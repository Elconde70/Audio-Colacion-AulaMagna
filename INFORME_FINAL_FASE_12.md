# Informe final — Fase 12

Fecha y hora: 2026-06-22 14:53:17 -03:00  
Commit base auditado: `7147aa5370aafb37c3439913f7f4a30e16459683` — `feat: completar secuencia y preparacion operativa`

## Resultado

La aplicación quedó preparada como candidata para la colación. Se ejecutaron las verificaciones automáticas, el preflight local y una apertura/cierre controlados desde el ejecutable `onedir` empaquetado.

## Archivos modificados durante la revisión

- `.gitignore`
- `app.py`
- `requirements.txt`
- `src/storage/config_repository.py`
- `src/ui/main_window.py`
- `src/ui/theme.py`
- `tests/test_config_repository.py`
- `build_windows_onedir.ps1`
- `MANUAL_OPERADOR.md`
- `CHECKLIST_EVENTO.md`
- `INFORME_FINAL_FASE_12.md`

## Pruebas aprobadas

- 32 pruebas unitarias: reproducción única, Stop, Emergencia, volumen, persistencia, validación de MP3, triggers, modos Supervisado/Automático/Secuencial, Vosk y preflight.
- `python -m src.core.preflight`: dependencias, modelo Vosk y seis dispositivos de entrada detectados.
- Modelo Vosk español cargado previamente desde `models/vosk-es/`.
- Tema institucional, logo y modelo incluidos en el paquete `onedir`.
- Smoke test del ejecutable empaquetado aprobado con `AudioColacionAulaMagna.exe --smoke-test`.
- El EXE empaquetado creó `config/app_config.json` y `logs/actividad.log` junto al ejecutable, sin escribir dentro de `_internal`.

## Pruebas fallidas

No hubo fallas en las pruebas automatizadas.

## Correcciones realizadas

- Separación entre recursos de solo lectura del bundle y datos escribibles de operación para PyInstaller `onedir`.
- Emergencia ahora detiene la escucha Vosk, cancela triggers pendientes y desactiva IA antes de mantener el bloqueo de reproducción.
- Persistencia del micrófono seleccionado en configuración normal y portable.
- `requirements.txt` actualizado con PyInstaller y script reproducible de empaquetado.

## Riesgos pendientes

- Jabra Speak 510 no estaba conectado durante el preflight; debe validarse presencialmente.
- No hay MP3 de ceremonia cargados en el repositorio, por lo que la prueba de salida física, archivos reales y volumen del Aula Magna debe hacerse con el evento cargado.
- Stream Deck y atajos globales requieren prueba en la laptop que se utilizará. Si el hook global no funciona, la aplicación conserva atajos locales con foco.
- El modo Automático debe usarse solo después de validar el Modo Supervisado con las frases reales de la locutora.

## Funciones que no deben utilizarse durante el evento sin prueba presencial

- Modo Automático de IA, hasta completar la prueba supervisada con el micrófono y guion real.
- Reproducción desde rutas externas no copiadas a la carpeta portable del evento.
- Atajos globales/Stream Deck no probados en la laptop final.
- Cualquier función futura no incluida en esta candidata: fundidos, control remoto, celular, panel web o ecualización.

## Ejecutable candidato

`D:\Desarrollo\Audio-Colacion-AulaMagna\dist\AudioColacionAulaMagna\AudioColacionAulaMagna.exe`
