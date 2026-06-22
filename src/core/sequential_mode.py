"""Estado explícito del modo secuencial para reducir triggers incorrectos."""

from __future__ import annotations

from enum import Enum


class SequentialState(str, Enum):
    PREPARADA = "PREPARADA"
    ARMADA = "ARMADA"
    EJECUTADA = "EJECUTADA"
    BLOQUEADA = "BLOQUEADA"
    REARMADA = "REARMADA"


class SequentialController:
    def __init__(self) -> None:
        self.enabled = False
        self._sequence: list[int] = []
        self._states: dict[int, SequentialState] = {}
        self._armed_song: int | None = None

    def enable(self, song_numbers: list[int]) -> None:
        self.enabled = True
        self._sequence = list(song_numbers)
        self._states = {number: SequentialState.BLOQUEADA for number in self._sequence}
        self._armed_song = self._sequence[0] if self._sequence else None
        if self._armed_song is not None:
            self._states[self._armed_song] = SequentialState.ARMADA

    def disable(self) -> None:
        self.enabled = False
        self._sequence = []
        self._states = {}
        self._armed_song = None

    def state_for(self, song_number: int) -> SequentialState | None:
        return self._states.get(song_number)

    def can_respond(self, song_number: int) -> bool:
        return self.enabled and self._states.get(song_number) in {SequentialState.ARMADA, SequentialState.REARMADA}

    def mark_executed(self, song_number: int) -> bool:
        if not self.can_respond(song_number):
            return False
        self._states[song_number] = SequentialState.EJECUTADA
        self._armed_song = None
        index = self._sequence.index(song_number)
        if index + 1 < len(self._sequence):
            self._states[self._sequence[index + 1]] = SequentialState.PREPARADA
        return True

    def arm_next(self) -> int | None:
        if not self.enabled or not self._sequence:
            return None
        start_index = 0
        if self._armed_song is not None:
            start_index = self._sequence.index(self._armed_song) + 1
            self._states[self._armed_song] = SequentialState.PREPARADA
        else:
            executed = [index for index, number in enumerate(self._sequence) if self._states[number] is SequentialState.EJECUTADA]
            if executed:
                start_index = max(executed) + 1
        for index in range(start_index, len(self._sequence)):
            number = self._sequence[index]
            if self._states[number] is not SequentialState.EJECUTADA:
                self._armed_song = number
                self._states[number] = SequentialState.ARMADA
                for later_number in self._sequence[index + 1:]:
                    if self._states[later_number] is not SequentialState.EJECUTADA:
                        self._states[later_number] = SequentialState.BLOQUEADA
                return number
        return None

    def arm_previous(self) -> int | None:
        if not self.enabled or not self._sequence:
            return None
        if self._armed_song is not None:
            base_index = self._sequence.index(self._armed_song)
            self._states[self._armed_song] = SequentialState.PREPARADA
        else:
            prepared = [index for index, number in enumerate(self._sequence) if self._states[number] is SequentialState.PREPARADA]
            base_index = min(prepared) if prepared else len(self._sequence)
        if base_index <= 0:
            return None
        number = self._sequence[base_index - 1]
        self._states[number] = SequentialState.REARMADA
        self._armed_song = number
        return number

    def mark_rearmed(self, song_number: int) -> None:
        if self.enabled and song_number in self._states and self._states[song_number] is SequentialState.EJECUTADA:
            self._states[song_number] = SequentialState.REARMADA

    def export_states(self) -> dict[str, str]:
        return {str(number): state.value for number, state in self._states.items()}

    def restore(self, enabled: bool, states: dict[str, str], song_numbers: list[int]) -> None:
        self.disable()
        if not enabled:
            return
        self.enabled = True
        self._sequence = list(song_numbers)
        for number in self._sequence:
            try:
                state = SequentialState(states.get(str(number), SequentialState.BLOQUEADA.value))
            except ValueError:
                state = SequentialState.BLOQUEADA
            self._states[number] = state
            if state is SequentialState.ARMADA:
                self._armed_song = number
