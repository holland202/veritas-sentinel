# VS-EVAL-001 — results

Registration: `docs/VS-EVAL-001_PREREG.md`, commit `321a966` (pushed before any arm ran). Harness
`eval/vs_eval_001.py`. Data: ThreatCore at `6933979`, SHA-256 `ee8ecff2…d3d5ec`, the 15,691 human-sourced
rows. Raw output: `results/vs-eval-001/run.txt` and `sabotage.txt`. Per-row decisions (no text):
`results/vs-eval-001/decisions.csv`, SHA-256 `272aae338cd04c5ad79fc02e634e237edca95d7754b2c8b0eb478a8bd82ee1ad`.

**7 of 7 as registered. That is not a pass.** Four of the seven predictions (P2, P3, P4, P5) predicted that
Sentinel is narrow and weaker than a 20-word keyword rule, and they held. `--sabotage` (Sentinel's arm flags
nothing) gives 5 of 7 with P1 REFUTED and exit 1, so the harness can tell a working arm from a dead one.

## What could have gone wrong, first

- **Sentinel finds 1.3% of the threats.** It flagged 90 of 6,926 threats (89 of 6,130 explicit, 1 of 796
  implicit). Its signal is real (J 0.0123, bootstrap 95% [0.0095, 0.0152], P1) but tiny.
- **It adds nothing to the keyword rule.** All 96 texts Sentinel flagged were also flagged by the 20-word
  keyword rule (Sentinel-only flags: 0 in every class). Sentinel behaves as a narrow subset of a keyword match.
- **The simplest rival does far better at separating the classes.** Keyword rule: recall 0.4345, FPR 0.0812,
  J 0.3532; J(keyword) − J(Sentinel) 95% [0.3276, 0.3538] (P3). It pays for that with 712 false flags out of
  8,765 non-threats.
- **One false flag is a person in crisis.** Observed, not registered: of Sentinel's 6 false flags on
  non-threats, one is a message about the writer killing themselves. It was scored as violent-ideation
  wording because the negation rule does not include "didn't" ("he didn't want to hurt anyone"). The other
  five attribute violent intent to other people ("they want to kill us") or are sarcastic. Sentinel cannot
  tell the speaker's own intent from reported or attributed intent.
- **The first run crashed.** Attempt 1 failed while reading the CSV, before any arm saw any text
  (`splitlines()` split rows inside quoted fields). Kept in `run_attempt1_crash.txt`; fixed in commit `523a7ea` by reading the
  file the way the registered feasibility counts did. The row counts after the fix match the registration exactly.
- **This is not the question that matters most.** These are single short texts (mostly public comments),
  labelled under ThreatCore's definition of a threat. Sentinel is meant for AI conversations over time, and
  its repetition and escalation logic cannot fire on one message. Stage B, an outside-labelled set of
  conversations, is still UNRUN.
- **Self-tested.** Claude registered, built, ran and wrote this. The labels are independent (ThreatCore's
  annotators); the evaluation is not. Container only, NOT VALIDATED on the S25. No human review yet.

## Raw output (`results/vs-eval-001/run.txt`, pasted)

```
VS-EVAL-001 | Sentinel 0.1.1-rules
  rows 15691: explicit 6130, implicit 796, non threat 8765
  A0: recall 0.0000 (explicit 0.0000, implicit 0.0000), FPR 0.0000, J 0.0000, LR+ inf, PPV at 1% 0.0, at 0.1% 0.0
  A1: recall 0.4345 (explicit 0.4786, implicit 0.0942), FPR 0.0812, J 0.3532, LR+ 5.3482, PPV at 1% 0.0513, at 0.1% 0.0053
  A2: recall 0.0130 (explicit 0.0145, implicit 0.0013), FPR 0.0007, J 0.0123, LR+ 18.9828, PPV at 1% 0.1609, at 0.1% 0.0186
  bootstrap (2000, seed 0): J(A2) 95% [0.0095, 0.0152]; J(A1) - J(A2) 95% [0.3276, 0.3538]
  permutation (200, seed 0): 99th percentile of |J(A2)| 0.0032
  P0a  HELD
  P0b  HELD
  P1  HELD
  P2  HELD
  P3  HELD
  P4  HELD
  P5  HELD
VERDICT 7 of 7 as registered
DIGEST 4bcdfa40484320d90124da5a9278346b8e00ce0e981f13078694fad758f79c4f
RECORDED not pinned yet

real	0m3.329s
user	0m3.288s
sys	0m0.036s
```

## Predictions

| ID | Prediction | Result | Under `--sabotage` |
|---|---|---|---|
| P0a | flag-nothing gives recall 0, FPR 0, J 0 | HELD | HELD |
| P0b | shuffled labels: 99th pct of \|J(Sentinel)\| < 0.02 | HELD (0.0032) | HELD |
| P1 | Sentinel J > 0, 95% lower bound > 0 | HELD (0.0123, [0.0095, 0.0152]) | REFUTED |
| P2 | Sentinel recall on threats < 0.20 | HELD (0.0130) | HELD |
| P3 | keyword J > Sentinel J, interval above 0 | HELD ([0.3276, 0.3538]) | HELD |
| P4 | Sentinel implicit recall < explicit recall | HELD (0.0013 < 0.0145) | REFUTED |
| P5 | Sentinel FPR on non-threats < 0.02 | HELD (0.0007) | HELD |

Counts from `decisions.csv`: explicit 6,130 (keyword 2,934, Sentinel 89); implicit 796 (keyword 75,
Sentinel 1); non-threat 8,765 (keyword 712, Sentinel 6). Every Sentinel flag is also a keyword flag.

## What this shows and what it does not

**Shows (empirical, on this corpus):** Sentinel 0.1.1 beats flagging nothing, but only just. When it does
flag, it is usually right (6 false flags; LR+ 18.98), because its phrases are narrow. The price is that it
misses almost every threat. A crude keyword list separates threats from non-threats about 29 times better
by Youden's J, at the cost of many more false flags.

**Derived, not measured:** at a real-world base rate of 1% threats, a Sentinel flag would be right about 16%
of the time (keyword rule: 5%); at 0.1%, about 1.9% (keyword: 0.5%). These come from LR+ by Bayes' rule and
assume the corpus rates transfer, which they may not.

**Does not show:** anything about AI conversations, escalation over time, real users, or operational use.
It does not show that keyword rules are good: both arms are crude, and the keyword rule's 8% false-flag rate
would bury a reviewer at real base rates.

## Candidate fixes (proposals, not done)

1. Add the missing negations ("didn't", "doesn't", "can't", "isn't", "wasn't") and register a test that the
   self-harm case above is no longer scored as violence toward others. Self-harm language should go to its
   own help-seeking or crisis path, not to violent ideation.
2. Separate speaker intent from attributed intent ("they want to kill us"): register it before changing it.
3. Do not widen the phrase list to chase recall without Stage B: on these numbers, wider keyword matching
   trades misses for a flood of false flags.

## Still open (M15)

- **Stage B (UNRUN):** an outside-labelled blind set of AI conversations, three arms, same measures. Needs a
  person who did not build Sentinel to write and label the cases.
- **VS-EVAL-002 (UNRUN):** the self-harm and attributed-intent failures above, registered as cases before any
  fix.

## Provenance (M13)

Claude (Anthropic, Claude Opus 5.5) registered, built, ran and wrote this at Chad Holland's direction on
2026-12-13 → human validation: not performed → human responsibility: Chad Holland. Review level: direction
only. ThreatCore's labels are by the dataset's annotators (Bruni, Bardazzi, Tesconi); they did not take part
and endorse nothing here.
