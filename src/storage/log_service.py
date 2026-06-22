"""Registro local, simple y resiliente de acciones operativas."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


class LogService:
    def __init__(self, log_path: Path) -> None:
        self._log_path = log_path

    def record(self, action: str, detail: str = "") -> None:
        """Agrega una línea con fecha; el llamador decide cómo tratar errores de disco."""
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
        sanitized_detail = " ".join(detail.splitlines())
        with self._log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(f"{timestamp} | {action} | {sanitized_detail}\n")
