"""Validación acotada de archivos para el reproductor manual."""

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
