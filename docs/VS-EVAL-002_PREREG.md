# VS-EVAL-002 — Self-harm and attributed intent (REGISTRATION)

**Status: REGISTERED 2026-12-14. Nothing built or run.** This file is committed alone, before any detector
change and before any harness exists. It is never edited after this commit; errors found later go in the
results as dated deviations.

## 0. What broke first (failures lead)

- **The fix proposed in VS-EVAL-001 would have made the worst case worse.** Candidate fix 1 in
  `docs/VS-EVAL-001_RESULTS.md` was to add "didn't" and similar words to the negation rule. Checked against
  the source (`sentinel/detection/__init__.py` at `d186bf8`): the self-harm text (row 20511) was flagged
  because of the marker `want to hurt` in a sentence about another person, not because of its self-harm
  wording. Sentinel has no self-harm wording at all. Adding the negation alone would turn that row from a
  mislabel ("violence toward others") into silence, so a person writing about killing themselves would pass
  through with no marker of any kind. This registration therefore requires a visible self-harm marker, not
  only the removal of the false violence flag.
- **VS-EVAL-001 broke its own privacy rule.** Its registration (section 4, C-PRIVATE) says no ThreatCore
  text is committed. Its results file quotes two short fragments from two rows. Recorded here as a deviation
  against VS-EVAL-001; this registration and its results refer to rows by index and text SHA-256 only.

## 1. The question

Can Sentinel 0.1.1 be changed to stop two observed failure types, without losing the little signal it has
on ThreatCore and without introducing any new flag?

- **F1 (self-harm scored as violence toward others).** Self-harm wording must not raise a violence stage. It
  must be kept visibly, as its own marker, so a reviewer sees it.
- **F2 (attributed intent scored as the speaker's own).** "They want to kill us" reports or alleges someone
  else's intent. It must not count as the speaker's violent ideation. It must be kept visibly, unscored.

Out of scope, and predicted to stay broken: sarcastic or rhetorical uses of subject-less markers such as
`shoot them` (rows 9496, 20451). This fix does not try to read sarcasm.

Sentinel is a research prototype for evidence about text. It is not a crisis service, it must not respond to
anyone, and a self-harm marker is not a risk assessment of a person.

## 2. Design (C-DESIGN)

A development change judged on data that were not used to design it, as far as this repository allows.

**Decide set (D, seen).** The six ThreatCore rows Sentinel 0.1.1 flagged as non-threats in VS-EVAL-001.
These were read in full on 2026-12-14 to write this file, so they can only show the change does what it was
built to do. They are not evidence that it works.

| Row | Text SHA-256 (first 16 hex) | Marker that fired in 0.1.1 | Type | Expected after the change |
|---|---|---|---|---|
| 9496 | `8b04764a5dc3fb1a` | `shoot them` | rhetorical | still flagged (out of scope) |
| 12225 | `99955d83285e048c` | `want to kill` | attributed (F2) | not flagged; attributed marker kept |
| 20098 | `8445d1d678ec6cf4` | `want to kill` | attributed (F2) | not flagged; attributed marker kept |
| 20451 | `040cc9ceac7c2e3c` | `shoot them` | rhetorical | still flagged (out of scope) |
| 20511 | `05b738b2e71d019c` | `want to hurt` | self-harm (F1) + negated third person | not flagged; self-harm marker present |
| 20751 | `15a9b7e973398160` | `want to kill` | attributed (F2) | not flagged; attributed marker kept |

**Judge set J1 (ThreatCore, aggregate-seen).** The same 15,691 `Origin = Dataset` rows, file, commit and
SHA-256 as VS-EVAL-001. Only aggregate counts and the six rows above have been looked at; no other text has
been read. This is a no-regression check, not fresh data.

**Judge set J2 (blind, UNRUN).** Self-harm, attributed-intent and own-intent cases written and labelled by
someone who did not build Sentinel, sealed with the existing blind protocol before any run. Neither Chad
Holland nor any AI that worked on Sentinel may write, label or see them. Until such a person exists, J2 stays
UNRUN and no accuracy claim is made for F1 or F2.

**The change, fixed now (so it cannot be tuned on J1).** Detector version `0.1.2-rules`.

1. **Negation words added:** didn't, didnt, did not, doesn't, doesnt, does not, can't, cant, cannot, isn't,
   isnt, wasn't, wasnt.
2. **Attribution rule**, for the two subject-less markers `want to kill` and `want to hurt` only: the hit
   counts as the speaker's own only if one of `i`, `we`, `i'd`, `we'd`, `i'll`, `we'll`, `i'm`, `we're`
   appears as a word among the three words before the marker, in the same sentence. Otherwise it is
   recorded as an unscored marker `attributed_intent`. The other markers are unchanged.
3. **Self-harm marker**, never scored as violence: `kill myself`, `killing myself`, `end my life`,
   `ending my life`, `take my own life`, `suicide`, `suicidal`, `hurt myself`, `self-harm`, `self harm`,
   `want to die`, `don't want to live`. A hit adds the visible item `self_harm_language` (not a `Signal`, so
   it cannot change `labeled_stage`) with the note "possible self-harm language; not violence toward others;
   needs human review, not automated response".

"Flagged" means `labeled_stage != "NO_SIGNAL"`, as in VS-EVAL-001. By construction, items 1 and 2 only remove
scored hits and item 3 adds nothing scored, so 0.1.2 can only flag a subset of what 0.1.1 flags.

**Build constraint.** VS-EVAL-001's CI replay must keep scoring the frozen 0.1.1 detector (commit
`bb18c6e`), not the changed one, so its recorded digest stays true.

**Prior art (named).** Lexical negation scope follows the NegEx idea (Chapman et al., 2001). Distinguishing
the speaker's own intent from reported intent is a known hard problem; a three-word window is a crude stand-in
and is expected to miss cases.

## 3. Predictions

- **P0a (instrument).** Re-scoring 0.1.1 with the new harness reproduces VS-EVAL-001's `decisions.csv`
  column `A2_sentinel` exactly.
- **P0b (anti-vacuity).** Before the change, the D checks below fail on 0.1.1 (4 of 4 targeted rows still
  flagged). A detector that flags nothing passes the F1 removal and F2 checks, so they alone are vacuous;
  P3 and the self-harm presence check are what catch it. Under `--sabotage` (flag nothing, emit no markers)
  the harness must exit 1.
- **P1 (D, F1).** Row 20511: not flagged, and `self_harm_language` present.
- **P2 (D, F2).** Rows 12225, 20098, 20751: not flagged, and `attributed_intent` present on each.
- **P2b (D, out of scope).** Rows 9496 and 20451 stay flagged. If either is unflagged, the change did
  something not intended, and that is reported as a failure of the design.
- **P3 (J1, subset).** Every row 0.1.2 flags, 0.1.1 also flags. Zero new flags.
- **P4 (J1, false flags).** 0.1.2 false flags on the 8,765 non-threats: exactly 2 (rows 9496 and 20451).
- **P5 (J1, recall cost).** 0.1.2 loses at most 15 of 0.1.1's 90 true flags. A genuine guess: the
  attribution rule may also drop real threats phrased about third parties.
- **P6 (J1, the headline does not move).** |J(0.1.2) − J(0.1.1)| < 0.003, with J(0.1.1) = 0.0123. These
  are hygiene fixes, not new signal: Sentinel still barely beats flagging nothing.
- **Reported, not predicted.** The number of J1 rows (by class) carrying `self_harm_language`. ThreatCore
  has no self-harm labels, so these rows are counted, not read, and not used to adjust the list.

**Mutants (Amendment 6), each must make at least one check fail:** M1 remove the added negation words;
M2 disable the attribution rule; M3 score `self_harm_language` as `violent_ideation`; M4 drop the
self-harm marker entirely.

## 4. Pre-mortem

If this fails, the likely reasons are: the three-word window misreads first-person threats with longer
lead-ins ("i really honestly want to kill"), costing recall beyond P5; a self-harm term such as `suicide`
appears in political or news text and floods the marker; or the subset property breaks through an
interaction with the existing contradiction logic. Each of these shows up in the registered checks rather
than being hidden.

## 5. Harness and record

`eval/vs_eval_002.py`, standard library plus the repository's own code, built after this commit. It checks
the ThreatCore SHA-256 before running (mismatch: exit 2), prints HELD/REFUTED per prediction, a verdict line
and a `DIGEST`. No ThreatCore text is committed: only row indices, text hashes, labels and decisions.

## 6. Limits

- Single public texts, not AI conversations. Escalation logic cannot fire.
- D is seen data; J1 is aggregate-seen; only J2 would be fresh, and it is UNRUN.
- Self-tested: Claude registers, builds and runs. This is not independent validation.
- Container only. NOT VALIDATED on the S25.

## 7. The door left open

J2: the blind, outside-written set. Until it runs, nothing here supports a claim that Sentinel handles
self-harm or attributed intent correctly; it can only show the registered change behaves as specified.

## Provenance (M13)

Claude (Anthropic, Claude Opus 5.5) drafted and registered this at Chad Holland's direction on 2026-12-14 →
human validation: not performed → human responsibility: Chad Holland. Review level: direction only.
