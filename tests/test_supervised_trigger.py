import unittest

from src.core.supervised_trigger import SupervisedTriggerController
from src.speech.trigger_matcher import TriggerMatch


class SupervisedTriggerControllerTests(unittest.TestCase):
    def test_only_the_pending_song_can_be_confirmed(self) -> None:
        controller = SupervisedTriggerController()
        match = TriggerMatch(2, "entrega de diplomas", "entrega de diplomas")
        controller.set_pending(match)

        self.assertIsNone(controller.confirm(1))
        self.assertEqual(match, controller.confirm(2))
        self.assertIsNone(controller.pending)

    def test_replacing_or_clearing_a_pending_trigger_returns_previous_one(self) -> None:
        controller = SupervisedTriggerController()
        first = TriggerMatch(1, "himno", "himno")
        second = TriggerMatch(2, "diplomas", "diplomas")

        self.assertIsNone(controller.set_pending(first))
        self.assertEqual(first, controller.set_pending(second))
        self.assertEqual(second, controller.clear())
