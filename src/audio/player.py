"""Un único servicio de audio: impide superposiciones entre canciones."""

from __future__ import annotations

from pathlib import Path
from threading import RLock
from typing import Protocol

from src.audio.audio_validator import validate_mp3


class AudioBackend(Protocol):
    def load(self, path: str) -> None: ...
    def play(self) -> None: ...
    def stop(self) -> None: ...
    def set_volume(self, volume: float) -> None: ...
    def get_busy(self) -> bool: ...


class PygameMusicBackend:
    """Adaptador pequeño para poder probar el controlador sin hardware de audio."""

    def __init__(self) -> None:
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._music = pygame.mixer.music
        except Exception as exc:  # pygame expone distintos errores según Windows/controlador
            raise RuntimeError(f"No se pudo inicializar la salida de audio: {exc}") from exc

    def load(self, path: str) -> None:
        self._music.load(path)

    def play(self) -> None:
        self._music.play()

    def stop(self) -> None:
        self._music.stop()

    def set_volume(self, volume: float) -> None:
        self._music.set_volume(volume)

    def get_busy(self) -> bool:
        return bool(self._music.get_busy())


class AudioPlayer:
    """Controlador central, sincronizado y de un único canal de reproducción."""

    def __init__(self, backend: AudioBackend | None = None, initial_volume: int = 80) -> None:
        self._backend = backend or PygameMusicBackend()
        self._lock = RLock()
        self._current_path: Path | None = None
        self._emergency_active = False
        self._volume = 80
        self.set_volume(initial_volume)

    @property
    def current_path(self) -> Path | None:
        with self._lock:
            return self._current_path

    @property
    def emergency_active(self) -> bool:
        with self._lock:
            return self._emergency_active

    @property
    def volume(self) -> int:
        with self._lock:
            return self._volume

    def set_volume(self, percentage: int | float) -> None:
        normalized = max(0, min(100, int(float(percentage))))
        with self._lock:
            self._backend.set_volume(normalized / 100)
            self._volume = normalized

    def play(self, path: Path) -> Path:
        """Detiene el canal anterior y reproduce ``path``. Nunca crea otro canal."""
        valid_path = validate_mp3(path)
        with self._lock:
            if self._emergency_active:
                raise RuntimeError("El sistema está en emergencia. Restablézcalo antes de reproducir.")
            self._backend.stop()
            self._current_path = None
            try:
                self._backend.load(str(valid_path))
                self._backend.play()
            except Exception as exc:
                raise RuntimeError(f"No se pudo reproducir '{valid_path.name}': {exc}") from exc
            self._current_path = valid_path
            return valid_path

    def stop(self) -> Path | None:
        with self._lock:
            previous_path = self._current_path
            self._backend.stop()
            self._current_path = None
            return previous_path

    def emergency_stop(self) -> Path | None:
        with self._lock:
            previous_path = self.stop()
            self._emergency_active = True
            return previous_path

    def reset_emergency(self) -> None:
        with self._lock:
            self._backend.stop()
            self._current_path = None
            self._emergency_active = False

    def is_playing(self) -> bool:
        with self._lock:
            return self._current_path is not None and self._backend.get_busy()
