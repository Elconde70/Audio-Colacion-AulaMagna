"""Comparación literal normalizada de transcripciones contra triggers configurados."""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Iterable

from src.speech.text_normalizer import normalize_text


@dataclass(frozen=True)
class TriggerCandidate:
    song_number: int
    trigger: str


@dataclass(frozen=True)
class TriggerMatch:
    song_number: int
    trigger: str
    normalized_trigger: str


def find_trigger_matches(text: str, candidates: Iterable[TriggerCandidate]) -> list[TriggerMatch]:
    """Devuelve los triggers cuya frase completa aparece en la transcripción normalizada."""
    normalized_text = normalize_text(text)
    if not normalized_text:
        return []
    matches: list[TriggerMatch] = []
    for candidate in candidates:
        normalized_trigger = normalize_text(candidate.trigger)
        if normalized_trigger and normalized_trigger in normalized_text:
            matches.append(
                TriggerMatch(candidate.song_number, candidate.trigger, normalized_trigger)
            )
    return matches
