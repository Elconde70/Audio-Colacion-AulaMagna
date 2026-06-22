import unittest

from src.core.sequential_mode import SequentialController, SequentialState


class SequentialControllerTests(unittest.TestCase):
    def test_only_one_song_is_armed_and_next_requires_manual_arming(self) -> None:
        controller = SequentialController()
        controller.enable([1, 2, 3])

        self.assertTrue(controller.can_respond(1))
        self.assertFalse(controller.can_respond(2))
        self.assertTrue(controller.mark_executed(1))
        self.assertEqual(SequentialState.PREPARADA, controller.state_for(2))
        self.assertFalse(controller.can_respond(2))
        self.assertEqual(2, controller.arm_next())
        self.assertTrue(controller.can_respond(2))

    def test_operator_can_go_back_and_rearm_previous_song(self) -> None:
        controller = SequentialController()
        controller.enable([1, 2, 3])
        controller.mark_executed(1)
        controller.arm_next()

        self.assertEqual(1, controller.arm_previous())
        self.assertEqual(SequentialState.REARMADA, controller.state_for(1))
        self.assertTrue(controller.can_respond(1))
