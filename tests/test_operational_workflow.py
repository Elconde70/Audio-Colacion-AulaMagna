from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.audio.player import AudioPlayer
from src.storage.config_repository import ConfigRepository


class FakeBackend:
    def __init__(self) -> None:
        self.loaded = ""
        self.playing = False
        self.stop_calls = 0

    def load(self, path: str) -> None:
        self.loaded = path

    def play(self) -> None:
        self.playing = True

    def stop(self) -> None:
        self.stop_calls += 1
        self.playing = False

    def set_volume(self, _volume: float) -> None:
        return

    def get_busy(self) -> bool:
        return self.playing


class OperationalWorkflowTests(unittest.TestCase):
    def test_play_stop_emergency_and_persistence_work_together(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "01.mp3"
            second = root / "02.mp3"
            first.touch()
            second.touch()
            backend = FakeBackend()
            player = AudioPlayer(backend)

            player.play(first)
            player.play(second)
            self.assertEqual(second.resolve(), player.current_path)
            player.emergency_stop()
            self.assertFalse(player.is_playing())
            with self.assertRaises(RuntimeError):
                player.play(first)
            player.reset_emergency()
            player.play(first)

            repository = ConfigRepository(root / "configuracion.json")
            repository.save_manual_setup(2, 80, [{"number": 1, "path": str(first)}])
            self.assertEqual(2, repository.load_manual_setup()["song_count"])
