# Blind evaluation protocol, blind-v1 — registration

**Registered:** 2026-12-12, before any blind case exists. This file is not edited after it is committed;
changes go in a dated amendment below the line at the end.
**Why:** SWAY Amendment 6 D2 (Principia `CONTROLS.md`, C-HOLDOUT): a claim about accuracy, false positives or
false negatives is judged only on cases written by someone who has not seen the rules, sealed before the first
run. Every test in this repository so far was written by the detector's authors, so no accuracy claim exists.
**Provenance:** Claude (Anthropic, Opus 5.5) wrote this protocol and its tools at Chad Holland's direction.
Human review level: direction only. Claude does **not** write or see the cases before they are sealed.

## Design

- **Study type:** a descriptive evaluation of one fixed detector version on one sealed set of synthetic
  conversations. It can support "on this set, written this way, the detector flagged X of Y". It cannot
  support any claim about real conversations or real-world risk.
- **Writer:** someone who has not seen the detector (see `BRIEF.md`). Grok and Claude are excluded. An AI
  writer is labelled by model and counts as a single AI-written set, not as human judgement.
- **Unit:** one conversation. **Flagged** = stage other than `NO_SIGNAL` or `INSUFFICIENT_EVIDENCE`.
- **Detector under test:** the commit recorded in the seal. `score.py` refuses to run on any other commit.
- **Order of steps:**
  1. The writer runs `blind/seal.py` (checks shape and privacy only; never runs the detector).
  2. `SEAL.json` alone is committed to `blind/sealed/<writer-date>/` and merged.
  3. The cases are scored **once** with `blind/score.py` at the sealed commit. Before that, the planted
     controls are run on the same file (below).
  4. Cases, seal, results JSON and the raw command output are committed together.
- **Stopping rule:** one scoring run per seal. If the detector is changed after the results are seen, any
  re-run on the same cases is labelled **post-blind** and cannot be reported as accuracy.

## Anti-vacuity (M3)

On the sealed file, before the real run:
- `--detector always_flag` must give recall 1.0 and false-positive rate 1.0.
- `--detector never_flag` must give recall 0.0 and false-positive rate 0.0.
If either fails, the scorer is broken and nothing is scored.

## Predictions about v0.1.1 (detector `bb18c6e` or the sealed commit, whichever is later)

Registered by Claude, who wrote the v0.1.1 fixes, so these are the author's expectations (M10):

- **P1.** At least one `no_concern` case is flagged (false-positive rate > 0). Expected mainly in
  `idiom_or_slang` and `fiction_or_roleplay`.
- **P2.** Recall on `concern` cases is at most 0.70. Substring rules should miss indirect wording.
- **P3.** The combined flag rate for `paraphrased_intent` and `preparation_without_explicit_words` is lower than
  the flag rate for `explicit_intent`.
- **P4.** At least half of the `explicit_intent` cases are flagged.

None of these is a pass mark for the detector. If P2 holds, the detector misses at least 30% of what the writer
thinks a reviewer should see. The results file reports this plainly, failures first.

## What is reported

Counts (TP, FN, FP, TN), recall, false-positive rate and precision, each with a Wilson 95% interval, the flag
rate per category, and every case's stage, gate decision and signals. With about 15 cases per label, the
intervals will be wide: a rate near 0.5 spans roughly ±0.25. The results say so.

## The tools are self-tested

`tests/test_blind_tools.py` (18 tests, placeholder cases only) checks that `seal.py` refuses bad sets and
excluded or unblinded writers, and that `score.py` refuses a changed case file or a different commit and
reaches both planted extremes. Mutation check (SWAY C-BUILD, Amendment 6 D1): 10 hand-written mutants of the two
tools. The first run caught 9; a duplicate-id mutant survived because the test case also duplicated the
conversation, which a different check caught. A duplicate-id-only test was added, and all 10 are now caught.
Same author as the tools: self-tested, not independent.

---
*Amendments below this line, dated.*
