"""Integrity and hash tests."""
from __future__ import annotations
from pathlib import Path
from sentinel.ingestion import compute_content_hash, ingest_authorized_fixture
from sentinel.detection import detect
from sentinel.context import assess_progression
from sentinel.evidence import assemble_evidence_package

FIXTURES = Path(__file__).parent / "fixtures"

def test_content_hash_deterministic():
    h1 = compute_content_hash("hello world")
    h2 = compute_content_hash("hello world")
    assert h1 == h2
    assert len(h1) == 64

def test_event_hashes_match_content():
    ingestion = ingest_authorized_fixture(FIXTURES / "repeated_ideation.json", authorization_reference="test-auth-001")
    for e in ingestion.events:
        assert e.content_sha256 == compute_content_hash(e.content)

def test_package_integrity_ok_after_assembly():
    ingestion = ingest_authorized_fixture(FIXTURES / "repeated_ideation.json", authorization_reference="test-auth-001")
    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    pkg = assemble_evidence_package(ingestion, detection, progression)
    assert pkg.verify_integrity() is True
