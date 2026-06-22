"""Validación de existencia y legibilidad de MP3 locales."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


class AudioValidationError(ValueError):
    """Señala un archivo que no es reproducible por la aplicación."""


def validate_mp3(path: Path) -> Path:
    """Devuelve la ruta resuelta si apunta a un MP3 existente y legible."""
    resolved = path.expanduser().resolve()
    if not resolved.exists() or not resolved.is_file():
        raise AudioValidationError("El archivo seleccionado ya no existe.")
    if resolved.suffix.lower() != ".mp3":
        raise AudioValidationError("Seleccione un archivo con extensión .mp3.")
    return resolved


@dataclass(frozen=True)
class ValidatedAudio:
    path: Path
    duration_seconds: float


def read_mp3_duration(path: Path) -> float:
    """Carga el MP3 sin reproducirlo y obtiene su duración desde pygame."""
    try:
        import pygame

        if not pygame.mixer.get_init():
            pygame.mixer.init()
        sound = pygame.mixer.Sound(str(path))
        duration = float(sound.get_length())
        del sound
        return duration
    except Exception as exc:
        raise AudioValidationError(f"No se pudo leer el MP3 '{path.name}': {exc}") from exc


def validate_playable_mp3(
    path: Path,
    duration_reader: Callable[[Path], float] = read_mp3_duration,
) -> ValidatedAudio:
    """Comprueba que un MP3 existe, puede cargarse y tiene duración válida."""
    resolved = validate_mp3(path)
    duration = float(duration_reader(resolved))
    if duration <= 0:
        raise AudioValidationError(f"El MP3 '{resolved.name}' no tiene una duración válida.")
    return ValidatedAudio(path=resolved, duration_seconds=duration)
