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
            on_activate_ai=lambda: calls.append(("activate_ai", None)),
            on_deactivate_ai=lambda: calls.append(("deactivate_ai", None)),
            on_manual_mode=lambda: calls.append(("manual_mode", None)),
            on_supervised_mode=lambda: calls.append(("supervised_mode", None)),
            on_automatic_mode=lambda: calls.append(("automatic_mode", None)),
            keyboard_loader=missing_keyboard,
        )

        self.assertEqual("local", service.activate())
        self.assertEqual(10, len(SONG_SHORTCUTS))
        self.assertEqual("ctrl+shift+e", CONTROL_SHORTCUTS["emergency"])
        for song_number in range(1, 10):
            self.assertEqual("break", root.bindings[f"<Control-Key-{song_number}>"](None))
        self.assertEqual("break", root.bindings["<Control-Key-0>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-S>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-R>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-E>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-A>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-D>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-M>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-U>"](None))
        self.assertEqual("break", root.bindings["<Control-Shift-Key-O>"](None))
        self.assertEqual([("song", number) for number in range(1, 11)], calls[:10])
        self.assertEqual(
            [("stop", None), ("reset", None), ("emergency", None), ("activate_ai", None), ("deactivate_ai", None),
             ("manual_mode", None), ("supervised_mode", None), ("automatic_mode", None)],
            calls[10:],
        )
