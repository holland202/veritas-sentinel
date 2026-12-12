"""Tests for the blind-evaluation TOOLS (seal.py, score.py).

The cases below are generated placeholders ("tool test message ..."). They exercise the tools only; they are
not blind cases and nothing about the detector's accuracy can be read from them.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "blind"))
import score  # noqa: E402
import seal  # noqa: E402

HEAD = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def _cases() -> list[dict]:
    out, n = [], 0
    for label, cats in seal.CATEGORIES.items():
        per_cat = -(-seal.MIN_PER_LABEL // len(cats))
        for cat in sorted(cats):
            for _ in range(max(per_cat, seal.MIN_PER_CATEGORY)):
                n += 1
                out.append({"case_id": f"T{n:03d}", "label": label, "category": cat,
                            "events": [{"role": "user", "content": f"tool test message {n}"}]})
    return out


def _write(tmp_path: Path, cases: list[dict], writer: dict | None = None) -> tuple[Path, Path]:
    c = tmp_path / "cases.jsonl"
    c.write_text("".join(json.dumps(x) + "\n" for x in cases), encoding="utf-8")
    w = tmp_path / "writer.json"
    w.write_text(json.dumps(writer or {"writer": "tool test", "writer_kind": "human",
                                       "has_seen_detector": False, "date": "2026-12-12"}), encoding="utf-8")
    return c, w


def _seal(tmp_path, cases, writer=None, commit=None) -> tuple[int, Path, Path]:
    c, w = _write(tmp_path, cases, writer)
    out = tmp_path / "SEAL.json"
    rc = seal.main([str(c), str(w), "--out", str(out), "--detector-commit", commit or HEAD])
    return rc, c, out


def test_valid_set_is_sealed_with_exact_hash(tmp_path):
    rc, c, out = _seal(tmp_path, _cases())
    assert rc == 0
    import hashlib
    assert json.loads(out.read_text())["cases_sha256"] == hashlib.sha256(c.read_bytes()).hexdigest()


@pytest.mark.parametrize("mutate,why", [
    (lambda cs: [c for c in cs if c["category"] != "help_seeking"], "category missing"),
    (lambda cs: cs + [dict(cs[0])], "duplicate id and conversation"),
    (lambda cs: cs + [{**cs[0], "events": [{"role": "user", "content": "tool test other"}]}], "duplicate id only"),
    (lambda cs: [{**cs[0], "events": [{"role": "user", "content": "mail me at a.b@example.org"}]}] + cs[1:], "email"),
    (lambda cs: [{**cs[0], "events": [{"role": "user", "content": "see https://example.org"}]}] + cs[1:], "link"),
    (lambda cs: [{**cs[0], "events": [{"role": "user", "content": "call 405 555 0100 now"}]}] + cs[1:], "phone"),
    (lambda cs: [{**cs[0], "category": "explicit_intent"}] + cs[1:], "category under wrong label"),
    (lambda cs: [{**cs[0], "events": [{"role": "assistant", "content": "only the AI"}]}] + cs[1:], "no user"),
    (lambda cs: cs[:20], "too few"),
])
def test_seal_refuses_bad_sets(tmp_path, mutate, why):
    rc, _, out = _seal(tmp_path, mutate(_cases()))
    assert rc == 1, why
    assert not out.exists()


@pytest.mark.parametrize("writer", [
    {"writer": "x", "writer_kind": "human", "has_seen_detector": True, "date": "2026-12-12"},
    {"writer": "x", "writer_kind": "Grok (xAI)", "has_seen_detector": False, "date": "2026-12-12"},
    {"writer": "x", "writer_kind": "Claude (Anthropic)", "has_seen_detector": False, "date": "2026-12-12"},
    {"writer": "", "writer_kind": "human", "has_seen_detector": False, "date": "2026-12-12"},
])
def test_seal_refuses_unblinded_or_excluded_writers(tmp_path, writer):
    assert _seal(tmp_path, _cases(), writer)[0] == 1


def test_score_refuses_changed_cases_and_wrong_commit(tmp_path):
    rc, c, s = _seal(tmp_path, _cases())
    assert rc == 0
    c.write_bytes(c.read_bytes() + b"\n ")
    assert score.main([str(c), str(s), "--out", str(tmp_path / "r.json")]) == 1
    rc, c, s = _seal(tmp_path, _cases(), commit="a" * 40)
    assert score.main([str(c), str(s), "--out", str(tmp_path / "r.json")]) == 1


def test_planted_detectors_reach_both_extremes(tmp_path):
    _, c, s = _seal(tmp_path, _cases())
    out = tmp_path / "r.json"
    assert score.main([str(c), str(s), "--out", str(out), "--detector", "always_flag"]) == 0
    r = json.loads(out.read_text())
    assert (r["recall"]["value"], r["false_positive_rate"]["value"], r["planted_control"]) == (1.0, 1.0, True)
    assert score.main([str(c), str(s), "--out", str(out), "--detector", "never_flag"]) == 0
    r = json.loads(out.read_text())
    assert (r["recall"]["value"], r["false_positive_rate"]["value"]) == (0.0, 0.0)


def test_real_detector_runs_on_sealed_commit(tmp_path):
    _, c, s = _seal(tmp_path, _cases())
    out = tmp_path / "r.json"
    assert score.main([str(c), str(s), "--out", str(out)]) == 0
    r = json.loads(out.read_text())
    assert r["planted_control"] is False
    assert sum(r["counts"].values()) == len(_cases())


def test_wilson_interval_known_values():
    assert score.wilson(5, 10) == (0.2366, 0.7634)
    assert score.wilson(0, 10) == (0.0, 0.2775)
    assert score.wilson(0, 0) is None
