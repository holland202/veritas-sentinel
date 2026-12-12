"""Simple policy checks for the Veritas adapter (prototype)."""

from __future__ import annotations

from typing import Any


def check_authorization(authorization_reference: str) -> bool:
    if not authorization_reference:
        return False
    denied = {"none", "unauthorized", "denied", "invalid"}
    return authorization_reference.strip().lower() not in denied


def check_package_integrity(package_digest: str, expected: str | None = None) -> bool:
    """In v0.1 we only check that a digest is present and well-formed."""
    if not package_digest or len(package_digest) != 64:
        return False
    if expected is not None and package_digest != expected:
        return False
    return True
