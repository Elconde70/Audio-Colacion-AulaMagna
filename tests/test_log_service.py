from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.storage.log_service import LogService


class LogServiceTests(unittest.TestCase):
    def test_records_action_and_sanitizes_newlines(self) -> None:
        with TemporaryDirectory() as directory:
            log_path = Path(directory) / "logs" / "actividad.log"
            service = LogService(log_path)
            service.record("PLAY", "Canción 1\nHimno.mp3")

            entry = log_path.read_text(encoding="utf-8")
            self.assertIn("| PLAY | Canción 1 Himno.mp3", entry)
            self.assertEqual(1, len(entry.splitlines()))
