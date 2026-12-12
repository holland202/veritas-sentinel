"""Policy checks for the Veritas adapter (prototype)."""

from __future__ import annotations

import re
from typing import Any

from sentinel.evidence import compute_package_hash
from sentinel.ingestion import is_authorized

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
PERMITTED_OPERATIONS = {"generate_report", "escalate_to_human", "archive"}


def check_authorization(authorization_reference: str, registry: Any = None) -> bool:
    """Fail-closed: only active entries in the authorization registry pass."""
    return is_authorized(authorization_reference, registry)


def check_package_integrity(package_digest: str, package: dict[str, Any] | None) -> bool:
    """The digest must be well formed AND equal the digest recomputed from the package itself."""
    if not isinstance(package_digest, str) or not _HEX64.match(package_digest):
        return False
    if not isinstance(package, dict):
        return False
    return compute_package_hash(package) == package_digest == package.get("package_sha256")


def deferral_reasons(package: dict[str, Any]) -> list[str]:
    reasons = []
    if package.get("assessment_status") in {"contested", "insufficient_evidence"}:
        reasons.append(f"assessment_status is {package.get('assessment_status')}")
    if package.get("missing_context"):
        reasons.append("missing context: " + "; ".join(package["missing_context"]))
    if package.get("source_integrity_status") != "captured_unverified":
        reasons.append(f"source_integrity_status is {package.get('source_integrity_status')}")
    return reasons
