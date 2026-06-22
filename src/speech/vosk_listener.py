"""Captura local con Vosk que comunica eventos seguros mediante una cola."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from queue import Empty, Full, Queue
from threading import Event, Thread, current_thread
from typing import Any, Literal


SpeechEventKind = Literal["status", "partial", "final", "error", "stopped"]


@dataclass(frozen=True)
class AudioInputDevice:
    index: int
    name: str
    sample_rate: int

    @property
    def label(self) -> str:
        return f"{self.name} · {self.sample_rate} Hz"


@dataclass(frozen=True)
class SpeechEvent:
    kind: SpeechEventKind
    text: str


def list_input_devices(sounddevice_module: Any | None = None) -> list[AudioInputDevice]:
    """Devuelve solo los dispositivos que realmente pueden capturar audio."""
    if sounddevice_module is None:
        import sounddevice as sounddevice_module

    devices = sounddevice_module.query_devices()
    result: list[AudioInputDevice] = []
    for index, device in enumerate(devices):
        if int(device["max_input_channels"]) <= 0:
            continue
        sample_rate = int(float(device["default_samplerate"]))
        result.append(AudioInputDevice(index=index, name=str(device["name"]), sample_rate=sample_rate))
    return result


class VoskListener:
    """Ejecuta captura y reconocimiento fuera de Tk; nunca toca widgets ni el reproductor."""

    def __init__(self, model_path: Path, device_index: int | None, sample_rate: int | None = None) -> None:
        self._model_path = model_path
        self._device_index = device_index
        self._sample_rate = sample_rate
        self._events: Queue[SpeechEvent] = Queue()
        self._audio_blocks: Queue[bytes] = Queue(maxsize=64)
        self._stop_event = Event()
        self._thread: Thread | None = None

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if self.is_running:
            return
        if not self._model_path.is_dir():
            raise FileNotFoundError(f"No se encontró el modelo Vosk en: {self._model_path}")
        self._stop_event.clear()
        self._thread = Thread(target=self._run, name="vosk-listener", daemon=True)
        self._thread.start()

    def stop(self, wait: bool = False, timeout_seconds: float = 2.0) -> None:
        self._stop_event.set()
        if wait and self._thread and self._thread is not current_thread():
            self._thread.join(timeout_seconds)

    def poll_events(self) -> list[SpeechEvent]:
        events: list[SpeechEvent] = []
        while True:
            try:
                events.append(self._events.get_nowait())
            except Empty:
                return events

    def clear_audio_buffer(self) -> None:
        """Descarta bloques pendientes al detener Vosk antes de iniciar audio."""
        while True:
            try:
                self._audio_blocks.get_nowait()
            except Empty:
                return

    def _emit(self, kind: SpeechEventKind, text: str) -> None:
        self._events.put(SpeechEvent(kind=kind, text=text))

    def _audio_callback(self, indata: Any, _frames: int, _time_info: Any, status: Any) -> None:
        if status:
            self._emit("status", f"Entrada de audio: {status}")
        try:
            self._audio_blocks.put_nowait(bytes(indata))
        except Full:
            # Se descarta el bloque más reciente antes que bloquear el hilo de captura.
            return

    def _run(self) -> None:
        try:
            import sounddevice
            import vosk

            device_info = sounddevice.query_devices(self._device_index, "input")
            sample_rate = self._sample_rate or int(float(device_info["default_samplerate"]))
            model = vosk.Model(str(self._model_path))
            recognizer = vosk.KaldiRecognizer(model, sample_rate)
            self._emit("status", f"Escuchando a {sample_rate} Hz")
            with sounddevice.RawInputStream(
                samplerate=sample_rate,
                blocksize=8000,
                device=self._device_index,
                dtype="int16",
                channels=1,
                callback=self._audio_callback,
            ):
                while not self._stop_event.is_set():
                    try:
                        audio_block = self._audio_blocks.get(timeout=0.2)
                    except Empty:
                        continue
                    if recognizer.AcceptWaveform(audio_block):
                        text = str(json.loads(recognizer.Result()).get("text", "")).strip()
                        if text:
                            self._emit("final", text)
                    else:
                        text = str(json.loads(recognizer.PartialResult()).get("partial", "")).strip()
                        if text:
                            self._emit("partial", text)
        except Exception as exc:
            self._emit("error", str(exc))
        finally:
            self._emit("stopped", "Escucha detenida")
