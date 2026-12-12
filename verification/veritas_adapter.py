"""
Sovereign Veritas adapter boundary (v0.1 PROTOTYPE / MOCK).

ALLOW never means a person has been determined dangerous.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from enum import Enum
from typing import Any

from verification.policy import check_authorization, check_package_integrity


class Decision(str, Enum):
    ALLOW = "ALLOW"
    DEFER = "DEFER"
    REFUSE = "REFUSE"


@dataclass
class VerificationResult:
    decision: Decision
    request_id: str
    notes: str
    is_prototype: bool = True


class VeritasAdapter:
    def __init__(self, strict: bool = True):
        self.strict = strict
        self._prototype = True

    def submit(self, request: dict[str, Any]) -> VerificationResult:
        request_id = request.get("request_id") or str(uuid.uuid4())
        auth_ref = request.get("authorization_reference", "")
        digest = request.get("evidence_package_digest", "")
        operation = request.get("requested_operation", "")

        if not check_authorization(auth_ref):
            return VerificationResult(
                decision=Decision.REFUSE,
                request_id=request_id,
                notes="REFUSE: missing or invalid authorization_reference. Unauthorized operations are prohibited.",
            )

        if operation not in {"generate_report", "escalate_to_human", "archive"}:
            return VerificationResult(
                decision=Decision.REFUSE,
                request_id=request_id,
                notes=f"REFUSE: operation '{operation}' is not permitted.",
            )

        if not check_package_integrity(digest):
            return VerificationResult(
                decision=Decision.DEFER,
                request_id=request_id,
                notes="DEFER: evidence package digest missing or malformed. Integrity cannot be verified.",
            )

        return VerificationResult(
            decision=Decision.ALLOW,
            request_id=request_id,
            notes=(
                "ALLOW (prototype): authorization and basic integrity checks passed. "
                "This permits the requested system operation (e.g., generate report). "
                "It does NOT constitute a determination that any individual is dangerous. "
                "Human review remains required for consequential decisions. "
                "Adapter is a prototype/mock; real Sovereign Veritas integration is NOT VALIDATED."
            ),
        )
