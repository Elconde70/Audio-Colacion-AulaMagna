"""Atajos para Stream Deck con alternativa local cuando no hay hook global."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


SONG_SHORTCUTS = {
    1: "ctrl+1", 2: "ctrl+2", 3: "ctrl+3", 4: "ctrl+4", 5: "ctrl+5",
    6: "ctrl+6", 7: "ctrl+7", 8: "ctrl+8", 9: "ctrl+9", 10: "ctrl+0",
}
CONTROL_SHORTCUTS = {
    "stop": "ctrl+shift+s",
    "emergency": "ctrl+shift+e",
    "reset": "ctrl+shift+r",
}


class HotkeyService:
    """Registra atajos globales si es posible y siempre conserva un fallback local."""

    def __init__(
        self,
        root: Any,
        on_song: Callable[[int], None],
        on_stop: Callable[[], None],
        on_emergency: Callable[[], None],
        on_reset: Callable[[], None],
        keyboard_loader: Callable[[], Any] | None = None,
    ) -> None:
        self._root = root
        self._on_song = on_song
        self._on_stop = on_stop
        self._on_emergency = on_emergency
        self._on_reset = on_reset
        self._keyboard_loader = keyboard_loader or self._load_keyboard
        self._keyboard: Any | None = None
        self._global_handlers: list[Any] = []

    @staticmethod
    def _load_keyboard() -> Any:
        import keyboard

        return keyboard

    def activate(self) -> str:
        try:
            self._keyboard = self._keyboard_loader()
            for number, shortcut in SONG_SHORTCUTS.items():
                self._global_handlers.append(
                    self._keyboard.add_hotkey(shortcut, lambda song=number: self._schedule(lambda: self._on_song(song)))
                )
            self._global_handlers.append(
                self._keyboard.add_hotkey(CONTROL_SHORTCUTS["stop"], lambda: self._schedule(self._on_stop))
            )
            self._global_handlers.append(
                self._keyboard.add_hotkey(CONTROL_SHORTCUTS["emergency"], lambda: self._schedule(self._on_emergency))
            )
            self._global_handlers.append(
                self._keyboard.add_hotkey(CONTROL_SHORTCUTS["reset"], lambda: self._schedule(self._on_reset))
            )
            return "global"
        except Exception:
            self.shutdown()
            self._bind_local()
            return "local"

    def _bind_local(self) -> None:
        for number, shortcut in SONG_SHORTCUTS.items():
            sequence = self._tk_sequence(shortcut)
            self._root.bind_all(sequence, lambda _event, song=number: self._run_local(lambda: self._on_song(song)), add="+")
        self._root.bind_all(self._tk_sequence(CONTROL_SHORTCUTS["stop"]),
                            lambda _event: self._run_local(self._on_stop), add="+")
        self._root.bind_all(self._tk_sequence(CONTROL_SHORTCUTS["emergency"]),
                            lambda _event: self._run_local(self._on_emergency), add="+")
        self._root.bind_all(self._tk_sequence(CONTROL_SHORTCUTS["reset"]),
                            lambda _event: self._run_local(self._on_reset), add="+")

    @staticmethod
    def _tk_sequence(shortcut: str) -> str:
        key = shortcut.rsplit("+", maxsplit=1)[1].upper()
        modifier_names = {"ctrl": "Control", "shift": "Shift", "alt": "Alt"}
        modifiers = "-".join(modifier_names[part] for part in shortcut.split("+")[:-1])
        return f"<{modifiers}-Key-{key}>"

    def _run_local(self, callback: Callable[[], None]) -> str:
        callback()
        return "break"

    def _schedule(self, callback: Callable[[], None]) -> None:
        self._root.after(0, callback)

    def shutdown(self) -> None:
        if self._keyboard:
            for handler in self._global_handlers:
                try:
                    self._keyboard.remove_hotkey(handler)
                except Exception:
                    continue
        self._global_handlers.clear()
        self._keyboard = None
