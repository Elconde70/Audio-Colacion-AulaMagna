"""Guardado básico y atómico de la configuración manual actual."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class ConfigRepository:
    """Escribe el estado de preparación sin acoplarlo a la interfaz."""

    def __init__(self, config_path: Path) -> None:
        self._config_path = config_path

    def save_manual_setup(
        self,
        song_count: int,
        volume: int,
        songs: list[dict[str, Any]],
        event_name: str = "Colación Aula Magna",
        event_directory: str | None = None,
        ai_enabled: bool = False,
        ai_mode: str = "manual",
        sequential_enabled: bool = False,
        sequential_states: dict[str, str] | None = None,
        selected_microphone: str | None = None,
    ) -> None:
        payload = {
            "version": 3,
            "event_name": event_name.strip() or "Colación Aula Magna",
            "song_count": song_count,
            "general_volume": volume,
            "ai_enabled": ai_enabled,
            "ai_mode": ai_mode,
            "sequential_enabled": sequential_enabled,
            "sequential_states": sequential_states or {},
            "selected_microphone": selected_microphone or "",
            "songs": songs,
        }
        if event_directory:
            payload["event_directory"] = event_directory
        self._config_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self._config_path.with_suffix(".tmp")
        temporary_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary_path.replace(self._config_path)

    def load_manual_setup(self) -> dict[str, Any] | None:
        """Obtiene la última preparación o ``None`` si todavía no existe."""
        if not self._config_path.exists():
            return None
        try:
            payload = json.loads(self._config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("La configuración guardada no se puede leer.") from exc
        if not isinstance(payload, dict) or not isinstance(payload.get("songs", []), list):
            raise ValueError("La configuración guardada tiene un formato inválido.")
        return payload
