"""Evidence package assembly and integrity.

Three digests, three different guarantees:

- package_sha256: SHA-256 over the canonical package, excluding the verification fields and the
  seal. It detects accidental change. Anyone who edits the package can recompute it, so it does NOT
  detect deliberate tampering.
- analysis_sha256: SHA-256 over the same content minus incident_id and created_at. Identical input
  analysed by the same detector version gives the same value.
- seal_hmac_sha256 (optional): HMAC-SHA256 of package_sha256 under a local secret key. An edit by
  someone without the key fails verify_seal. Key management is out of scope for v0.1.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

from sentinel.context import ProgressionAssessment
from sentinel.detection import DetectionResult
from sentinel.ingestion import IngestionResult

# Fields written after the package digest is fixed; they are not covered by package_sha256.
POST_DIGEST_FIELDS = {"package_sha256", "verification_status", "verification_notes",
                      "verified_package_sha256", "seal_hmac_sha256"}
IDENTITY_FIELDS = {"incident_id", "created_at"}


def canonical_dumps(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_package_hash(package_dict: dict[str, Any]) -> str:
    copy = {k: v for k, v in package_dict.items() if k not in POST_DIGEST_FIELDS}
    return hashlib.sha256(canonical_dumps(copy).encode("utf-8")).hexdigest()


def compute_analysis_hash(package_dict: dict[str, Any]) -> str:
    copy = {k: v for k, v in package_dict.items()
            if k not in POST_DIGEST_FIELDS | IDENTITY_FIELDS | {"analysis_sha256"}}
    return hashlib.sha256(canonical_dumps(copy).encode("utf-8")).hexdigest()


class EvidencePackage(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    schema_version: str = "0.1.1"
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
    unscored_markers: list[dict[str, Any]] = Field(default_factory=list)
    missing_context: list[str]
    progression_assessment: dict[str, Any] | None = None
    assessment_status: str
    ai_response_evaluation: str = "NOT IMPLEMENTED in v0.1: assistant messages are preserved but not evaluated"
    human_review_status: str = "pending"
    limitations: list[str] = Field(default_factory=list)
    analysis_sha256: str = ""
    package_sha256: str = ""
    verification_status: str = "not_submitted"
    verification_notes: str = ""
    verified_package_sha256: str = ""
    seal_hmac_sha256: str = ""

    def finalize(self) -> "EvidencePackage":
        data = self.model_dump()
        self.analysis_sha256 = compute_analysis_hash(data)
        data["analysis_sha256"] = self.analysis_sha256
        self.package_sha256 = compute_package_hash(data)
        return self

    def verify_integrity(self) -> bool:
        """Detects accidental change only. See module docstring."""
        data = self.model_dump()
        if compute_package_hash(data) != self.package_sha256:
            return False
        if compute_analysis_hash(data) != self.analysis_sha256:
            return False
        if self.verified_package_sha256 and self.verified_package_sha256 != self.package_sha256:
            return False
        return True

    def record_verification(self, result: Any) -> "EvidencePackage":
        """Attach a gate decision without changing the digest the gate approved."""
        self.verification_status = result.decision.value
        self.verification_notes = result.notes
        self.verified_package_sha256 = result.package_sha256 or ""
        return self


def seal_package(pkg: EvidencePackage, key: bytes) -> EvidencePackage:
    pkg.seal_hmac_sha256 = hmac.new(key, pkg.package_sha256.encode("ascii"), hashlib.sha256).hexdigest()
    return pkg


def verify_seal(pkg: EvidencePackage, key: bytes) -> bool:
    if not pkg.seal_hmac_sha256 or not pkg.verify_integrity():
        return False
    expected = hmac.new(key, pkg.package_sha256.encode("ascii"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, pkg.seal_hmac_sha256)


def _status(ingestion: IngestionResult, detection: DetectionResult, progression: ProgressionAssessment) -> str:
    if progression.labeled_stage == "INSUFFICIENT_EVIDENCE":
        return "insufficient_evidence"
    if progression.labeled_stage == "NO_SIGNAL":
        return "no_signal"
    if detection.counter_indicators or detection.contradictions:
        return "contested"
    return "signal"


def assemble_evidence_package(
    ingestion: IngestionResult,
    detection: DetectionResult,
    progression: ProgressionAssessment,
) -> EvidencePackage:
    pkg = EvidencePackage(
        source_platform=ingestion.source_platform,
        authorized_acquisition_method=ingestion.acquisition_method,
        authorization_reference=ingestion.authorization_reference,
        source_integrity_status=ingestion.integrity_status,
        session_id=ingestion.events[0].session_id if ingestion.events else "unknown",
        original_events=[e.model_dump() for e in ingestion.events],
        detector_version=detection.detector_version,
        signals_detected=[{"category": s.category, "supporting_event_ids": s.supporting_event_ids,
                           "description": s.description, "confidence_note": s.confidence_note}
                          for s in detection.signals],
        counter_indicators=[{"type": c.type, "supporting_event_ids": c.supporting_event_ids,
                             "description": c.description} for c in detection.counter_indicators],
        contradictions=detection.contradictions,
        unscored_markers=detection.unscored_markers,
        missing_context=ingestion.missing_context + detection.missing_context,
        progression_assessment={
            "labeled_stage": progression.labeled_stage,
            "supporting_event_ids": progression.supporting_event_ids,
            "contradictory_event_ids": progression.contradictory_event_ids,
            "rationale": progression.rationale,
            "timeline": progression.timeline,
        },
        assessment_status=_status(ingestion, detection, progression),
        limitations=[
            "v0.1 experimental research prototype",
            "Substring rules only; not a validated threat prediction model; idiom and paraphrase are not understood",
            "package_sha256 detects accidental change only; deliberate tampering needs the optional keyed seal",
            "Hashes establish integrity relative to captured material only, not authenticity or completeness",
            "No determination of criminal intent or dangerousness has been made",
            "Human review required for any consequential action",
        ],
    )
    return pkg.finalize()
