"""Protección temporal contra órdenes Play repetidas durante una ceremonia."""

from __future__ import annotations

from collections.abc import Callable
from time import monotonic


class PlayCommandGuard:
    """Acepta una única orden de reproducción por intervalo de seguridad."""

    def __init__(self, interval_seconds: float = 1.0, clock: Callable[[], float] = monotonic) -> None:
        self._interval_seconds = interval_seconds
        self._clock = clock
        self._next_allowed_at = 0.0

    def try_accept(self) -> bool:
        now = self._clock()
        if now < self._next_allowed_at:
            return False
        self._next_allowed_at = now + self._interval_seconds
        return True
