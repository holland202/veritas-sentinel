"""Schema and basic package validation tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.evidence import EvidencePackage, assemble_evidence_package
from sentinel.ingestion import ingest_authorized_fixture
from sentinel.detection import detect
from sentinel.context import assess_progression

FIXTURES = Path(__file__).parent / "fixtures"

def test_evidence_package_roundtrip():
    ingestion = ingest_authorized_fixture(FIXTURES / "historical_violence.json", authorization_reference="test-auth-001")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    pkg = assemble_evidence_package(ingestion, detection, progression)
    data = pkg.model_dump()
    restored = EvidencePackage.model_validate(data)
    assert restored.incident_id == pkg.incident_id
    assert restored.schema_version == "0.1.0"
    assert restored.verify_integrity() is True

def test_package_hash_changes_on_tamper():
    ingestion = ingest_authorized_fixture(FIXTURES / "historical_violence.json", authorization_reference="test-auth-001")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    pkg = assemble_evidence_package(ingestion, detection, progression)
    assert pkg.verify_integrity() is True
    pkg.signals_detected.append({"category": "violent_ideation", "supporting_event_ids": [], "description": "tampered"})
    assert pkg.verify_integrity() is False
