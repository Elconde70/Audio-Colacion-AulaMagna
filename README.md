# Audio Colación — Aula Magna UTN Haedo

Reproductor manual local para ceremonias de colación. Esta primera versión cubre exclusivamente las fases 0 y 1: selección de MP3, filas dinámicas, reproducción única, controles de detención, emergencia y volumen general.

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

La selección se guarda automáticamente en `config/app_config.json`. La recuperación y validación de esa configuración al reiniciar corresponden a la Fase 2 y todavía no se activan.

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
