# Plan de desarrollo por fases
## Sistema de reproducción musical para Colación de Grado - Aula Magna UTN Haedo

**Ruta de trabajo prevista:**  
`D:\Desarrollo\Audio-Colacion-AulaMagna`

**Nombre sugerido del documento:**  
`PLAN_DESARROLLO.md`

**Objetivo general:**  
Desarrollar una aplicación de escritorio para Windows 11 que permita reproducir archivos `.mp3` de forma manual y, en fases posteriores, dispararlos mediante reconocimiento de voz en tiempo real con Vosk.

La prioridad absoluta es garantizar que cada canción pueda seleccionarse, identificarse y reproducirse correctamente mediante Play, sin superposición de audios y con controles de Stop y Emergencia confiables.

---

# 1. Principios del proyecto

1. El sistema debe funcionar completamente de forma local.
2. La reproducción manual debe funcionar aunque la inteligencia artificial esté deshabilitada.
3. Solo una canción puede reproducirse a la vez.
4. La interfaz debe ser clara, sencilla y segura para un operador durante una ceremonia.
5. Las funciones avanzadas deben agregarse como módulos independientes.
6. La inteligencia artificial nunca debe bloquear el funcionamiento manual.
7. El botón de Emergencia debe tener prioridad sobre cualquier otro proceso.
8. La aplicación debe utilizar la identidad visual institucional de UTN Haedo.
9. La carpeta `utn_haedo_app_theme` será la fuente oficial de colores, estilos, iconos y logotipos.
10. Dentro de la paleta institucional se priorizarán los tonos claros, suaves y pasteles.

---

# 2. Stack tecnológico

## Lenguaje

- Python 3.11 o superior.

## Interfaz gráfica

Preferencia inicial:

- `CustomTkinter`.

Alternativa:

- `Tkinter` estándar.

## Reproducción de audio

Opción recomendada:

- `python-vlc`.

Dependencia externa:

- VLC Media Player instalado o librerías VLC incluidas en la distribución.

## Reconocimiento de voz

- Vosk.
- Modelo de idioma español.
- `sounddevice` para captura del micrófono.

## Persistencia

- Archivos JSON para configuraciones.
- Archivos de texto o `.log` para registros.

## Empaquetado

- PyInstaller.
- Distribución inicial recomendada: `onedir`.

---

# 3. Estructura sugerida del proyecto

```text
D:\Desarrollo\Audio-Colacion-AulaMagna
│
├── app.py
├── requirements.txt
├── PLAN_DESARROLLO.md
├── README.md
├── config/
│   ├── app_config.json
│   └── event_config.json
├── assets/
│   ├── icons/
│   └── logos/
├── utn_haedo_app_theme/
├── audio/
│   └── eventos/
├── models/
│   └── vosk-es/
├── logs/
├── src/
│   ├── __init__.py
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── song_row.py
│   │   ├── status_panel.py
│   │   └── theme.py
│   ├── audio/
│   │   ├── player.py
│   │   └── audio_validator.py
│   ├── speech/
│   │   ├── vosk_listener.py
│   │   ├── trigger_matcher.py
│   │   └── text_normalizer.py
│   ├── core/
│   │   ├── state_machine.py
│   │   ├── event_manager.py
│   │   └── emergency_manager.py
│   ├── storage/
│   │   ├── config_repository.py
│   │   └── log_service.py
│   └── integrations/
│       └── hotkeys.py
└── tests/
    ├── test_audio_player.py
    ├── test_config_repository.py
    ├── test_trigger_matcher.py
    └── test_state_machine.py
```

---

# 4. Fase 0 - Preparación del proyecto

## Objetivo

Crear una base ordenada y verificable antes de desarrollar funciones.

## Tareas

1. Crear la carpeta del proyecto.
2. Crear entorno virtual.
3. Crear archivo `requirements.txt`.
4. Crear estructura de carpetas.
5. Revisar la carpeta `utn_haedo_app_theme`.
6. Identificar:
   - Colores institucionales.
   - Tonos claros y pasteles.
   - Tipografías.
   - Logotipos.
   - Iconos.
   - Bordes.
   - Espaciados.
7. Crear un módulo central `theme.py`.
8. Evitar colores escritos directamente en cada componente.
9. Crear una ventana mínima para comprobar el tema.

## Criterio de aceptación

- El proyecto inicia sin errores.
- Existe una ventana básica.
- El tema institucional se carga desde un único módulo.
- La interfaz usa colores claros o pasteles de la paleta institucional.

---

# 5. Fase 1 - Reproductor manual mínimo funcional

## Prioridad

**Máxima.**

Esta fase debe completarse antes de incorporar Vosk, triggers o Stream Deck.

## Objetivo

Permitir que el operador reproduzca manualmente todas las canciones del acto.

## Funciones

### 5.1 Cantidad de canciones

En la parte superior de la aplicación:

```text
Cantidad de canciones: [ 8 ]
[ Generar filas ]
```

Reglas:

- Mínimo: 1.
- Máximo inicial recomendado: 30.
- La cantidad de filas se genera dinámicamente.

### 5.2 Estructura de cada fila

Cada fila debe contener:

1. Botón con número de canción.
2. Texto con el nombre del archivo.
3. Botón Abrir.
4. Botón Play.
5. Botón Stop.
6. Indicador de estado.

Ejemplo:

```text
[ 1 ]  Himno Nacional Argentino.mp3  [ Abrir ] [ Play ] [ Stop ]  PREPARADA
```

### 5.3 Selección de archivo

Antes de seleccionar:

```text
Canción no seleccionada
```

Al pulsar Abrir:

1. Abrir selector de archivos.
2. Filtrar por `.mp3`.
3. Guardar la ruta completa.
4. Mostrar solo el nombre del archivo.
5. Habilitar Play.
6. Guardar automáticamente la configuración.

### 5.4 Comportamiento de Play

Cuando el operador pulse Play:

1. Deshabilitar temporalmente el botón para evitar doble pulsación.
2. Verificar que el archivo existe.
3. Detener cualquier audio que esté reproduciéndose.
4. Cargar el archivo seleccionado.
5. Iniciar la reproducción.
6. Cambiar el estado de la fila a `REPRODUCIENDO`.
7. Destacar visualmente la fila.
8. Registrar la acción.
9. Mantener habilitado Stop.
10. Rehabilitar Play después del intervalo de seguridad.

### 5.5 Comportamiento de Stop

Al pulsar Stop:

1. Detener la canción.
2. Cambiar el estado a `DETENIDA`.
3. Registrar la acción.
4. No iniciar ninguna otra canción automáticamente.

### 5.6 Stop General

Debe existir un botón general:

```text
[ DETENER TODO ]
```

Debe detener cualquier reproducción sin activar el modo Emergencia.

### 5.7 Emergencia

Debe existir un botón grande y claramente visible:

```text
[ EMERGENCIA ]
```

En esta primera fase debe:

1. Detener inmediatamente cualquier audio.
2. Bloquear temporalmente nuevas reproducciones.
3. Cambiar el estado general a `EMERGENCIA`.
4. Requerir una acción manual para restablecer.

### 5.8 Volumen general

Agregar:

- Slider de volumen.
- Valor porcentual.
- Rango: 0 a 100.
- Valor inicial sugerido: 80.

### 5.9 Reproducción única

Regla obligatoria:

- Nunca pueden reproducirse dos canciones simultáneamente.

Debe existir una única instancia central del reproductor o un controlador que garantice exclusión mutua.

## Estados de fila

- `SIN_ARCHIVO`
- `PREPARADA`
- `REPRODUCIENDO`
- `DETENIDA`
- `ERROR`

## Criterios de aceptación

1. Se puede generar cualquier cantidad de filas dentro del límite.
2. Cada fila permite seleccionar un MP3 distinto.
3. El nombre del archivo se muestra correctamente.
4. Play inicia el archivo correcto.
5. Stop detiene el archivo correcto.
6. Stop General detiene cualquier reproducción.
7. Emergencia detiene inmediatamente el audio.
8. Nunca se reproducen dos archivos simultáneamente.
9. Play está deshabilitado si no hay archivo.
10. La interfaz mantiene el tema institucional.

---

# 6. Fase 2 - Guardado, recuperación y validación

## Prioridad

Alta.

## Objetivo

Evitar reconfigurar el evento cada vez que se inicia la aplicación.

## Funciones

### 6.1 Guardado automático

Guardar en JSON:

- Nombre del evento.
- Cantidad de canciones.
- Número de fila.
- Ruta completa del MP3.
- Nombre visible.
- Volumen general.
- Estado de activación futura de IA.
- Trigger futuro.

### 6.2 Recuperación

Al iniciar:

1. Leer el archivo de configuración.
2. Reconstruir las filas.
3. Cargar nombres y rutas.
4. Verificar existencia de los archivos.
5. Marcar errores si una ruta ya no existe.

### 6.3 Validación inicial

Al abrir una configuración:

- Verificar archivo existente.
- Verificar extensión.
- Intentar cargar el MP3.
- Verificar duración válida.
- Mostrar resumen general.

Ejemplo:

```text
8 canciones verificadas
8 archivos disponibles
0 errores
```

## Criterios de aceptación

- La configuración sobrevive al cierre y reinicio.
- Si falta un archivo, la aplicación lo informa.
- La aplicación no se cierra por una ruta inválida.
- Los errores aparecen por fila.

---

# 7. Fase 3 - Seguridad operativa

## Prioridad

Alta, después del reproductor manual.

## Objetivo

Reducir errores durante la ceremonia.

## Funciones

### 7.1 Protección contra doble clic

- Bloqueo temporal de Play.
- Intervalo sugerido: 1 segundo.
- No permitir múltiples eventos de reproducción simultáneos.

### 7.2 Protección contra cierre accidental

Al cerrar:

```text
Hay un evento activo.
¿Desea cerrar la aplicación?
```

### 7.3 Modo pantalla completa

- Opción para maximizar.
- Opción para mantener la ventana siempre visible.
- Escape debe salir del modo pantalla completa, no cerrar el programa.

### 7.4 Registro de actividad

Registrar:

- Inicio de aplicación.
- Archivo seleccionado.
- Play.
- Stop.
- Stop General.
- Emergencia.
- Errores.
- Restablecimiento.

### 7.5 Botón Restablecer

Después de Emergencia:

```text
[ RESTABLECER SISTEMA ]
```

Debe:

1. Limpiar el estado de emergencia.
2. Verificar que no haya audio en reproducción.
3. Volver al estado manual seguro.

## Criterios de aceptación

- No hay reproducciones dobles por pulsaciones repetidas.
- La aplicación no se cierra accidentalmente.
- El log registra las operaciones principales.
- La salida de Emergencia requiere acción manual.

---

# 8. Fase 4 - Gestión local de archivos del evento

## Prioridad

Media-alta.

## Objetivo

Evitar depender de archivos dispersos en el escritorio, Descargas, OneDrive o pendrives.

## Funciones

Al seleccionar una canción, ofrecer:

```text
Copiar archivo a la carpeta del evento
```

Estructura sugerida:

```text
audio/
└── eventos/
    └── Colacion_2026-06-26/
        ├── canciones/
        │   ├── 01_Himno_Nacional.mp3
        │   ├── 02_Entrada_Autoridades.mp3
        │   └── 03_Entrega_Diplomas.mp3
        ├── configuracion.json
        └── logs/
```

## Reglas

- Copiar, no mover.
- Mantener numeración.
- Evitar nombres duplicados.
- Sanitizar nombres de archivo.
- Guardar rutas relativas cuando sea posible.

## Criterios de aceptación

- La carpeta del evento puede copiarse completa a otra computadora.
- La aplicación encuentra los audios usando rutas locales del evento.
- No depende de OneDrive ni de una unidad extraíble.

---

# 9. Fase 5 - Stream Deck mediante atajos

## Prioridad

Media.

## Objetivo

Permitir control físico de respaldo.

## Funciones

Atajos sugeridos:

```text
Ctrl + 1        Canción 1
Ctrl + 2        Canción 2
Ctrl + 3        Canción 3
Ctrl + 4        Canción 4
Ctrl + 5        Canción 5
Ctrl + 6        Canción 6
Ctrl + 7        Canción 7
Ctrl + 8        Canción 8
Ctrl + 9        Canción 9
Ctrl + 0        Canción 10
Ctrl + Shift + S    Stop General
Ctrl + Shift + E    Emergencia
Ctrl + Shift + R    Restablecer
```

## Reglas

- Los atajos deben funcionar aunque la aplicación no tenga el foco, si es posible.
- Emergencia siempre debe responder.
- Cada atajo debe respetar las mismas validaciones que los botones.

## Criterios de aceptación

- Los botones del Stream Deck ejecutan la canción correcta.
- Stop General funciona desde el Stream Deck.
- Emergencia funciona desde el Stream Deck.

---

# 10. Fase 6 - Preparación de la interfaz para IA

## Prioridad

Media, posterior al reproductor estable.

## Objetivo

Agregar los controles visuales necesarios sin activar todavía la reproducción automática.

## Elementos por fila

1. Check:
   ```text
   Activar por IA
   ```

2. Campo:
   ```text
   Frase trigger
   ```

3. Estado:
   ```text
   IA DESHABILITADA
   PREPARADA
   ESPERANDO TRIGGER
   TRIGGER DETECTADO
   EJECUTADA
   ```

4. Indicador verde parpadeante:
   - Solo cuando la fila está habilitada.
   - Solo cuando tiene archivo válido.
   - Solo cuando tiene trigger.
   - Solo cuando el sistema está escuchando.

## Controles generales

- Activar IA.
- Desactivar IA.
- Modo Manual.
- Modo Supervisado.
- Modo Automático.
- Última frase reconocida.

## Criterios de aceptación

- Los controles se muestran sin afectar el modo manual.
- El check y el trigger se guardan en configuración.
- La reproducción manual continúa funcionando aunque la IA falle.

---

# 11. Fase 7 - Instalación y configuración de Vosk

## Prioridad

Posterior al reproductor manual.

## Objetivo

Escuchar y transcribir la voz de la locutora en tiempo real.

## Dependencias

```bash
pip install vosk sounddevice
```

## Tareas

1. Descargar un modelo Vosk en español.
2. Guardarlo dentro de:
   ```text
   models/vosk-es/
   ```
3. Detectar micrófonos disponibles.
4. Mostrar una lista de dispositivos.
5. Permitir seleccionar:
   - Jabra Speak 510.
   - Micrófono de la laptop.
6. Obtener frecuencia de muestreo.
7. Capturar bloques de audio.
8. Mostrar resultados parciales.
9. Mostrar resultados finales.
10. Ejecutar Vosk en un hilo separado.
11. Evitar bloquear la interfaz.
12. Poder iniciar y detener la escucha.

## Flujo

```text
Micrófono
    ↓
sounddevice
    ↓
Vosk
    ↓
Texto parcial o final
    ↓
Normalización
    ↓
Comparación con triggers
```

## Reglas

- La interfaz nunca debe congelarse.
- La escucha debe poder detenerse inmediatamente.
- Vosk no debe controlar directamente el reproductor desde su hilo.
- Debe enviar eventos seguros al hilo principal.

## Criterios de aceptación

- Vosk muestra texto en tiempo real.
- La interfaz sigue respondiendo.
- Se puede cambiar de micrófono.
- Se puede detener la escucha.
- Funciona sin Internet.

---

# 12. Fase 8 - Normalización y detección de triggers

## Prioridad

Posterior a Vosk.

## Objetivo

Detectar frases configuradas de manera predecible.

## Normalización

Aplicar a texto reconocido y trigger:

- Minúsculas.
- Eliminación de tildes.
- Eliminación de puntuación.
- Espacios simples.
- Comparación por frase contenida.

Ejemplo:

```text
Texto reconocido:
Invitamos a escuchar el Himno Nacional Argentino.

Texto normalizado:
invitamos a escuchar el himno nacional argentino

Trigger:
himno nacional argentino
```

## Primera estrategia

- Coincidencia literal normalizada.
- No utilizar reconocimiento semántico en la primera versión.

## Recomendaciones para triggers

Buenos:

```text
himno nacional argentino
procederemos a la entrega de diplomas
recibimos a las autoridades presentes
```

Evitar:

```text
ahora
música
autoridades
bienvenidos
```

## Criterios de aceptación

- Los triggers detectan frases completas.
- No distingue entre mayúsculas y minúsculas.
- No falla por tildes.
- No dispara palabras aisladas no configuradas.

---

# 13. Fase 9 - Modo IA supervisada

## Prioridad

Antes de la automatización total.

## Objetivo

Permitir que Vosk detecte el trigger, pero que el operador confirme el Play.

## Comportamiento

Cuando se detecta un trigger:

1. Marcar la fila.
2. Mostrar:
   ```text
   TRIGGER DETECTADO
   ```
3. Hacer parpadear el botón Play.
4. Mostrar la frase reconocida.
5. No reproducir automáticamente.
6. Esperar confirmación manual.

## Ventaja

Permite probar Vosk en un evento real sin entregar el control total a la IA.

## Criterios de aceptación

- La detección no inicia audio.
- El operador confirma manualmente.
- El trigger detectado queda registrado.
- La fila correcta queda destacada.

---

# 14. Fase 10 - Modo IA automático

## Prioridad

Posterior a pruebas suficientes del modo supervisado.

## Objetivo

Disparar automáticamente la canción correcta.

## Comportamiento

1. Detectar trigger completo.
2. Verificar que la canción esté armada.
3. Desactivar Vosk antes de reproducir.
4. Vaciar el búfer.
5. Detener cualquier audio anterior.
6. Ejecutar Play.
7. Marcar la canción como ejecutada.
8. Mantener la IA desactivada al finalizar.
9. Requerir reactivación manual.

## Protección contra repetición

Cada canción tendrá estados:

- `PENDIENTE`
- `ARMADA`
- `EJECUTADA`
- `BLOQUEADA`
- `REARMADA`

No debe volver a dispararse hasta ser rearmada.

## Criterios de aceptación

- Un trigger ejecuta solo una canción.
- No se repite automáticamente.
- La IA se detiene antes del audio.
- La IA no se reactiva por sí sola.
- El modo manual siempre tiene prioridad.

---

# 15. Fase 11 - Modo secuencial

## Prioridad

Alta dentro de la automatización.

## Objetivo

Reducir disparos incorrectos.

## Comportamiento

Solo una canción puede estar armada.

Ejemplo:

```text
Canción 1: EJECUTADA
Canción 2: ARMADA
Canción 3: BLOQUEADA
Canción 4: BLOQUEADA
```

Después de ejecutar la canción 2:

```text
Canción 2: EJECUTADA
Canción 3: PREPARADA
```

La IA no se reactivará automáticamente. El operador decide cuándo continuar.

## Criterios de aceptación

- Solo una canción responde a triggers.
- Las canciones futuras permanecen bloqueadas.
- El operador puede avanzar o retroceder manualmente.

---

# 16. Fase 12 - Pruebas y preparación del evento

## Pruebas obligatorias

### Reproducción

- Todas las canciones reproducen.
- Cada Play ejecuta el archivo correcto.
- Stop responde inmediatamente.
- Stop General responde inmediatamente.
- Emergencia responde inmediatamente.
- No hay superposición.

### Persistencia

- La configuración se guarda.
- La configuración se recupera.
- Las rutas se validan.

### Vosk

- Detecta el Jabra.
- Detecta el micrófono de la laptop.
- Muestra texto parcial.
- Muestra texto final.
- Detecta triggers.
- Puede detenerse.

### Seguridad

- Doble clic no inicia dos reproducciones.
- No puede cerrarse accidentalmente.
- Emergencia detiene todo.
- La IA no escucha durante la reproducción.

### Windows

Antes del evento:

1. Conectar la laptop al cargador.
2. Desactivar suspensión.
3. Desactivar apagado automático de pantalla.
4. Pausar Windows Update.
5. Desactivar notificaciones.
6. Cerrar Teams, Outlook, WhatsApp y navegadores.
7. Verificar salida de audio.
8. Verificar micrófono.
9. Desactivar ahorro de energía USB.
10. Probar Stream Deck.
11. Probar cada MP3.
12. Llevar copia en pendrive.
13. Tener VLC preparado como reproductor alternativo.

---

# 17. Funciones que quedan para el final

Estas funciones no deben retrasar el primer desarrollo funcional:

- Fade in.
- Fade out.
- Volumen por canción.
- Normalización automática de audio.
- Ecualizador.
- Control desde celular.
- Panel web.
- Control remoto.
- Plugin propio para Stream Deck.
- Reconocimiento semántico.
- Whisper como motor alternativo.
- Transcripción completa del evento.
- Estadísticas.
- Historial avanzado.
- Varias salidas de audio.
- Programación por horarios.
- Forma de onda.
- Sincronización en red.
- Varias computadoras.

---

# 18. Orden definitivo de implementación

## Bloque obligatorio inicial

1. Tema institucional.
2. Generación de filas.
3. Selección de MP3.
4. Play.
5. Stop.
6. Stop General.
7. Emergencia.
8. Reproducción única.
9. Volumen general.
10. Estado visual.
11. Guardado.
12. Recuperación.
13. Validación.

## Bloque de seguridad

14. Protección contra doble clic.
15. Confirmación de cierre.
16. Logs.
17. Copia local de canciones.
18. Stream Deck.

## Bloque de IA supervisada

19. Controles de IA.
20. Instalación de Vosk.
21. Selección de micrófono.
22. Transcripción en tiempo real.
23. Normalización.
24. Detección de triggers.
25. Modo supervisado.

## Bloque de IA automática

26. Disparo automático.
27. Bloqueo de repetición.
28. Limpieza de búfer.
29. Modo secuencial.
30. Rearmado.

## Bloque final

31. Fundidos.
32. Volumen por canción.
33. Control remoto.
34. Whisper.
35. Mejoras avanzadas.

---

# 19. Definición de versión inicial

## Versión 0.1 - Reproductor manual

Debe incluir:

- Filas dinámicas.
- Selección de MP3.
- Play.
- Stop.
- Stop General.
- Emergencia.
- Volumen.
- Tema institucional.
- Una sola canción simultánea.
- Guardado básico.

## Versión 0.2 - Seguridad

- Validaciones.
- Logs.
- Protección de cierre.
- Protección contra doble clic.
- Copia local de archivos.
- Stream Deck.

## Versión 0.3 - IA supervisada

- Vosk.
- Micrófono.
- Texto reconocido.
- Triggers.
- Aviso visual.
- Confirmación del operador.

## Versión 0.4 - IA automática

- Disparo automático.
- Estados de armado.
- Bloqueo de repetición.
- Modo secuencial.
- Rearmado.

---

# 20. Reglas de codificación para Codex

1. Separar interfaz, audio, IA y persistencia.
2. No colocar toda la aplicación en un único archivo.
3. Usar clases pequeñas y responsabilidades claras.
4. Manejar excepciones.
5. Registrar errores.
6. No bloquear el hilo principal.
7. Vosk debe ejecutarse en un hilo o worker independiente.
8. El reproductor debe ser un servicio central.
9. No permitir múltiples instancias de audio.
10. No escribir rutas absolutas en el código.
11. Usar configuración externa.
12. Usar `pathlib`.
13. Incorporar type hints.
14. Agregar comentarios donde haya decisiones operativas importantes.
15. Crear pruebas unitarias para:
    - Normalización.
    - Triggers.
    - Persistencia.
    - Máquina de estados.
16. Mantener el modo manual independiente de Vosk.
17. Emergencia debe funcionar aunque la IA falle.
18. La interfaz debe ser utilizable con mouse y Stream Deck.
19. Los errores deben mostrarse sin cerrar la aplicación.
20. Priorizar estabilidad sobre efectos visuales.

---

# 21. Primera tarea para Codex

Codex debe comenzar únicamente con la Fase 0 y la Fase 1.

## Entregable inicial

Una aplicación que:

1. Inicie en Windows 11.
2. Cargue el tema institucional.
3. Permita elegir la cantidad de canciones.
4. Genere filas.
5. Permita seleccionar MP3.
6. Muestre el nombre.
7. Reproduzca con Play.
8. Detenga con Stop.
9. Detenga todo con Stop General.
10. Detenga todo con Emergencia.
11. Impida dos reproducciones simultáneas.
12. Permita controlar el volumen.

No incorporar Vosk hasta que este bloque esté validado.

---

# 22. Criterio principal de éxito

El sistema se considera funcional cuando el operador puede ejecutar cada canción manualmente, sin retrasos apreciables, sin superposición y con capacidad inmediata de detener el audio.

La automatización por voz se agregará después como un módulo independiente y supervisado.
