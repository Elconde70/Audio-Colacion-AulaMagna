from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.audio.audio_validator import AudioValidationError, validate_mp3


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
