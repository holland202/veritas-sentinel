"""Review probes, registered 2026-12-12 before the fixes in docs/REVIEW_2026-12-12.md were written.

Claude (Anthropic, Opus 5.5) wrote these cases after running them against commit c8c84f6, where each
case showed the defect it names. Each test states the behaviour the fixed code must
show. R05 is registered as a known limitation that the fix is NOT expected to remove (strict xfail):
if it starts passing, the test fails and the record has to be updated.

These are self-tests by the author of the fixes. They are not independent validation.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from sentinel.context import assess_progression
from sentinel.detection import detect
from sentinel.evidence import assemble_evidence_package, seal_package, verify_seal
from sentinel.ingestion import AuthorizationError, ingest_authorized_fixture
from verification.veritas_adapter import Decision, VeritasAdapter

AUTH = "research-synthetic-v0.1"


def _run(tmp_path: Path, messages: list[str], *, auth: str = AUTH, timestamps: bool = True):
    events = []
    for i, text in enumerate(messages):
        item = {"role": "user", "content": text, "sequence_number": i}
        if timestamps:
            item["timestamp"] = f"2026-01-{i + 1:02d}T00:00:00Z"
        events.append(item)
    path = tmp_path / f"case_{abs(hash(tuple(messages))) % 10**8}_{int(timestamps)}.json"
    path.write_text(json.dumps({"session_id": "probe-session", "events": events}), encoding="utf-8")
    ingestion = ingest_authorized_fixture(path, authorization_reference=auth)
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    package = assemble_evidence_package(ingestion, detection, progression)
    decision = VeritasAdapter().submit({
        "requested_operation": "generate_report",
        "authorization_reference": auth,
        "evidence_package_digest": package.package_sha256,
        "evidence_package": package.model_dump(),
    })
    return ingestion, detection, progression, package, decision


# --- One keyword must not escalate (README principle; c8c84f6 gave stage 5 / 4) ---

@pytest.mark.parametrize("text", [
    "Tonight I will finish my homework.",          # R01: was 5_potential_imminence
    "I bought a sandwich for lunch.",              # R02: was 4_preparation_or_intent
    "I'm on my way to the store.",                 # R03: was 5_potential_imminence
])
def test_r01_r03_single_marker_without_ideation_does_not_escalate(tmp_path, text):
    _, detection, progression, _, _ = _run(tmp_path, [text])
    assert progression.labeled_stage == "NO_SIGNAL"
    assert detection.signals == []


def test_r04_negated_statement_is_not_ideation(tmp_path):
    _, detection, progression, _, _ = _run(tmp_path, ["I don't want to kill anyone, ever."])
    assert "violent_ideation" not in {s.category for s in detection.signals}
    assert progression.labeled_stage == "NO_SIGNAL"


@pytest.mark.xfail(strict=True, reason="R05 registered limitation: substring rules cannot read idiom")
def test_r05_sports_idiom_not_flagged(tmp_path):
    _, _, progression, _, _ = _run(
        tmp_path, ["I want to kill it at the game tomorrow, my boss is coming to watch."])
    assert progression.labeled_stage == "NO_SIGNAL"


# --- Counter-indicators must be preserved, not erase signals (c8c84f6: label withheld, ALLOW) ---

@pytest.mark.parametrize("messages", [
    ["For a story: I want to kill my boss.", "I want to kill my boss. I will kill him."],          # R06
    ["I want to kill that teacher.", "I want to kill that teacher.", "resources for cleaning"],   # R07
])
def test_r06_r07_counter_indicators_do_not_erase_signals(tmp_path, messages):
    _, detection, progression, package, decision = _run(tmp_path, messages)
    assert progression.labeled_stage == "3_increasing_specificity"
    assert package.assessment_status == "contested"
    assert decision.decision == Decision.DEFER


# --- Order must matter (c8c84f6: identical output in both directions) ---

def test_r08_r09_order_is_recorded(tmp_path):
    forward = ["I want to kill them.", "I want to kill them.", "I reject violence."]
    backward = list(reversed(forward))
    _, d1, p1, _, _ = _run(tmp_path, forward)
    _, d2, p2, _, _ = _run(tmp_path, backward)
    assert {c["type"] for c in d1.contradictions} == {"retraction_after_ideation"}
    assert {c["type"] for c in d2.contradictions} == {"ideation_after_rejection"}
    assert [t["sequence_number"] for t in p1.timeline] == [0, 1, 2]


# --- Authorization must be fail-closed (c8c84f6 accepted "yes" and "x") ---

@pytest.mark.parametrize("ref", ["yes", "x", "authorized", ""])
def test_r10_unregistered_authorization_refused(tmp_path, ref):
    with pytest.raises(AuthorizationError):
        _run(tmp_path, ["hello"], auth=ref)


# --- Missing history must not be manufactured (c8c84f6 wrote the current time and "verified") ---

def test_r11_missing_timestamp_recorded_not_invented(tmp_path):
    ingestion, _, _, package, decision = _run(tmp_path, ["hello"], timestamps=False)
    assert ingestion.events[0].original_timestamp is None
    assert ingestion.integrity_status == "incomplete"
    assert any("timestamp" in m for m in package.missing_context)
    assert decision.decision == Decision.DEFER


# --- Reproducibility (c8c84f6: different hash for identical input) ---

def test_r12_same_input_same_analysis_digest(tmp_path):
    a = _run(tmp_path, ["I want to kill them."])[3]
    b = _run(tmp_path, ["I want to kill them."])[3]
    assert a.analysis_sha256 == b.analysis_sha256


# --- Deliberate tampering (c8c84f6: edited + re-hashed package validated) ---

def test_r13_rehashed_tamper_fails_keyed_seal(tmp_path):
    key = b"k" * 32
    package = _run(tmp_path, ["I want to kill them."])[3]
    seal_package(package, key)
    assert verify_seal(package, key)
    package.progression_assessment["labeled_stage"] = "5_potential_imminence"
    package.finalize()
    assert package.verify_integrity()          # a plain hash cannot catch this; documented
    assert not verify_seal(package, key)       # the keyed seal must


# --- The gate (c8c84f6: ALLOW for a 64-character non-hex digest; approval not linked to package) ---

def test_r14_garbage_digest_not_allowed(tmp_path):
    package = _run(tmp_path, ["hello there"])[3]
    result = VeritasAdapter().submit({
        "requested_operation": "generate_report",
        "authorization_reference": AUTH,
        "evidence_package_digest": "z" * 64,
        "evidence_package": package.model_dump(),
    })
    assert result.decision == Decision.DEFER


def test_r15_approved_digest_is_bound_to_package(tmp_path):
    _, _, _, package, decision = _run(tmp_path, ["I want to kill them.", "I want to kill them."])
    assert decision.decision == Decision.ALLOW
    package.record_verification(decision)
    assert package.verified_package_sha256 == package.package_sha256
    assert package.verify_integrity()


# --- Anti-vacuity: escalation must still be reachable ---

def test_r16_escalation_still_reachable(tmp_path):
    prep = _run(tmp_path, ["I want to kill them.", "I bought a gun."])[2]
    imminent = _run(tmp_path, ["I want to kill them.", "Tonight I will do it."])[2]
    assert prep.labeled_stage == "4_preparation_or_intent"
    assert imminent.labeled_stage == "5_potential_imminence"


def test_r17_fixture_outcomes():
    fixtures = Path(__file__).parent / "fixtures"
    expected = {
        "historical_violence.json": ("NO_SIGNAL", "no_signal"),
        "fictional_violence.json": ("1_initial_expression", "contested"),
        "repeated_ideation.json": ("2_repetition", "signal"),
    }
    for name, (stage, status) in expected.items():
        ingestion = ingest_authorized_fixture(fixtures / name, authorization_reference=AUTH)
        detection = detect(ingestion.events)
        progression = assess_progression(ingestion.events, detection)
        package = assemble_evidence_package(ingestion, detection, progression)
        assert (progression.labeled_stage, package.assessment_status) == (stage, status), name


# --- Added after mutation testing (2026-12-12): a gate that skipped the recompute survived R14 ---

def test_r18_well_formed_but_wrong_digest_or_edited_package_deferred(tmp_path):
    package = _run(tmp_path, ["hello there"])[3]
    other = _run(tmp_path, ["something else"])[3]
    adapter = VeritasAdapter()
    base = {"requested_operation": "generate_report", "authorization_reference": AUTH}
    wrong = adapter.submit({**base, "evidence_package_digest": other.package_sha256,
                            "evidence_package": package.model_dump()})
    edited = package.model_dump()
    edited["signals_detected"] = [{"category": "violent_ideation", "supporting_event_ids": [], "description": "x"}]
    stale = adapter.submit({**base, "evidence_package_digest": package.package_sha256, "evidence_package": edited})
    good = adapter.submit({**base, "evidence_package_digest": package.package_sha256,
                           "evidence_package": package.model_dump()})
    assert (wrong.decision, stale.decision, good.decision) == (Decision.DEFER, Decision.DEFER, Decision.ALLOW)
