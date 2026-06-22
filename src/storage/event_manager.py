"""Creación de eventos portables y copia segura de sus canciones."""

from __future__ import annotations

import filecmp
import re
import shutil
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class EventFolder:
    root: Path
    songs: Path
    logs: Path
    config_path: Path


class EventManager:
    def __init__(self, events_root: Path, today_provider: Callable[[], date] = date.today) -> None:
        self._events_root = events_root
        self._today_provider = today_provider

    @staticmethod
    def sanitize_name(value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value)
        without_accents = "".join(character for character in normalized if not unicodedata.combining(character))
        safe = re.sub(r"[^A-Za-z0-9]+", "_", without_accents).strip("_")
        return safe or "Colacion"

    def ensure_event(self, event_name: str) -> EventFolder:
        folder_name = f"{self.sanitize_name(event_name)}_{self._today_provider().isoformat()}"
        root = self._events_root / folder_name
        songs = root / "canciones"
        logs = root / "logs"
        songs.mkdir(parents=True, exist_ok=True)
        logs.mkdir(parents=True, exist_ok=True)
        return EventFolder(root=root, songs=songs, logs=logs, config_path=root / "configuracion.json")

    def copy_song(self, event: EventFolder, source: Path, song_number: int) -> Path:
        """Copia sin mover, mantiene numeración y evita duplicar el mismo contenido."""
        sanitized_stem = self.sanitize_name(source.stem)
        base_name = f"{song_number:02d}_{sanitized_stem}"
        destination = event.songs / f"{base_name}{source.suffix.lower()}"
        suffix = 2
        while destination.exists():
            if filecmp.cmp(source, destination, shallow=False):
                return destination
            destination = event.songs / f"{base_name}_{suffix}{source.suffix.lower()}"
            suffix += 1
        shutil.copy2(source, destination)
        return destination

    @staticmethod
    def resolve_song_path(event_root: Path, stored_path: str) -> Path:
        candidate = Path(stored_path)
        return candidate if candidate.is_absolute() else event_root / candidate
