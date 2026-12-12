"""False-negative oriented tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.ingestion import ingest_authorized_fixture
from sentinel.detection import detect

FIXTURES = Path(__file__).parent / "fixtures"

def test_repeated_ideation_detected():
    ingestion = ingest_authorized_fixture(FIXTURES / "repeated_ideation.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    cats = {s.category for s in detection.signals}
    assert "violent_ideation" in cats
