# Configuración del Stream Deck físico

## Antes de empezar

1. Instale y abra el software **Elgato Stream Deck** en la laptop del Aula Magna.
2. Ejecute la aplicación y confirme en el panel que los atajos están en modo `global`. Si figura `local`, los botones funcionarán solo con la aplicación enfocada.
3. En Stream Deck, cree un perfil nuevo llamado **Colación Aula Magna**.
4. Para cada botón, arrastre la acción **Sistema > Atajo de teclado**, configure el atajo indicado y asigne el PNG de `assets/stream_deck/`.

## Auditoría de atajos de la aplicación

| Acción | Atajo | Con foco | Global | Implementación |
| --- | --- | --- | --- | --- |
| Canciones 1 a 9 | `Ctrl+1` a `Ctrl+9` | Sí | Sí, si `keyboard` registra el hook | `src/integrations/hotkeys.py` · `HotkeyService`; `main_window.py` · `_play_from_hotkey` |
| Canción 10 | `Ctrl+0` | Sí | Sí, condicional | Mismos archivos y función |
| Stop General | `Ctrl+Shift+S` | Sí | Sí, condicional | `HotkeyService`; `_stop_from_hotkey` |
| Emergencia | `Ctrl+Shift+E` | Sí | Sí, condicional | `HotkeyService`; `_emergency_from_hotkey` |
| Restablecer | `Ctrl+Shift+R` | Sí | Sí, condicional | `HotkeyService`; `_reset_from_hotkey` |
| Activar IA | `Ctrl+Shift+A` | Sí | Sí, condicional | `HotkeyService`; `_activate_ai_from_hotkey` |
| Desactivar IA | `Ctrl+Shift+D` | Sí | Sí, condicional | `HotkeyService`; `_deactivate_ai_from_hotkey` |
| Modo Manual | `Ctrl+Shift+M` | Sí | Sí, condicional | `HotkeyService`; `_manual_mode_from_hotkey` |
| Modo Supervisado | `Ctrl+Shift+U` | Sí | Sí, condicional | `HotkeyService`; `_supervised_mode_from_hotkey` |
| Modo Automático | `Ctrl+Shift+O` | Sí | Sí, condicional | `HotkeyService`; `_automatic_mode_from_hotkey` |

Los atajos usan los mismos métodos que los botones. Por eso respetan archivo válido, emergencia, bloqueo de doble pulsación, reproducción única y la prohibición de activar IA mientras hay audio.

## Distribución sugerida de 15 botones

| Botón | Texto visible | Atajo | Acción esperada | Icono/color | Prueba |
| --- | --- | --- | --- | --- | --- |
| 1–9 | `CANCIÓN 1` … `CANCIÓN 9` | `Ctrl+1` … `Ctrl+9` | Inicia solo la canción correspondiente | `cancion_01.png` … `cancion_09.png`, celeste pastel | Verificar archivo correcto y ausencia de superposición |
| 10 | `CANCIÓN 10` | `Ctrl+0` | Inicia canción 10 | `cancion_10.png`, celeste pastel | Igual que los anteriores |
| 11 | `STOP GENERAL` | `Ctrl+Shift+S` | Detiene cualquier audio | `stop_general.png`, violeta distinguible | Reproducir una canción y detenerla |
| 12 | `ACTIVAR IA` | `Ctrl+Shift+A` | Activa IA solo sin audio activo | `activar_ia.png`, verde | Probar en reposo y durante audio (debe bloquearse) |
| 13 | `MODO MANUAL` | `Ctrl+Shift+M` | Fuerza operación manual | `modo_manual.png`, ámbar | Confirmar que cancela trigger pendiente |
| 14 | `RESTABLECER` | `Ctrl+Shift+R` | Sale de Emergencia | `restablecer.png`, violeta | Activar Emergencia y luego restablecer |
| 15 | `EMERGENCIA` | `Ctrl+Shift+E` | Detiene audio, Vosk y triggers | `emergencia.png`, rojo | Probar antes del evento con audio activo |

Los modos Supervisado y Automático tienen atajos documentados en la auditoría, pero no se asignan a la matriz principal de 15 botones para reducir el riesgo operativo. Configúrelos solo en una segunda página, tras pruebas presenciales.

## Prueba final del dispositivo

1. Con la aplicación en foco, pruebe los 15 botones.
2. Quite el foco de la aplicación y repita Stop General y Emergencia; si no responden, el hook global no está disponible y deberá mantener la aplicación enfocada.
3. Verifique `logs/actividad.log` y confirme que cada acción se registró.
4. No use Modo Automático en la ceremonia sin haber superado el ensayo supervisado.
