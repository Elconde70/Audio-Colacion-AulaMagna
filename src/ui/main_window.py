"""Ventana principal del reproductor manual, sin IA ni automatizaciones."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from src.audio.audio_validator import AudioValidationError, validate_playable_mp3
from src.audio.player import AudioPlayer
from src.core.play_command_guard import PlayCommandGuard
from src.core.automatic_trigger import AutomaticTriggerController
from src.core.state_machine import SongState, SystemState
from src.core.supervised_trigger import SupervisedTriggerController
from src.core.sequential_mode import SequentialController
from src.integrations.hotkeys import HotkeyService
from src.storage.config_repository import ConfigRepository
from src.storage.event_manager import EventFolder, EventManager
from src.storage.log_service import LogService
from src.speech.vosk_listener import AudioInputDevice, VoskListener, list_input_devices
from src.speech.trigger_matcher import TriggerCandidate, TriggerMatch, find_trigger_matches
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
        self.config_repository = ConfigRepository(theme.DATA_ROOT / "config" / "app_config.json")
        self.log_service = LogService(theme.DATA_ROOT / "logs" / "actividad.log")
        self.event_manager = EventManager(theme.DATA_ROOT / "audio" / "eventos")
        self.event_folder: EventFolder | None = None
        self.event_config_repository: ConfigRepository | None = None
        self.event_log_service: LogService | None = None
        self.play_command_guard = PlayCommandGuard()
        self.automatic_trigger = AutomaticTriggerController()
        self.supervised_trigger = SupervisedTriggerController()
        self.sequential_controller = SequentialController()
        self.rows: list[SongRow] = []
        self.active_row: SongRow | None = None
        self._volume_var = ctk.IntVar(value=80)
        self._count_var = ctk.StringVar(value="8")
        self._event_name = "Colación Aula Magna"
        self._ai_enabled = False
        self._ai_mode = "manual"
        self._ai_listening = False
        self._speech_listener: VoskListener | None = None
        self._input_devices: dict[str, AudioInputDevice] = {}
        self._saved_microphone_label = ""
        self._system_status_var = ctk.StringVar(value="LISTO PARA OPERAR")
        self._validation_summary_var = ctk.StringVar(value="Sin configuración cargada")
        self._event_status_var = ctk.StringVar(value="Evento local: todavía no se copiaron canciones")
        self._hotkey_status_var = ctk.StringVar(value="Atajos Stream Deck: preparando respaldo")
        self._ai_system_status_var = ctk.StringVar(value="IA DESHABILITADA · modo manual")
        self._last_phrase_var = ctk.StringVar(value="Sin reconocimiento de voz (Fase 7)")
        self._microphone_var = ctk.StringVar(value="No se detectaron micrófonos")
        self._speech_status_var = ctk.StringVar(value="Micrófono detenido")
        self._supervision_status_var = ctk.StringVar(value="Supervisión IA: sin trigger pendiente")
        self._always_visible_var = ctk.BooleanVar(value=False)
        self._sequential_enabled_var = ctk.BooleanVar(value=False)
        self._sequential_status_var = ctk.StringVar(value="Modo secuencial desactivado")
        self._is_fullscreen = False
        self._logo_image: ctk.CTkImage | None = None
        self._build_layout()
        self._initialize_player()
        self._restore_saved_configuration()
        self._refresh_input_devices()
        self.hotkey_service = HotkeyService(
            self, self._play_from_hotkey, self._stop_from_hotkey,
            self._emergency_from_hotkey, self._reset_from_hotkey,
            self._activate_ai_from_hotkey, self._deactivate_ai_from_hotkey,
            self._manual_mode_from_hotkey, self._supervised_mode_from_hotkey,
            self._automatic_mode_from_hotkey,
        )
        hotkey_mode = self.hotkey_service.activate()
        self._hotkey_status_var.set(
            f"Atajos Stream Deck ({hotkey_mode}): Ctrl+1…0 · Ctrl+Shift+S/E/R"
        )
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

        event_bar = ctk.CTkFrame(self, fg_color=theme.VERDE_SOFT, corner_radius=10)
        event_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(event_bar, textvariable=self._event_status_var, text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)
        ctk.CTkButton(event_bar, text="Abrir evento", width=125, fg_color=theme.SURFACE,
                      hover_color=theme.VERDE, text_color=theme.AZUL,
                      command=self._open_event_configuration).pack(side="right", padx=8, pady=6)

        hotkey_bar = ctk.CTkFrame(self, fg_color=theme.VIOLETA_SOFT, corner_radius=10)
        hotkey_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(hotkey_bar, textvariable=self._hotkey_status_var, text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)

        ai_bar = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=10, border_width=1, border_color=theme.BORDER)
        ai_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(ai_bar, textvariable=self._ai_system_status_var, text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)
        ctk.CTkButton(ai_bar, text="Desactivar IA", width=116, fg_color=theme.AMARILLO_SOFT,
                      hover_color=theme.AMARILLO, text_color=theme.AZUL,
                      command=self._deactivate_ai).pack(side="right", padx=(4, 10), pady=6)
        ctk.CTkButton(ai_bar, text="Activar IA", width=100, fg_color=theme.CELESTE_SOFT,
                      hover_color=theme.CELESTE, text_color=theme.AZUL,
                      command=self._activate_ai).pack(side="right", padx=4, pady=6)

        ai_mode_bar = ctk.CTkFrame(self, fg_color=theme.SURFACE_SOFT, corner_radius=10)
        ai_mode_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(ai_mode_bar, text="Modo IA", text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=7)
        self.ai_mode_buttons: dict[str, ctk.CTkButton] = {}
        for mode, label in (("manual", "Manual"), ("supervisado", "Supervisado"), ("automatico", "Automático")):
            button = ctk.CTkButton(ai_mode_bar, text=label, width=108, fg_color=theme.CELESTE_SOFT,
                                   hover_color=theme.CELESTE, text_color=theme.AZUL,
                                   command=lambda selected=mode: self._set_ai_mode(selected))
            button.pack(side="left", padx=4, pady=6)
            self.ai_mode_buttons[mode] = button
        ctk.CTkLabel(ai_mode_bar, text="Última frase", text_color=theme.MUTED,
                     font=(theme.FONT, 12, "bold")).pack(side="left", padx=(24, 6), pady=7)
        ctk.CTkEntry(ai_mode_bar, textvariable=self._last_phrase_var, state="disabled", width=310,
                     font=(theme.FONT, 12)).pack(side="left", padx=4, pady=6)

        supervision_bar = ctk.CTkFrame(self, fg_color=theme.AMARILLO_SOFT, corner_radius=10)
        supervision_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(supervision_bar, textvariable=self._supervision_status_var, text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)

        sequence_bar = ctk.CTkFrame(self, fg_color=theme.VIOLETA_SOFT, corner_radius=10)
        sequence_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkCheckBox(sequence_bar, text="Modo secuencial", variable=self._sequential_enabled_var,
                        command=self._toggle_sequential_mode, fg_color=theme.AZUL, hover_color=theme.AZUL_HOVER,
                        text_color=theme.AZUL, font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)
        ctk.CTkLabel(sequence_bar, textvariable=self._sequential_status_var, text_color=theme.AZUL,
                     font=(theme.FONT, 12, "bold")).pack(side="left", padx=10, pady=8)
        ctk.CTkButton(sequence_bar, text="Volver", width=78, fg_color=theme.SURFACE,
                      hover_color=theme.VIOLETA, text_color=theme.AZUL,
                      command=self._arm_previous_sequence).pack(side="right", padx=(4, 10), pady=6)
        ctk.CTkButton(sequence_bar, text="Armar siguiente", width=120, fg_color=theme.SURFACE,
                      hover_color=theme.VIOLETA, text_color=theme.AZUL,
                      command=self._arm_next_sequence).pack(side="right", padx=4, pady=6)

        microphone_bar = ctk.CTkFrame(self, fg_color=theme.CELESTE_SOFT, corner_radius=10)
        microphone_bar.pack(fill="x", padx=24, pady=(0, 12))
        ctk.CTkLabel(microphone_bar, text="Micrófono Vosk", text_color=theme.AZUL,
                     font=(theme.FONT, 13, "bold")).pack(side="left", padx=16, pady=8)
        self.microphone_menu = ctk.CTkOptionMenu(microphone_bar, variable=self._microphone_var,
                                                 values=["No se detectaron micrófonos"], width=290,
                                                 fg_color=theme.SURFACE, button_color=theme.AZUL,
                                                 button_hover_color=theme.AZUL_HOVER, text_color=theme.AZUL,
                                                 command=self._on_microphone_selected)
        self.microphone_menu.pack(side="left", padx=6, pady=6)
        ctk.CTkButton(microphone_bar, text="Recargar", width=82, fg_color=theme.SURFACE,
                      hover_color=theme.CELESTE, text_color=theme.AZUL,
                      command=self._refresh_input_devices).pack(side="left", padx=4, pady=6)
        self.start_listening_button = ctk.CTkButton(microphone_bar, text="Iniciar escucha", width=128,
                                                     fg_color=theme.AZUL, hover_color=theme.AZUL_HOVER,
                                                     command=self._start_listening)
        self.start_listening_button.pack(side="right", padx=(4, 10), pady=6)
        self.stop_listening_button = ctk.CTkButton(microphone_bar, text="Detener escucha", width=132,
                                                    fg_color=theme.AMARILLO_SOFT, hover_color=theme.AMARILLO,
                                                    text_color=theme.AZUL, command=self._stop_listening, state="disabled")
        self.stop_listening_button.pack(side="right", padx=4, pady=6)
        ctk.CTkLabel(microphone_bar, textvariable=self._speech_status_var, text_color=theme.MUTED,
                     font=(theme.FONT, 12, "bold")).pack(side="right", padx=12, pady=8)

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
        self.automatic_trigger = AutomaticTriggerController()
        self.sequential_controller.disable()
        self.active_row = None
        for number in range(1, count + 1):
            row = SongRow(self.rows_container, number, self.choose_file, self.play_row, self.stop_row,
                          self._on_song_ai_configuration_changed, self._on_song_ai_rearm)
            row.pack(fill="x", padx=12, pady=6)
            self.rows.append(row)
        if persist:
            self._save_basic_configuration()
        self._refresh_ai_visuals()
        self._set_system_state(SystemState.LISTO, "LISTO PARA OPERAR")

    def choose_file(self, row: SongRow) -> None:
        selected = filedialog.askopenfilename(title=f"Seleccionar MP3 para canción {row.number}",
                                              filetypes=[("Archivos MP3", "*.mp3"), ("Todos los archivos", "*.*")])
        if not selected:
            return
        try:
            selected_path = validate_playable_mp3(Path(selected)).path
            if messagebox.askyesno(
                "Copiar al evento",
                "¿Copiar este archivo a la carpeta local del evento?\n\n"
                "La copia permite trasladar el evento completo a otra computadora.",
            ):
                selected_path = self._copy_song_to_event(selected_path, row.number)
            row.choose_file(selected_path)
            self._refresh_ai_visuals()
            self._save_basic_configuration()
            self._validate_configuration()
            self._log("ARCHIVO_SELECCIONADO", f"Canción {row.number}: {row.path}")
        except (AudioValidationError, OSError, RuntimeError) as exc:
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
            confirmed_trigger = self.supervised_trigger.confirm(row.number)
            if confirmed_trigger:
                row.clear_trigger_detection()
                self._supervision_status_var.set(f"Confirmado · canción {row.number} en reproducción")
                self._log("TRIGGER_CONFIRMADO", f"Canción {row.number}: {confirmed_trigger.trigger}")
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
        self._clear_pending_trigger("cancelado por detención")
        if self.player:
            self.player.stop()
        if self.active_row:
            self.active_row.set_state(SongState.DETENIDA)
            self.active_row = None
        if not self.player or not self.player.emergency_active:
            self._set_system_state(SystemState.LISTO, "DETENIDO · LISTO PARA OPERAR")
        self._log(action, detail)

    def emergency(self) -> None:
        self._stop_listening()
        self._ai_enabled = False
        self._ai_listening = False
        self._refresh_ai_visuals()
        self._clear_pending_trigger("cancelado por emergencia")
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
                "ai_enabled": row.ai_enabled,
                "trigger": row.trigger,
                "ai_executed": row.auto_executed,
            }
            for row in self.rows
        ]
        try:
            self.config_repository.save_manual_setup(
                len(self.rows), self._volume_var.get(), songs, self._event_name,
                str(self.event_folder.root) if self.event_folder else None,
                self._ai_enabled, self._ai_mode,
                self.sequential_controller.enabled, self.sequential_controller.export_states(),
                self._saved_microphone_label,
            )
            if self.event_folder and self.event_config_repository:
                self.event_config_repository.save_manual_setup(
                    len(self.rows), self._volume_var.get(), self._portable_songs(), self._event_name,
                    ai_enabled=self._ai_enabled, ai_mode=self._ai_mode,
                    sequential_enabled=self.sequential_controller.enabled,
                    sequential_states=self.sequential_controller.export_states(),
                    selected_microphone=self._saved_microphone_label,
                )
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
        self._set_ai_settings_from_configuration(saved)
        self._saved_microphone_label = str(saved.get("selected_microphone") or "")
        saved_event_directory = saved.get("event_directory")
        if isinstance(saved_event_directory, str) and Path(saved_event_directory).is_dir():
            try:
                self._set_event_folder(Path(saved_event_directory))
            except OSError as exc:
                self._log("ERROR_CARPETA_EVENTO", str(exc))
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
            path = self._resolve_song_path(str(saved_song["path"]))
            display_name = str(saved_song.get("display_name") or path.name)
            try:
                row.choose_file(validate_playable_mp3(path).path)
            except AudioValidationError as exc:
                row.restore_invalid_file(path, display_name, "ERROR")
            self.automatic_trigger.restore_executed(row.number, bool(saved_song.get("ai_executed", False)))
            row.set_ai_configuration(
                bool(saved_song.get("ai_enabled", False)), str(saved_song.get("trigger") or ""),
                bool(saved_song.get("ai_executed", False)),
            )
        self._validate_configuration()
        self._restore_sequential_settings(saved)
        self._refresh_ai_visuals()
        self._set_system_state(SystemState.LISTO, "CONFIGURACIÓN RECUPERADA · LISTO")

    def _copy_song_to_event(self, source: Path, song_number: int) -> Path:
        if not self.event_folder:
            self._set_event_folder(self.event_manager.ensure_event(self._event_name).root)
        if not self.event_folder:
            raise RuntimeError("No se pudo crear la carpeta local del evento.")
        copied_path = self.event_manager.copy_song(self.event_folder, source, song_number)
        self._event_status_var.set(f"Evento local: {self.event_folder.root.name}")
        self._log("ARCHIVO_COPIADO_EVENTO", f"Canción {song_number}: {copied_path}")
        return copied_path

    def _set_event_folder(self, event_root: Path) -> None:
        songs = event_root / "canciones"
        logs = event_root / "logs"
        songs.mkdir(parents=True, exist_ok=True)
        logs.mkdir(parents=True, exist_ok=True)
        self.event_folder = EventFolder(event_root, songs, logs, event_root / "configuracion.json")
        self.event_config_repository = ConfigRepository(self.event_folder.config_path)
        self.event_log_service = LogService(self.event_folder.logs / "actividad.log")
        self._event_status_var.set(f"Evento local: {event_root.name}")

    def _portable_songs(self) -> list[dict[str, object]]:
        portable_songs: list[dict[str, object]] = []
        for row in self.rows:
            stored_path: str | None = str(row.path) if row.path else None
            if row.path and self.event_folder:
                try:
                    stored_path = row.path.relative_to(self.event_folder.root).as_posix()
                except ValueError:
                    # Un archivo no copiado conserva su ruta absoluta para no ocultar el riesgo operativo.
                    stored_path = str(row.path)
            portable_songs.append(
                {
                    "number": row.number,
                    "path": stored_path,
                    "display_name": row.path.name if row.path else None,
                    "ai_enabled": row.ai_enabled,
                    "trigger": row.trigger,
                    "ai_executed": row.auto_executed,
                }
            )
        return portable_songs

    def _resolve_song_path(self, stored_path: str) -> Path:
        if self.event_folder:
            return self.event_manager.resolve_song_path(self.event_folder.root, stored_path)
        return Path(stored_path)

    def _open_event_configuration(self) -> None:
        selected = filedialog.askopenfilename(
            title="Abrir configuración portable del evento",
            initialdir=theme.DATA_ROOT / "audio" / "eventos",
            filetypes=[("Configuración de evento", "configuracion.json"), ("Archivos JSON", "*.json")],
        )
        if not selected:
            return
        repository = ConfigRepository(Path(selected))
        try:
            saved = repository.load_manual_setup()
            if not saved:
                raise ValueError("La configuración del evento está vacía.")
            self._set_event_folder(Path(selected).parent)
            self._apply_external_configuration(saved)
            self._log("EVENTO_ABIERTO", str(selected))
        except (OSError, ValueError) as exc:
            self._log("ERROR_ABRIR_EVENTO", str(exc))
            messagebox.showerror("No se pudo abrir el evento", str(exc))

    def _apply_external_configuration(self, saved: dict[str, object]) -> None:
        """Aplica una configuración portable recién abierta, resolviendo rutas relativas."""
        try:
            count = int(saved.get("song_count", 8))
            if not self.MIN_SONGS <= count <= self.MAX_SONGS:
                raise ValueError
        except (TypeError, ValueError):
            raise ValueError("La cantidad de canciones del evento es inválida.")
        self._event_name = str(saved.get("event_name") or "Colación Aula Magna")
        self._set_ai_settings_from_configuration(saved)
        self._saved_microphone_label = str(saved.get("selected_microphone") or "")
        self._count_var.set(str(count))
        try:
            volume = max(0, min(100, int(saved.get("general_volume", 80))))
        except (TypeError, ValueError):
            volume = 80
        self._volume_var.set(volume)
        self.volume_label.configure(text=f"{volume}%")
        if self.player:
            self.player.set_volume(volume)
        self.generate_rows(persist=False)
        songs = saved.get("songs", [])
        songs_by_number = {
            item.get("number"): item for item in songs if isinstance(item, dict) and isinstance(item.get("number"), int)
        }
        for row in self.rows:
            saved_song = songs_by_number.get(row.number)
            if not saved_song or not saved_song.get("path"):
                continue
            path = self._resolve_song_path(str(saved_song["path"]))
            display_name = str(saved_song.get("display_name") or path.name)
            try:
                row.choose_file(validate_playable_mp3(path).path)
            except AudioValidationError:
                row.restore_invalid_file(path, display_name, "ERROR")
            self.automatic_trigger.restore_executed(row.number, bool(saved_song.get("ai_executed", False)))
            row.set_ai_configuration(
                bool(saved_song.get("ai_enabled", False)), str(saved_song.get("trigger") or ""),
                bool(saved_song.get("ai_executed", False)),
            )
        self._validate_configuration()
        self._restore_sequential_settings(saved)
        self._refresh_ai_visuals()
        self._save_basic_configuration()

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

    def _activate_ai(self) -> None:
        if self.player and self.player.is_playing():
            self._speech_status_var.set("IA no puede activarse durante una reproducción")
            self._log("IA_ACTIVACION_BLOQUEADA", "Hay audio en reproducción")
            return
        self._ai_enabled = True
        self._ai_listening = False
        self._refresh_ai_visuals()
        self._save_basic_configuration()
        self._log("IA_ACTIVADA", "Controles preparados; escucha disponible en Fase 7")

    def _deactivate_ai(self) -> None:
        self._stop_listening()
        self._clear_pending_trigger("cancelado al desactivar IA")
        self._ai_enabled = False
        self._ai_listening = False
        self._refresh_ai_visuals()
        self._save_basic_configuration()
        self._log("IA_DESACTIVADA", "Modo manual mantiene prioridad")

    def _set_ai_mode(self, mode: str) -> None:
        if mode not in {"manual", "supervisado", "automatico"}:
            return
        self._ai_mode = mode
        if mode == "manual":
            self._clear_pending_trigger("cancelado al volver a modo manual")
        self._refresh_ai_visuals()
        self._save_basic_configuration()
        self._log("MODO_IA", f"Modo seleccionado: {mode}")

    def _on_song_ai_configuration_changed(self, _row: SongRow) -> None:
        self._refresh_ai_visuals()
        self._save_basic_configuration()

    def _on_song_ai_rearm(self, row: SongRow) -> None:
        row.rearm_ai()
        self.automatic_trigger.rearm(row.number)
        self.sequential_controller.mark_rearmed(row.number)
        self._apply_sequential_states()
        self._refresh_ai_visuals()
        self._save_basic_configuration()
        self._log("IA_REARMADA", f"Canción {row.number} habilitada nuevamente para IA")

    def _set_ai_settings_from_configuration(self, saved: dict[str, object]) -> None:
        self._ai_enabled = bool(saved.get("ai_enabled", False))
        stored_mode = str(saved.get("ai_mode") or "manual")
        self._ai_mode = stored_mode if stored_mode in {"manual", "supervisado", "automatico"} else "manual"
        self._ai_listening = False

    def _restore_sequential_settings(self, saved: dict[str, object]) -> None:
        enabled = bool(saved.get("sequential_enabled", False))
        raw_states = saved.get("sequential_states", {})
        states = raw_states if isinstance(raw_states, dict) else {}
        self.sequential_controller.restore(enabled, states, [row.number for row in self.rows])
        self._sequential_enabled_var.set(enabled)
        self._apply_sequential_states()

    def _refresh_ai_visuals(self) -> None:
        mode_label = self._ai_mode.capitalize()
        if self._ai_enabled:
            self._ai_system_status_var.set(f"IA PREPARADA · modo {mode_label} · escucha disponible en Fase 7")
        else:
            self._ai_system_status_var.set(f"IA DESHABILITADA · modo {mode_label}")
        for mode, button in self.ai_mode_buttons.items():
            button.configure(fg_color=theme.AZUL if mode == self._ai_mode else theme.CELESTE_SOFT,
                             text_color=theme.SURFACE if mode == self._ai_mode else theme.AZUL)
        for row in self.rows:
            row.refresh_ai_status(self._ai_enabled, self._ai_listening)
        self._apply_sequential_states()

    def _toggle_sequential_mode(self) -> None:
        if self._sequential_enabled_var.get():
            self.sequential_controller.enable([row.number for row in self.rows])
            self._sequential_status_var.set("Secuencia activa · canción 1 armada")
            self._log("SECUENCIA_ACTIVADA", "Solo una canción responde a triggers")
        else:
            self.sequential_controller.disable()
            self._sequential_status_var.set("Modo secuencial desactivado")
            self._log("SECUENCIA_DESACTIVADA", "Todas las canciones configuradas vuelven a estar disponibles")
        self._apply_sequential_states()
        self._save_basic_configuration()

    def _arm_next_sequence(self) -> None:
        song_number = self.sequential_controller.arm_next()
        if song_number is None:
            self._sequential_status_var.set("No hay una canción siguiente para armar")
            return
        self._sequential_status_var.set(f"Secuencia · canción {song_number} ARMADA")
        self._apply_sequential_states()
        self._save_basic_configuration()
        self._log("SECUENCIA_SIGUIENTE", f"Canción {song_number} armada")

    def _arm_previous_sequence(self) -> None:
        song_number = self.sequential_controller.arm_previous()
        if song_number is None:
            self._sequential_status_var.set("No hay una canción anterior para rearmar")
            return
        row = self.rows[song_number - 1]
        row.rearm_ai()
        self.automatic_trigger.rearm(song_number)
        self._sequential_status_var.set(f"Secuencia · canción {song_number} REARMADA")
        self._apply_sequential_states()
        self._save_basic_configuration()
        self._log("SECUENCIA_ANTERIOR", f"Canción {song_number} rearmada")

    def _apply_sequential_states(self) -> None:
        if not self.sequential_controller.enabled:
            for row in self.rows:
                row.set_sequential_state(None)
            return
        for row in self.rows:
            state = self.sequential_controller.state_for(row.number)
            row.set_sequential_state(state.value if state else None)

    def _refresh_input_devices(self) -> None:
        try:
            devices = list_input_devices()
        except Exception as exc:
            self._input_devices = {}
            self.microphone_menu.configure(values=["No se detectaron micrófonos"])
            self._microphone_var.set("No se detectaron micrófonos")
            self._speech_status_var.set("No se pudo consultar el micrófono")
            self._log("ERROR_MICROFONOS", str(exc))
            return
        self._input_devices = {device.label: device for device in devices}
        labels = list(self._input_devices)
        if not labels:
            labels = ["No se detectaron micrófonos"]
        self.microphone_menu.configure(values=labels)
        selected_label = self._saved_microphone_label if self._saved_microphone_label in self._input_devices else labels[0]
        self._microphone_var.set(selected_label)
        self._saved_microphone_label = selected_label if selected_label in self._input_devices else ""
        self._speech_status_var.set(f"{len(self._input_devices)} micrófono(s) disponible(s)")
        self._log("MICROFONOS_ACTUALIZADOS", self._speech_status_var.get())

    def _on_microphone_selected(self, selected_label: str) -> None:
        if selected_label not in self._input_devices:
            return
        self._saved_microphone_label = selected_label
        self._save_basic_configuration()
        self._log("MICROFONO_SELECCIONADO", selected_label)

    def _start_listening(self) -> None:
        if not self._ai_enabled:
            messagebox.showinfo("IA deshabilitada", "Active IA antes de iniciar la escucha.")
            return
        selected_device = self._input_devices.get(self._microphone_var.get())
        if not selected_device:
            messagebox.showwarning("Micrófono", "Seleccione un micrófono de entrada válido.")
            return
        model_path = theme.MODEL_ROOT / "vosk-es"
        try:
            listener = VoskListener(model_path, selected_device.index, selected_device.sample_rate)
            listener.start()
        except (FileNotFoundError, RuntimeError) as exc:
            self._speech_status_var.set("No se pudo iniciar la escucha")
            self._log("ERROR_INICIAR_ESCUCHA", str(exc))
            messagebox.showerror("Vosk", str(exc))
            return
        self._speech_listener = listener
        self._ai_listening = True
        self._refresh_ai_visuals()
        self.start_listening_button.configure(state="disabled")
        self.stop_listening_button.configure(state="normal")
        self._speech_status_var.set("Iniciando Vosk…")
        self._log("ESCUCHA_INICIADA", selected_device.label)
        self.after(100, self._poll_speech_events)

    def _stop_listening(self) -> None:
        listener = self._speech_listener
        if listener:
            listener.stop()
            listener.clear_audio_buffer()
        self._speech_listener = None
        self._ai_listening = False
        self._clear_pending_trigger("cancelado al detener escucha")
        self._refresh_ai_visuals()
        if hasattr(self, "start_listening_button"):
            self.start_listening_button.configure(state="normal")
            self.stop_listening_button.configure(state="disabled")
        self._speech_status_var.set("Micrófono detenido")
        if listener:
            self._log("ESCUCHA_DETENIDA", "Detenida por el operador")

    def _poll_speech_events(self) -> None:
        listener = self._speech_listener
        if not listener:
            return
        for event in listener.poll_events():
            if event.kind == "partial":
                self._last_phrase_var.set(event.text)
            elif event.kind == "final":
                self._last_phrase_var.set(event.text)
                self._log("TRANSCRIPCION_FINAL", event.text)
                self._evaluate_triggers(event.text)
            elif event.kind == "status":
                self._speech_status_var.set(event.text)
            elif event.kind == "error":
                self._speech_status_var.set("Error de escucha")
                self._last_phrase_var.set(event.text)
                self._log("ERROR_VOSK", event.text)
            elif event.kind == "stopped":
                self._ai_listening = False
                self._refresh_ai_visuals()
                self.start_listening_button.configure(state="normal")
                self.stop_listening_button.configure(state="disabled")
                self._speech_status_var.set(event.text)
        if self._speech_listener is listener and listener.is_running:
            self.after(100, self._poll_speech_events)

    def _evaluate_triggers(self, recognized_text: str) -> None:
        """Marca coincidencias visuales sin iniciar reproducción: la confirmación llega en Fase 9."""
        if not (self._ai_enabled and self._ai_listening):
            return
        candidates = [
            TriggerCandidate(row.number, row.trigger)
            for row in self.rows
            if row.ai_enabled and row.valid_audio and row.trigger
            and (self._ai_mode != "automatico" or self.automatic_trigger.can_execute(row.number))
            and (not self.sequential_controller.enabled or self.sequential_controller.can_respond(row.number))
        ]
        matches = find_trigger_matches(recognized_text, candidates)
        if not matches:
            return
        if self._ai_mode == "automatico":
            self._execute_automatic_trigger(matches[0])
            return
        requires_confirmation = self._ai_mode == "supervisado"
        if not requires_confirmation:
            for match in matches:
                self.rows[match.song_number - 1].mark_trigger_detected()
                self._log("TRIGGER_DETECTADO", f"Canción {match.song_number}: {match.trigger}")
            self._speech_status_var.set(f"{len(matches)} trigger(s) detectado(s) · modo manual")
            return
        selected_match = matches[0]
        previous_match = self.supervised_trigger.set_pending(selected_match)
        if previous_match and previous_match.song_number != selected_match.song_number:
            previous_row = self.rows[previous_match.song_number - 1]
            previous_row.clear_trigger_detection()
            previous_row.refresh_ai_status(self._ai_enabled, self._ai_listening)
        row = self.rows[selected_match.song_number - 1]
        row.mark_trigger_detected(request_confirmation=True)
        self._log("TRIGGER_DETECTADO", f"Canción {selected_match.song_number}: {selected_match.trigger}")
        self._supervision_status_var.set(
            f"TRIGGER DETECTADO · canción {selected_match.song_number} · pulse Play para confirmar"
        )
        self._speech_status_var.set("Confirmación manual requerida · no se inició audio")

    def _execute_automatic_trigger(self, match: TriggerMatch) -> None:
        """Fase 10: corta Vosk, limpia cola y ejecuta exactamente una canción armada."""
        row = self.rows[match.song_number - 1]
        if not row.can_auto_execute or not self.automatic_trigger.can_execute(row.number):
            self._log("TRIGGER_BLOQUEADO", f"Canción {row.number} ya fue ejecutada o no está armada")
            return
        self._speech_status_var.set(f"Trigger automático · canción {row.number} · deteniendo escucha")
        self._stop_listening()
        self.stop_all(action="AUTO_STOP_PREVIO", detail=f"Antes de canción {row.number}")
        try:
            if not self.player:
                raise RuntimeError("No hay salida de audio disponible.")
            self._set_play_controls_enabled(False)
            self.after(self.PLAY_LOCK_MS, self._release_play_controls)
            self.player.play(row.path)
            self.active_row = row
            row.set_state(SongState.REPRODUCIENDO)
            row.mark_ai_executed()
            self.automatic_trigger.mark_executed(row.number)
            self.sequential_controller.mark_executed(row.number)
            self._ai_enabled = False
            self._ai_listening = False
            self._refresh_ai_visuals()
            if self.sequential_controller.enabled:
                self._sequential_status_var.set("Secuencia · el operador debe armar la próxima canción")
            self._set_system_state(SystemState.REPRODUCIENDO, f"AUTOMÁTICO · CANCIÓN {row.number}")
            self._speech_status_var.set("IA desactivada · reactivación manual requerida")
            self._save_basic_configuration()
            self._log("PLAY_AUTOMATICO", f"Canción {row.number}: {match.trigger}")
        except (RuntimeError, AudioValidationError) as exc:
            self._log("ERROR_PLAY_AUTOMATICO", f"Canción {row.number}: {exc}")
            self._speech_status_var.set("Error al ejecutar automático")
            messagebox.showerror("Reproducción automática", str(exc))

    def _clear_pending_trigger(self, reason: str) -> None:
        pending = self.supervised_trigger.clear()
        if not pending:
            return
        row = self.rows[pending.song_number - 1]
        row.clear_trigger_detection()
        row.refresh_ai_status(self._ai_enabled, self._ai_listening)
        self._supervision_status_var.set(f"Supervisión IA: {reason}")
        self._log("TRIGGER_CANCELADO", f"Canción {pending.song_number}: {reason}")

    def _play_from_hotkey(self, song_number: int) -> None:
        if song_number > len(self.rows):
            self._log("ATAJO_SIN_FILA", f"Ctrl para canción {song_number}: fila inexistente")
            return
        row = self.rows[song_number - 1]
        if not row.path or not row.valid_audio:
            self._log("ATAJO_SIN_ARCHIVO", f"Canción {song_number}: no está preparada")
            return
        self._log("ATAJO_CANCION", f"Canción {song_number}")
        self.play_row(row)

    def _stop_from_hotkey(self) -> None:
        self.stop_all(action="ATAJO_STOP_GENERAL", detail="Ctrl+Shift+S")

    def _emergency_from_hotkey(self) -> None:
        self._log("ATAJO_EMERGENCIA", "Ctrl+Shift+E")
        self.emergency()

    def _reset_from_hotkey(self) -> None:
        self._log("ATAJO_RESTABLECER", "Ctrl+Shift+R")
        self.reset_emergency()

    def _activate_ai_from_hotkey(self) -> None:
        self._log("ATAJO_ACTIVAR_IA", "Ctrl+Shift+A")
        self._activate_ai()

    def _deactivate_ai_from_hotkey(self) -> None:
        self._log("ATAJO_DESACTIVAR_IA", "Ctrl+Shift+D")
        self._deactivate_ai()

    def _manual_mode_from_hotkey(self) -> None:
        self._log("ATAJO_MODO_MANUAL", "Ctrl+Shift+M")
        self._set_ai_mode("manual")

    def _supervised_mode_from_hotkey(self) -> None:
        self._log("ATAJO_MODO_SUPERVISADO", "Ctrl+Shift+U")
        self._set_ai_mode("supervisado")

    def _automatic_mode_from_hotkey(self) -> None:
        self._log("ATAJO_MODO_AUTOMATICO", "Ctrl+Shift+O")
        self._set_ai_mode("automatico")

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
        self._stop_listening()
        self.hotkey_service.shutdown()
        self._log("CIERRE_APLICACION", "Cierre confirmado por el operador")
        self.destroy()

    def _log(self, action: str, detail: str = "") -> None:
        try:
            self.log_service.record(action, detail)
            if self.event_log_service:
                self.event_log_service.record(action, detail)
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
