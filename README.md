# Audio Colación — Aula Magna UTN Haedo

Reproductor manual local para ceremonias de colación. La versión actual cubre las fases 0 a 3: selección y validación de MP3, recuperación de la preparación, reproducción única, controles de detención, emergencia y seguridad operativa.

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

## Estructura

- `src/ui/`: ventana, filas y adaptación del tema institucional.
- `src/audio/`: servicio central de audio basado en un único canal de `pygame`.
- `src/core/`: estados compartidos de la aplicación.
- `src/storage/`: guardado básico y atómico de la preparación actual.
- `utn_haedo_app_theme/`: fuente institucional de paleta y logotipo, conservada sin cambios.

## Verificación

```powershell
python -m unittest discover -s tests -v
```
