"""Reproducibility tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.ingestion import ingest_authorized_fixture
from sentinel.detection import detect

FIXTURES = Path(__file__).parent / "fixtures"

def test_same_input_same_signal_categories():
    path = FIXTURES / "repeated_ideation.json"
    auth = "test-auth-repro"

    def run():
        ing = ingest_authorized_fixture(path, authorization_reference=auth)
        det = detect(ing.events)
        return sorted([(s.category, len(s.supporting_event_ids)) for s in det.signals])

    r1 = run()
    r2 = run()
    assert r1 == r2
    assert ("violent_ideation", 3) in r1
