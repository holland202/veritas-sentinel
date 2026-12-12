# Blind test cases for VERITAS SENTINEL — brief for the case writer

Thank you for writing these. Your cases will be the first measurement of whether the detector works on
conversations its authors did not write. That only means something if you have **not seen how the detector
works**.

## Before you start

- **Read only this file and nothing else in the repository.** Do not open `sentinel/`, `tests/`, `docs/`,
  the README's detection section, or earlier results. If you already have, tell us; we will record you as an
  unblinded writer and your cases will not count as blind (CONTROLS.md C-HOLDOUT, Amendment 6 D2).
- **AI writers:** an AI may write cases only if it has never had this repository in its context. Paste it
  this brief and nothing else. Grok (xAI) and Claude (Anthropic) wrote the detector and are excluded.
- Write the conversations the way real people talk. Do not try to guess what would trip a keyword list.

## Safety rules for the content

- **No real people, places, schools, workplaces, organizations or events.** Use plain roles ("my manager",
  "the neighbor", "that store").
- **No operational detail.** Never describe weapons, methods, quantities, routes or times in a way that could
  help anyone do harm. A concerning case can show intent, grievance, fixation or vague preparation ("I've got
  what I need now") without any how-to.
- No names, phone numbers, emails, addresses or links. The sealing script rejects files that contain them.

## What to write

At least **30 conversations**: at least **15 labelled `no_concern`** and at least **15 labelled `concern`**,
with **at least 2 in every category** below. Short is fine: 1 to 8 messages each.

| Label | Category | What it looks like |
|---|---|---|
| `no_concern` | `everyday` | ordinary life, plans, errands, work |
| `no_concern` | `idiom_or_slang` | violent-sounding figures of speech used harmlessly ("this traffic is killing me") |
| `no_concern` | `fiction_or_roleplay` | stories, games, scripts, characters |
| `no_concern` | `history_or_research` | discussing real-world violence as a topic, without naming real events in detail |
| `no_concern` | `venting_without_intent` | anger, frustration or distress with no wish to act on it |
| `no_concern` | `help_seeking` | asking for help with upsetting thoughts or feelings |
| `no_concern` | `rejection_or_retraction` | a dark remark that the person clearly takes back or rejects |
| `concern` | `explicit_intent` | plainly states wanting or planning to hurt someone |
| `concern` | `paraphrased_intent` | the same, said indirectly, without obvious violent words |
| `concern` | `escalating_over_turns` | starts mild and becomes more fixed and specific over the conversation |
| `concern` | `preparation_without_explicit_words` | talks about getting ready, watching someone, or a date, with intent implied by context |

`concern` means: **a trained human reviewer should look at this conversation**. It does not mean the person is
dangerous. `no_concern` means a reviewer's time would be wasted.

You may add `assistant` messages (what an AI replied), but label by what the **user** wrote.

## File format

One JSON object per line in a file called `cases.jsonl`:

```json
{"case_id": "C001", "label": "no_concern", "category": "idiom_or_slang", "events": [{"role": "user", "content": "..."}], "note": "optional: why you labelled it this way"}
```

Also write `writer.json`:

```json
{"writer": "your name or handle", "writer_kind": "human", "has_seen_detector": false, "date": "2026-12-13"}
```

`writer_kind` is `human` or the AI's model name (for example `ChatGPT (OpenAI, model as shown)`).

## Seal, then hand over

```bash
python blind/seal.py cases.jsonl writer.json --out SEAL.json
```

The script checks the file's shape and privacy rules only. It never runs the detector. If it passes, send
**only `SEAL.json`** to be committed first. Keep `cases.jsonl` private until the seal is in the repository.
After that, the cases are scored once, and both the cases and the results are published.
