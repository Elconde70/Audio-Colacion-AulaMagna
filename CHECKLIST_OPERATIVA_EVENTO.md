# Checklist operativo — Colación Aula Magna

Usar este documento junto con `python -m src.core.preflight` desde el entorno virtual. La verificación automática no reproduce canciones ni toma el micrófono: las pruebas de audio se confirman presencialmente.

## Antes de cargar el evento

- [ ] Ejecutar `\.venv\Scripts\python.exe -m src.core.preflight` y resolver todos los elementos `ERROR`.
- [ ] Conectar la laptop al cargador y comprobar que conserva carga.
- [ ] Desactivar suspensión y apagado automático de pantalla.
- [ ] Pausar Windows Update y desactivar notificaciones.
- [ ] Cerrar Teams, Outlook, WhatsApp, navegadores y cualquier reproductor de audio.
- [ ] Desactivar el ahorro de energía USB si se utilizará Jabra o Stream Deck.
- [ ] Tener VLC disponible como reproductor alternativo.

## Prueba de reproducción

- [ ] Abrir o preparar la carpeta portable del evento desde **Abrir evento**.
- [ ] Verificar que cada MP3 tenga estado `PREPARADA` y que el resumen no muestre errores.
- [ ] Probar cada canción y confirmar que reproduce el archivo correcto.
- [ ] Probar Play repetido: no debe haber dos audios simultáneos.
- [ ] Probar Stop por canción y **DETENER TODO**.
- [ ] Probar **EMERGENCIA** y luego **Restablecer sistema**.
- [ ] Confirmar volumen general y salida física al Aula Magna.

## Prueba de Vosk e IA

- [ ] Conectar Jabra Speak 510 o seleccionar el micrófono de la laptop.
- [ ] Pulsar **Recargar** y verificar que el dispositivo aparece.
- [ ] Activar IA, iniciar escucha y verificar texto parcial/final en “Última frase”.
- [ ] Probar un trigger en Modo Supervisado: debe parpadear Play, sin reproducir audio.
- [ ] Probar confirmación manual de Play.
- [ ] Si se usará Modo Automático, probar solo con una canción no crítica: IA debe detenerse antes del audio y exigir rearme.
- [ ] Si se usará Modo Secuencial, verificar **Armar siguiente** y **Volver**.

## Respaldo y cierre

- [ ] Probar atajos o botones del Stream Deck: canción, Stop General y Emergencia.
- [ ] Copiar la carpeta portable del evento y `models/vosk-es/` a un pendrive.
- [ ] Confirmar que `configuracion.json`, `canciones/` y `logs/` están presentes.
- [ ] Guardar una copia del log final si se realizaron pruebas.

## Resultado

Fecha: __________  Operador: __________  Aula/Salida: __________

Observaciones y acciones pendientes:

____________________________________________________________________________
