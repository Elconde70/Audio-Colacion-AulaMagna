"""Estado de una única confirmación manual pendiente para modo Supervisado."""

from __future__ import annotations

from src.speech.trigger_matcher import TriggerMatch


class SupervisedTriggerController:
    def __init__(self) -> None:
        self._pending: TriggerMatch | None = None

    @property
    def pending(self) -> TriggerMatch | None:
        return self._pending

    def set_pending(self, match: TriggerMatch) -> TriggerMatch | None:
        previous = self._pending
        self._pending = match
        return previous

    def confirm(self, song_number: int) -> TriggerMatch | None:
        if self._pending is None or self._pending.song_number != song_number:
            return None
        confirmed = self._pending
        self._pending = None
        return confirmed

    def clear(self) -> TriggerMatch | None:
        pending = self._pending
        self._pending = None
        return pending
