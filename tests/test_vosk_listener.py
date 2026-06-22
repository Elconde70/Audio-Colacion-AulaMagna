from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.speech.vosk_listener import AudioInputDevice, VoskListener, list_input_devices


class FakeSoundDevice:
    @staticmethod
    def query_devices():
        return [
            {"name": "Salida", "max_input_channels": 0, "default_samplerate": 48000},
            {"name": "Jabra Speak 510", "max_input_channels": 1, "default_samplerate": 44100},
        ]


class VoskListenerTests(unittest.TestCase):
    def test_lists_only_input_devices_with_sample_rate(self) -> None:
        devices = list_input_devices(FakeSoundDevice())

        self.assertEqual([AudioInputDevice(1, "Jabra Speak 510", 44100)], devices)
        self.assertEqual("Jabra Speak 510 · 44100 Hz", devices[0].label)

    def test_requires_model_directory_before_starting_thread(self) -> None:
        with TemporaryDirectory() as directory:
            missing_model = Path(directory) / "missing"
            listener = VoskListener(missing_model, device_index=0)

            with self.assertRaises(FileNotFoundError):
                listener.start()

    def test_clears_pending_audio_buffer(self) -> None:
        with TemporaryDirectory() as directory:
            listener = VoskListener(Path(directory), device_index=0)
            listener._audio_blocks.put(b"stale")

            listener.clear_audio_buffer()
            self.assertTrue(listener._audio_blocks.empty())
