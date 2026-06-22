"""Protección persistente contra repetir una ejecución automática."""

from __future__ import annotations


class AutomaticTriggerController:
    def __init__(self) -> None:
        self._executed_songs: set[int] = set()

    def can_execute(self, song_number: int) -> bool:
        return song_number not in self._executed_songs

    def mark_executed(self, song_number: int) -> None:
        self._executed_songs.add(song_number)

    def rearm(self, song_number: int) -> None:
        self._executed_songs.discard(song_number)

    def restore_executed(self, song_number: int, executed: bool) -> None:
        if executed:
            self.mark_executed(song_number)
        else:
            self.rearm(song_number)
