# 🎸 Frets on Fire v1.0.11 para PortMaster

| Portada | En partida |
| --- | --- |
| [![Portada](screenshots/cover.png)](screenshots/cover.png) | [![En partida](screenshots/gameplay.png)](screenshots/gameplay.png) |

**Descarga directa:** [frets-on-fire-original-v1.0.11.zip](https://github.com/Smok8/fretsonfire-portmaster/releases/download/v1.0.11/frets-on-fire-original-v1.0.11.zip) (66.583.485 bytes, MD5 `c6118f42213f64068bfd705150359030`, SHA-256 `a43c6b70097eb993fff37541ad4cf1b98ea2eb6006d3b808a01ce0ad24d6fd1b`)

Guías: [Cómo se juega](COMO-SE-JUEGA.md) · [Agregar canciones](GUIA-CANCIONES.md) · [Cómo se hizo](COMO-SE-HIZO.md)

Esto es el **Frets on Fire original** de Unreal Voodoo, no un motor
nuevo ni una copia: el código del juego (revival Python 3
`sildur/fretsonfire` 1.6.1, GPL-2.0+) corre tal cual en la consola,
con su menú, su escenario, sus dificultades, sus récords y su editor
de canciones. La traducción al español que trae el propio juego viene
activada de serie.

## Instalación

- Copia `frets-on-fire-original-v1.0.11.zip` a la carpeta **autoinstall**
  de PortMaster y arranca PortMaster para que lo instale.
- La primera vez puede descargar el runtime Ren'Py
  (`renpy_8.3.4.squashfs`) si no está ya en la consola; hace falta
  Wi-Fi solo para esa descarga.

## Controles (mando de la consola)

| Acción | Botón |
| --- | --- |
| Trastes verde, rojo, amarillo, azul, naranja | **L2, L1, R1, R2, A** |
| Rasguear | **Cruceta arriba/abajo** |
| Moverse por menús | Cruceta |
| Confirmar en menús | **A** |
| Volver | **B** |
| Pausa en partida | **Start** (solo en partida) |
| Salir del juego | **Select+Start** o la opción **Salir** del menú principal |

Dos formas de acertar: **toca el traste justo cuando la nota
cruce la línea** (sin rasguear, desde v1.0.11) o, como en el
original de PC, mantén pulsados los trastes de la nota y rasguea
con la cruceta o X/Y cuando cruce la línea. El reparto es el que
propuso Smok: los cuatro gatillos/hombros para verde a azul y la
A para el naranja, dejando el pulgar izquierdo libre para rasguear;
la A confirma en menús y es traste en partida, sin conflicto. En los acordes hay que mantener todos
los trastes a la vez. Volver en el menú principal no cierra el juego:
Select+Start sale del juego desde cualquier pantalla.
La dificultad **Fácil** viene preseleccionada en cada arranque;
tras elegir canción puedes escoger otra en esa sesión.

## Sin contador de FPS

La v1.0.11 final va **sin contador de FPS en pantalla**: fue una
herramienta de diagnóstico de las versiones de prueba y ya cumplió
su trabajo (menú a 58,8 fps y partida a 32-47 fps medidos en la
RG40XX H de Smok, que confirmó el juego jugable). Si alguien lo
quiere volver a ver, sigue en **Opciones > Configuración de vídeo >
Mostrar FPS**, y el `log.txt` sigue anotando una línea `[fps]` cada
cinco segundos por si algún día hace falta diagnosticar.

## Cómo se toca: el rasgueo, explicado en físico

Esto es lo que más cuesta si nunca jugaste al original en PC, así
que va paso a paso, como si tuvieras la consola en las manos:

1. Las notas bajan por el mástil hacia una línea de abajo, cada una
   en su carril de color: verde, rojo, amarillo, azul y naranja.
2. Cuando una nota llega a la línea, tienes que tener **mantenido**
   el botón de su color: verde **L2**, rojo **L1**, amarillo **R1**,
   azul **R2** y naranja **A**. Mantener, no soltar enseguida: es
   como pisar la cuerda en el traste correcto de una guitarra.
3. Y en ese mismo momento hay que **rasguear**: dar un toque a la
   **cruceta arriba o abajo** con el pulgar izquierdo, o a **X/Y**
   con el derecho. Rasguear es el gesto de pasar la púa por las
   cuerdas: sin ese toque, aunque tengas el color correcto
   mantenido, la nota no cuenta. Es la mecánica del juego original
   de PC, donde se jugaba con el teclado agarrado como una guitarra.
4. En los acordes (dos notas a la vez) mantén los dos colores a la
   vez y rasguea una sola vez.
5. Si aciertas, suben los puntos y la racha y la guitarra suena; si
   fallas, la guitarra se calla hasta el siguiente acierto. No hace
   falta soltar el color entre notas seguidas del mismo color: se
   rasguea una vez por nota.
6. Atajo de esta versión: tocar el traste justo cuando la nota
   cruza la línea también acierta, sin rasguear. El rasgueo clásico
   sigue valiendo igual; juega como te resulte más cómodo.

La dificultad **Fácil** viene preseleccionada en cada arranque, así
que la primera partida es entrar, elegir canción y tocar.

## Canciones

Dentro van **8 canciones libres** listas para tocar, de los packs de
Debian: 4 de Muldjord (CC BY-SA 3.0) y 4 de Sectoid (MIT), con sus
licencias en la carpeta del juego. Las 3 canciones que traía el
Frets on Fire de PC **no** van dentro porque su licencia prohíbe
redistribuirlas fuera del ejecutable original.

Es verdad que hoy cuesta encontrar canciones: los foros de la época
están casi todos caídos. Por eso el juego trae **importador**: deja
los `.zip` de canciones que consigas en

```
ports/frets-on-fire-original/import/
```

y al arrancar el juego los abre, aplana la doble carpeta típica,
copia cada canción a `conf/.fretsonfire/songs/` y mueve el zip a
`import/hechas/`. Si el zip solo trae `notes.chart` (Clone Hero) lo
deja donde estaba y lo anota en el log, porque el juego original
solo lee `notes.mid`. También puedes copiar a mano cada carpeta de
canción (`song.ini` + `notes.mid` + `guitar.ogg`, y `song.ogg` si
tiene acompañamiento) en
`ports/frets-on-fire-original/conf/.fretsonfire/songs/`.

Dónde sacarlas hoy, de más limpio a más comunitario:

- Packs libres de Debian (las 8 que ya van dentro salen de aquí;
  en la página, descarga el `.deb` de arquitectura `all` y saca las
  carpetas de canción, o deja el contenido en zip en `import/`):
  https://packages.debian.org/en/forky/all/fretsonfire-songs-muldjord
  y https://packages.debian.org/de/trixie/all/fretsonfire-songs-sectoid
- La wiki de la comunidad, que sigue viva y explica el formato:
  https://fretsonfire.wiki/add-custom-songs-frets-on-fire/ y la base
  clásica http://fretsonfire.wikidot.com/custom-songs (requiere
  registro; muchos enlaces viejos están muertos, paciencia).
- Tus discos de Guitar Hero de PS2 importados con el Frets on Fire
  clásico en el PC (menú Editor de canciones > Importar canciones
  de Guitar Hero): copia las carpetas resultantes tal cual o en zip
  a `import/`.
- Charts de la comunidad para uso personal, por ejemplo
  https://www.enchor.us/ o https://customsongscentral.com/ , siempre
  que vengan con `notes.mid`; si solo traen `notes.chart`, el
  original no los lee.

La configuración, los récords y tus canciones viven en
`ports/frets-on-fire-original/conf/`, así que instalar una versión
nueva encima no los borra.

## Estado y limitaciones honestas

- Probado en el host con las piezas exactas de la consola forzadas
  (sin `pygame.font` ni `pygame.mixer`, cruceta por bits, audio
  SDL2_mixer directo): menú en español, lista de canciones,
  dificultad, partida con escenario original y pausa.
- La v1.0 no arrancó en la RG40XX H de Smok: el viewport GL
  inicial venía a cero en gl4es/Mali y el juego dividía por cero.
  La v1.0.1 usa la resolución pedida y fija el viewport a mano;
  la v1.0.2 fuerza la plataforma EGL de PyOpenGL (el contexto real
  de la RG es EGL, no GLX) para que el primer texto del menú no
  explote al guardar los punteros de vértices;
  la v1.0.6 añadió el contador FPS y midió en la RG menú a 58 fps
  pero partida a 9-24 y lista a 2-3; la v1.0.9 optimiza mallas,
  temporizador, escenario y ventana de acierto. La v1.0.10 quedó
  confirmada jugable en la RG40XX H/Knulli; la v1.0.11 añade el
  acierto tocando el traste y retira el contador FPS de pantalla.
- ROCKNIX sin probar.
- El tutorial original no está, porque su canción es de las
  propietarias retiradas; la entrada del menú se quitó para que no
  llevara a un error.

## Si falla

Pasa el `log.txt` entero de `ports/frets-on-fire-original/`, con la
consola y el firmware. El registro dice el driver de vídeo SDL, el
renderer GL real y qué librerías GL se mapearon, que es justo lo que
separa un fallo de contexto de un fallo del juego.


## Novedades v1.0.9 (auditoria completa)

- La guitarra y el ritmo paran/funden en su propio canal y liberan
  su memoria al descartar la cancion: ya no siguen sonando en el
  menu ni se acumulan decenas de MB al ojear canciones.
- Soltar la cruceta ya no apaga un rasgueo mantenido con X/Y.
- Una cancion mala se salta con aviso en el log, no cierra el juego.
- Importador seguro: exige notes.mid + Ogg validos, sanea nombres
  y no sobrescribe canciones existentes.
- Video/audio seguros forzados (640x480, 60 fps, sin MSAA,
  44100 Hz, buffer 2048); en Opciones quedan volumen, delay A/V
  (migrado a 25 ms), mostrar FPS y escala de texto recortada.
- Gatillos analogicos (ejes) resueltos ademas de botones, para
  firmwares tipo ROCKNIX. Guardados atomicos e ini corrupto se
  aparta y regenera.
- Editor sin crash con la A; importadores internos fuera del menu
  (pedian teclado y oggenc): importar es con zip en import/.
- En la lista, izquierda/derecha salta de pagina. La B en partida
  pausa, igual que Start. El log anota [rasgueo], [nota] y [fps].

## Novedades v1.0.10 (regresion v1.0.9 corregida)

- La v1.0.9 rompio la entrada a la cancion: al dar a Jugar salia
  un mensaje y saltaba a resultados como si la cancion hubiera
  terminado. Causa: doble desempaquetado de sonido
  (StreamingSound pasaba self.sound y Channel.play volvia a pedir
  .sound). Corregido desempaquetando una sola vez y aceptando
  ambas formas; tambien arregla el mismo error en la preescucha
  de la lista de canciones.
- Sin cambios de controles, canciones ni optimizacion: todo lo
  de la v1.0.9 (auditoria, canales propios, [rasgueo]) se queda.

## Novedades v1.0.11 (dar a las notas)

- Log v1.0.10 de Smok: partida a 32-47 fps y ni una linea
  [rasgueo] ni [nota]. El rendimiento ya no era el problema: el
  original solo dejaba tocar el traste (tap) con racha previa,
  asi que pulsar el traste al llegar la nota no hacia nada ni
  sumaba. Ahora tocar el traste correcto acierta sin racha ni
  rasgueo obligatorio; si no coincide no castiga. El rasgueo
  clasico con cruceta o X/Y sigue valiendo igual.
- Aviso en pantalla durante la cuenta atras de como acertar.
- El log anota [tecla] y [traste] ademas de [rasgueo], [nota]
  y [fps], para ver que llega en cada pulsacion.
- Smok confirmo la v1.0.10 jugable en su RG40XX H al recordar
  la mecanica del rasgueo, asi que la v1.0.11 final va sin
  contador de FPS en pantalla (migracion unica a apagado; se
  puede reencender en Opciones > Configuracion de video).
