from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.audio.player import AudioPlayer


class FakeBackend:
    def __init__(self) -> None:
        self.loaded: str | None = None
        self.playing = False
        self.stop_calls = 0
        self.volume = 0.0

    def load(self, path: str) -> None:
        self.loaded = path

    def play(self) -> None:
        self.playing = True

    def stop(self) -> None:
        self.stop_calls += 1
        self.playing = False

    def set_volume(self, volume: float) -> None:
        self.volume = volume

    def get_busy(self) -> bool:
        return self.playing


class AudioPlayerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = TemporaryDirectory()
        self.first = Path(self.tmp.name) / "primera.mp3"
        self.second = Path(self.tmp.name) / "segunda.mp3"
        self.first.touch()
        self.second.touch()
        self.backend = FakeBackend()
        self.player = AudioPlayer(self.backend)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_playing_a_new_song_stops_the_previous_one(self) -> None:
        self.player.play(self.first)
        self.player.play(self.second)

        self.assertEqual(self.second.resolve(), self.player.current_path)
        self.assertTrue(self.player.is_playing())
        self.assertGreaterEqual(self.backend.stop_calls, 2)

    def test_emergency_blocks_play_until_reset(self) -> None:
        self.player.play(self.first)
        self.player.emergency_stop()

        with self.assertRaisesRegex(RuntimeError, "emergencia"):
            self.player.play(self.second)

        self.player.reset_emergency()
        self.player.play(self.second)
        self.assertEqual(self.second.resolve(), self.player.current_path)

    def test_volume_is_limited_to_safe_range(self) -> None:
        self.player.set_volume(125)
        self.assertEqual(100, self.player.volume)
        self.assertEqual(1.0, self.backend.volume)
