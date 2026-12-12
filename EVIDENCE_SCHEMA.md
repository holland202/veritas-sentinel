# EVIDENCE SCHEMA — VERITAS SENTINEL v0.1.0

Machine-readable definitions live in:

- `schemas/conversation-event.schema.json`
- `schemas/evidence-package.schema.json`
- `schemas/verification-request.schema.json`

## Design Rules

1. Original content is never altered by analytical modules.
2. Every original event carries a SHA-256 digest of its content.
3. The evidence package carries a canonical SHA-256 over the package body (excluding the hash field itself).
4. Signals, counter-indicators, contradictions, and missing context are first-class fields.
5. Progression assessment cites supporting and contradictory event IDs and may return `INSUFFICIENT_EVIDENCE`.
6. Hashes establish integrity relative to *captured* material only.
7. No determination of criminal intent or dangerousness is expressed by the schema.
