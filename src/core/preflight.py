"""Verificación local previa a una ceremonia, sin iniciar reproducción ni captura."""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Callable

from src.speech.vosk_listener import AudioInputDevice, list_input_devices


class CheckStatus(str, Enum):
    OK = "OK"
    WARNING = "ADVERTENCIA"
    ERROR = "ERROR"


@dataclass(frozen=True)
class PreflightCheck:
    name: str
    status: CheckStatus
    detail: str


def run_preflight(
    root_dir: Path,
    dependency_exists: Callable[[str], bool] | None = None,
    devices_provider: Callable[[], list[AudioInputDevice]] = list_input_devices,
) -> list[PreflightCheck]:
    """Revisa dependencias, modelo y dispositivos sin alterar el estado de la app."""
    dependency_exists = dependency_exists or (lambda name: importlib.util.find_spec(name) is not None)
    checks: list[PreflightCheck] = []
    for module in ("customtkinter", "pygame", "vosk", "sounddevice"):
        installed = dependency_exists(module)
        checks.append(PreflightCheck(
            f"Dependencia {module}",
            CheckStatus.OK if installed else CheckStatus.ERROR,
            "Disponible" if installed else "Ejecute pip install -r requirements.txt",
        ))
    model_path = root_dir / "models" / "vosk-es"
    checks.append(PreflightCheck(
        "Modelo Vosk español",
        CheckStatus.OK if model_path.is_dir() else CheckStatus.ERROR,
        str(model_path) if model_path.is_dir() else "Falta models/vosk-es",
    ))
    try:
        devices = devices_provider()
    except Exception as exc:
        checks.append(PreflightCheck("Micrófonos", CheckStatus.ERROR, str(exc)))
        return checks
    checks.append(PreflightCheck(
        "Micrófonos de entrada",
        CheckStatus.OK if devices else CheckStatus.ERROR,
        ", ".join(device.label for device in devices) if devices else "No se detectaron dispositivos de entrada",
    ))
    jabra_present = any("jabra" in device.name.casefold() for device in devices)
    checks.append(PreflightCheck(
        "Jabra Speak 510",
        CheckStatus.OK if jabra_present else CheckStatus.WARNING,
        "Detectado" if jabra_present else "Conéctelo y pulse Recargar micrófonos si será usado",
    ))
    return checks


def format_report(checks: list[PreflightCheck]) -> str:
    return "\n".join(f"[{check.status.value}] {check.name}: {check.detail}" for check in checks)


def main() -> None:
    root_dir = Path(__file__).resolve().parents[2]
    print(format_report(run_preflight(root_dir)))


if __name__ == "__main__":
    main()
