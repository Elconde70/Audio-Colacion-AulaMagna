import unittest

from src.integrations.hotkeys import CONTROL_SHORTCUTS, SONG_SHORTCUTS, HotkeyService


class FakeRoot:
    def __init__(self) -> None:
        self.bindings = {}

    def bind_all(self, sequence, callback, add=None) -> None:
        self.bindings[sequence] = callback

    def after(self, _delay, callback) -> None:
        callback()


class HotkeyServiceTests(unittest.TestCase):
    def test_falls_back_to_local_bindings_and_dispatches_commands(self) -> None:
        root = FakeRoot()
        calls = []

        def missing_keyboard():
            raise ImportError("optional dependency unavailable")

        service = HotkeyService(
            root,
            on_song=lambda number: calls.append(("song", number)),
            on_stop=lambda: calls.append(("stop", None)),
            on_emergency=lambda: calls.append(("emergency", None)),
            on_reset=lambda: calls.append(("reset", None)),
            keyboard_loader=missing_keyboard,
        )

        self.assertEqual("local", service.activate())
        self.assertEqual(10, len(SONG_SHORTCUTS))
        self.assertEqual("ctrl+shift+e", CONTROL_SHORTCUTS["emergency"])
        self.assertEqual("break", root.bindings["<Control-Key-1>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-E>"](None))
        self.assertEqual([("song", 1), ("emergency", None)], calls)
