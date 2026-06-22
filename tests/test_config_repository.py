import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.storage.config_repository import ConfigRepository


class ConfigRepositoryTests(unittest.TestCase):
    def test_saves_manual_setup_atomically_as_json(self) -> None:
        with TemporaryDirectory() as directory:
            config_path = Path(directory) / "config" / "app_config.json"
            repository = ConfigRepository(config_path)
            repository.save_manual_setup(1, 80, [{"number": 1, "path": "C:/audio/himno.mp3"}])

            saved = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(1, saved["song_count"])
            self.assertEqual(80, saved["general_volume"])
            self.assertEqual("C:/audio/himno.mp3", saved["songs"][0]["path"])
            self.assertFalse(config_path.with_suffix(".tmp").exists())

    def test_loads_previously_saved_setup(self) -> None:
        with TemporaryDirectory() as directory:
            config_path = Path(directory) / "app_config.json"
            repository = ConfigRepository(config_path)
            repository.save_manual_setup(2, 65, [], event_name="Colación 2026")

            loaded = repository.load_manual_setup()
            self.assertIsNotNone(loaded)
            self.assertEqual("Colación 2026", loaded["event_name"])
            self.assertEqual(2, loaded["song_count"])

    def test_saves_optional_event_directory(self) -> None:
        with TemporaryDirectory() as directory:
            config_path = Path(directory) / "app_config.json"
            repository = ConfigRepository(config_path)
            repository.save_manual_setup(1, 80, [], event_directory="D:/evento")

            self.assertEqual("D:/evento", repository.load_manual_setup()["event_directory"])

    def test_saves_ai_configuration(self) -> None:
        with TemporaryDirectory() as directory:
            config_path = Path(directory) / "app_config.json"
            repository = ConfigRepository(config_path)
            repository.save_manual_setup(1, 80, [], ai_enabled=True, ai_mode="supervisado")

            saved = repository.load_manual_setup()
            self.assertTrue(saved["ai_enabled"])
            self.assertEqual("supervisado", saved["ai_mode"])

    def test_saves_selected_microphone(self) -> None:
        with TemporaryDirectory() as directory:
            config_path = Path(directory) / "app_config.json"
            repository = ConfigRepository(config_path)
            repository.save_manual_setup(1, 80, [], selected_microphone="Jabra Speak 510 · 44100 Hz")

            self.assertEqual("Jabra Speak 510 · 44100 Hz", repository.load_manual_setup()["selected_microphone"])
