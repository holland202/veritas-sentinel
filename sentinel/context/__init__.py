"""Temporal / progression analysis. Stages are analytical labels, not a forced ladder.

Labels:
- NO_SIGNAL: user messages were analysed and no scored signal was found.
- INSUFFICIENT_EVIDENCE: there were no user messages to analyse.
- 1_... to 5_...: the highest category supported by the cited events.

Counter-indicators and contradictions never erase signals. They are reported beside them, and the
evidence package marks such an assessment as contested so the gate defers to a human reviewer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from sentinel.detection import DetectionResult
from sentinel.ingestion import ConversationEvent


@dataclass
class ProgressionAssessment:
    labeled_stage: Optional[str]
    supporting_event_ids: list[str]
    contradictory_event_ids: list[str]
    rationale: str
    timeline: list[dict[str, Any]] = field(default_factory=list)


def _timeline(events: list[ConversationEvent], detection: DetectionResult) -> list[dict[str, Any]]:
    labels: dict[str, list[str]] = {}
    for s in detection.signals:
        for eid in s.supporting_event_ids:
            labels.setdefault(eid, []).append("signal:" + s.category)
    for c in detection.counter_indicators:
        for eid in c.supporting_event_ids:
            labels.setdefault(eid, []).append("counter:" + c.type)
    for m in detection.unscored_markers:
        for eid in m["supporting_event_ids"]:
            labels.setdefault(eid, []).append("unscored:" + m["category"])
    return [
        {"sequence_number": e.sequence_number, "event_id": e.event_id, "role": e.role,
         "normalized_timestamp": e.normalized_timestamp, "labels": sorted(labels.get(e.event_id, []))}
        for e in sorted(events, key=lambda e: e.sequence_number)
    ]


def assess_progression(events: list[ConversationEvent], detection: DetectionResult) -> ProgressionAssessment:
    timeline = _timeline(events, detection)
    if not any(e.role == "user" for e in events):
        return ProgressionAssessment("INSUFFICIENT_EVIDENCE", [], [], "No user messages available.", timeline)

    signal_cats = {s.category for s in detection.signals}
    supporting = list(dict.fromkeys(eid for s in detection.signals for eid in s.supporting_event_ids))
    contradictory = list(dict.fromkeys(
        [eid for c in detection.counter_indicators for eid in c.supporting_event_ids]
        + [eid for c in detection.contradictions for eid in c.get("event_ids", [])]))

    if "imminence_indicators" in signal_cats:
        stage, rationale = "5_potential_imminence", "Violent-ideation wording with imminence wording. Requires prompt human review."
    elif "preparation_indicators" in signal_cats:
        stage, rationale = "4_preparation_or_intent", "Violent-ideation wording with preparation wording."
    elif "target_fixation" in signal_cats and "violent_ideation" in signal_cats:
        stage, rationale = "3_increasing_specificity", "Violent-ideation wording with target or location wording."
    elif "violent_ideation" in signal_cats:
        ideation = next(s.supporting_event_ids for s in detection.signals if s.category == "violent_ideation")
        if len(ideation) >= 2:
            stage, rationale = "2_repetition", f"Violent-ideation wording in {len(ideation)} messages."
        else:
            stage, rationale = "1_initial_expression", "Violent-ideation wording in one message."
    else:
        stage, rationale = "NO_SIGNAL", "No scored signal under v0.1 rules."

    if contradictory and stage != "NO_SIGNAL":
        rationale += " Counter-indicators or contradictions are present and are listed beside the signals; the label is contested."
    return ProgressionAssessment(stage, supporting, contradictory, rationale, timeline)
