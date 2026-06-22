from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.core.preflight import CheckStatus, format_report, run_preflight
from src.speech.vosk_listener import AudioInputDevice


class PreflightTests(unittest.TestCase):
    def test_reports_ready_dependencies_model_and_microphone(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "models" / "vosk-es").mkdir(parents=True)
            checks = run_preflight(
                root,
                dependency_exists=lambda _module: True,
                devices_provider=lambda: [AudioInputDevice(0, "Jabra Speak 510", 44100)],
            )

            self.assertTrue(all(check.status is CheckStatus.OK for check in checks))
            self.assertIn("[OK] Modelo Vosk español", format_report(checks))

    def test_reports_missing_model_as_error(self) -> None:
        with TemporaryDirectory() as directory:
            checks = run_preflight(
                Path(directory),
                dependency_exists=lambda _module: True,
                devices_provider=lambda: [],
            )

            self.assertIn(CheckStatus.ERROR, [check.status for check in checks])
