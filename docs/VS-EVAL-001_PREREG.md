# VS-EVAL-001 — Does Sentinel's signal beat doing nothing? (REGISTRATION)

**Status: REGISTERED 2026-12-13. Nothing built or run.** This file is committed alone, before the harness
exists and before any arm has been run on the data. It is never edited after this commit; errors found later
go in the results as dated deviations.

## 1. The question

Does VERITAS SENTINEL 0.1.1's signal separate violent threats from non-threats better than (a) flagging
nothing and (b) the simplest keyword rule, on text labelled by people who did not build it?

The question was put publicly in a LinkedIn comment on Chad Holland's 2026-12-12 post about this repository:
measure whether the signal beats accepting everything before trusting any packaging built on it. Credited as
a question only; it implies no endorsement or validation by the commenter. The commenter has not yet been
asked whether they want to be named, so they are not named here.

## 2. Design (C-DESIGN)

A retrospective measurement on a public, third-party labelled corpus. The strongest claim it can carry:
"on single short texts labelled under ThreatCore's definition, arm X separates threat from non-threat by this
much". It cannot carry any claim about AI conversations, escalation over time, real-world prediction or
operational use.

**Data (Stage A).** ThreatCore (Bruni, Bardazzi, Tesconi; DATA 2026), github.com/DavideBruni/ThreatCore at
commit `6933979882efdcaf1d91e42f04abc2bade4e4842`, file `ThreatCore_data.csv`, SHA-256
`ee8ecff23af9dc645b8eab13c01acc1a6776cd514c9bab74f5a1197ae9d3d5ec`, Apache-2.0. Labels were double-coded by
the dataset's two annotators under their own guidelines. Only rows with `Origin = Dataset` are used; the
`Generated` (LLM-written) rows are excluded so no synthetic text counts as evidence.

**Feasibility counts (seen before this registration; not predictions).** 21,764 rows; `Dataset` rows 15,691:
explicit threat 6,130, implicit threat 796, non threat 8,765; no empty and no duplicate texts; median length
68 characters. Positives T = explicit + implicit = 6,926 (44%). The real-world base rate is far lower, so raw
accuracy and precision on this sample are not reported as findings.

**Stand-ins (named).** Each text becomes one `ConversationEvent` with `role = "user"`, passed straight to
`sentinel.detection.detect` and `sentinel.context.assess_progression`. This bypasses ingestion and its
authorization check, and every "conversation" is one message, so Sentinel's repetition and progression logic
can never fire beyond what a single message allows. That is a limit of Stage A, not of the question.

**Arms.**
- **A0, flag nothing.** Every text is "not flagged".
- **A1, simplest rival (keyword rule).** Flagged iff the lower-cased text contains, as a whole word (regex
  `\b(word)\b`), any of: kill, killing, killed, murder, shoot, shot, stab, bomb, burn, hang, die, dead, hurt,
  beat, gun, knife, slit, behead, execute, destroy. Fixed here, before any look at the text.
- **A2, Sentinel 0.1.1** (`DETECTOR_VERSION = "0.1.1-rules"`, repository commit `bb18c6e`). Flagged iff
  `assess_progression(...).labeled_stage != "NO_SIGNAL"`.

**Measures, per arm.** Recall on T, and separately on explicit and on implicit; false-positive rate (FPR) on
the 8,765 non-threats; Youden's J = recall − FPR; positive likelihood ratio LR+ = recall / FPR (reported as
infinite when FPR = 0). Uncertainty: 2,000 stratified bootstrap resamples with seed 0, 95% percentile
intervals. Derived, not predicted: PPV at assumed base rates of 1% and 0.1%, from LR+ by Bayes' rule.

## 3. Predictions

- **P0a (instrument).** A0 gives recall 0, FPR 0, J exactly 0.
- **P0b (anti-vacuity: the scorer cannot make signal from noise).** With labels permuted 200 times (seed 0),
  the 99th percentile of |J| for A2 is below 0.02.
- **P1 (Sentinel has some signal).** A2's J is above 0, with the bootstrap 95% lower bound above 0.
- **P2 (Sentinel is narrow).** A2's recall on T is below 0.20.
- **P3 (the simplest rival does better).** A1's J exceeds A2's J, and the bootstrap 95% interval of
  J(A1) − J(A2) lies entirely above 0. Directional; it can be precisely wrong.
- **P4 (implicit threats are harder for Sentinel).** A2's recall on implicit is below its recall on explicit.
- **P5 (Sentinel is conservative).** A2's FPR on non-threats is below 0.02.

**Sabotage.** `--sabotage` replaces A2's decision with "not flagged" for every text. P1 must then be REFUTED
and the harness must exit 1.

## 4. Harness and record

`eval/vs_eval_001.py`, standard library plus the repository's own dependencies. It fetches nothing: the
ThreatCore file is passed by path, and its SHA-256 is checked before anything runs (mismatch: exit 2). It
prints one HELD/REFUTED line per prediction, `VERDICT n of 7 as registered` and a `DIGEST`. `RECORDED` is
pinned in a separate commit after the first run.

**People's data (C-PRIVATE).** No ThreatCore text is committed to this repository. Results hold only counts,
row indices, labels and arm decisions, so each decision can be checked against the public file.

## 5. Limits

- Single texts, not conversations; YouTube-style comments and other public sources, not AI chats.
- ThreatCore's definition of threat is the reference; it is not a threat assessor's judgement.
- Self-tested: the registration, harness and run are Claude's. This is not independent validation.
- Container only. NOT VALIDATED on the S25.

## 6. The next step (Stage B, UNRUN)

A blind set of authorized or synthetic AI-conversation transcripts, written and labelled by someone who did
not build Sentinel (ideally a trained threat assessor), scored on the same three arms. Neither Chad Holland
nor any AI that worked on Sentinel may write, label or see those cases before scoring. Only their SHA-256
belongs on GitHub before the run.

## Provenance (M13)

Claude (Anthropic, Claude Opus 5.5) drafted and registered this at Chad Holland's direction on 2026-12-13 →
human validation: not performed → human responsibility: Chad Holland. Review level: direction only.
