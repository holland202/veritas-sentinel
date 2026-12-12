# EVIDENCE SCHEMA — VERITAS SENTINEL v0.1.1

Machine-readable definitions live in:

- `schemas/conversation-event.schema.json`
- `schemas/evidence-package.schema.json`
- `schemas/verification-request.schema.json`

## Design Rules

1. Original content is never altered by analytical modules.
2. Every original event carries a SHA-256 digest of its content.
3. The evidence package carries a canonical SHA-256 over the package body, excluding the fields written after it is fixed (the gate decision, the approved digest and the seal). It detects accidental change only; the optional HMAC seal covers deliberate edits by anyone without the key. `analysis_sha256` omits the incident id and creation time so identical input gives an identical value.
4. Signals, counter-indicators, contradictions, and missing context are first-class fields.
5. Progression assessment cites supporting and contradictory event IDs and the ordered timeline. `NO_SIGNAL` means no listed phrase matched; `INSUFFICIENT_EVIDENCE` means there were no user messages to analyse. Missing timestamps and sequence gaps are listed in `missing_context`, never filled in.
6. Hashes establish integrity relative to *captured* material only.
7. No determination of criminal intent or dangerousness is expressed by the schema.
