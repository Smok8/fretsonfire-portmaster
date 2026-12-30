# Cómo se hizo Frets on Fire ORIGINAL v1.0.6

Documento técnico para reproducir el port. Solo va en el pack git,
nunca en el zip jugable.

## Qué pidió Smok y qué se descartó

El 2026-12-30 Smok pidió Frets on Fire para PortMaster. Primero se
le entregó un motor nuevo compatible con sus canciones y lo rechazó
con razón: «quiero jugar el original, no un motor nuevo». Este
paquete es el juego original.

## Base elegida

- Original clásico 1.3.110 (2008): Python 2 + PyOpenGL de escritorio.
  No entra en el runtime de la consola.
- FoFiX: fork con módulos nativos C/Cython, ffmpeg y SDL 1.2, sin
  release estable desde 3.123 (2021). Descartado.
- **Revival `sildur/fretsonfire` 1.6.1** (PyPI `fretsonfire`, sdist
  SHA-256 `9f2091e947d8662cc854f4890536e3a7bb26d95fcfb53129ebea0f808804b28f`):
  el mismo código de Unreal Voodoo portado a Python 3 por su autor
  original. GPL-2.0+. Trae la traducción al español del juego.
- Se retiraron las 3 canciones incluidas y el tutorial: su licencia
  prohíbe redistribuirlas fuera del ejecutable. En su lugar van 8
  canciones libres de Debian (Muldjord CC BY-SA 3.0, Sectoid MIT).

## Ruta en la consola

Runtime Ren'Py de PortMaster (`renpy_8.3.4`): Python 3.12 +
pygame_sdl2. Ese runtime no trae `pygame.font` ni `pygame.mixer`, ni
numpy, ni Pillow, ni skia, y Python 3.12 ya no trae `asyncore`.
Todo eso lo da `compat.py` sin tocar la lógica del juego:

- `pygame.font`: fuente bitmap pre-renderizada en el host desde las
  .ttf originales (`default`/`title`/`international` a 22 y 108 px,
  los dos únicos tamaños que usa `Data.py`), datos en
  `fuente_datos.py`. Ojo: `SysFont` debe devolver la internacional,
  porque la `default` no tiene la é y «Créditos» salía con cuadro.
- `pygame.mixer`: SDL2_mixer directo por ctypes, buscando la librería
  dentro del runtime Ren'Py (`FOF_RENPY`). Dos trampas reales:
  sin `restype = c_void_p`, ctypes trunca el puntero de
  `Mix_LoadMUS` a int y segfaulta en 64 bits; y `get_pos` no puede
  devolver -1, porque `Song.getPosition` lo usa para mover las
  notas, así que hay reloj propio con pausas descontadas y callback
  `Mix_HookMusicFinished` para el evento de fin.
- `numpy`: solo es caché de vértices/colores float32 para
  `glVertexPointer`/`glColorPointer`. Sustituto ctypes con handler
  registrado en PyOpenGL; `numpy.array(x, dtype)` lanza ImportError
  a propósito para que PyOpenGL caiga a sus handlers ctypes.
- `PIL`: decodificador PNG propio con zlib (tipos 0/2/3/4/6,
  filtros 0-4, paleta/tRNS; sin Adam7). El `tobytes` debe honrar el
  stride -1 o las texturas salen del revés.
- `asyncore`: implementación real mínima con select, porque el juego
  lo usa hasta en solitario (servidor local en localhost:12345).
  Un stub vacío rompía al pulsar Jugar.
- `OpenGL.GLU`: gluPerspective/gluLookAt/gluOrtho2D en Python puro y
  gluBuild2DMipmaps vía glGenerateMipmap. Sin libGLU no hay segunda
  instancia GL que desincronizar.
- SVG: skia no existe en la consola; todos los SVG traen PNG hermano
  y `Svg.py` lo usa redimensionado al tamaño pedido. `glow`,
  `loading` y `neck` se re-rasterizaron en el host porque su PNG
  hermano era más pequeño que el dibujo.

## OpenGL fijo sobre Mali

El juego dibuja con OpenGL 1.x de función fija. La Mali solo habla
GLES, así que entra gl4es (los `libGL.so.1`/`libEGL.so.1` aarch64 ya
probados en Frogatto), con las lecciones de aquel port:

- `gl4es.aarch64` **fuera** de `LD_LIBRARY_PATH`, o gl4es encuentra
  su propio EGL envoltorio y se llama a sí mismo hasta segfault.
- SDL y PyOpenGL reciben gl4es por ruta absoluta
  (`SDL_VIDEO_GL_DRIVER`, `SDL_VIDEO_EGL_DRIVER`, `FOF_LIBGL`,
  `FOF_LIBEGL` en el cargador parcheado de PyOpenGL 3.1.7 vendored,
  sin acelerador: `PYOPENGL_USE_ACCELERATE=0`).
- `main.py` precarga gl4es con `RTLD_GLOBAL` para una sola instancia.
- Knulli: `LIBGL_FB=2` + `SDL_VIDEODRIVER=mali` forzados, sin fiarse
  de la detección libgl. `LIBGL_EGL`/`LIBGL_GLES` apuntan al EGL/GLES
  reales del firmware buscados en rutas del sistema.
- Contexto: perfil ES 2.0 pedido con valores numéricos SDL_GLattr
  (21→4, 17→2, 18→0) en `Video.py` si `FOF_GLES`, porque
  pygame_sdl2 recortado puede no exponer las constantes y pedir
  compatibilidad de escritorio repite el fallo de Frogatto.
- Al contrario que en el Trivial 2D, aquí **no** va
  `PYGAME_SDL2_AVOID_GL`: queremos la ventana OpenGL.
- Atlas de glifos limitado a 1024 px para no pedir texturas enormes
  a la Mali.

## Controles

Índices crudos resueltos en cada arranque desde
`SDL_GAMECONTROLLERCONFIG` por `actualizar_controles.py`, que siembra
`conf/.fretsonfire/fretsonfire.ini` (español, 640x480, pantalla
completa, sin multisample, 60 fps, nombre Smok, dificultad Fácil) y
reescribe solo las teclas. Trampa: `highpriority` debe ir a False o
el bucle de temporización mata de hambre a los hilos de carga.

Reparto físico: trastes **L1, X, Y, B, R1**, rasgueo **R2/L2**,
cruceta menús, **B** confirma (parche mínimo: los menús originales
confirman también con KEY4, que es B), **A** vuelve/pausa y **Start**
se traduce a Escape en `main.py` para pausar. La cruceta de
pygame_sdl2 llega como entero de bits y `Input.py` lo convierte a
tupla. Sin gptokeyb; salida desde el menú Salir, Select+Start sin
verificar y sin prometer.

Parches al código original, todos en el parche del pack git: menús
confirmar con B y navegar solo con cruceta, fuera la entrada
Tutorial, atlas 1024, cruceta por bits y `event.joy`/`unicode`
defensivos, SVG sin skia, atributos GL numéricos/perfil ES y
limpieza de texturas con id entero sin numpy.

## Verificación en host

Con `FOF_FORCE_SHIMS=1` (las piezas exactas de la consola forzadas:
sin font/mixer, cruceta por bits, audio SDL2_mixer) y teclas
inyectadas por `herramientas/prueba_host.py` bajo Xvfb: menú en
español con logo y guitarrista originales, Jugar, lista de canciones
con preescucha, dificultad, partida con escenario/mástil/trastes
originales, cuenta atrás «¡Prepárate!», pausa y vuelta. Capturas
revisadas visualmente.

Lo que el host **no** prueba: el contexto GLES que crea el SDL del
runtime Ren'Py con gl4es en la Mali, el rendimiento de PyOpenGL por
ctypes en el H700, que SDL2_mixer del runtime suene por los altavoces
y la sincronía fina audio/notas. Eso solo lo confirma Smok en su
RG40XX H; el primer `log.txt` trae driver SDL, renderer GL y
librerías mapeadas para separar los fallos. ROCKNIX sin probar.

## Empaquetado

Zip completo para autoinstall con metadatos en raíz, `port.json`
`"version": 4`, runtime `renpy_8.3.4.squashfs`, cover y screenshot
640x480, cero symlinks, sin `conf/`, sin caché y sin este documento
dentro. Parche ligero sin canciones para descomprimir sobre `ports/`
encima de una instalación original ya hecha. Carpeta y lanzador con
«Original» en el nombre para no pisar el motor nuevo rechazado.


## v1.0.1: el viewport a cero (log real de Smok, 2026-12-30)

La v1.0 no arrancó en la RG40XX H/Knulli de Smok. Su log prueba
que casi todo funcionaba: runtime Ren'Py montado, controles
resueltos (trastes L1=7 X=6 Y=5 B=4 R1=8), audio SDL2_mixer
abierto, driver SDL `mali`, contexto gl4es creado sobre Mali-G31
(`GL4ES wrapping ARM`, `2.1 gl4es wrapper 1.1.7`) y mando
detectado. Murió justo después, en `View.__init__`, con
`ZeroDivisionError`: `GameEngine` leía `glGetIntegerv(GL_VIEWPORT)`
y en gl4es/Mali fbdev el viewport inicial viene a cero hasta que
alguien llama a `glViewport`, así que ancho y alto salían 0. En el
host no pasaba porque el GL de escritorio sí inicializa el
viewport al crear la ventana.

Tratamiento v1.0.1, sin tocar lógica de juego: si el viewport
viene a cero, `GameEngine` usa la resolución pedida en la
configuración (640x480), lo anota en el log y fija
`glViewport(0,0,w,h)` explícitamente; `View` protege la división y
las lecturas de viewport posteriores con su geometría conocida;
`main.py` anota `GL_VIEWPORT tras ventana` y lo fija si viene a
cero; y `Font` protege `GL_MAX_TEXTURE_SIZE` a cero con 1024, que
era el siguiente sospechoso del mismo tipo. Portada nueva de estilo
comercial a petición de Smok: solo el logo en llamas y el tipo
con el teclado sobre el escenario, sin «ORIGINAL», sin versión y
sin características escritas. Sin confirmar aún en RG; ROCKNIX sin
probar.

## v1.0.2: el contexto GLX que no existía (log real de Smok, 2026-12-30)

La v1.0.1 ya casi arrancaba en la RG40XX H: fondo rojo, algo de
sonido y fuera. Su log prueba que el viewport quedó corregido
(`GL_VIEWPORT tras ventana: [0,0,0,0]`, fijado a 640x480), que el
contexto gl4es sobre Mali-G31 existía, que cargaron fondo, tipo y
logo del menú principal y que los sonidos se precargaron. Murió en
el primer fotograma del menú, al dibujar el texto:
`Font._renderString -> glVertexPointer -> contextdata.setValue ->
OpenGL.error.Error: Attempt to retrieve context when no valid
context`.

La causa: PyOpenGL elige plataforma por entorno y en Linux cae a
GLX. Su `GetCurrentContext` era `glXGetCurrentContext` de la
libGL de gl4es, pero el contexto real que SDL creó en la RG es
EGL (driver `mali`, `LIBGL_FB=2`), no GLX, así que la pregunta
devolvía 0 aunque el contexto existía y dibujaba. PyOpenGL usa ese
identificador como clave para guardar referencias a los arrays de
vértices que GL lee al dibujar (`glVertexPointer`,
`glTexCoordPointer`, `glColorPointer` en Font.py y Guitar.py), y
con clave 0 lanzaba la excepción. En el host no pasaba porque el
GL de escritorio sí es GLX y el contexto se anunciaba bien.

Tratamiento v1.0.2, sin tocar lógica de juego: el lanzador y
`main.py` (antes de importar OpenGL) fuerzan
`PYOPENGL_PLATFORM=egl`, para que PyOpenGL pregunte por
`eglGetCurrentContext` al EGL envoltorio de gl4es, que es quien
creó el contexto vía SDL; `egl.py` pone `restype=c_void_p` para no
truncar el puntero a 32 bits en aarch64; `main.py` anota en el log
el contexto actual que ve PyOpenGL tras crear la ventana; y como
red de seguridad, `contextdata.py` ya no explota si el contexto se
anuncia a 0: el juego tiene una sola ventana y un solo contexto
toda la partida, así que el almacén de punteros usa una clave
única constante, que es correcto porque cada `gl*Pointer`
reescribe su referencia antes de dibujar.

Verificación en host: compilación de los archivos tocados,
`bash -n` del lanzador y simulación exacta del fallo (plataforma
EGL con `GetCurrentContext` devolviendo 0): guardar y leer los
punteros de vértices y coordenadas ya no explota. Lo que el host
no prueba: que el menú se vea y se juegue en la Mali real, el
rendimiento de PyOpenGL en el H700 y la sincronía audio/notas.
Sin confirmar aún en RG; ROCKNIX sin probar; post NO PUBLICAR.

## v1.0.4: la A que cerraba el juego (2026-12-30)

Log de Smok con v1.0.2: menú principal con música de fondo y
cruceta funcionando, y al dar a Jugar con la A, salida limpia con
código 0, sin traceback (`View: Pop: Menu / Pop: MainMenu`). No era
un crash: la A física era `key_cancel` («volver») y en el menú
principal volver desmontaba el menú y cerraba el juego. El reparto
B confirma / A vuelve era nuestro, pero Smok pulsó A esperando
confirmar, como en la mayoría de menús.

Tratamiento: nueva acción `ACCEPT` en `Player.py` con config
`key_accept` sembrada a la A física; menús, diálogos y lobby
confirman con A y con B (KEY4); `key_cancel` pasa a Select;
Escape (Start traducido en `main.py`) siempre mapea a CANCEL, con
lo que Start pausa de verdad (antes Escape no estaba mapeado y la
pausa por Start era humo); X (traste 2, KEY2) ya no cancela en
menús; y `Menu.onCancel` puede devolver True para quedarse, que es
lo que hace el menú principal: volver en la raíz no cierra, se sale
solo con Salir. Verificado con `herramientas/mando_virtual.py`
(6/6: A confirma, B confirma, Select/Start en raíz no cierran,
Select en submenú vuelve, X no cancela) y sembrando el ini con el
`SDL_GAMECONTROLLERCONFIG` real de Smok (A=3, B=4, Select=9).

Portada v1.0.4 (`herramientas/generar_portada.py`): logo en llamas
y tipo con teclado, «Portable» en degradado llama bajo FIRE y
esquina inferior izquierda «v1.6.1 · Unreal Voodoo» (la versión
portada y el creador original, no nuestra versión), como pidió
Smok. Sin «ORIGINAL» ni características en la portada.

Canciones: Smok avisó de que hoy cuesta encontrarlas (foros de
la época caídos). Nuevo `importar_canciones.py`, ejecutado por el
lanzador en cada arranque: zip en `import/` -> busca carpetas con
`notes.mid`, aplana doble carpeta, `song.ogg` sin `guitar.ogg` se
copia como `guitar.ogg`, crea `song.ini` si falta, mueve el zip a
`import/hechas/`; si solo hay `notes.chart` lo deja y lo anota.
Probado en host con zip de doble carpeta y zip solo-chart. Fuentes
documentadas en README: packs libres Debian, wiki viva
fretsonfire.wiki, wikidot clásico con registro, importación desde
discos Guitar Hero PS2 propios y charts comunitarios con notes.mid.


## v1.0.4 (2026-12-30): controles de Smok y lista de canciones

El log de la v1.0.3 prueba menú con música, lista de canciones y
entrada a partida sin crash (salida limpia código 0). Cambios:
trastes L2/L1/R1/R2/A (verde a naranja), rasgueo cruceta
arriba/abajo, A confirma y B vuelve en menús, Start solo pausa en
partida (Escape ya no cancela en menús). Para que la A sea a la vez
confirmar y traste naranja, `Player.Controls` combina banderas con
OR y los chequeos pasan a bitwise. Lista de canciones: repetición
de cruceta mantenida solo donde el juego pide key repeat (menús y
lista, nunca en partida), preescucha con espera de 2,5 s para no
cargar audio al pasar, y menos cassettes 3D por fotograma.
Portada: «Portable» a la izquierda.

## v1.0.5 (2026-12-30): crash en partida, cruceta y cargas

Log de Smok en RG40XX H/Knulli con la v1.0.4: menú, lista de
canciones, dificultad y entrada a partida funcionaban, pero al
pulsar un botón sin mapear en partida `GuitarScene.keyPressed`
hacía `None & int` y la escena moría volviendo al menú ("parece
que no le doy a nada"). Corregido con `or 0`, como ya hacían
`keyReleased` y el resto de escenas.

La cruceta "a veces no respondía" en menús: una diagonal
generaba un id de hat combinado que no estaba mapeado a ninguna
dirección. `Input.py` ahora descompone el hat en cardinales y
pulsa/suelta cada dirección por separado (en partida, arriba en
diagonal sigue rasgueando); la repetición en menús repite los
cardinales mantenidos. Probado con eventos sintéticos:
arriba+izquierda pulsa ambos, soltar izquierda solo suelta ese.

Rendimiento: el log probaba cargas síncronas de segundos
(`loadingImage` 4,6 s, fondo de dificultad 4,7 s, preescucha
3,5-5,8 s) y underruns ALSA. Tres causas atacadas: (1) cada
hilo cargador hacía `os.nice(5)`, acumulativo, bajando la
prioridad de todo el proceso hasta el mínimo; ahora
`setpriority` absoluto e idempotente. (2) El decodificador PNG
propio deshacía los filtros Sub/Up byte a byte en Python; ahora
con enteros grandes sin acarreo entre bytes, verificado idéntico
a PIL en todos los PNG del juego. (3) Cuatro fondos venían a
958-1496 px de ancho para una pantalla de 640: `editor`,
`stage_background` y `keyboard` bajan a 640 px y `loading` a
512, con lo que su decodificación en host pasa de 0,16-0,44 s a
0,02-0,19 s y en la H700 el ahorro es mayor.

Select+Start sale del juego (QUIT del propio juego) desde
cualquier pantalla, resuelto desde `SDL_GAMECONTROLLERCONFIG`
(back/start), sin gptokeyb; Start solo sigue siendo pausa.
La dificultad Fácil queda preseleccionada en cada arranque
(`difficulty=2` reescrito en el ini); en la sesión se puede
elegir otra tras la canción. Sin actualizar ya se podía poner
Fácil: es el selector que sale tras elegir canción.

Verificación host: mando virtual lógico 6/6 con el reparto
actual, cruceta diagonal sintética, PNG idénticos a PIL y
compilación de los archivos tocados. Sin confirmar en RG:
rendimiento real, sincronía audio/notas y ROCKNIX.


## v1.0.6 (2026-12-30): contador FPS visible y en el log

Smok preguntó si se podía activar algo para ver los FPS. El
juego original ya calculaba `Timer.fpsEstimate` cada algo más de
250 ms, pero solo lo enseñaba dentro de su capa de depuración de
PC (Alt+D), inalcanzable con el mando e imposible de leer entera
a 640x480. La v1.0.6 reutiliza esa misma estimación, sin medir
otra cosa ni tocar el bucle: `GameEngine.renderFpsCounter()` se
llama después de dibujar la escena y antes de `video.flip()`, en
carga cuando la fuente ya existe y en el bucle principal, y
dibuja una sola línea pequeña arriba a la derecha, por ejemplo
`FPS 60`, con fondo oscuro semitransparente. Verde desde 50,
amarillo de 30 a 49 y rojo por debajo de 30. El objetivo
sembrado en la consola es 60 fps (`video.fps=60`), así que 60 es
el techo normal del temporizador, no una cifra inventada.

Nueva clave `video.showfps`, activada de serie y sembrada solo
si falta en el ini, para no pisar un No guardado. Se cambia con
mando en Opciones > Configuración de vídeo > Mostrar FPS, con
aplicación inmediata. Aunque se apague el dibujo, el log anota
`[fps] <valor>` cada cinco segundos, para comparar menú, lista
de canciones y partida en el próximo registro de Smok sin
depender de una foto.

Verificación host: `herramientas/prueba_fps.py` extrae el método
real y lo ejecuta con GL/fuente/vista/log falsos, 5/5 (60/42/24
con su color, apagado sin dibujo pero con log, y sin línea antes
de cinco segundos); siembra del ini comprobada con clave ausente
(nace True) y con False guardado (se respeta); mando virtual
lógico 6/6; compilación de los archivos tocados y `bash -n` del
lanzador. Sin confirmar en RG: que el contador se lea bien sobre
el escenario real y qué cifras da en partida; ROCKNIX sin probar.

## v1.0.7 (2026-12-30): optimización tras medir FPS reales

Log de Smok con v1.0.6 en RG40XX H/Knulli: menú principal
58,6-58,8 fps, pero lista de canciones 2,3-3,1 fps y partida
9,4-24,1 fps, con underruns ALSA. Con ese ritmo las notas saltan
de fotograma en fotograma y el rasgueo se procesa tarde: su
sensación de "no puedo darle a ninguna nota" era el rendimiento,
no su puntería ni el reparto de trastes (el log confirma trastes
L2=13 L1=7 R1=8 R2=14 A=3 y entrada a partida sin crash).

Causas atacadas, todas medidas o leídas en el código:
(1) `Mesh.py` compilaba cada malla en una display list y gl4es la
repetía polígono a polígono: nota 202 polígonos x3 sub-mallas,
tecla 154 x5, cassette 1248. Ahora la geometría se triangula una
vez a arrays de vértices (respaldo ctypes de compat) y cada
fotograma es un `glDrawArrays` por sub-malla, con las mismas
transformaciones y luces. Verificado en host construyendo las
cinco mallas (note/key/cassette/library/label) con GL falso:
todas dibujan, 606/444/3744/600/126 vértices en total.
(2) `Timer.advanceFrame` giraba en vacío con `wait(0)` (o ni eso
en highPriority), quemando un núcleo y compitiendo con el audio;
ahora duerme lo que falta menos 1 ms.
(3) Consultas GL por fotograma fuera: `View` pedía
`glGetIntegerv(GL_VIEWPORT)` en cada cambio de proyección y
`Font` pedía `glGetFloatv(GL_CURRENT_COLOR)` por texto; ahora
geometría conocida y alfa recordado en `Theme.currentAlpha`.
(4) Escenario: de 6 luces foreground aditivas enormes (scale 3)
quedan 2 simétricas; fondo, batería, altavoces y público intactos.
(5) Lista de canciones: solo seleccionado y vecinos cercanos
(abs(d) < 0,34, antes 0,55).
(6) Fuente: textos cortos (marcador, multiplicador) también se
cachean; antes se reconstruían cada fotograma.
(7) Acierto más fino para la consola: ventana early/late de
periodo/3,5 a periodo/2,6 (a 120 bpm, de ±143 ms a ±192 ms) y
keyBurst de 30 a 90 ms, porque a pocos fps el traste puede llegar
un fotograma después del rasgueo.

Sin confirmar en RG: fps reales en partida y lista, sincronía y
si la ventana nueva se siente justa o demasiado fácil; ROCKNIX sin
probar; post NO PUBLICAR. Parche suplementario
`parche-v1.0.7-optimizacion.patch` verificado en reversa contra
el árbol que construye el zip.

## v1.0.8 (2026-12-30): mas optimizacion y registro de notas

Log de Smok con v1.0.7: lista de canciones 35-44 fps (antes
2-3), partida 10-27 fps con muchas notas (antes 9-24), menu 58,8.
Mejora real pero insuficiente en tramos densos, y seguia sin
sentir aciertos. El log no registraba aciertos, asi que no se
podia separar punteria, sincronia o control.

Cambios: (1) Mesh cachea nodos/transformaciones y ya no
reconfigura luces en cada render (antes 3 renders por nota
recorriendo escenas); estados cliente una vez por malla.
(2) Nota sin la capa oscura Mesh_002: dos renders en vez de tres.
(3) Onda de notas tocadas con mitad de vertices.
(4) Luces foreground del escenario de escala 3.0 a 1.6 (fill
rate aditivo en Mali). (5) Registro [nota] ACIERTO/fallo con
posicion, trastes requeridos y mantenidos, racha y puntos, para
que el proximo log pruebe si suma. El efecto al acertar ya
existia: racha "N hit", puntos arriba, brillo en el traste y
volumen de guitarra; al fallar, "Missed!" y guitarra a cero.
(6) Rasgueo alternativo con X/Y fisicas ademas de cruceta
arriba/abajo, por si la cruceta con el pulgar izquierdo mientras
los indices aguantan trastes es lo incomodo.

Sin confirmar en RG: fps en tramos densos, si acierta y suma,
sincronia; ROCKNIX sin probar; post NO PUBLICAR.

## v1.0.9 (2026-12-30): auditoria completa arreglada

Log v1.0.8 de Smok: partida 32-47 fps, menu 58,8, lista con
tramo 38-45; sin lineas [nota], asi que no se podia saber si
rasgueaba sin traste, si el traste no llegaba o si no rasgueaba.
La v1.0.9 anota [rasgueo] con mantenidos/requeridos y resuelve
siempre el rasgueo sin traste como fallo tras la gracia de 90 ms.

Auditoria AUDITORIA-2026-12-30.md aplicada entera: (1) audio por
canal propio: StreamingSound usa canal 1/2, Sound recuerda sus
canales, stop/fadeout solo propios, close() libera el chunk con
Mix_FreeChunk al descartar cancion/preescucha/menu (stop a secas
no libera porque restartSong vuelve a play); (2) heldKeys por bit:
soltar cruceta ya no apaga rasgueo X/Y; (3) cancion mala contenida
en Loader (log + None), pantallas esperan tambien loader.exception,
SongInfo records corruptos ignorados, Track sin tempo usa 120 bpm,
loadSong exige audio y notes.mid; (4) importador seguro: nombre
saneado, cabeceras MThd/OggS, audio obligatorio, temporal+rename,
no sobrescribe; (5) valores seguros forzados cada arranque
(640x480/60/sin MSAA/44100/buffer 2048, uploadscores fuera),
opciones peligrosas y remapeo fuera de Opciones, escala texto
recortada, delay A/V migrado una vez de 100 a 25 ms y get_pos
descuenta el buffer; (6) gatillos analogicos aN codificados como
eje en alto, Start/Select como eje traducidos en main.py, aviso
en log si falta un control; (7) unicode=str/xrange=range en compat
y llamadas unicode() a str() en el juego; (8) guardado atomico
config/records/ini e ini corrupto apartado y regenerado; (9) fuera
setpriority del proceso; (10) editor: A combinada ya no peta,
heldFrets discard, difficulties list, importadores internos fuera
del menu (teclado/oggenc), queda editar cancion existente;
(11) menores: izquierda/derecha pagina en lista, B pausa
documentada, urlopen con timeout 5 y subida fuera del menu,
comentario Select+Start del lanzador corregido.

Verificacion host: herramientas/prueba_v109.py 18/18 (rasgueos,
audio canal propio/free con SDL falso, importador .. y no
sobrescribir, ejes e ini corrupto, records corruptos, loader) y
mando_virtual.py 6/6; compileall de todo el codigo. Sin confirmar
en RG: acierto/sincronia con [rasgueo]/[nota], ROCKNIX con ejes;
post NO PUBLICAR.

## v1.0.10 (2026-12-30): regresion v1.0.9 corregida, sin volver atras

Log v1.0.9 de Smok: menu, lista y dificultad bien; al entrar a
la cancion, GuitarScene.run -> Song.play -> guitarTrack.play ->
Audio.Channel.play(sound.sound) con AttributeError 'Sound' object
has no attribute 'sound'; el juego mostraba el mensaje y saltaba
a GameResultsScene como si la cancion hubiera terminado. El mismo
error salia en la preescucha (SongChooser.None). Causa nuestra de
la v1.0.9: StreamingSound.play pasaba self.sound (el Sound de
compat/pygame.mixer, sin .sound) y Channel.play volvia a pedir
.sound, doble desempaquetado. Antes de la v1.0.9 el canal se
ignoraba y sonaba por Sound.play, por eso no pasaba.

Arreglo minimo, sin revertir la auditoria: StreamingSound pasa el
Sound del juego entero (self) y Channel.play desempaqueta una sola
vez con getattr(sound, "sound", sound), aceptando tambien el Sound
de compat directo. Canales propios 1/2, stop/fadeout propios y
close() liberando chunk se quedan tal cual.

Verificacion host: herramientas/prueba_v1010.py 6/6 con mixer
estilo compat (Sound sin .sound): guitarra canal 1, ritmo canal 2,
Channel.play con ambas formas, volumen/fade/stop en su canal y
close libera. prueba_v109.py sigue 18/18 y mando_virtual 6/6.
Sin confirmar en RG: entrada a cancion, acierto/sincronia,
ROCKNIX; post NO PUBLICAR.

## v1.0.11 (2026-12-30): dar a las notas sin rasgueo obligatorio

Log v1.0.10 de Smok: menu 58,8 fps, lista 45,3, partida
32-47 fps, salida limpia y ni una sola linea [rasgueo] ni [nota]
en toda la sesion. El rendimiento ya no era el muro. La cruceta
arriba/abajo es el mismo hat que navega los menus (key_up/key_down
y key_action1/key_action2 comparten id), asi que el rasgueo por
cruceta habria quedado registrado si se hubiera producido; la
lectura que encaja es que Smok pulsaba el traste al llegar la
nota, como en un juego de ritmo de consola, y no rasgueaba. Y ahi
estaba la trampa del original: el tap (tocar el traste) solo
contaba con racha > 0 y nota tappable, asi que la primera nota
exigia rasgueo si o si y pulsar el traste no hacia nada, no
sumaba, no salia efecto y no quedaba registro.

Arreglo en GuitarScene.keyPressed/keyReleased: si los trastes
mantenidos coinciden con la nota requerida, la pulsacion (o la
soltada que completa el acorde) acierta igual que un rasgueo,
sin racha previa ni tappable; si no coinciden no castiga. El
rasgueo clasico con cruceta o X/Y no cambia. Aviso en pantalla
durante la cuenta atras. Registro nuevo [tecla] por cada tecla
que llega a la escena y [traste] con mantenidos/requeridos/
coincide, para separar en el proximo log si es control,
sincronia o punteria.

Verificacion host: herramientas/prueba_v1011.py 8/8 (traste sin
racha acierta, equivocado no castiga, rasgueo cruceta y X,
acorde al completar, soltar de mas acierta, registros), mas
mando_virtual 6/6, prueba_v109 18/18 y prueba_v1010 6/6. Sin
confirmar en RG: que por fin suma, sincronia fina, ROCKNIX;
post NO PUBLICAR.

## Cierre v1.0.11 final sin FPS (2026-12-30)

Smok confirmó la v1.0.10 jugable en su RG40XX H al recordar la
mecánica del rasgueo (mantener el traste del color y rasguear con
cruceta o X/Y; el log v1.0.10 no tenía ni un [rasgueo] porque
pulsaba solo el traste, y el tap original exigía racha previa).
Pidió la v1.0.11 pero ya sin el contador de FPS, post con mimo,
pack git con todas las mejoras e instrucciones claras de rasgueo
y de añadir canciones.

Cambios de cierre, sin tocar jugabilidad ni optimización:

- `actualizar_controles.py`: migración única `fps_v1011` que pone
  `video/showfps=False` una vez; después manda Opciones. Antes se
  sembraba True solo si faltaba, así que las instalaciones de
  prueba lo tenían encendido y no se habría apagado solo.
- `GameEngine.py`: default de `showfps` a False para instalaciones
  nuevas sin ini. La opción sigue en Opciones > Configuración de
  vídeo > Mostrar FPS y el log sigue anotando [fps] cada 5 s.
- Verificado con tres ini sintéticos (encendido sin marca ->
  apagado; encendido con marca -> se respeta; sin ini -> apagado),
  prueba_v1011 8/8 y mando virtual 6/6.
- README con sección física del rasgueo paso a paso, post
  SE PUEDE PUBLICAR con mimo (descripción, rasgueo, canciones,
  instalación completo/parche, técnica, licencias, checksums,
  ROCKNIX sin probar) y GUIA-CANCIONES corregida: el importador
  ya no sobrescribe, entra como -2.
- Zips reconstruidos con el mismo nombre v1.0.11 a petición de
  Smok (es la .11 final sin FPS, no una versión nueva):
  completo SHA-256
  62689227f9b7522f0ee7aef5d615192d71b087635817f2ca7f1658febf1b3424,
  parche SHA-256
  30344c2004ad3792f9c34db8545af3652e04d335701d522a722e9cc37bfcbc05.
  Metadatos en raíz, port.json version 4, lanzador ejecutable,
  cero __pycache__/conf/COMO-SE-HIZO dentro; completo con las
  40 entradas de las 8 canciones, parche sin ellas.
- Estado: jugable confirmado por Smok en RG40XX H/Knulli
  (v1.0.10; la .11 final solo apaga el contador y añade el tap,
  pendiente su confirmación rápida de esta exacta). ROCKNIX sin
  probar. 
