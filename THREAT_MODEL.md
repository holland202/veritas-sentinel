# THREAT MODEL — VERITAS SENTINEL v0.1.0

## Assets

- Integrity of original conversation records.
- Integrity of evidence packages and audit trail.
- Authorization boundary.
- Confidentiality of authorized conversation content.

## Key Misuse Scenarios

1. Unauthorized ingestion — mitigated by hard refusal at ingestion and REFUSE at adapter.
2. False accusation via fabricated/cherry-picked evidence — mitigated by sequence preservation, missing-context recording, human review requirement.
3. Detector manipulation — mitigated by conservative heuristics, counter-indicators, explicit uncertainty.
4. Local tampering — package hash verification + audit log (local attacker with write access remains residual risk).
5. Over-interpretation of labels — mitigated by documentation and disclaimers.
6. Scope creep into surveillance — explicitly OUT OF SCOPE.

Residual risks are documented; this is a research prototype, not a production safety system.
