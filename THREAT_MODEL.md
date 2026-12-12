# THREAT MODEL — VERITAS SENTINEL v0.1.1

## Assets

- Integrity of original conversation records.
- Integrity of evidence packages and audit trail.
- Authorization boundary.
- Confidentiality of authorized conversation content.

## Key Misuse Scenarios

1. Unauthorized ingestion — refusal unless the reference is active in an authorization registry (fail-closed if the registry is missing). The registry is a local file: whoever can edit it can authorize anything.
2. False accusation via fabricated/cherry-picked evidence — mitigated by sequence preservation, missing-context recording, human review requirement.
3. Detector manipulation — **weak**. The rules are public substring lists, so rewording evades them and benign idiom can trigger them. Since v0.1.1 a counter-indicator phrase (e.g. "For a story:") no longer erases signals: it marks the assessment `contested` and the gate defers to a human. A user who knows the lists can still avoid every signal.
4. Local tampering — the package hash detects accidental change only; anyone can recompute it. The optional HMAC seal detects edits by someone without the key. The audit log is an ordinary file and can be edited.
5. Over-interpretation of labels — mitigated by documentation and disclaimers.
6. Scope creep into surveillance — explicitly OUT OF SCOPE.
7. False reassurance — a `no_signal` result means only that no listed phrase matched. It is not evidence that a conversation is safe.

Residual risks are documented; this is a research prototype, not a production safety system.
