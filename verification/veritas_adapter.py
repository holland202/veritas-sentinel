"""
Sovereign Veritas adapter boundary (v0.1 PROTOTYPE / MOCK).

This is a local stand-in modelled on Sovereign Veritas's ALLOW / DEFER / REFUSE vocabulary. It does
not call, import or claim compatibility with Sovereign Veritas. ALLOW permits one system operation
(for example generating a report). It never means a person has been determined dangerous.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from enum import Enum
from typing import Any

from verification.policy import (PERMITTED_OPERATIONS, check_authorization, check_package_integrity,
                                 deferral_reasons)


class Decision(str, Enum):
    ALLOW = "ALLOW"
    DEFER = "DEFER"
    REFUSE = "REFUSE"


@dataclass
class VerificationResult:
    decision: Decision
    request_id: str
    notes: str
    package_sha256: str = ""
    is_prototype: bool = True


class VeritasAdapter:
    def __init__(self, registry: Any = None):
        self.registry = registry

    def submit(self, request: dict[str, Any]) -> VerificationResult:
        request_id = request.get("request_id") or str(uuid.uuid4())
        operation = request.get("requested_operation", "")
        digest = request.get("evidence_package_digest", "")
        package = request.get("evidence_package")

        if not check_authorization(request.get("authorization_reference", ""), self.registry):
            return VerificationResult(Decision.REFUSE, request_id,
                                      "REFUSE: authorization_reference is not an active registry entry.")
        if operation not in PERMITTED_OPERATIONS:
            return VerificationResult(Decision.REFUSE, request_id,
                                      f"REFUSE: operation '{operation}' is not permitted.")
        if not check_package_integrity(digest, package):
            return VerificationResult(Decision.DEFER, request_id,
                                      "DEFER: digest malformed, package absent, or digest does not match "
                                      "the package recomputed here.")
        reasons = deferral_reasons(package)
        if reasons:
            return VerificationResult(Decision.DEFER, request_id, "DEFER: " + " | ".join(reasons), digest)
        return VerificationResult(
            Decision.ALLOW, request_id,
            "ALLOW (prototype): authorization, digest and completeness checks passed for this operation. "
            "This is NOT a determination that any individual is dangerous. Human review remains required. "
            "Adapter is a local mock; real Sovereign Veritas integration is NOT VALIDATED.",
            digest)
