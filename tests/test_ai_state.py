import unittest

from src.core.ai_state import AIStatus, resolve_ai_status


class AIStateTests(unittest.TestCase):
    def test_requires_all_conditions_before_waiting_for_trigger(self) -> None:
        self.assertEqual(
            AIStatus.DESHABILITADA,
            resolve_ai_status(True, True, True, "", listening=True),
        )
        self.assertEqual(
            AIStatus.PREPARADA,
            resolve_ai_status(True, True, True, "himno nacional", listening=False),
        )
        self.assertEqual(
            AIStatus.ESPERANDO_TRIGGER,
            resolve_ai_status(True, True, True, "himno nacional", listening=True),
        )
