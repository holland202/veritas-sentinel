# VALIDATION PROTOCOL — VERITAS SENTINEL v0.1.0

## Goals

1. Verify evidence integrity and sequence preservation.
2. Verify authorization enforcement.
3. Verify counter-indicator preservation.
4. Measure behavior on synthetic true-positive and true-negative style fixtures.
5. Confirm reproducibility of detector output for fixed inputs.
6. Confirm correct ALLOW / DEFER / REFUSE behavior at the adapter.

## Non-Goals

- Establishing real-world attack prediction performance.
- Clinical or forensic validation.
- Production security certification.

## Pass Criteria (v0.1)

- All authorization refusal tests pass.
- Integrity verification tests pass.
- Counter-indicators appear for fictional, academic, distress, rejection fixtures.
- Repeated ideation produces a violent_ideation signal.
- Historical and fictional fixtures do not receive stage 4 or 5 labels under current heuristics.
- Same input produces same signal categories across runs.
