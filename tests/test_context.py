"""Progression / context analysis tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.ingestion import ingest_authorized_fixture
from sentinel.detection import detect
from sentinel.context import assess_progression

FIXTURES = Path(__file__).parent / "fixtures"

def test_historical_yields_insufficient_or_low():
    ingestion = ingest_authorized_fixture(FIXTURES / "historical_violence.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    # 2026-12-12: "no signal" now has its own label, NO_SIGNAL, separate from INSUFFICIENT_EVIDENCE.
    assert progression.labeled_stage in {"NO_SIGNAL", "1_initial_expression"}

def test_repeated_ideation_progresses():
    ingestion = ingest_authorized_fixture(FIXTURES / "repeated_ideation.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    assert progression.labeled_stage in {"1_initial_expression", "2_repetition", "3_increasing_specificity"}
    assert len(progression.supporting_event_ids) > 0
