# Audio Colación — Aula Magna UTN Haedo

Reproductor manual local para ceremonias de colación. La versión actual cubre las fases 0 a 12: selección y validación de MP3, recuperación, reproducción única, seguridad operativa, carpeta portable, atajos, IA, Vosk, triggers, automatización protegida, secuencia y preparación de evento.

## Requisitos

- Windows 11
- Python 3.10 o superior (el plan prevé 3.11 para la distribución final)
- Salida de audio configurada en Windows

## Ejecución

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

## Operación manual

1. Indique entre 1 y 30 canciones y seleccione **Generar filas**.
2. Use **Abrir MP3** en cada fila. El nombre visible no modifica el archivo original.
3. **Play** siempre detiene la pista anterior antes de iniciar la nueva.
4. **Detener todo** corta la reproducción sin bloquear el sistema.
5. **Emergencia** corta el audio y bloquea nuevos Play hasta pulsar **Restablecer sistema**.

La selección se guarda automáticamente en `config/app_config.json`. Al abrir la aplicación se recuperan las filas y el volumen; cada MP3 se vuelve a validar por existencia, carga y duración. Los archivos inválidos quedan marcados como `ERROR`, sin impedir que el resto del sistema opere.

Las acciones operativas se registran en `logs/actividad.log`. El botón Play tiene un bloqueo global de un segundo para prevenir dobles pulsaciones; `Esc` sale de pantalla completa sin cerrar la aplicación.

Al seleccionar un MP3, el operador puede copiarlo a una carpeta local de evento dentro de `audio/eventos/`. Allí se crea `canciones/`, `logs/` y `configuracion.json`; este último usa rutas relativas para los audios copiados. Use **Abrir evento** para cargar esa configuración en otra computadora.

## Atajos de respaldo

- `Ctrl+1` a `Ctrl+9`: canciones 1 a 9; `Ctrl+0`: canción 10.
- `Ctrl+Shift+S`: detener todo.
- `Ctrl+Shift+E`: emergencia.
- `Ctrl+Shift+R`: restablecer.

Con la dependencia opcional `keyboard` instalada, los atajos se registran globalmente; si Windows no permite el hook, funcionan con la aplicación enfocada. Se pueden asignar directamente a botones de un Stream Deck.

## Preparación de IA

Cada canción permite activar IA y definir una frase trigger. Los controles generales guardan el modo Manual, Supervisado o Automático. El reproductor manual conserva siempre el control: Vosk solo transcribe en esta fase y no inicia audio.

## Vosk y micrófono

El modelo local de español debe estar en `models/vosk-es/`. Desde el panel **Micrófono Vosk**, seleccione el dispositivo (por ejemplo, Jabra Speak 510), active IA y pulse **Iniciar escucha**. Los resultados parciales y finales se muestran en “Última frase”; la captura se ejecuta en un hilo separado y no controla el reproductor. **Detener escucha** corta la captura de inmediato.

Los triggers se comparan solo contra transcripciones finales, sin distinción de mayúsculas, tildes o puntuación. Una coincidencia marca la fila como **TRIGGER DETECTADO** y requiere confirmación manual; no reproduce audio en esta fase.

En **Modo Supervisado**, solo una canción queda pendiente: su botón Play parpadea y el operador debe pulsarlo para confirmar la reproducción. Emergencia, detener todo, detener escucha o volver a Modo Manual cancelan la confirmación pendiente.

En **Modo Automático**, un trigger válido detiene Vosk, vacía su búfer, detiene el audio previo y ejecuta una única canción. La fila queda como `EJECUTADA`, IA se desactiva y la canción no puede repetirse hasta pulsar **Rearmar**. El modo manual continúa disponible en todo momento.

## Modo secuencial

Al activarlo, solo la primera canción queda `ARMADA`; las futuras se muestran como `BLOQUEADA`. Después de ejecutar una canción, la siguiente queda preparada pero no responde hasta que el operador pulse **Armar siguiente** y reactive IA. **Volver** rearma la canción anterior para repetirla si fuera necesario.

## Estructura

- `src/ui/`: ventana, filas y adaptación del tema institucional.
- `src/audio/`: servicio central de audio basado en un único canal de `pygame`.
- `src/core/`: estados compartidos de la aplicación.
- `src/storage/`: guardado básico y atómico de la preparación actual.
- `utn_haedo_app_theme/`: fuente institucional de paleta y logotipo, conservada sin cambios.

## Verificación

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.core.preflight
```

Antes de una ceremonia, completar [CHECKLIST_OPERATIVA_EVENTO.md](CHECKLIST_OPERATIVA_EVENTO.md). La verificación automática comprueba dependencias, modelo y micrófonos sin captar audio; las pruebas presenciales de cada MP3, salida de sonido, Vosk y Stream Deck siguen siendo obligatorias.

## Empaquetado Windows

Con el entorno virtual instalado, ejecute:

```powershell
.\build_windows_onedir.ps1
```

La candidata queda en `dist\AudioColacionAulaMagna\AudioColacionAulaMagna.exe`. Distribuya la carpeta completa: contiene el tema institucional, logo, modelo Vosk y dependencias de audio. Consulte [MANUAL_OPERADOR.md](MANUAL_OPERADOR.md) y [CHECKLIST_EVENTO.md](CHECKLIST_EVENTO.md) antes del evento.
