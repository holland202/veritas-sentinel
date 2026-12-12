"""Evidence package assembly and integrity."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

from sentinel.context import ProgressionAssessment
from sentinel.detection import DetectionResult
from sentinel.ingestion import IngestionResult


def canonical_dumps(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_package_hash(package_dict: dict[str, Any]) -> str:
    copy = {k: v for k, v in package_dict.items() if k != "package_sha256"}
    return hashlib.sha256(canonical_dumps(copy).encode("utf-8")).hexdigest()


class EvidencePackage(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    schema_version: str = "0.1.0"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source_platform: str
    authorized_acquisition_method: str
    authorization_reference: str
    source_integrity_status: str
    session_id: str
    original_events: list[dict[str, Any]]
    detector_version: str
    signals_detected: list[dict[str, Any]]
    counter_indicators: list[dict[str, Any]]
    contradictions: list[dict[str, Any]]
    missing_context: list[str]
    progression_assessment: dict[str, Any] | None = None
    assessment_status: str
    verification_status: str = "not_submitted"
    verification_notes: str = ""
    human_review_status: str = "pending"
    package_sha256: str = ""
    limitations: list[str] = Field(default_factory=list)

    def finalize(self) -> "EvidencePackage":
        data = self.model_dump()
        data["package_sha256"] = ""
        self.package_sha256 = compute_package_hash(data)
        return self

    def verify_integrity(self) -> bool:
        data = self.model_dump()
        expected = data.pop("package_sha256", "")
        actual = compute_package_hash(data)
        return expected == actual


def assemble_evidence_package(
    ingestion: IngestionResult,
    detection: DetectionResult,
    progression: ProgressionAssessment,
) -> EvidencePackage:
    events_dicts = [e.model_dump() for e in ingestion.events]
    signals = [{"category": s.category, "supporting_event_ids": s.supporting_event_ids, "description": s.description, "confidence_note": s.confidence_note} for s in detection.signals]
    counters = [{"type": c.type, "supporting_event_ids": c.supporting_event_ids, "description": c.description} for c in detection.counter_indicators]
    assessment_status = "complete"
    if progression.labeled_stage == "INSUFFICIENT_EVIDENCE" and not detection.signals:
        assessment_status = "insufficient_evidence"

    pkg = EvidencePackage(
        source_platform=ingestion.source_platform,
        authorized_acquisition_method=ingestion.acquisition_method,
        authorization_reference=ingestion.authorization_reference,
        source_integrity_status=ingestion.integrity_status,
        session_id=ingestion.events[0].session_id if ingestion.events else "unknown",
        original_events=events_dicts,
        detector_version=detection.detector_version,
        signals_detected=signals,
        counter_indicators=counters,
        contradictions=detection.contradictions,
        missing_context=detection.missing_context,
        progression_assessment={
            "labeled_stage": progression.labeled_stage,
            "supporting_event_ids": progression.supporting_event_ids,
            "contradictory_event_ids": progression.contradictory_event_ids,
            "rationale": progression.rationale,
        },
        assessment_status=assessment_status,
        limitations=[
            "v0.1 experimental research prototype",
            "Heuristic detection only; not a validated threat prediction model",
            "Hashes establish integrity relative to captured material only",
            "No determination of criminal intent or dangerousness has been made",
            "Human review required for any consequential action",
        ],
    )
    return pkg.finalize()
