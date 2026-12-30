# 🎸 Frets on Fire Portable v1.0.11 — SE PUEDE PUBLICAR ✅

🎸 **El Frets on Fire de siempre, el original, resucitado en la
consola.** No es un clon ni un motor nuevo que lo imita: es el
código original de Unreal Voodoo (el revival Python 3 de su propio
autor, `sildur/fretsonfire` 1.6.1) corriendo tal cual en la RG,
con su menú con el guitarrista de teclado, su escenario con la
batería y los altavoces, sus dificultades, sus récords y su editor
de canciones, **en español**. Confirmado jugable por Smok en su
RG40XX H con Knulli: menú a 58,8 fps y partida a 32-47 fps.

🎵 **8 canciones libres dentro** para tocar nada más instalar
(4 de Muldjord, CC BY-SA 3.0, y 4 de Sectoid, MIT, de los packs
libres de Debian, con sus licencias dentro del zip). Las 3
canciones que traía el Frets on Fire de PC no van dentro porque su
licencia prohíbe redistribuirlas fuera del ejecutable original;
a cambio, el juego trae importador para meter las tuyas (abajo).

## 🕹️ Cómo se toca (el rasgueo, explicado en físico)

Si nunca jugaste al original en PC, esto es lo único que hay que
entender, y es la mecánica de toda la vida del juego:

1. Las notas bajan por el mástil hacia una línea de abajo, cada
   una en su carril de color: verde, rojo, amarillo, azul, naranja.
2. Cuando una nota llega a la línea, ten **mantenido** el botón de
   su color: verde **L2**, rojo **L1**, amarillo **R1**, azul
   **R2**, naranja **A**. Es como pisar la cuerda en el traste
   correcto: se mantiene, no se suelta enseguida.
3. Y en ese mismo momento **rasguea**: un toque a la **cruceta
   arriba o abajo** con el pulgar izquierdo, o a **X/Y** con el
   derecho. Rasguear es pasar la púa por las cuerdas: sin ese
   toque, aunque lleves el color correcto mantenido, la nota no
   cuenta. En PC se jugaba con el teclado agarrado como una
   guitarra, y de ahí viene la mecánica.
4. En los acordes mantén los dos colores a la vez y rasguea una
   sola vez. Entre notas seguidas del mismo color no hace falta
   soltar: se rasguea una vez por nota.
5. Si aciertas suben puntos y racha y la guitarra suena; si fallas
   la guitarra se calla hasta el siguiente acierto.
6. Atajo de esta versión: tocar el traste justo cuando la nota
   cruza la línea también acierta, sin rasguear. El rasgueo
   clásico sigue valiendo igual; cada uno como le sea más cómodo.

La dificultad **Fácil** viene preseleccionada en cada arranque,
así que la primera partida es entrar, elegir canción y tocar.

**Resto de controles:** cruceta navega menús (izquierda/derecha
salta de página en la lista de canciones), **A** confirma, **B**
vuelve (en partida pausa, igual que Start), **Start** pausa solo
en partida y **Select+Start** sale del juego desde cualquier
pantalla. La v1.0.11 final va **sin contador de FPS en pantalla**
(fue herramienta de diagnóstico de las versiones de prueba; quien
lo quiera lo reenciende en Opciones > Configuración de vídeo >
Mostrar FPS).

## 🎶 Añadir tus canciones

Cada canción es una carpeta con `notes.mid` (las notas),
`guitar.ogg` (la pista de guitarra) y, si lo tiene, `song.ogg`
(el acompañamiento) y `song.ini` (título y artista). Ojo: el
juego original solo lee `notes.mid`; los charts de Clone Hero que
solo traen `notes.chart` no los lee, y el audio tiene que ser
`.ogg` de verdad (un `.opus` hay que convertirlo en el PC).

La forma fácil, con el importador que trae el port:

1. Deja los `.zip` de canciones tal cual, sin descomprimir, en
   `ports/frets-on-fire-original/import/` (si la carpeta no
   existe, créala o arranca el juego una vez y la crea él).
2. Arranca el juego: antes del menú importa cada zip, aplana la
   típica doble carpeta, copia las canciones a su sitio y mueve
   el zip a `import/hechas/`. Si un zip no trae canción válida se
   queda donde estaba y el registro explica por qué; si una
   canción ya existía, la nueva entra como `-2`, nunca sobrescribe
   la tuya.
3. Entra en **Jugar** y estarán en la lista junto a las 8 de serie.

También vale copiar las carpetas a mano en
`ports/frets-on-fire-original/conf/.fretsonfire/songs/`.
Tus canciones, configuración y récords viven en `conf/`, así que
instalar una versión nueva encima no los borra.

**Dónde sacar canciones hoy:** los packs libres de Debian
(https://packages.debian.org/en/forky/all/fretsonfire-songs-muldjord
y https://packages.debian.org/de/trixie/all/fretsonfire-songs-sectoid),
la wiki de la comunidad que sigue viva
(https://fretsonfire.wiki/add-custom-songs-frets-on-fire/), tus
discos de Guitar Hero de PS2 importados con el Frets on Fire
clásico en PC, o charts de la comunidad para uso personal
(https://www.enchor.us/ , https://customsongscentral.com/)
siempre que traigan `notes.mid`. La guía completa, con los
fallos típicos y cómo leerlos en el registro, va en
`GUIA-CANCIONES.md`.

## 📦 Instalación

- **Zip completo (64 MB) a `autoinstall`** de PortMaster y
  arrancar PortMaster para que lo instale. La primera vez puede
  descargar el runtime Ren'Py (`renpy_8.3.4.squashfs`) si no está
  ya en la consola; hace falta Wi-Fi solo para esa descarga.
- El **parche ligero (7,6 MB, sin canciones)** solo vale
  descomprimido encima de `ports/` si ya tienes instalada esta
  versión original; nunca en autoinstall.
- SHA-256 del completo:
  `62689227f9b7522f0ee7aef5d615192d71b087635817f2ca7f1658febf1b3424`
- SHA-256 del parche:
  `30344c2004ad3792f9c34db8545af3652e04d335701d522a722e9cc37bfcbc05`

## 🔧 Técnica, en breve

El original es Python con OpenGL fijo 1.x de escritorio, y la Mali
de la RG solo habla GLES: corre sobre el pygame_sdl2 del runtime
Ren'Py de PortMaster con gl4es traduciendo su OpenGL a GLES2 y
PyOpenGL incluido, con capa de compatibilidad propia para lo que
ese runtime no trae (fuente, audio SDL2_mixer directo, PNG). Para
que fuera jugable en el H700 hubo que optimizar de verdad: las
mallas 3D pasaron de display lists repetidas polígono a polígono
a arrays de vértices de una sola llamada (la partida pasó de
9-24 fps a 32-47 y la lista de canciones de 2-3 a 35-45), el
temporizador duerme en vez de quemar un núcleo, y la ventana de
acierto es algo más generosa que en PC. Código GPL-2.0+:
https://github.com/sildur/fretsonfire

⚠️ **Honestidad:** confirmado jugable en RG40XX H con Knulli
Firefly; **ROCKNIX sin probar** (los gatillos como ejes están
resueltos en código, pero nadie lo ha confirmado en hardware).
El tutorial original no está porque su canción es de las
propietarias retiradas. Si algo falla, pasa el `log.txt` entero
de `ports/frets-on-fire-original/` con la consola y el firmware.
