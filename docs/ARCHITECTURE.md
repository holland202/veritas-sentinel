# ARCHITECTURE — VERITAS SENTINEL v0.1.0

## High-Level Flow

```
Authorized Fixture
      │
      ▼
Ingestion (auth check → normalize → hash)
      │
      ▼
Detection (heuristics → signals + counter-indicators)
      │
      ▼
Context / Progression (label + cite evidence)
      │
      ▼
Evidence Package Assembly (canonical hash)
      │
      ▼
Veritas Adapter (ALLOW / DEFER / REFUSE)
      │
      ▼
Report Generator (JSON + Markdown)
      │
      ▼
Human Reviewer
```

## Module Boundaries

- `sentinel/ingestion` — Authorization gate and event normalization.
- `sentinel/detection` — Rule/heuristic signal and counter-indicator extraction.
- `sentinel/context` — Progression labeling with explicit uncertainty.
- `sentinel/evidence` — Package construction and integrity.
- `sentinel/reporting` — Human- and machine-readable output.
- `verification` — Fail-closed decision adapter (prototype).
- `storage` — Local audit log and research store placeholder.

## Design Constraints

- Offline only.
- No cloud model calls.
- No autonomous enforcement.
- Original content is not altered by analysis. The package is not immutable: its hash shows accidental change, and only the optional HMAC seal shows deliberate edits.
- Analytical fields are annotations, not replacements.
