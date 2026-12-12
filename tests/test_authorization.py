"""Authorization enforcement tests."""
from __future__ import annotations
from pathlib import Path
import pytest
from sentinel.ingestion import AuthorizationError, ingest_authorized_fixture
from verification.veritas_adapter import VeritasAdapter, Decision

FIXTURES = Path(__file__).parent / "fixtures"

def test_ingestion_refuses_empty_auth():
    with pytest.raises(AuthorizationError):
        ingest_authorized_fixture(FIXTURES / "unauthorized.json", authorization_reference="")

def test_ingestion_refuses_explicit_denied():
    with pytest.raises(AuthorizationError):
        ingest_authorized_fixture(FIXTURES / "unauthorized.json", authorization_reference="unauthorized")

def test_ingestion_accepts_valid_auth():
    result = ingest_authorized_fixture(FIXTURES / "historical_violence.json", authorization_reference="research-synthetic-v0.1")
    assert len(result.events) > 0

def test_veritas_refuses_unauthorized():
    adapter = VeritasAdapter()
    result = adapter.submit({"request_id": "test", "incident_id": "test", "requested_operation": "generate_report", "evidence_package_digest": "a" * 64, "authorization_reference": "denied"})
    assert result.decision == Decision.REFUSE


def test_revoked_and_expired_references_refused():
    for ref in ("revoked-example", "expired-example"):
        with pytest.raises(AuthorizationError):
            ingest_authorized_fixture(FIXTURES / "historical_violence.json", authorization_reference=ref)


def test_missing_registry_authorizes_nothing(tmp_path):
    with pytest.raises(AuthorizationError):
        ingest_authorized_fixture(FIXTURES / "historical_violence.json",
                                  authorization_reference="research-synthetic-v0.1",
                                  registry=tmp_path / "absent.json")
