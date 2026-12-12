# VERITAS SENTINEL

**Conversational Threat Signal Detection & Evidence Verification**

**v0.1.0 — EXPERIMENTAL RESEARCH PROTOTYPE**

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
sentinel analyze tests/fixtures/historical_violence.json --out reports/

# Validate an existing evidence package
sentinel validate path/to/evidence-package.json

# Run the full test suite
pytest -v
```

All processing is local. Conversation content never leaves the machine in this prototype.

## Evidence Integrity

- Every original event receives a SHA-256 digest.
- Evidence packages use canonical serialization for deterministic manifest hashing.
- Append-only audit log records every significant system action.
- Tamper detection is performed on load.
- Hashes establish integrity relative to *captured* material. They do **not** independently establish authenticity, completeness, or truth.

See `EVIDENCE_SCHEMA.md` and `schemas/`.

## Sovereign Veritas Integration

A clean adapter boundary is provided (`verification/veritas_adapter.py`).

In v0.1 the adapter is a **documented prototype/mock**. It implements the three decision outcomes:

- **ALLOW** — Permits report generation after required checks pass.  
  Does **not** mean a person has been determined dangerous.
- **DEFER** — Incomplete, contradictory, or unverified evidence.
- **REFUSE** — Unauthorized or prohibited operation.

Real integration with Sovereign Veritas requires examining its actual public interface and is marked **NOT VALIDATED** until independently tested. See `VERITAS_INTERFACE.md`.

## Detection Categories (Evidence Labels Only)

| Category               | Description                                      |
|------------------------|--------------------------------------------------|
| Violent ideation       | Repeated expressions of wanting to hurt people   |
| Target fixation        | Persistent focus on a particular person/group/location |
| Threat development     | Movement from abstract toward expressed intent   |
| Preparation indicators | Evidence of real-world preparatory behavior      |
| Imminence indicators   | Specific, credible indications of approaching threat |

These are **descriptive evidence labels**, not diagnoses or predictions.

Counter-indicators are first-class: fictional/historical/academic context, distress without intent, explicit rejection of violence, help-seeking, retractions, contradictions.

A single keyword is never sufficient for escalation.

## Testing & Validation

Synthetic fixtures cover historical, fictional, academic, distress, help-seeking, repeated ideation, contradictions, rejections, missing messages, timestamp alteration, tampering, and unauthorized ingestion.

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
- Retention and deletion are documented and partially implemented; full policy enforcement is incomplete.
- False-positive and false-negative behavior on real multi-week conversations is unknown.
- Legal review of any human escalation process is the responsibility of any party that would deploy beyond research.

## Security & Privacy

See `SECURITY.md`, `THREAT_MODEL.md`, and `DATA_GOVERNANCE.md`.

Key points:

- Explicit authorization required at ingestion.
- Pseudonymous session identifiers.
- No telemetry of conversation content.
- No external network transmission in the offline path.
- No functionality to intercept private accounts or bypass access controls.

## Project Home

GitHub: https://github.com/holland202/veritas-sentinel

## Citation / Attribution

Experimental research prototype under Principia Artificialis / Sovereign Veritas research program.

Architect: Chad Edward Holland (holland202)

---

*Vincit Omnia Veritas*
