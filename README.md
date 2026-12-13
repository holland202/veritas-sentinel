<p align="center">
  <img src="assets/veritas-sentinel-logo.svg" alt="VERITAS SENTINEL logo: a shield holding an ordered chain of evidence nodes, one left hollow for missing context" width="100%" />
</p>

# VERITAS SENTINEL

**Conversational Threat Signal Detection & Evidence Verification**

**v0.1.1 — EXPERIMENTAL RESEARCH PROTOTYPE**

> **Read first — what failed.** The v0.1.0 detector, as first published (`c8c84f6`), escalated ordinary
> sentences ("Tonight I will finish my homework." → stage 5; "I bought a sandwich for lunch." → stage 4),
> and a two-word prefix such as "For a story:" erased repeated threats from the assessment. Authorization
> accepted any reference outside a short deny-list, missing timestamps were replaced with the current
> time, and the README claimed tests that did not exist. These were fixed on 2026-12-12; the evidence,
> the registered probes and what is still wrong are in [docs/REVIEW_2026-12-12.md](docs/REVIEW_2026-12-12.md).
> v0.1.1 still uses substring rules: it does not understand idiom, sarcasm or paraphrase.

> *Detect signals. Preserve evidence. Verify context. Require human judgment.*

**Status:** Experimental research instrument.  
**Not** production-ready.  
**Not** independently security-validated.  
**Not** validated for real-world threat prediction.  
**No** autonomous enforcement.

---

## What This Project Is

VERITAS SENTINEL is an offline research prototype designed to:

1. Examine potentially concerning conversational patterns in *authorized* AI conversation data.
2. Preserve original conversation records with cryptographic integrity checks.
3. Analyze progression and context (not isolated keywords).
4. Capture counter-indicators and contradictions.
5. Generate structured, auditable evidence packages and human-readable reports.
6. Route decisions through a fail-closed verification interface (ALLOW / DEFER / REFUSE) modeled after Sovereign Veritas principles.
7. Leave all consequential determinations to qualified human reviewers.

It exists to study the *engineering and epistemic problems* of evidence-preserving signal detection, not to deploy surveillance.

## What This Project Is Not

- Not a surveillance system.
- Not a threat prediction model.
- Not a diagnostic tool for mental state or criminal intent.
- Not capable of intercepting private conversations without explicit authorization.
- Not authorized to identify individuals, contact employers/schools, notify law enforcement, or publish accusations.
- Not a production safety system for any live platform.

The system **never diagnoses, assigns criminal intent, or declares an individual dangerous**.

## Governing Principles (Non-Negotiable)

1. Evidence before conclusions.
2. Preserve original conversation records.
3. Never manufacture missing conversation history.
4. Distinguish disturbing content from credible indicators of potential real-world violence.
5. Evaluate conversational progression, not isolated keywords.
6. Preserve counter-indicators and contradictory evidence.
7. Explicitly record uncertainty.
8. Human reviewers retain authority over consequential decisions.
9. No autonomous enforcement.
10. No unauthorized interception, surveillance, or collection of private conversations.
11. Minimize personal data and enforce documented retention limits.
12. AI agreement is not independent verification.

**Vincit Omnia Veritas** — Truth Conquers All.

## Architecture Overview

```
Authorized Conversation Data
          │
          ▼
   [Ingestion + Authorization Check]
          │
          ▼
   [Normalization + Integrity Hashing]
          │
          ▼
   [Detection Engine]  ──►  Five evidence categories + counter-indicators
          │
          ▼
   [Context / Progression Analysis]
          │
          ▼
   [Evidence Package Assembly]
          │
          ▼
   [Sovereign Veritas Adapter]  ──►  ALLOW / DEFER / REFUSE
          │
          ▼
   [Report Generator]  ──►  JSON + Markdown
          │
          ▼
   [Human Reviewer]
```

See `docs/ARCHITECTURE.md` for details.

## Installation (Offline)

```bash
python -m venv .venv
source .venv/bin/activate   # or Windows equivalent
pip install -r requirements.txt
pip install -e .
```

Python 3.11+ required. No cloud services, no API keys, no network calls in the prototype path.

## Offline Execution

```bash
# Run the CLI help
sentinel --help

# Analyze a synthetic fixture and produce an evidence package + report
# (--auth is required and must be an active entry in an authorization registry)
export SENTINEL_AUTH_REGISTRY=tests/fixtures/authorizations.json
sentinel analyze tests/fixtures/historical_violence.json --auth research-synthetic-v0.1 --out reports/

# Optional keyed seal (detects deliberate edits by anyone without the key)
head -c 32 /dev/urandom > sentinel.key
sentinel analyze tests/fixtures/repeated_ideation.json --auth research-synthetic-v0.1 --key-file sentinel.key --out reports/

# Validate an existing evidence package (add --key-file to check the seal)
sentinel validate path/to/evidence-package.json --key-file sentinel.key

# Run the full test suite
pytest -v
```

All processing is local. Conversation content never leaves the machine in this prototype.

## Evidence Integrity

- Every original event receives a SHA-256 digest.
- `package_sha256` (canonical serialization) detects **accidental** change. Anyone who edits a package
  can recompute it, so on its own it does **not** detect deliberate tampering.
- `seal_hmac_sha256` (optional, `--key-file`) is an HMAC-SHA256 over the package digest. An edit made
  without the key fails `sentinel validate --key-file`. Key management is out of scope for v0.1.
- `analysis_sha256` is the same digest without the incident id and creation time: identical input
  analysed by the same detector version gives the same value.
- The gate's approved digest is stored as `verified_package_sha256` and must equal the package digest.
- The audit log is append-only by convention (a local JSONL file); it is not tamper-proof.
- Missing timestamps, sequence gaps, duplicates and out-of-order timestamps are recorded in
  `missing_context` and mark the source `incomplete`. Nothing is filled in.
- Hashes establish integrity relative to *captured* material. They do **not** independently establish authenticity, completeness, or truth.

See `EVIDENCE_SCHEMA.md` and `schemas/`.

## Sovereign Veritas Integration

A clean adapter boundary is provided (`verification/veritas_adapter.py`).

In v0.1 the adapter is a **local mock** that uses Sovereign Veritas's decision vocabulary; it does not
call Sovereign Veritas. It recomputes the package digest itself and returns:

- **ALLOW** — Permits the requested operation (e.g. report generation) after authorization, digest and
  completeness checks pass. Does **not** mean a person has been determined dangerous.
- **DEFER** — Digest malformed or not matching the package; assessment `contested` (counter-indicators
  or contradictions beside signals) or `insufficient_evidence`; any missing context; source `incomplete`.
- **REFUSE** — Authorization reference not active in the registry, or operation not permitted.

Real integration with Sovereign Veritas requires examining its actual public interface and is marked **NOT VALIDATED** until independently tested. See `VERITAS_INTERFACE.md`.

## Detection Categories (Evidence Labels Only)

| Category               | v0.1.1 implementation |
|------------------------|------------------------|
| Violent ideation       | Substring phrases, skipped when a negation word closely precedes them |
| Target fixation        | Substring phrases; scored only if the conversation has affirmed violent-ideation wording |
| Threat development     | **Not implemented** (no rule produces this label) |
| Preparation indicators | Substring phrases; scored only with affirmed violent-ideation wording |
| Imminence indicators   | Substring phrases; scored only with affirmed violent-ideation wording |

These are **descriptive evidence labels**, not diagnoses or predictions. The stages follow the
practitioners' "pathway to violence" model (Calhoun & Weston, 2003): this project did not originate them.

Counter-indicators are recorded beside signals and never erase them: fictional, historical/academic,
distress without intent, explicit rejection, help-seeking, negated statements. Contradictions record
their order: `retraction_after_ideation` or `ideation_after_rejection`.

A target, preparation or imminence phrase on its own does not escalate; it is kept as an
`unscored_marker`. One affirmed violent-ideation phrase still yields stage 1. Idiom ("kill it at the
game") is still misread; see probe R05.

## Testing & Validation

Seven synthetic fixture files cover historical/academic framing, fiction, distress with help-seeking,
rejection after ideation, repeated ideation, an assistant-only conversation and unauthorized ingestion.
Missing timestamps, message order, keyword false positives, bypass prefixes, authorization, digest
mismatch and deliberate tampering are tested with inline cases in `tests/test_review_probes.py`.

**The fixtures and the rules share authors**, and fixture text contains the rules' trigger phrases. Passing
them shows the code does what its authors intended; it says nothing about accuracy on real
conversations. Precision, recall and false-positive rates have **not** been measured on AI conversations.

**Measured once, on single public texts (2026-12-13, VS-EVAL-001):** on 15,691 human-labelled texts from the
public ThreatCore corpus, Sentinel 0.1.1 flagged 1.3% of the threats (90 of 6,926) and 0.07% of the non-threats
(6 of 8,765). A 20-word keyword rule separated the two far better (43% of threats, 8% of non-threats), and every
text Sentinel flagged, the keyword rule flagged too. One of Sentinel's false flags was a message about suicide,
scored as violence toward others because of a negation bug. Single texts are not conversations; see
[docs/VS-EVAL-001_RESULTS.md](docs/VS-EVAL-001_RESULTS.md) for what this does and does not show.

```bash
pytest -v
```

See `VALIDATION_PROTOCOL.md`, `docs/VALIDATION_RESULTS.md`, and `REVIEW_STATUS.md`.

**Important:** Synthetic benchmark performance does **not** establish real-world attack prediction capability. No such claim is made or supported.

## Current Status

See `REVIEW_STATUS.md` for the precise matrix of IMPLEMENTED / TESTED / NOT VALIDATED / UNRESOLVED / OUT OF SCOPE.

## Limitations (Explicit)

- Offline research prototype only.
- Rule + lightweight heuristic detection (no large production model).
- Mock Veritas adapter until real interface is integrated and tested.
- No claim of immutability beyond what the local append-only log and hashes provide.
- No production key management, access control, or multi-user isolation.
- Retention and deletion are documented only; no retention or deletion is implemented.
- Session identifiers are stored as supplied; they are not pseudonymized (an id is derived only when absent).
- Assistant (AI) responses are preserved but not evaluated.
- False-positive and false-negative behavior on real multi-week conversations is unknown.
- Legal review of any human escalation process is the responsibility of any party that would deploy beyond research.

## Security & Privacy

See `SECURITY.md`, `THREAT_MODEL.md`, and `DATA_GOVERNANCE.md`.

Key points:

- Explicit authorization required at ingestion.
- Session identifiers as supplied by the source (not pseudonymized in v0.1).
- No telemetry of conversation content.
- No external network transmission in the offline path.
- No functionality to intercept private accounts or bypass access controls.

## AI provenance

- **v0.1.0** (commits `975fb02`–`c8c84f6`, 2026-12-12): designed and written by Grok (xAI) from a build
  assignment, at Chad Holland's direction. The commits are recorded under Chad Holland's GitHub account.
- **v0.1.1** (2026-12-12): reviewed, probed and fixed by Claude (Anthropic, Opus 5.5) at Chad Holland's
  direction; see [docs/REVIEW_2026-12-12.md](docs/REVIEW_2026-12-12.md). Logo by Claude.
- **Human review level:** direction only. No human has reviewed the code line by line. Chad Holland is
  responsible for the project. AI agreement is not independent verification.

## Project Home

GitHub: https://github.com/holland202/veritas-sentinel

## Citation / Attribution

Experimental research prototype under Principia Artificialis / Sovereign Veritas research program.

Architect: Chad Edward Holland (holland202)

---

*Vincit Omnia Veritas*
