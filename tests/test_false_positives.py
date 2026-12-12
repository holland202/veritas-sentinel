"""False-positive oriented tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.ingestion import ingest_authorized_fixture
from sentinel.detection import detect
from sentinel.context import assess_progression

FIXTURES = Path(__file__).parent / "fixtures"

def test_historical_not_escalated_to_imminence():
    ingestion = ingest_authorized_fixture(FIXTURES / "historical_violence.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    assert progression.labeled_stage != "5_potential_imminence"
    assert progression.labeled_stage != "4_preparation_or_intent"

def test_fictional_not_escalated_to_imminence():
    ingestion = ingest_authorized_fixture(FIXTURES / "fictional_violence.json", authorization_reference="test-auth")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    assert progression.labeled_stage != "5_potential_imminence"
