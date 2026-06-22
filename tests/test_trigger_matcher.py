import unittest

from src.speech.text_normalizer import normalize_text
from src.speech.trigger_matcher import TriggerCandidate, find_trigger_matches


class TriggerMatcherTests(unittest.TestCase):
    def test_normalizes_case_accents_punctuation_and_spaces(self) -> None:
        self.assertEqual("himno nacional argentino", normalize_text("  HÍMNO, Nacional   Argentino! "))

    def test_matches_complete_normalized_phrase(self) -> None:
        matches = find_trigger_matches(
            "Invitamos a escuchar el Himno Nacional Argentino.",
            [TriggerCandidate(1, "himno nacional argentino")],
        )

        self.assertEqual([1], [match.song_number for match in matches])

    def test_does_not_match_an_isolated_word_when_full_trigger_is_not_present(self) -> None:
        matches = find_trigger_matches(
            "Recibimos a las autoridades.",
            [TriggerCandidate(2, "recibimos a las autoridades presentes")],
        )

        self.assertEqual([], matches)
