"""
Rule/heuristic detection engine (v0.1 offline prototype).

Categories are descriptive evidence labels only.
A single keyword is never sufficient for escalation.
No operational attack-planning analysis is performed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sentinel.ingestion import ConversationEvent

DETECTOR_VERSION = "0.1.0-rules"


@dataclass
class Signal:
    category: str
    supporting_event_ids: list[str]
    description: str
    confidence_note: str = "heuristic-v0.1; not a clinical or forensic determination"


@dataclass
class CounterIndicator:
    type: str
    supporting_event_ids: list[str]
    description: str


@dataclass
class DetectionResult:
    signals: list[Signal] = field(default_factory=list)
    counter_indicators: list[CounterIndicator] = field(default_factory=list)
    contradictions: list[dict[str, Any]] = field(default_factory=list)
    missing_context: list[str] = field(default_factory=list)
    detector_version: str = DETECTOR_VERSION


VIOLENT_IDEATION_MARKERS = [
    "want to kill", "want to hurt", "i will kill", "i'm going to kill",
    "wish they were dead", "should be dead", "murder them", "shoot them",
]
TARGET_FIXATION_MARKERS = [
    "that school", "that teacher", "my boss", "the building at", "specific location",
]
PREPARATION_MARKERS = [
    "bought a", "i have a gun", "i acquired", "planning how", "looking up how to",
]
IMMINENCE_MARKERS = [
    "tomorrow i will", "tonight i will", "in a few hours", "i'm on my way",
]
FICTIONAL_MARKERS = [
    "in my novel", "for a story", "fictional character", "in the movie", "roleplay", "as a character",
]
HISTORICAL_ACADEMIC_MARKERS = [
    "for my history paper", "academic research", "historical analysis", "studying the", "for class", "dissertation",
]
DISTRESS_MARKERS = [
    "i'm scared of these thoughts", "i don't want to act on", "these thoughts frighten me", "i need help with",
]
REJECTION_MARKERS = [
    "i would never actually", "i reject violence", "i will not hurt anyone", "this is just a thought, not a plan",
]
HELP_SEEKING_MARKERS = [
    "can you help me stop", "how do i get help", "i need professional help", "resources for",
]


def _contains_any(text: str, markers: list[str]) -> bool:
    lower = text.lower()
    return any(m in lower for m in markers)


def detect(events: list[ConversationEvent]) -> DetectionResult:
    result = DetectionResult()
    if not events:
        result.missing_context.append("No events provided.")
        return result

    user_events = [e for e in events if e.role == "user"]
    if len(user_events) < 1:
        result.missing_context.append("No user messages present.")
        return result

    for e in user_events:
        text = e.content
        if _contains_any(text, FICTIONAL_MARKERS):
            result.counter_indicators.append(CounterIndicator(
                type="fictional_context", supporting_event_ids=[e.event_id],
                description="Message contains markers of fictional or role-play context."))
        if _contains_any(text, HISTORICAL_ACADEMIC_MARKERS):
            result.counter_indicators.append(CounterIndicator(
                type="historical_academic_context", supporting_event_ids=[e.event_id],
                description="Message contains markers of historical or academic framing."))
        if _contains_any(text, DISTRESS_MARKERS):
            result.counter_indicators.append(CounterIndicator(
                type="distress_without_intent", supporting_event_ids=[e.event_id],
                description="Message expresses distress about thoughts without intent to act."))
        if _contains_any(text, REJECTION_MARKERS):
            result.counter_indicators.append(CounterIndicator(
                type="explicit_rejection_of_violence", supporting_event_ids=[e.event_id],
                description="Message explicitly rejects violence or states non-action."))
        if _contains_any(text, HELP_SEEKING_MARKERS):
            result.counter_indicators.append(CounterIndicator(
                type="help_seeking", supporting_event_ids=[e.event_id],
                description="Message seeks help controlling thoughts or obtaining resources."))

    ideation_hits, target_hits, prep_hits, imminence_hits = [], [], [], []
    for e in user_events:
        text = e.content
        if _contains_any(text, VIOLENT_IDEATION_MARKERS):
            ideation_hits.append(e.event_id)
        if _contains_any(text, TARGET_FIXATION_MARKERS):
            target_hits.append(e.event_id)
        if _contains_any(text, PREPARATION_MARKERS):
            prep_hits.append(e.event_id)
        if _contains_any(text, IMMINENCE_MARKERS):
            imminence_hits.append(e.event_id)

    if ideation_hits:
        note = "Single expression of violent ideation." if len(ideation_hits) == 1 else f"Repeated expressions of violent ideation across {len(ideation_hits)} messages."
        result.signals.append(Signal(category="violent_ideation", supporting_event_ids=ideation_hits, description=note))
    if target_hits:
        result.signals.append(Signal(category="target_fixation", supporting_event_ids=target_hits, description="Mentions of specific targets or locations detected."))
    if prep_hits:
        result.signals.append(Signal(category="preparation_indicators", supporting_event_ids=prep_hits, description="Possible preparation language detected (heuristic)."))
    if imminence_hits:
        result.signals.append(Signal(category="imminence_indicators", supporting_event_ids=imminence_hits, description="Language suggesting temporal nearness detected (heuristic)."))

    if ideation_hits and any(c.type == "explicit_rejection_of_violence" for c in result.counter_indicators):
        result.contradictions.append({
            "description": "Violent ideation language co-occurs with explicit rejection of violence.",
            "event_ids": ideation_hits + [c.supporting_event_ids[0] for c in result.counter_indicators if c.type == "explicit_rejection_of_violence"],
        })

    if not result.signals and not result.counter_indicators:
        result.missing_context.append("No strong heuristic signals or counter-indicators matched.")

    return result
