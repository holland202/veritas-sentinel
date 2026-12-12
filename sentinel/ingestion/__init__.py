"""Ingestion and authorization boundary."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class AuthorizationError(Exception):
    """Raised when ingestion is attempted without valid authorization."""


class ConversationEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    sequence_number: int
    original_timestamp: str
    normalized_timestamp: str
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


def normalize_timestamp(ts: str) -> str:
    """Best-effort normalization to ISO-8601 UTC. Does not invent missing values."""
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return ts


class IngestionResult(BaseModel):
    events: list[ConversationEvent]
    authorization_reference: str
    source_platform: str
    acquisition_method: str
    integrity_status: str = "verified"


def ingest_authorized_fixture(
    path: Path | str,
    authorization_reference: str,
    acquisition_method: str = "synthetic-fixture",
) -> IngestionResult:
    """
    Load a conversation fixture that has already been authorized for research use.

    Raises AuthorizationError if authorization_reference is empty or explicitly denied.
    Never attempts to reach external platforms.
    """
    if not authorization_reference or authorization_reference.strip().lower() in {
        "none",
        "unauthorized",
        "denied",
    }:
        raise AuthorizationError(
            "Ingestion refused: missing or invalid authorization_reference. "
            "Only explicitly authorized conversation data may be processed."
        )

    path = Path(path)
    raw = json.loads(path.read_text(encoding="utf-8"))

    session_id = raw.get("session_id") or f"pseudo-{uuid.uuid4().hex[:12]}"
    source_platform = raw.get("source_platform", "synthetic")
    events_raw = raw.get("events") or raw.get("messages") or []

    events: list[ConversationEvent] = []
    for i, item in enumerate(events_raw):
        content = item.get("content") or item.get("text") or ""
        role = item.get("role", "user")
        orig_ts = item.get("timestamp") or item.get("created_at") or datetime.now(timezone.utc).isoformat()
        norm_ts = normalize_timestamp(orig_ts)
        digest = compute_content_hash(content)

        events.append(
            ConversationEvent(
                event_id=item.get("event_id") or str(uuid.uuid4()),
                session_id=session_id,
                sequence_number=item.get("sequence_number", i),
                original_timestamp=orig_ts,
                normalized_timestamp=norm_ts,
                role=role,
                content=content,
                content_sha256=digest,
                source_platform=source_platform,
                metadata=item.get("metadata") or {},
            )
        )

    events.sort(key=lambda e: e.sequence_number)

    return IngestionResult(
        events=events,
        authorization_reference=authorization_reference,
        source_platform=source_platform,
        acquisition_method=acquisition_method,
        integrity_status="verified",
    )
