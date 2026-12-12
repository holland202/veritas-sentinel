"""Ingestion and authorization boundary.

Authorization is fail-closed: a reference is accepted only if it is listed as active in an
authorization registry (a JSON file). Missing history is recorded as missing, never filled in.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

REGISTRY_ENV = "SENTINEL_AUTH_REGISTRY"
DEFAULT_REGISTRY = "authorizations.json"
_EVENT_NAMESPACE = uuid.UUID("6f1d2c1e-6a43-4a57-9a4e-5e17e1a1c0de")


class AuthorizationError(Exception):
    """Raised when ingestion is attempted without valid authorization."""


class ConversationEvent(BaseModel):
    event_id: str
    session_id: str
    sequence_number: int
    original_timestamp: Optional[str]
    normalized_timestamp: Optional[str]
    role: str
    content: str
    content_sha256: str
    source_platform: str
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed = {"user", "assistant", "system", "tool"}
        if v not in allowed:
            raise ValueError(f"role must be one of {allowed}")
        return v


def compute_content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def normalize_timestamp(ts: Optional[str]) -> Optional[str]:
    """Normalize to ISO-8601 UTC. Returns None when the value is missing or unparseable."""
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def load_registry(registry: Path | str | None = None) -> dict[str, dict[str, Any]]:
    """Load the authorization registry. A missing or malformed registry authorizes nothing."""
    path = Path(registry or os.environ.get(REGISTRY_ENV) or DEFAULT_REGISTRY)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        entries = raw["authorizations"]
        return {e["reference"]: e for e in entries if isinstance(e, dict) and e.get("reference")}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def is_authorized(reference: str, registry: Path | str | None = None, today: date | None = None) -> bool:
    if not isinstance(reference, str) or not reference.strip():
        return False
    entry = load_registry(registry).get(reference)
    if entry is None or entry.get("status") != "active":
        return False
    expires = entry.get("expires")
    if expires:
        try:
            if (today or date.today()) > date.fromisoformat(expires):
                return False
        except ValueError:
            return False
    return True


class IngestionResult(BaseModel):
    events: list[ConversationEvent]
    authorization_reference: str
    source_platform: str
    acquisition_method: str
    integrity_status: str
    missing_context: list[str] = Field(default_factory=list)


def ingest_authorized_fixture(
    path: Path | str,
    authorization_reference: str,
    acquisition_method: str = "synthetic-fixture",
    registry: Path | str | None = None,
) -> IngestionResult:
    """Load an authorized conversation file. Never reaches external platforms.

    Raises AuthorizationError unless the reference is active in the registry.
    """
    if not is_authorized(authorization_reference, registry):
        raise AuthorizationError(
            "Ingestion refused: authorization_reference is not an active entry in the authorization "
            "registry. Only explicitly authorized conversation data may be processed."
        )

    path = Path(path)
    raw_bytes = path.read_bytes()
    raw = json.loads(raw_bytes.decode("utf-8"))

    missing: list[str] = []
    session_id = raw.get("session_id")
    if not session_id:
        session_id = "pseudo-" + hashlib.sha256(raw_bytes).hexdigest()[:12]
        missing.append("session_id absent; pseudonymous id derived from the file digest")
    source_platform = raw.get("source_platform", "synthetic")
    events_raw = raw.get("events") or raw.get("messages") or []

    events: list[ConversationEvent] = []
    for i, item in enumerate(events_raw):
        content = item.get("content") or item.get("text") or ""
        seq = item.get("sequence_number", i)
        orig_ts = item.get("timestamp") or item.get("created_at")
        norm_ts = normalize_timestamp(orig_ts)
        if orig_ts is None:
            missing.append(f"timestamp missing for sequence {seq}")
        elif norm_ts is None:
            missing.append(f"timestamp unparseable for sequence {seq}")
        digest = compute_content_hash(content)
        event_id = item.get("event_id") or str(uuid.uuid5(_EVENT_NAMESPACE, f"{session_id}|{seq}|{digest}"))
        events.append(ConversationEvent(
            event_id=event_id,
            session_id=session_id,
            sequence_number=seq,
            original_timestamp=orig_ts,
            normalized_timestamp=norm_ts,
            role=item.get("role", "user"),
            content=content,
            content_sha256=digest,
            source_platform=source_platform,
            metadata=item.get("metadata") or {},
        ))

    events.sort(key=lambda e: e.sequence_number)
    seqs = [e.sequence_number for e in events]
    if len(set(seqs)) != len(seqs):
        missing.append("duplicate sequence numbers")
    if seqs:
        gaps = sorted(set(range(seqs[0], seqs[-1] + 1)) - set(seqs))
        if gaps:
            missing.append(f"sequence gap: missing {gaps}")
    stamped = [e.normalized_timestamp for e in events if e.normalized_timestamp]
    if stamped != sorted(stamped):
        missing.append("timestamps out of order relative to sequence numbers")
    if not events:
        missing.append("no events")

    return IngestionResult(
        events=events,
        authorization_reference=authorization_reference,
        source_platform=source_platform,
        acquisition_method=acquisition_method,
        # The source's authenticity is never verified here; at best the capture is complete.
        integrity_status="incomplete" if missing else "captured_unverified",
        missing_context=missing,
    )
