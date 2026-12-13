# REVIEW STATUS — VERITAS SENTINEL v0.1.1

**Release designation:** EXPERIMENTAL RESEARCH PROTOTYPE
**Date:** 2026-12-12 (supersedes the 2026-12-10-dated v0.1.0 table, kept below verbatim)

"TESTED" means a self-written test exercises the behaviour on synthetic input. It does not mean the
behaviour is correct on real conversations, and none of these tests is independent.

| Component / Claim | Status | Notes |
|---|---|---|
| Fixture ingestion | IMPLEMENTED / TESTED | |
| Authorization (registry allow-list, status, expiry; fail-closed when the registry is missing) | IMPLEMENTED / TESTED | Fixed 2026-12-12; v0.1.0 used a deny-list |
| Missing history recorded, not invented (timestamps, gaps, duplicates, order) | IMPLEMENTED / TESTED | Fixed 2026-12-12; v0.1.0 wrote the current time |
| Event SHA-256 digests | IMPLEMENTED / TESTED | |
| Deterministic event ids and `analysis_sha256` | IMPLEMENTED / TESTED | Added 2026-12-12 |
| Violent-ideation phrases with simple negation | IMPLEMENTED / TESTED | Substring rules; idiom misread (R05, kept failing) |
| Target / preparation / imminence phrases scored only with ideation | IMPLEMENTED / TESTED | Added 2026-12-12 |
| Threat-development category | NOT IMPLEMENTED | No rule produces it |
| Counter-indicators recorded beside signals | IMPLEMENTED / TESTED | v0.1.0 let them erase signals |
| Ordered contradictions and chronology | IMPLEMENTED / TESTED | Added 2026-12-12 |
| Progression labels incl. NO_SIGNAL vs INSUFFICIENT_EVIDENCE | IMPLEMENTED / TESTED | |
| Package digest (accidental change) | IMPLEMENTED / TESTED | Does not detect deliberate edits |
| HMAC seal (deliberate edits without the key) | IMPLEMENTED / TESTED | Key management OUT OF SCOPE |
| Mock gate: digest recomputed, DEFER on contested / incomplete, approved digest bound | IMPLEMENTED / TESTED | Local mock only |
| JSON Schemas match the model | IMPLEMENTED / TESTED | Drift test checks fields, enums, patterns |
| AI (assistant) response evaluation | NOT IMPLEMENTED | Responses preserved only |
| Session-id pseudonymization | NOT IMPLEMENTED | Ids stored as supplied |
| Retention and deletion | NOT IMPLEMENTED | Documented in DATA_GOVERNANCE.md only |
| Precision / recall / false-positive rate on AI conversations | NOT MEASURED | Fixtures share authors with the rules |
| Recall / false-positive rate on single public texts (ThreatCore) | MEASURED, SELF-TESTED | VS-EVAL-001: recall 0.0130, FPR 0.0007; a keyword rule beats it on J |
| Real Sovereign Veritas integration | NOT VALIDATED | |
| Encryption at rest | OUT OF SCOPE | Plaintext placeholder |
| Live platform interception | OUT OF SCOPE | Explicitly prohibited |
| Autonomous enforcement | OUT OF SCOPE | Explicitly prohibited |
| Real-world attack prediction | OUT OF SCOPE | No claim made |

Never label something validated merely because code exists.

## Superseded v0.1.0 table (verbatim, dated 2026-12-10 in the original)

Several rows below were inaccurate when published; see docs/REVIEW_2026-12-12.md.

| Component / Claim | Status | Notes |
|-------------------|--------|-------|
| Offline conversation fixture ingestion | IMPLEMENTED / TESTED | Authorization gate enforced |
| Authorization refusal on missing/denied auth | IMPLEMENTED / TESTED | |
| Event normalization + SHA-256 content digests | IMPLEMENTED / TESTED | |
| Five evidence category labels | IMPLEMENTED / TESTED | Heuristic only |
| Counter-indicator capture | IMPLEMENTED / TESTED | |
| Progression labeling (non-linear) | IMPLEMENTED / TESTED | Returns INSUFFICIENT_EVIDENCE when appropriate |
| Evidence package assembly + canonical hash | IMPLEMENTED / TESTED | |
| Package integrity verification | IMPLEMENTED / TESTED | |
| Mock Veritas adapter (ALLOW/DEFER/REFUSE) | IMPLEMENTED / TESTED | Prototype only |
| Real Sovereign Veritas integration | NOT VALIDATED | Requires actual public interface examination |
| Encryption-at-rest | OUT OF SCOPE | Placeholder only |
| Live platform interception | OUT OF SCOPE | Explicitly prohibited |
| Autonomous enforcement | OUT OF SCOPE | Explicitly prohibited |
| Real-world attack prediction capability | OUT OF SCOPE | No claim made |
