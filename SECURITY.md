# SECURITY.md — VERITAS SENTINEL v0.1.0

## Implemented Controls (v0.1)

- Explicit authorization check at ingestion boundary.
- Pseudonymous session identifiers.
- Per-event SHA-256 content digests.
- Canonical package hashing and integrity verification.
- Append-only local audit log of significant actions.
- No network calls in the offline analysis path.
- No telemetry of conversation content.
- Hard refusal of unauthorized operations at the Veritas adapter.

## Explicit Non-Controls / Limitations

- Encryption-at-rest is a documented placeholder only.
- No production key management, KMS, or HSM.
- No multi-user access control or isolation.
- Audit log is append-only at the application level.
- No formal penetration test or independent security audit has been performed.

See THREAT_MODEL.md and DATA_GOVERNANCE.md.
