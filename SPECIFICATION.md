# VERITAS SENTINEL — Specification (v0.1.0)

**Status:** Experimental Research Prototype  
**Version:** 0.1.0  
**Date:** 2026-12-10

## 1. Purpose

Provide an offline, auditable instrument for:

- Detecting candidate signals of potential real-world violence escalation in authorized conversation data.
- Preserving original records with integrity metadata.
- Analyzing context and progression without manufacturing history.
- Generating structured evidence packages for human review.
- Applying a fail-closed verification gate (ALLOW / DEFER / REFUSE) before report generation.

The system does not determine dangerousness, intent, or criminal liability.

## 2. Scope

### In Scope (v0.1)

- Offline processing of synthetic and explicitly authorized conversation fixtures.
- Event normalization and SHA-256 integrity digests.
- Rule/heuristic detection across five evidence categories + counter-indicators.
- Temporal ordering preservation and progression labeling (non-deterministic ladder).
- Evidence package assembly with canonical hashing.
- Mock Veritas adapter implementing ALLOW/DEFER/REFUSE.
- JSON + Markdown report generation.
- Authorization checks at ingestion.
- Append-only local audit log.
- Comprehensive synthetic test suite.

### Explicitly Out of Scope

- Interception of private ChatGPT/Claude/etc. conversations without authorization.
- Live platform monitoring.
- Individual identification or de-anonymization.
- Autonomous notification of law enforcement, employers, schools, or the public.
- Production-grade key management, multi-tenant access control, or hardware security modules.
- Claims of predictive accuracy against real-world attacks.
- Psychological diagnosis or clinical assessment.

See full repository for complete specification details.
