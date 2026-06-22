import unittest

from src.core.play_command_guard import PlayCommandGuard


class PlayCommandGuardTests(unittest.TestCase):
    def test_blocks_repeated_play_during_interval(self) -> None:
        now = [10.0]
        guard = PlayCommandGuard(interval_seconds=1.0, clock=lambda: now[0])

        self.assertTrue(guard.try_accept())
        self.assertFalse(guard.try_accept())
        now[0] = 11.0
        self.assertTrue(guard.try_accept())
