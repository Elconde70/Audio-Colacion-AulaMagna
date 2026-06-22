# Informe — Fase 13

Fecha: 2026-06-22

## Implementado

- Auditoría completa de atajos en `STREAM_DECK_CONFIGURACION.md`.
- Atajos existentes conservados y nuevos atajos para Activar/Desactivar IA y modos Manual, Supervisado y Automático.
- Pruebas de despacho de atajos para canciones 1 a 10, Stop General, Emergencia, Restablecer e IA.
- Bloqueo de Activar IA mientras existe reproducción activa.
- 15 iconos PNG institucionales en `assets/stream_deck/`.
- `verificar_instalacion.ps1` de solo lectura operativa (salvo una sonda temporal de escritura fuera del contenido de configuración).
- `crear_paquete_evento.ps1` para generar carpeta portable, ZIP y `CONTENIDO_PAQUETE.md` sin mover MP3 originales.

## Archivos creados

- `STREAM_DECK_CONFIGURACION.md`
- `verificar_instalacion.ps1`
- `crear_paquete_evento.ps1`
- `scripts/generar_iconos_stream_deck.py`
- `assets/stream_deck/cancion_01.png` a `cancion_10.png`
- `assets/stream_deck/stop_general.png`
- `assets/stream_deck/activar_ia.png`
- `assets/stream_deck/modo_manual.png`
- `assets/stream_deck/restablecer.png`
- `assets/stream_deck/emergencia.png`

## Archivos modificados

- `src/integrations/hotkeys.py`
- `src/ui/main_window.py`
- `tests/test_hotkeys.py`

## Empaquetado y paquete portable

- `build_windows_onedir.ps1` finalizó correctamente con PyInstaller 6.21.0 y regeneró `dist\AudioColacionAulaMagna\`.
- Ejecutable generado: `dist\AudioColacionAulaMagna\AudioColacionAulaMagna.exe`.
- Paquete portable generado: `paquetes_portables\AudioColacionAulaMagna_v1.0.0-rc1_portable\`.
- ZIP generado: `paquetes_portables\AudioColacionAulaMagna_v1.0.0-rc1_portable.zip`.
- `CONTENIDO_PAQUETE.md` existe dentro del paquete portable y también fue comprobado dentro del ZIP.
- El paquete contiene el ejecutable y `_internal/` con dependencias, modelo Vosk, tema institucional y logo; además de configuración, logs, documentación, script de verificación y los 15 iconos PNG de Stream Deck.
- Se corrigió el formato de las expresiones del script `verificar_instalacion.ps1` para que pueda ejecutarse en PowerShell y para que la ausencia de dispositivos físicos se informe como advertencia, no como fallo de software.

## Pruebas aprobadas

- Suite unitaria completa: **32 aprobadas, 0 fallidas**.
- Preflight de software: dependencias `customtkinter`, `pygame`, `vosk` y `sounddevice` disponibles; modelo Vosk disponible.
- Onedir: ejecutable, dependencias, modelo Vosk, tema institucional y logo verificados.
- Verificación portable: ejecutable, modelo, tema, configuración, logs, permiso de escritura, documentación y 15 iconos Stream Deck verificados.
- Smoke test del ejecutable onedir: apertura y cierre controlados con código de salida 0.
- Smoke test del ejecutable dentro del paquete portable: apertura y cierre controlados con código de salida 0.
- ZIP: existencia y contenido esencial (`AudioColacionAulaMagna.exe`, `CONTENIDO_PAQUETE.md` e iconos Stream Deck) verificados.

## Pruebas físicas pendientes

- Jabra Speak 510 y selección del micrófono de la ceremonia.
- Stream Deck físico y mapeo real de cada atajo.
- Salida de audio hacia la consola del Aula Magna.
- MP3 definitivos, niveles de volumen y secuencia real de la ceremonia.
- Ensayo supervisado del Modo Automático en el Aula Magna.

Estas pruebas no se simularon. La falta de Jabra Speak 510, Stream Deck, consola o MP3 definitivos no invalida las verificaciones de software de la Fase 13.
