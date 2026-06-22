"""Fila reutilizable para una canción del acto."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import customtkinter as ctk

from src.core.state_machine import SongState
from src.ui import theme


class SongRow(ctk.CTkFrame):
    def __init__(
        self,
        master: ctk.CTkBaseClass,
        number: int,
        on_choose: Callable[["SongRow"], None],
        on_play: Callable[["SongRow"], None],
        on_stop: Callable[["SongRow"], None],
    ) -> None:
        super().__init__(master, fg_color=theme.SURFACE, border_width=1, border_color=theme.BORDER, corner_radius=10)
        self.number = number
        self.path: Path | None = None
        self.valid_audio = False
        self.state = SongState.SIN_ARCHIVO
        self._on_choose = on_choose
        self._on_play = on_play
        self._on_stop = on_stop
        self._name_var = ctk.StringVar(value="Canción no seleccionada")
        self._state_var = ctk.StringVar(value=self.state.value)

        self.grid_columnconfigure(1, weight=1)
        self.number_label = ctk.CTkLabel(self, text=str(number), width=38, height=38, corner_radius=19,
                                         fg_color=theme.CELESTE_SOFT, text_color=theme.AZUL,
                                         font=(theme.FONT, 16, "bold"))
        self.number_label.grid(row=0, column=0, padx=(14, 10), pady=12)
        ctk.CTkLabel(self, textvariable=self._name_var, anchor="w", text_color=theme.TEXT,
                     font=(theme.FONT, 15, "bold")).grid(row=0, column=1, sticky="ew", padx=(0, 10), pady=12)
        ctk.CTkButton(self, text="Abrir MP3", width=94, fg_color=theme.CELESTE_SOFT, hover_color=theme.CELESTE,
                      text_color=theme.AZUL, command=lambda: self._on_choose(self)).grid(row=0, column=2, padx=5, pady=12)
        self.play_button = ctk.CTkButton(self, text="▶ Play", width=76, fg_color=theme.AZUL,
                                         hover_color=theme.AZUL_HOVER, command=lambda: self._on_play(self), state="disabled")
        self.play_button.grid(row=0, column=3, padx=5, pady=12)
        ctk.CTkButton(self, text="■ Stop", width=76, fg_color=theme.AMARILLO_SOFT, hover_color=theme.AMARILLO,
                      text_color=theme.AZUL, command=lambda: self._on_stop(self)).grid(row=0, column=4, padx=5, pady=12)
        self.status_label = ctk.CTkLabel(self, textvariable=self._state_var, width=118, height=30, corner_radius=15,
                                         fg_color=theme.AMARILLO_SOFT, text_color=theme.AZUL,
                                         font=(theme.FONT, 12, "bold"))
        self.status_label.grid(row=0, column=5, padx=(8, 14), pady=12)

    def choose_file(self, path: Path) -> None:
        self.path = path
        self.valid_audio = True
        self._name_var.set(path.name)
        self.set_state(SongState.PREPARADA)
        self.play_button.configure(state="normal")

    def restore_invalid_file(self, path: Path, display_name: str | None, reason: str) -> None:
        """Conserva la referencia para informar el problema al operador sin permitir Play."""
        self.path = path
        self.valid_audio = False
        self._name_var.set(display_name or path.name)
        self.set_state(SongState.ERROR, reason)
        self.play_button.configure(state="disabled")

    def set_state(self, state: SongState, detail: str | None = None) -> None:
        self.state = state
        self._state_var.set(detail or state.value)
        colors = {
            SongState.SIN_ARCHIVO: (theme.AMARILLO_SOFT, theme.AZUL, theme.SURFACE),
            SongState.PREPARADA: (theme.CELESTE_SOFT, theme.AZUL, theme.SURFACE),
            SongState.REPRODUCIENDO: (theme.VERDE_SOFT, theme.AZUL, theme.VERDE_SOFT),
            SongState.DETENIDA: (theme.VIOLETA_SOFT, theme.AZUL, theme.SURFACE),
            SongState.ERROR: (theme.ROJO_SOFT, theme.ROJO, theme.SURFACE),
        }
        badge_color, text_color, row_color = colors[state]
        self.status_label.configure(fg_color=badge_color, text_color=text_color)
        self.configure(fg_color=row_color, border_color=theme.VERDE if state is SongState.REPRODUCIENDO else theme.BORDER)

    def set_play_enabled(self, enabled: bool) -> None:
        self.play_button.configure(state="normal" if enabled and self.path and self.valid_audio else "disabled")
