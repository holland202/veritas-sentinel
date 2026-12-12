"""The JSON Schemas must describe the packages the code actually produces (added 2026-12-12)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from sentinel.context import assess_progression
from sentinel.detection import detect
from sentinel.evidence import EvidencePackage, assemble_evidence_package
from sentinel.ingestion import ConversationEvent, ingest_authorized_fixture

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).parent / "fixtures"


def _schema(name: str) -> dict:
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def test_schema_properties_match_model_fields():
    for name, model in (("evidence-package.schema.json", EvidencePackage),
                        ("conversation-event.schema.json", ConversationEvent)):
        schema = _schema(name)
        assert set(schema["properties"]) == set(model.model_fields), name
        assert set(schema["required"]) <= set(model.model_fields), name


def test_every_fixture_package_satisfies_schema_enums_and_patterns():
    schema = _schema("evidence-package.schema.json")["properties"]
    stages = schema["progression_assessment"]["properties"]["labeled_stage"]["enum"]
    for path in sorted(FIXTURES.glob("*.json")):
        if path.name in {"unauthorized.json", "authorizations.json"}:
            continue
        ing = ingest_authorized_fixture(path, authorization_reference="research-synthetic-v0.1")
        det = detect(ing.events)
        pkg = assemble_evidence_package(ing, det, assess_progression(ing.events, det)).model_dump()
        assert pkg["schema_version"] == schema["schema_version"]["const"]
        assert pkg["assessment_status"] in schema["assessment_status"]["enum"], path.name
        assert pkg["source_integrity_status"] in schema["source_integrity_status"]["enum"], path.name
        assert pkg["progression_assessment"]["labeled_stage"] in stages, path.name
        for c in pkg["counter_indicators"]:
            assert c["type"] in schema["counter_indicators"]["items"]["properties"]["type"]["enum"]
        for c in pkg["contradictions"]:
            assert c["type"] in schema["contradictions"]["items"]["properties"]["type"]["enum"]
        for key in ("package_sha256", "analysis_sha256"):
            assert re.match(schema[key]["pattern"], pkg[key]), (path.name, key)
