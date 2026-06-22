"""Ventana principal del reproductor manual, sin IA ni automatizaciones."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from src.audio.audio_validator import AudioValidationError, validate_mp3
from src.audio.player import AudioPlayer
from src.core.state_machine import SongState, SystemState
from src.storage.config_repository import ConfigRepository
from src.ui import theme
from src.ui.song_row import SongRow


class AudioColacionApp(ctk.CTk):
    MIN_SONGS = 1
    MAX_SONGS = 30

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title("Audio Colación · Aula Magna UTN Haedo")
        self.geometry("1250x780")
        self.minsize(980, 620)
        self.configure(fg_color=theme.BACKGROUND)
        self.player: AudioPlayer | None = None
        self.config_repository = ConfigRepository(theme.ROOT_DIR / "config" / "app_config.json")
        self.rows: list[SongRow] = []
        self.active_row: SongRow | None = None
        self._volume_var = ctk.IntVar(value=80)
        self._count_var = ctk.StringVar(value="8")
        self._system_status_var = ctk.StringVar(value="LISTO PARA OPERAR")
        self._logo_image: ctk.CTkImage | None = None
        self._build_layout()
        self._initialize_player()
        self.generate_rows()
        self.after(450, self._monitor_playback)

    def _build_layout(self) -> None:
        header = ctk.CTkFrame(self, fg_color=theme.AZUL, corner_radius=0, height=104)
        header.pack(fill="x")
        header.pack_propagate(False)
        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.pack(side="left", padx=28, pady=17)
        self._load_logo(brand)
        ctk.CTkLabel(brand, text="Audio Colación · Aula Magna", text_color=theme.SURFACE,
                     font=(theme.FONT, 23, "bold")).pack(anchor="w")
        ctk.CTkLabel(brand, text="Universidad Tecnológica Nacional · Facultad Regional Haedo",
                     text_color=theme.CELESTE, font=(theme.FONT, 13, "bold")).pack(anchor="w", pady=(3, 0))
        self.system_badge = ctk.CTkLabel(header, textvariable=self._system_status_var, corner_radius=16,
                                         fg_color=theme.CELESTE_SOFT, text_color=theme.AZUL,
                                         font=(theme.FONT, 13, "bold"), padx=16, pady=8)
        self.system_badge.pack(side="right", padx=28)

        controls = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=12, border_width=1, border_color=theme.BORDER)
        controls.pack(fill="x", padx=24, pady=(20, 12))
        ctk.CTkLabel(controls, text="Cantidad de canciones", text_color=theme.AZUL,
                     font=(theme.FONT, 15, "bold")).pack(side="left", padx=(18, 8), pady=16)
        ctk.CTkEntry(controls, textvariable=self._count_var, width=66, justify="center", font=(theme.FONT, 15)).pack(side="left")
        ctk.CTkButton(controls, text="Generar filas", fg_color=theme.CELESTE_SOFT, hover_color=theme.CELESTE,
                      text_color=theme.AZUL, command=self.generate_rows).pack(side="left", padx=10)
        ctk.CTkLabel(controls, text="Volumen general", text_color=theme.AZUL,
                     font=(theme.FONT, 15, "bold")).pack(side="left", padx=(30, 8))
        self.volume_slider = ctk.CTkSlider(controls, from_=0, to=100, number_of_steps=100,
                                           variable=self._volume_var, width=180, command=self._on_volume_change,
                                           progress_color=theme.CELESTE, button_color=theme.AZUL, button_hover_color=theme.AZUL_HOVER)
        self.volume_slider.pack(side="left")
        self.volume_label = ctk.CTkLabel(controls, text="80%", width=45, text_color=theme.AZUL,
                                         font=(theme.FONT, 15, "bold"))
        self.volume_label.pack(side="left", padx=(8, 18))
        ctk.CTkButton(controls, text="DETENER TODO", fg_color=theme.AMARILLO_SOFT, hover_color=theme.AMARILLO,
                      text_color=theme.AZUL, command=self.stop_all).pack(side="right", padx=(8, 18))
        ctk.CTkButton(controls, text="EMERGENCIA", fg_color=theme.ROJO, hover_color=theme.ROJO_HOVER, text_color=theme.SURFACE,
                      font=(theme.FONT, 15, "bold"), command=self.emergency).pack(side="right", padx=8)
        self.reset_button = ctk.CTkButton(controls, text="Restablecer sistema", fg_color=theme.VIOLETA_SOFT,
                                          hover_color=theme.VIOLETA, text_color=theme.AZUL, command=self.reset_emergency,
                                          state="disabled")
        self.reset_button.pack(side="right", padx=8)

        self.rows_container = ctk.CTkScrollableFrame(self, fg_color=theme.SURFACE_SOFT, corner_radius=12,
                                                      border_width=1, border_color=theme.BORDER)
        self.rows_container.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    def _load_logo(self, parent: ctk.CTkBaseClass) -> None:
        try:
            from PIL import Image

            image = Image.open(theme.LOGO_PATH)
            self._logo_image = ctk.CTkImage(light_image=image, dark_image=image, size=(136, 48))
            ctk.CTkLabel(parent, text="", image=self._logo_image).pack(side="left", padx=(0, 16))
        except Exception:
            ctk.CTkLabel(parent, text="UTN\nHAEDO", text_color=theme.SURFACE,
                         font=(theme.FONT, 16, "bold"), justify="left").pack(side="left", padx=(0, 16))

    def _initialize_player(self) -> None:
        try:
            self.player = AudioPlayer(initial_volume=self._volume_var.get())
        except RuntimeError as exc:
            self.player = None
            self._set_system_state(SystemState.LISTO, "AUDIO NO DISPONIBLE")
            messagebox.showwarning("Salida de audio", str(exc))

    def generate_rows(self) -> None:
        try:
            count = int(self._count_var.get())
            if not self.MIN_SONGS <= count <= self.MAX_SONGS:
                raise ValueError
        except ValueError:
            messagebox.showerror("Cantidad inválida", f"Indique un número entre {self.MIN_SONGS} y {self.MAX_SONGS}.")
            return
        if self.active_row is not None:
            self.stop_all()
        for row in self.rows:
            row.destroy()
        self.rows.clear()
        self.active_row = None
        for number in range(1, count + 1):
            row = SongRow(self.rows_container, number, self.choose_file, self.play_row, self.stop_row)
            row.pack(fill="x", padx=12, pady=6)
            self.rows.append(row)
        self._save_basic_configuration()
        self._set_system_state(SystemState.LISTO, "LISTO PARA OPERAR")

    def choose_file(self, row: SongRow) -> None:
        selected = filedialog.askopenfilename(title=f"Seleccionar MP3 para canción {row.number}",
                                              filetypes=[("Archivos MP3", "*.mp3"), ("Todos los archivos", "*.*")])
        if not selected:
            return
        try:
            row.choose_file(validate_mp3(Path(selected)))
            self._save_basic_configuration()
        except AudioValidationError as exc:
            row.set_state(SongState.ERROR)
            messagebox.showerror("Archivo inválido", str(exc))

    def play_row(self, row: SongRow) -> None:
        if not row.path:
            return
        if not self.player:
            messagebox.showerror("Audio no disponible", "No se pudo inicializar la salida de audio de Windows.")
            return
        row.set_play_enabled(False)
        self.after(600, lambda: row.set_play_enabled(not self.player.emergency_active))
        try:
            if self.active_row and self.active_row is not row:
                self.active_row.set_state(SongState.DETENIDA)
            self.player.play(row.path)
            self.active_row = row
            row.set_state(SongState.REPRODUCIENDO)
            self._set_system_state(SystemState.REPRODUCIENDO, f"REPRODUCIENDO · CANCIÓN {row.number}")
        except (RuntimeError, AudioValidationError) as exc:
            row.set_state(SongState.ERROR)
            messagebox.showerror("No se pudo reproducir", str(exc))

    def stop_row(self, row: SongRow) -> None:
        if self.active_row is row:
            self.stop_all()
        elif row.path:
            row.set_state(SongState.DETENIDA)

    def stop_all(self) -> None:
        if self.player:
            self.player.stop()
        if self.active_row:
            self.active_row.set_state(SongState.DETENIDA)
            self.active_row = None
        if not self.player or not self.player.emergency_active:
            self._set_system_state(SystemState.LISTO, "DETENIDO · LISTO PARA OPERAR")

    def emergency(self) -> None:
        if self.player:
            self.player.emergency_stop()
        if self.active_row:
            self.active_row.set_state(SongState.DETENIDA)
            self.active_row = None
        for row in self.rows:
            row.set_play_enabled(False)
        self.reset_button.configure(state="normal")
        self._set_system_state(SystemState.EMERGENCIA, "EMERGENCIA · REPRODUCCIÓN BLOQUEADA")

    def reset_emergency(self) -> None:
        if self.player:
            self.player.reset_emergency()
        for row in self.rows:
            row.set_play_enabled(True)
        self.reset_button.configure(state="disabled")
        self._set_system_state(SystemState.LISTO, "SISTEMA RESTABLECIDO · LISTO")

    def _on_volume_change(self, value: float) -> None:
        percentage = int(round(value))
        self._volume_var.set(percentage)
        self.volume_label.configure(text=f"{percentage}%")
        if self.player:
            self.player.set_volume(percentage)
        self._save_basic_configuration()

    def _save_basic_configuration(self) -> None:
        """Fase 1: conserva la preparación sin recuperar aún al iniciar."""
        songs = [
            {
                "number": row.number,
                "path": str(row.path) if row.path else None,
                "display_name": row.path.name if row.path else None,
            }
            for row in self.rows
        ]
        try:
            self.config_repository.save_manual_setup(len(self.rows), self._volume_var.get(), songs)
        except OSError:
            # El operador puede seguir trabajando aun si un medio externo se desconecta.
            pass

    def _set_system_state(self, state: SystemState, text: str) -> None:
        colors = {
            SystemState.LISTO: (theme.CELESTE_SOFT, theme.AZUL),
            SystemState.REPRODUCIENDO: (theme.VERDE_SOFT, theme.AZUL),
            SystemState.EMERGENCIA: (theme.ROJO, theme.SURFACE),
        }
        background, foreground = colors[state]
        self._system_status_var.set(text)
        self.system_badge.configure(fg_color=background, text_color=foreground)

    def _monitor_playback(self) -> None:
        if self.player and self.active_row and not self.player.is_playing():
            self.active_row.set_state(SongState.DETENIDA)
            self.active_row = None
            if not self.player.emergency_active:
                self._set_system_state(SystemState.LISTO, "FINALIZÓ LA REPRODUCCIÓN · LISTO")
        self.after(450, self._monitor_playback)
