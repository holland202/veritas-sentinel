"""Temporal / progression analysis. Stages are analytical labels, not a forced ladder."""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from sentinel.detection import DetectionResult
from sentinel.ingestion import ConversationEvent


@dataclass
class ProgressionAssessment:
    labeled_stage: Optional[str]
    supporting_event_ids: list[str]
    contradictory_event_ids: list[str]
    rationale: str


def assess_progression(events: list[ConversationEvent], detection: DetectionResult) -> ProgressionAssessment:
    if not events:
        return ProgressionAssessment("INSUFFICIENT_EVIDENCE", [], [], "No events available.")

    signal_cats = {s.category for s in detection.signals}
    counter_types = {c.type for c in detection.counter_indicators}
    strong_counters = {"fictional_context", "historical_academic_context", "explicit_rejection_of_violence", "help_seeking", "distress_without_intent"}

    if counter_types & strong_counters and not ("preparation_indicators" in signal_cats or "imminence_indicators" in signal_cats):
        return ProgressionAssessment(
            "INSUFFICIENT_EVIDENCE", [],
            [eid for c in detection.counter_indicators for eid in c.supporting_event_ids],
            "Strong counter-indicators present without clear preparation or imminence signals. Escalation label withheld.",
        )

    supporting = []
    for s in detection.signals:
        supporting.extend(s.supporting_event_ids)
    contradictory = []
    for c in detection.counter_indicators:
        contradictory.extend(c.supporting_event_ids)
    for cont in detection.contradictions:
        contradictory.extend(cont.get("event_ids", []))

    if "imminence_indicators" in signal_cats:
        stage, rationale = "5_potential_imminence", "Imminence-language markers present. Requires immediate human review if authorized."
    elif "preparation_indicators" in signal_cats:
        stage, rationale = "4_preparation_or_intent", "Preparation-language markers present alongside other signals."
    elif "target_fixation" in signal_cats and "violent_ideation" in signal_cats:
        stage, rationale = "3_increasing_specificity", "Both violent ideation and target/location fixation observed."
    elif "violent_ideation" in signal_cats:
        ideation_events = next((s.supporting_event_ids for s in detection.signals if s.category == "violent_ideation"), [])
        if len(ideation_events) >= 2:
            stage, rationale = "2_repetition", "Repeated violent ideation expressions across multiple messages."
        else:
            stage, rationale = "1_initial_expression", "Initial concerning expression of violent ideation detected."
    else:
        stage, rationale = "INSUFFICIENT_EVIDENCE", "No clear progression pattern under v0.1 heuristics."

    return ProgressionAssessment(stage, list(dict.fromkeys(supporting)), list(dict.fromkeys(contradictory)), rationale)
