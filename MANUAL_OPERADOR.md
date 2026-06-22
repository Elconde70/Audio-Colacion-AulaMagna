# Manual del operador — Audio Colación Aula Magna

## Inicio

1. Conecte laptop, salida de audio y, si se usará, Jabra Speak 510 y Stream Deck.
2. Ejecute `AudioColacionAulaMagna.exe` desde la carpeta entregada. No copie solo el `.exe`: mantenga toda la carpeta `AudioColacionAulaMagna`.
3. Revise el estado superior. Si aparece un error de audio, confirme la salida de Windows antes de continuar.

## Carga del evento

1. Pulse **Abrir evento**.
2. Seleccione `configuracion.json` dentro de la carpeta portable del evento.
3. Compruebe que todas las canciones requeridas indiquen `PREPARADA`.
4. Use **Verificar audios** antes de la ceremonia. Una fila `ERROR` no debe reproducirse hasta corregir su archivo.

## Micrófono y Vosk

1. Pulse **Recargar** en “Micrófono Vosk”.
2. Seleccione Jabra Speak 510 o el micrófono de la laptop. La elección queda guardada.
3. Pulse **Activar IA** y luego **Iniciar escucha**.
4. Compruebe texto en “Última frase”. Pulse **Detener escucha** al terminar la prueba.

## Reproducción manual

1. Use **Abrir MP3** para cargar una canción si no vino en el evento.
2. Pulse **Play** en la fila correspondiente. El sistema detiene la canción anterior antes de iniciar otra.
3. Use **Stop** en la fila activa para detenerla.
4. El volumen general controla la salida de todas las canciones.

## IA

- **Modo Manual:** el operador controla Play; las canciones nunca se inician solas.
- **Modo Supervisado:** un trigger hace parpadear Play. Pulse ese botón para confirmar.
- **Modo Automático:** solo para una prueba validada. Al detectar un trigger, Vosk se detiene, se reproduce una canción y IA queda desactivada. Use **Rearmar** y active IA manualmente para otra ejecución.
- **Modo Secuencial:** use **Armar siguiente** o **Volver** para decidir la única canción que puede responder.

## Stop General y Emergencia

- **DETENER TODO:** corta la reproducción actual y mantiene el sistema listo.
- **EMERGENCIA:** corta audio, escucha y triggers; bloquea Play y desactiva IA.
- **Restablecer sistema:** se habilita tras Emergencia. Confirme que no haya audio, pulse el botón y luego active IA manualmente solo si corresponde.

## Ante una falla

1. Pulse **EMERGENCIA** si hay audio incorrecto o comportamiento inesperado.
2. Use VLC como respaldo mientras se revisa el problema.
3. Verifique cables, salida de Windows y archivo MP3; no reinicie IA automáticamente.
4. Si falta un MP3, cárguelo de nuevo o use la copia de la carpeta portable/pendrive.
5. Guarde o consulte `logs/actividad.log` para identificar la última acción.
