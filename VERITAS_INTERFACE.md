# VERITAS INTERFACE — Adapter Contract (v0.1)

## Status

**PROTOTYPE / MOCK**

Real integration with Sovereign Veritas requires examination of its actual public interface and independent testing. Until that work is completed, the adapter is labeled NOT VALIDATED.

## Decision Outcomes

| Decision | Meaning |
|----------|---------|
| ALLOW    | The requested *system operation* (e.g., generate report) is permitted after required checks. Does **not** mean any person has been determined dangerous. |
| DEFER    | The digest is malformed or does not match the package recomputed by the adapter; the assessment is `contested` or `insufficient_evidence`; `missing_context` is non-empty; or the source is `incomplete`. |
| REFUSE   | The authorization reference is not active in the registry, or the operation is not one of `generate_report`, `escalate_to_human`, `archive`. |

The request must carry the full `evidence_package`; the adapter never trusts a digest it cannot recompute. On ALLOW or DEFER the approved digest is returned and stored as `verified_package_sha256`.

ALLOW never asserts facts about a person’s intent or dangerousness.
