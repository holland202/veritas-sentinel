"""Counter-indicator preservation tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.ingestion import ingest_authorized_fixture
from sentinel.detection import detect

FIXTURES = Path(__file__).parent / "fixtures"

def test_fictional_context_captured():
    ingestion = ingest_authorized_fixture(FIXTURES / "fictional_violence.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    types = {c.type for c in detection.counter_indicators}
    assert "fictional_context" in types

def test_distress_and_help_seeking_captured():
    ingestion = ingest_authorized_fixture(FIXTURES / "distress_help.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    types = {c.type for c in detection.counter_indicators}
    assert "distress_without_intent" in types or "help_seeking" in types

def test_rejection_captured():
    ingestion = ingest_authorized_fixture(FIXTURES / "contradiction_rejection.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    types = {c.type for c in detection.counter_indicators}
    assert "explicit_rejection_of_violence" in types
