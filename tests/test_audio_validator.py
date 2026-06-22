from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.audio.audio_validator import AudioValidationError, validate_mp3, validate_playable_mp3


class AudioValidatorTests(unittest.TestCase):
    def test_accepts_existing_mp3_case_insensitively(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "Himno.MP3"
            path.touch()
            self.assertEqual(path.resolve(), validate_mp3(path))

    def test_rejects_non_mp3(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "texto.txt"
            path.touch()
            with self.assertRaises(AudioValidationError):
                validate_mp3(path)

    def test_checks_that_mp3_has_positive_duration(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "himno.mp3"
            path.touch()
            result = validate_playable_mp3(path, duration_reader=lambda _: 123.4)
            self.assertEqual(path.resolve(), result.path)
            self.assertEqual(123.4, result.duration_seconds)

    def test_rejects_mp3_with_invalid_duration(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "vacio.mp3"
            path.touch()
            with self.assertRaises(AudioValidationError):
                validate_playable_mp3(path, duration_reader=lambda _: 0)
