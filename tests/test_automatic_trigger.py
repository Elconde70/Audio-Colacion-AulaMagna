import unittest

from src.core.automatic_trigger import AutomaticTriggerController


class AutomaticTriggerControllerTests(unittest.TestCase):
    def test_song_does_not_execute_twice_until_rearmed(self) -> None:
        controller = AutomaticTriggerController()

        self.assertTrue(controller.can_execute(3))
        controller.mark_executed(3)
        self.assertFalse(controller.can_execute(3))
        controller.rearm(3)
        self.assertTrue(controller.can_execute(3))
