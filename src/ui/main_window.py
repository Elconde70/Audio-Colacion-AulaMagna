"""Ventana principal del reproductor manual, sin IA ni automatizaciones."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from src.audio.audio_validator import AudioValidationError, validate_playable_mp3
from src.audio.player import AudioPlayer
from src.core.play_command_guard import PlayCommandGuard
from src.core.state_machine import SongState, SystemState
from src.storage.config_repository import ConfigRepository
from src.storage.log_service import LogService
from src.ui import theme
from src.ui.song_row import SongRow


class AudioColacionApp(ctk.CTk):
    MIN_SONGS = 1
    MAX_SONGS = 30
    PLAY_LOCK_MS = 1000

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
        self.log_service = LogService(theme.ROOT_DIR / "logs" / "actividad.log")
        self.play_command_guard = PlayCommandGuard()
        self.rows: list[SongRow] = []
        self.active_row: SongRow | None = None
        self._volume_var = ctk.IntVar(value=80)
        self._count_var = ctk.StringVar(value="8")
        self._event_name = "Colación Aula Magna"
        self._system_status_var = ctk.StringVar(value="LISTO PARA OPERAR")
        self._validation_summary_var = ctk.StringVar(value="Sin configuración cargada")
        self._always_visible_var = ctk.BooleanVar(value=False)
        self._is_fullscreen = False
        self._logo_image: ctk.CTkImage | None = None
        self._build_layout()
        self._initialize_player()
        self._restore_saved_configuration()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.bind("<Escape>", self._exit_fullscreen)
        self.bind("<F11>", lambda _event: self._toggle_fullscreen())
        self._log("INICIO_APLICACION", "Sistema preparado para operación manual")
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

        validation_bar = ctk.CTkFrame(self, fg_color=theme.CELESTE_SOFT, corner_radius=10)
        validation_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(validation_bar, textvariable=self._validation_summary_var, text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)
        ctk.CTkButton(validation_bar, text="Verificar audios", width=135, fg_color=theme.SURFACE,
                      hover_color=theme.CELESTE, text_color=theme.AZUL,
                      command=lambda: self._validate_configuration(show_message=True)).pack(side="right", padx=8, pady=6)

        view_bar = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=10, border_width=1, border_color=theme.BORDER)
        view_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(view_bar, text="Modo operativo", text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=7)
        ctk.CTkButton(view_bar, text="Maximizar", width=100, fg_color=theme.CELESTE_SOFT, hover_color=theme.CELESTE,
                      text_color=theme.AZUL, command=self._maximize_window).pack(side="right", padx=(4, 10), pady=6)
        self.fullscreen_button = ctk.CTkButton(view_bar, text="Pantalla completa", width=154,
                                               fg_color=theme.CELESTE_SOFT, hover_color=theme.CELESTE,
                                               text_color=theme.AZUL, command=self._toggle_fullscreen)
        self.fullscreen_button.pack(side="right", padx=4, pady=6)
        ctk.CTkCheckBox(view_bar, text="Siempre visible", variable=self._always_visible_var,
                        command=self._toggle_always_visible, fg_color=theme.AZUL, hover_color=theme.AZUL_HOVER,
                        text_color=theme.AZUL).pack(side="right", padx=12, pady=6)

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
            self._log("ERROR_AUDIO", str(exc))
            messagebox.showwarning("Salida de audio", str(exc))

    def generate_rows(self, persist: bool = True) -> None:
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
        if persist:
            self._save_basic_configuration()
        self._set_system_state(SystemState.LISTO, "LISTO PARA OPERAR")

    def choose_file(self, row: SongRow) -> None:
        selected = filedialog.askopenfilename(title=f"Seleccionar MP3 para canción {row.number}",
                                              filetypes=[("Archivos MP3", "*.mp3"), ("Todos los archivos", "*.*")])
        if not selected:
            return
        try:
            row.choose_file(validate_playable_mp3(Path(selected)).path)
            self._save_basic_configuration()
            self._validate_configuration()
            self._log("ARCHIVO_SELECCIONADO", f"Canción {row.number}: {row.path}")
        except AudioValidationError as exc:
            row.set_state(SongState.ERROR)
            self._log("ERROR_ARCHIVO", f"Canción {row.number}: {exc}")
            messagebox.showerror("Archivo inválido", str(exc))

    def play_row(self, row: SongRow) -> None:
        if not row.path:
            return
        if not self.player:
            messagebox.showerror("Audio no disponible", "No se pudo inicializar la salida de audio de Windows.")
            return
        if not self.play_command_guard.try_accept():
            self._log("PLAY_BLOQUEADO", f"Canción {row.number}: intervalo de seguridad activo")
            return
        self._set_play_controls_enabled(False)
        self.after(self.PLAY_LOCK_MS, self._release_play_controls)
        try:
            if self.active_row and self.active_row is not row:
                self.active_row.set_state(SongState.DETENIDA)
            self.player.play(row.path)
            self.active_row = row
            row.set_state(SongState.REPRODUCIENDO)
            self._set_system_state(SystemState.REPRODUCIENDO, f"REPRODUCIENDO · CANCIÓN {row.number}")
            self._log("PLAY", f"Canción {row.number}: {row.path}")
        except (RuntimeError, AudioValidationError) as exc:
            row.set_state(SongState.ERROR)
            self._log("ERROR_PLAY", f"Canción {row.number}: {exc}")
            messagebox.showerror("No se pudo reproducir", str(exc))

    def stop_row(self, row: SongRow) -> None:
        if self.active_row is row:
            self.stop_all(action="STOP_CANCION", detail=f"Canción {row.number}: {row.path}")
        elif row.path:
            row.set_state(SongState.DETENIDA)
            self._log("STOP_CANCION", f"Canción {row.number}: no estaba en reproducción")

    def stop_all(self, action: str = "STOP_GENERAL", detail: str = "Detención solicitada por el operador") -> None:
        if self.player:
            self.player.stop()
        if self.active_row:
            self.active_row.set_state(SongState.DETENIDA)
            self.active_row = None
        if not self.player or not self.player.emergency_active:
            self._set_system_state(SystemState.LISTO, "DETENIDO · LISTO PARA OPERAR")
        self._log(action, detail)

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
        self._log("EMERGENCIA", "Audio detenido y nuevas reproducciones bloqueadas")

    def reset_emergency(self) -> None:
        if self.player:
            self.player.reset_emergency()
            if self.player.is_playing():
                self._set_system_state(SystemState.EMERGENCIA, "EMERGENCIA · AUDIO AÚN ACTIVO")
                self._log("ERROR_RESTABLECIMIENTO", "El audio continuó activo después del restablecimiento")
                return
        for row in self.rows:
            row.set_play_enabled(True)
        self.reset_button.configure(state="disabled")
        self._set_system_state(SystemState.LISTO, "SISTEMA RESTABLECIDO · LISTO")
        self._log("RESTABLECER_SISTEMA", "Estado de emergencia limpiado")

    def _on_volume_change(self, value: float) -> None:
        percentage = int(round(value))
        self._volume_var.set(percentage)
        self.volume_label.configure(text=f"{percentage}%")
        if self.player:
            self.player.set_volume(percentage)
        self._save_basic_configuration()

    def _save_basic_configuration(self) -> None:
        """Persiste el estado local de la preparación sin depender de la UI."""
        songs = [
            {
                "number": row.number,
                "path": str(row.path) if row.path else None,
                "display_name": row.path.name if row.path else None,
                "ai_enabled": False,
                "trigger": "",
            }
            for row in self.rows
        ]
        try:
            self.config_repository.save_manual_setup(len(self.rows), self._volume_var.get(), songs, self._event_name)
        except OSError:
            # El operador puede seguir trabajando aun si un medio externo se desconecta.
            self._log("ERROR_GUARDADO", "No se pudo guardar la configuración")

    def _restore_saved_configuration(self) -> None:
        """Reconstruye la preparación guardada y marca cada archivo que haya fallado."""
        try:
            saved = self.config_repository.load_manual_setup()
        except ValueError as exc:
            messagebox.showwarning("Configuración", str(exc))
            self.generate_rows()
            return
        if not saved:
            self.generate_rows()
            return
        try:
            count = int(saved.get("song_count", 8))
            if not self.MIN_SONGS <= count <= self.MAX_SONGS:
                raise ValueError
        except (TypeError, ValueError):
            count = 8
        self._event_name = str(saved.get("event_name") or "Colación Aula Magna")
        try:
            volume = max(0, min(100, int(saved.get("general_volume", 80))))
        except (TypeError, ValueError):
            volume = 80
        self._count_var.set(str(count))
        self._volume_var.set(volume)
        self.volume_label.configure(text=f"{volume}%")
        if self.player:
            self.player.set_volume(volume)
        self.generate_rows(persist=False)
        songs_by_number = {
            item.get("number"): item
            for item in saved.get("songs", [])
            if isinstance(item, dict) and isinstance(item.get("number"), int)
        }
        for row in self.rows:
            saved_song = songs_by_number.get(row.number)
            if not saved_song or not saved_song.get("path"):
                continue
            path = Path(str(saved_song["path"]))
            display_name = str(saved_song.get("display_name") or path.name)
            try:
                row.choose_file(validate_playable_mp3(path).path)
            except AudioValidationError as exc:
                row.restore_invalid_file(path, display_name, "ERROR")
        self._validate_configuration()
        self._set_system_state(SystemState.LISTO, "CONFIGURACIÓN RECUPERADA · LISTO")

    def _validate_configuration(self, show_message: bool = False) -> None:
        """Verifica archivos disponibles y muestra una síntesis clara para el operador."""
        verified = 0
        errors = 0
        for row in self.rows:
            if not row.path:
                continue
            try:
                valid_path = validate_playable_mp3(row.path).path
                if row is not self.active_row:
                    row.choose_file(valid_path)
                verified += 1
            except AudioValidationError:
                errors += 1
                row.restore_invalid_file(row.path, row.path.name, "ERROR")
                self._log("ERROR_VALIDACION", f"Canción {row.number}: {row.path}")
        summary = f"{verified} canciones verificadas · {verified} archivos disponibles · {errors} errores"
        self._validation_summary_var.set(summary)
        if show_message:
            title = "Validación completada" if errors == 0 else "Validación con errores"
            notifier = messagebox.showinfo if errors == 0 else messagebox.showwarning
            notifier(title, summary)

    def _set_play_controls_enabled(self, enabled: bool) -> None:
        for row in self.rows:
            row.set_play_enabled(enabled)

    def _release_play_controls(self) -> None:
        emergency_active = self.player is not None and self.player.emergency_active
        self._set_play_controls_enabled(not emergency_active)

    def _maximize_window(self) -> None:
        try:
            self.state("zoomed")
            self._log("MAXIMIZAR_VENTANA", "Ventana maximizada")
        except Exception as exc:
            self._log("ERROR_MAXIMIZAR", str(exc))

    def _toggle_fullscreen(self) -> None:
        self._is_fullscreen = not self._is_fullscreen
        self.attributes("-fullscreen", self._is_fullscreen)
        self.fullscreen_button.configure(text="Salir pantalla completa" if self._is_fullscreen else "Pantalla completa")
        self._log("PANTALLA_COMPLETA", "Activada" if self._is_fullscreen else "Desactivada")

    def _exit_fullscreen(self, _event: object | None = None) -> None:
        if not self._is_fullscreen:
            return
        self._is_fullscreen = False
        self.attributes("-fullscreen", False)
        self.fullscreen_button.configure(text="Pantalla completa")
        self._log("PANTALLA_COMPLETA", "Desactivada con Escape")

    def _toggle_always_visible(self) -> None:
        enabled = bool(self._always_visible_var.get())
        self.attributes("-topmost", enabled)
        self._log("SIEMPRE_VISIBLE", "Activado" if enabled else "Desactivado")

    def _on_close(self) -> None:
        active_event = self.active_row is not None or any(row.path for row in self.rows)
        if active_event and not messagebox.askyesno(
            "Cerrar aplicación", "Hay un evento activo.\n¿Desea cerrar la aplicación?"
        ):
            return
        if self.player:
            self.player.stop()
        self._log("CIERRE_APLICACION", "Cierre confirmado por el operador")
        self.destroy()

    def _log(self, action: str, detail: str = "") -> None:
        try:
            self.log_service.record(action, detail)
        except OSError:
            # El log no puede bloquear los controles operativos en una ceremonia.
            return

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
