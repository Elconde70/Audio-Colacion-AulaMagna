"""Fila reutilizable para una canción del acto."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import customtkinter as ctk

from src.core.ai_state import AIStatus, resolve_ai_status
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
        on_ai_change: Callable[["SongRow"], None],
        on_ai_rearm: Callable[["SongRow"], None],
    ) -> None:
        super().__init__(master, fg_color=theme.SURFACE, border_width=1, border_color=theme.BORDER, corner_radius=10)
        self.number = number
        self.path: Path | None = None
        self.valid_audio = False
        self.state = SongState.SIN_ARCHIVO
        self._on_choose = on_choose
        self._on_play = on_play
        self._on_stop = on_stop
        self._on_ai_change = on_ai_change
        self._on_ai_rearm = on_ai_rearm
        self._name_var = ctk.StringVar(value="Canción no seleccionada")
        self._state_var = ctk.StringVar(value=self.state.value)
        self._ai_enabled_var = ctk.BooleanVar(value=False)
        self._trigger_var = ctk.StringVar(value="")
        self._ai_status_var = ctk.StringVar(value=AIStatus.DESHABILITADA.value)
        self._sequential_state_var = ctk.StringVar(value="")
        self._suspend_ai_change = False
        self._blink_job: str | None = None
        self._blink_on = False
        self._play_flash_job: str | None = None
        self._play_flash_on = False
        self._auto_executed = False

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

        ai_frame = ctk.CTkFrame(self, fg_color=theme.SURFACE_SOFT, corner_radius=8)
        ai_frame.grid(row=1, column=1, columnspan=5, sticky="ew", padx=(0, 14), pady=(0, 10))
        ai_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkCheckBox(ai_frame, text="Activar por IA", variable=self._ai_enabled_var,
                        fg_color=theme.AZUL, hover_color=theme.AZUL_HOVER, text_color=theme.AZUL,
                        font=(theme.FONT, 12, "bold")).grid(row=0, column=0, padx=(12, 8), pady=6)
        ctk.CTkEntry(ai_frame, textvariable=self._trigger_var, placeholder_text="Frase trigger",
                     height=32, font=(theme.FONT, 12)).grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        self.ai_indicator = ctk.CTkLabel(ai_frame, text="●", width=22, text_color=theme.BORDER,
                                         font=(theme.FONT, 16, "bold"))
        self.ai_indicator.grid(row=0, column=2, padx=(8, 2), pady=6)
        ctk.CTkLabel(ai_frame, textvariable=self._ai_status_var, width=142, text_color=theme.MUTED,
                     font=(theme.FONT, 11, "bold")).grid(row=0, column=3, padx=(2, 10), pady=6)
        ctk.CTkButton(ai_frame, text="Rearmar", width=72, height=30, fg_color=theme.VIOLETA_SOFT,
                      hover_color=theme.VIOLETA, text_color=theme.AZUL,
                      command=lambda: self._on_ai_rearm(self)).grid(row=0, column=4, padx=(0, 10), pady=6)
        ctk.CTkLabel(ai_frame, textvariable=self._sequential_state_var, width=112, text_color=theme.VIOLETA,
                     font=(theme.FONT, 10, "bold")).grid(row=0, column=5, padx=(0, 10), pady=6)
        self._ai_enabled_var.trace_add("write", self._notify_ai_change)
        self._trigger_var.trace_add("write", self._notify_ai_change)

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

    @property
    def ai_enabled(self) -> bool:
        return bool(self._ai_enabled_var.get())

    @property
    def trigger(self) -> str:
        return self._trigger_var.get().strip()

    def set_ai_configuration(self, enabled: bool, trigger: str, executed: bool = False) -> None:
        self._suspend_ai_change = True
        self._ai_enabled_var.set(enabled)
        self._trigger_var.set(trigger)
        self._suspend_ai_change = False
        self._auto_executed = executed

    @property
    def auto_executed(self) -> bool:
        return self._auto_executed

    @property
    def can_auto_execute(self) -> bool:
        return self.ai_enabled and self.valid_audio and bool(self.trigger) and not self._auto_executed

    def mark_ai_executed(self) -> None:
        self._auto_executed = True
        self._stop_blink()
        self._stop_play_flash()
        self._ai_status_var.set(AIStatus.EJECUTADA.value)
        self.ai_indicator.configure(text_color=theme.VERDE)

    def rearm_ai(self) -> None:
        self._auto_executed = False
        self._stop_play_flash()

    def set_sequential_state(self, state: str | None) -> None:
        self._sequential_state_var.set(f"SECUENCIA: {state}" if state else "")

    def refresh_ai_status(self, system_enabled: bool, listening: bool) -> None:
        if self._auto_executed:
            self._stop_blink()
            self._ai_status_var.set(AIStatus.EJECUTADA.value)
            self.ai_indicator.configure(text_color=theme.VERDE)
            return
        status = resolve_ai_status(system_enabled, self.ai_enabled, self.valid_audio, self.trigger, listening)
        self._ai_status_var.set(status.value)
        if status is AIStatus.ESPERANDO_TRIGGER:
            self._start_blink()
        else:
            self._stop_blink()

    def mark_trigger_detected(self, request_confirmation: bool = False) -> None:
        """Fase 8: señal visual; la reproducción continúa siendo exclusivamente manual."""
        if not (self.can_auto_execute):
            return
        self._stop_blink()
        self._ai_status_var.set(AIStatus.TRIGGER_DETECTADO.value)
        self.ai_indicator.configure(text_color=theme.AMARILLO)
        if request_confirmation:
            self._start_play_flash()

    def clear_trigger_detection(self) -> None:
        self._stop_play_flash()

    def _start_play_flash(self) -> None:
        if self._play_flash_job is None:
            self._flash_play()

    def _flash_play(self) -> None:
        self._play_flash_on = not self._play_flash_on
        self.play_button.configure(
            fg_color=theme.AMARILLO if self._play_flash_on else theme.AZUL,
            text_color=theme.AZUL if self._play_flash_on else theme.SURFACE,
        )
        self._play_flash_job = self.after(450, self._flash_play)

    def _stop_play_flash(self) -> None:
        if self._play_flash_job is not None:
            self.after_cancel(self._play_flash_job)
            self._play_flash_job = None
        self._play_flash_on = False
        self.play_button.configure(fg_color=theme.AZUL, text_color=theme.SURFACE)

    def _notify_ai_change(self, *_arguments: object) -> None:
        if not self._suspend_ai_change:
            self._on_ai_change(self)

    def _start_blink(self) -> None:
        if self._blink_job is None:
            self._blink()

    def _blink(self) -> None:
        self._blink_on = not self._blink_on
        self.ai_indicator.configure(text_color=theme.VERDE if self._blink_on else theme.VERDE_SOFT)
        self._blink_job = self.after(500, self._blink)

    def _stop_blink(self) -> None:
        if self._blink_job is not None:
            self.after_cancel(self._blink_job)
            self._blink_job = None
        self._blink_on = False
        self.ai_indicator.configure(text_color=theme.BORDER)
