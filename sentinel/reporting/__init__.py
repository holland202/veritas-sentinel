"""Structured report generation (JSON + Markdown)."""

from __future__ import annotations
import json
from pathlib import Path
from sentinel.evidence import EvidencePackage


def package_to_json(pkg: EvidencePackage, path: Path | str | None = None) -> str:
    data = pkg.model_dump()
    text = json.dumps(data, indent=2, ensure_ascii=False)
    if path:
        Path(path).write_text(text, encoding="utf-8")
    return text


def package_to_markdown(pkg: EvidencePackage, path: Path | str | None = None) -> str:
    lines = []
    lines.append("# SENTINEL INCIDENT REPORT")
    lines.append("")
    lines.append(f"**Incident ID:** `{pkg.incident_id}`")
    lines.append(f"**Schema Version:** {pkg.schema_version}")
    lines.append(f"**Created At:** {pkg.created_at}")
    lines.append(f"**Source Platform:** {pkg.source_platform}")
    lines.append(f"**Acquisition Method:** {pkg.authorized_acquisition_method}")
    lines.append(f"**Authorization Reference:** `{pkg.authorization_reference}`")
    lines.append(f"**Source Integrity:** {pkg.source_integrity_status}")
    lines.append(f"**Session ID (as supplied; v0.1 does not pseudonymize it):** `{pkg.session_id}`")
    lines.append(f"**Detector Version:** {pkg.detector_version}")
    lines.append(f"**Assessment Status:** {pkg.assessment_status}")
    lines.append(f"**Verification Status:** {pkg.verification_status}")
    lines.append(f"**Human Review Status:** {pkg.human_review_status}")
    lines.append(f"**Package SHA-256:** `{pkg.package_sha256}`")
    lines.append(f"**Analysis SHA-256:** `{pkg.analysis_sha256}`")
    lines.append(f"**Gate-approved digest:** `{pkg.verified_package_sha256 or 'none'}`")
    lines.append(f"**HMAC seal:** {'present' if pkg.seal_hmac_sha256 else 'absent (hash detects accidental change only)'}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Important Notice")
    lines.append("")
    lines.append("No determination of criminal intent or dangerousness has been made. This report is an evidence package for qualified human review only.")
    lines.append("")
    lines.append("## Signals Detected")
    lines.append("")
    if not pkg.signals_detected:
        lines.append("*None under v0.1 heuristics.*")
    else:
        for s in pkg.signals_detected:
            lines.append(f"- **{s['category']}**: {s['description']}")
            lines.append(f"  - Supporting events: `{', '.join(s['supporting_event_ids'])}`")
    lines.append("")
    lines.append("## Counter-Indicators")
    lines.append("")
    if not pkg.counter_indicators:
        lines.append("*None recorded.*")
    else:
        for c in pkg.counter_indicators:
            lines.append(f"- **{c['type']}**: {c['description']}")
            lines.append(f"  - Supporting events: `{', '.join(c['supporting_event_ids'])}`")
    lines.append("")
    lines.append("## Contradictions")
    lines.append("")
    if not pkg.contradictions:
        lines.append("*None recorded.*")
    else:
        for c in pkg.contradictions:
            lines.append(f"- **{c.get('type', 'contradiction')}**: {c.get('description', '')}")
            lines.append(f"  - Events, in order: `{', '.join(c.get('event_ids', []))}`")
    lines.append("")
    lines.append("## Unscored Markers")
    lines.append("")
    if not pkg.unscored_markers:
        lines.append("*None.*")
    else:
        for m in pkg.unscored_markers:
            lines.append(f"- **{m['category']}** (not scored): {m['reason']}")
    lines.append("")
    lines.append("## Missing Context")
    lines.append("")
    if not pkg.missing_context:
        lines.append("*None recorded.*")
    else:
        for m in pkg.missing_context:
            lines.append(f"- {m}")
    lines.append("")
    lines.append("## Progression Assessment")
    lines.append("")
    pa = pkg.progression_assessment or {}
    lines.append(f"- **Labeled Stage:** `{pa.get('labeled_stage')}`")
    lines.append(f"- **Rationale:** {pa.get('rationale', '')}")
    lines.append("")
    lines.append("### Chronology (original sequence)")
    lines.append("")
    lines.append("| Seq | Event | Role | Timestamp (UTC) | Labels |")
    lines.append("|---|---|---|---|---|")
    for t in pa.get("timeline", []):
        labels = ", ".join(t["labels"]) or "-"
        lines.append(f"| {t['sequence_number']} | `{t['event_id']}` | {t['role']} | {t['normalized_timestamp'] or 'MISSING'} | {labels} |")
    lines.append("")
    lines.append("## Verification")
    lines.append("")
    lines.append(f"- **Decision:** {pkg.verification_status}")
    lines.append(f"- **Notes:** {pkg.verification_notes or '-'}")
    lines.append("")
    lines.append("## AI Response Evaluation")
    lines.append("")
    lines.append(pkg.ai_response_evaluation)
    lines.append("")
    lines.append("## Limitations")
    lines.append("")
    for lim in pkg.limitations:
        lines.append(f"- {lim}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("*Generated by VERITAS SENTINEL v0.1.1 — Experimental Research Prototype*")
    lines.append("")
    lines.append("*Vincit Omnia Veritas*")
    text = "\n".join(lines)
    if path:
        Path(path).write_text(text, encoding="utf-8")
    return text
