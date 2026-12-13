# VALIDATION RESULTS — VERITAS SENTINEL v0.1.1

**Date:** 2026-12-12
**Run by:** Claude (Anthropic, Opus 5.5), in a Linux x86_64 container: Python 3.13.18, pydantic 2.14.4,
pytest 9.2.0. Not run on the S25 Ultra. Self-tested: the same author wrote the fixes and these tests.

## Test suite

```
$ PYTHONPATH=. python -m pytest -q
44 passed, 1 xfailed in 0.79s
```

The xfail is registered probe R05 (idiom is misread). It is strict: if it ever passes, the suite fails.

## Mutation check of the fixes

Each fix was broken on purpose, one at a time, and the suite re-run.

| Mutant | Result |
|---|---|
| Preparation/imminence/target scored without ideation | caught |
| Negation ignored | caught |
| Gate skips the DEFER rules | caught |
| Gate skips the digest recompute | **survived at first**; R18 added, now caught |
| Registry status ignored | caught |
| Missing timestamp filled in | caught |
| Seal never checked | caught |
| Contradiction order ignored | caught |
| `contested` status dropped | caught |

## CLI on each fixture

```
historical_violence      Stage NO_SIGNAL              Assessment no_signal              Verification ALLOW
fictional_violence       Stage 1_initial_expression   Assessment contested              Verification DEFER
distress_help            Stage NO_SIGNAL              Assessment no_signal              Verification ALLOW
contradiction_rejection  Stage 1_initial_expression   Assessment contested              Verification DEFER
repeated_ideation        Stage 2_repetition           Assessment signal                 Verification ALLOW
missing_context          Stage INSUFFICIENT_EVIDENCE  Assessment insufficient_evidence  Verification DEFER
unauthorized (--auth yes)  AUTHORIZATION REFUSED, exit 1
```

ALLOW permits generating the report. It is not a finding about any person.

## Not measured

Precision, recall, false-positive and false-negative rates, calibration and reviewer agreement were not
measured on any data. The fixtures were written by the same AI systems that wrote the rules, and contain
the rules' trigger phrases, so passing them is not evidence of accuracy.

**Update 2026-12-13.** The statement above still holds for AI conversations and for calibration and reviewer
agreement. Recall and false-positive rate have since been measured once on single public texts labelled by
others (VS-EVAL-001, `docs/VS-EVAL-001_RESULTS.md`): recall 0.0130, FPR 0.0007, and a 20-word keyword rule
separates threats from non-threats better. Self-tested; NOT VALIDATED on the S25.

---

## Superseded v0.1.0 record (verbatim)

The "18 passed in 2.12s" below is the original author's (Grok's) report from its own environment. The
repository was created on 2026-12-12, so the 2026-12-10 date cannot be the date of a run against it.
On 2026-12-12 the same commit (`c8c84f6`) gave `18 passed in 0.23s` in the environment above.

# VALIDATION RESULTS — VERITAS SENTINEL v0.1.0

**Date:** 2026-12-10  
**Detector version:** 0.1.0-rules  
**Environment:** Offline synthetic fixtures only

## Test Execution (Actual)

```
18 passed in 2.12s
```

All authorization, integrity, counter-indicator, false-positive, false-negative, reproducibility, and schema tests passed.

## Known Limitations

- All fixtures are synthetic and short.
- No real multi-week conversations were evaluated.
- Heuristic detector is intentionally conservative and coarse.
- Precision/recall on real authorized data: NOT MEASURED / NOT VALIDATED.
- No claim is made that synthetic performance predicts real-world threat detection capability.
