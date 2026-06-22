from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.storage.event_manager import EventManager


class EventManagerTests(unittest.TestCase):
    def test_creates_sanitized_portable_structure_and_copies_song(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "Himno Nacional Árgentino!.MP3"
            source.write_bytes(b"audio-de-prueba")
            manager = EventManager(root / "eventos", today_provider=lambda: date(2026, 6, 26))

            event = manager.ensure_event("Colación de Grado")
            copied = manager.copy_song(event, source, 1)

            self.assertEqual("Colacion_de_Grado_2026-06-26", event.root.name)
            self.assertTrue(event.logs.is_dir())
            self.assertEqual("01_Himno_Nacional_Argentino.mp3", copied.name)
            self.assertEqual(b"audio-de-prueba", copied.read_bytes())

    def test_does_not_duplicate_same_file_and_resolves_relative_path(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "marcha.mp3"
            source.write_bytes(b"same-audio")
            manager = EventManager(root / "eventos", today_provider=lambda: date(2026, 1, 1))
            event = manager.ensure_event("Colación")

            first = manager.copy_song(event, source, 2)
            second = manager.copy_song(event, source, 2)

            self.assertEqual(first, second)
            self.assertEqual(event.songs / "02_marcha.mp3", manager.resolve_song_path(event.root, "canciones/02_marcha.mp3"))
