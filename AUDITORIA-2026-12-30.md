# Auditoría de código — Frets on Fire Portable v1.0.8

Fecha: 2026-12-30. Alcance: lanzador, `main.py`, `compat.py`,
`actualizar_controles.py`, `importar_canciones.py` y el código del
juego en `package/frets-on-fire-original/fretsonfire/`, con atención
a las pantallas que Smok aún no ha pisado en la RG (resultados,
opciones, editor, importadores, créditos) y a canciones importadas
defectuosas. No se ha cambiado código ni se ha hecho versión nueva:
Smok está probando la v1.0.8 y esta auditoría es para decidir la
siguiente. Verificación hecha en host: compilación de todos los
módulos, mando virtual lógico 6/6, inspección de los dos zip
(metadatos en raíz, lanzador ejecutable, cero symlinks, sin `conf/`,
sin caché, sin log) y reproducción aislada de dos fallos.

## Fallos seguros que le pueden pasar jugando

1. **La pista de guitarra sigue sonando al salir de la canción.**
   `StreamingSound` (Audio.py) no sobrescribe `play`/`stop`: hereda
   de `Sound`, cuyo `stop()` en nuestro shim es un no-op y cuyo
   `fadeout()` hace `Mix_FadeOutChannel(-1)`, es decir, apaga todos
   los canales. Al cambiar de canción, volver al menú o llegar a
   resultados, `song.stop()` para la música de fondo pero no la
   guitarra ni el acompañamiento, que seguirán hasta que acabe el
   OGG, mezclados con el menú o con la siguiente canción. Y el
   fadeout de la preescucha o del menú puede matar canales ajenos.
   Es el fallo oculto más importante: está en el camino normal de
   juego, no en una pantalla rara. Tratamiento: que cada `Sound`
   recuerde el canal donde suena y pare/funda solo ese canal, y que
   `StreamingSound` use de verdad el canal que se le pasa (1 y 2).

2. **Fuga de memoria al ojear canciones y al rejugar.** Cada
   preescucha y cada partida cargan la pista de guitarra entera con
   `Mix_LoadWAV`, que la decodifica completa en RAM (una canción de
   4 minutos estéreo a 44,1 kHz son unos 80 MB), y el chunk nunca se
   libera: no hay ningún `Mix_FreeChunk` en `compat.py`. En una
   consola de 1 GB, ojear diez canciones con preescucha o rejugar
   varias veces puede acabar en muerte por memoria sin traceback.
   La música de fondo sí se libera al cargar la siguiente
   (`Mix_FreeMusic`), la guitarra no. Tratamiento: liberar el chunk
   al parar/destruir el sonido, o pasar la guitarra a streaming
   real como segundo `Mix_Music` no es posible (SDL2_mixer solo tiene
   una música), así que liberar y, si hace falta, bajar la
   preescucha a solo `song.ogg`.

3. **Soltar un rasgueo mata el otro.** En `Controls.keyPressed`
   (Player.py) nunca se crea la entrada en `heldKeys`, así que la
   contabilidad de teclas mantenidas no funciona: si mantienes X
   rasgueando y sueltas la cruceta arriba, el rasgueo se apaga
   aunque X siga pulsada. Reproducido en host con la lógica exacta.
   Afecta a rasguear alternando cruceta y X/Y, justo el reparto
   nuevo. Tratamiento: crear la lista al pulsar y contar por acción.

4. **El editor peta con la A.** En `Editor.controlPressed` se hace
   `KEYS.index(control)`, pero la A llega como `KEY5|ACCEPT`
   combinado y eso lanza `ValueError` (reproducido en host). Además
   `heldFrets.remove` puede lanzar `KeyError`, y PageUp/PageDown
   usan `difficulties.values().index`, que en Python 3 no existe.
   El editor además pide texto (nombre, BPM, color) sin teclado en
   la consola y el importador de Guitar Hero pide una ruta y llama a
   `oggenc`, que no está. Conclusión honesta: el editor y los
   importadores internos hoy son decoración que puede petar; o se
   arreglan para mando o se retiran del menú principal para no
   prometer lo que no va. El importador nuestro de zip sí funciona.

5. **Una canción mala puede tumbar el juego entero.** El cargador de
   recursos relanza la excepción del hilo en el bucle principal, así
   que una preescucha o una canción con `notes.mid` corrupto, sin
   audio, sin tempo antes de las notas (`Track.update` usa `bpm`
   que puede ser `None`) o con `scores` corrupto en `song.ini`
   (`Cerealizer.loads` sin proteger en `SongInfo`) cierra el juego
   en vez de saltar esa canción. El importador tampoco exige que
   haya audio: importa carpetas con solo `notes.mid` y luego
   `loadSong` intenta cargar un `guitar.ogg` inexistente como
   música. Tratamiento: validar en el importador (notes.mid + algún
   ogg), proteger `SongInfo` y que el cargador anote el error y
   siga, al menos en preescucha.

6. **El importador puede escribir fuera de su carpeta.** Si dentro
   del zip la canción está en una carpeta llamada `..`, el destino
   calculado es `conf/.fretsonfire/` en vez de `songs/<nombre>/`, y
   sobrescribe sin avisar si ya existe una canción con ese nombre.
   Un zip a medias (corrupto a mitad) deja la canción a medio copiar
   y se reintenta en cada arranque. Tratamiento: sanear el nombre,
   no sobrescribir sin renombrar y copiar a temporal + renombrar.

## Riesgos de configuración y de otros firmwares

7. **Opciones que pueden dejar el juego injugable.** En Opciones se
   puede poner antialiasing 8x, resolución distinta, pantalla
   completa no, FPS 1, frecuencia de audio 8000, buffer 65536 o
   escala de texto 250 %, y todo eso persiste porque
   `actualizar_controles.py` solo siembra vídeo/audio la primera
   vez. En una Mali-G31 el 8x puede hacer la presentación lentísima
   o fallar, y no hay forma de volver sin editar el ini a mano.
   Tratamiento: forzar en cada arranque los valores seguros de
   vídeo/audio (como ya se hace con controles y dificultad) o
   recortar las opciones ofrecidas a las que la consola aguanta.
   Lo mismo al revés: los controles que el jugador remapee en
   Opciones se pierden en cada arranque porque se reescriben desde
   el mando real; hay que decirlo o respetarlos.

8. **Gatillos analógicos en otros firmwares.** Los trastes verde y
   azul se resuelven buscando `lefttrigger:bN` en
   `SDL_GAMECONTROLLERCONFIG`. Si en ROCKNIX u otro firmware los
   gatillos vienen como ejes (`lefttrigger:a2`), la expresión no
   casa y se cae al índice por defecto 13/14, que puede ser otro
   botón o no existir: dos trastes muertos sin aviso. Igual con
   Start/Select en `main.py`. En la RG de Smok vienen como
   botones y funciona; para publicar hay que resolver también ejes
   (el juego ya sabe codificar ejes) o avisar en el log.

9. **Dependencia silenciosa del Python de Ren'Py.** El código usa
   `unicode()` en Menú, resultados, lista de canciones y editor, y
   `xrange` en una ruta de Font.py. En Python 3 eso no existe; si
   en la RG funciona es porque el Python del runtime Ren'Py define
   `unicode` como compatibilidad. Si algún día el runtime cambia o
   se cae al python3 del sistema (el lanzador lo intenta como
   respaldo), el juego petará en el primer menú. Tratamiento:
   definir `unicode = str` en `compat.py` y quitar el `xrange`.

10. **Guardados no atómicos y configuración corrupta.** Config,
    récords (`song.ini`) y canciones del editor se escriben
    directamente sobre el archivo; un Select+Start o un apagón a
    mitad deja el ini corrupto, y `ConfigParser.read` sin proteger
    puede impedir el siguiente arranque. Tratamiento: escribir a
    temporal y renombrar, y si el ini no parsea, apartarlo y
    regenerar.

11. **Prioridad del proceso rebajada para siempre.** El cargador
    pone `setpriority(..., 5)` a todo el proceso en la primera
    carga y nunca lo restaura: el juego entero corre con prioridad
    baja frente al resto del sistema, lo que puede contribuir a los
    underruns de ALSA que se ven en los logs. Era para que las
    cargas no compitieran, pero se aplica al proceso, no al hilo.
    Tratamiento: quitarlo o aplicarlo solo durante la carga.

12. **Reloj de posición de la música.** `get_pos` cuenta desde que
    se llama a `Mix_PlayMusic`, sin el retardo del buffer
    (2048 muestras a 44,1 kHz son unos 46 ms) ni el desplazamiento
    inicial si se empieza a mitad; el juego resta además el delay
    A/V de 100 ms por defecto. Si Smok sigue sintiendo que las
    notas van desplazadas respecto a la música con FPS ya decentes,
    el siguiente ajuste es ese delay, no la ventana de acierto. Las
    líneas `[nota]` de la v1.0.8 lo dirán: si los fallos salen con
    requeridos correctos pero siempre pronto o siempre tarde, es
    sincronía; si salen con trastes distintos, es control.

## Menores

- La B en partida pausa (es CANCEL), además de Start; conviene que
  Smok lo sepa porque es fácil darle sin querer buscando traste.
- Izquierda/derecha en la lista de canciones no salta de página
  (PageUp/PageDown no tienen botón asignado); con muchas canciones
  importadas se hará lento llegar al final.
- La búsqueda de canciones y el nombre en récords necesitan
  teclado; el nombre viene sembrado como Smok y se acepta con A,
  así que no bloquea, pero no se puede cambiar en la consola.
- Subir récords a internet está desactivado por defecto y la URL es
  de la época; si se activa en Opciones intentará conectar a un
  servicio probablemente muerto, sin timeout en `urlopen`.
- El comentario del lanzador que dice que Select+Start no está
  verificado quedó viejo: ya está implementado desde la v1.0.5.
- Los zip están limpios: sin `conf/`, sin caché, sin log, sin
  symlinks, lanzador ejecutable y metadatos en raíz. El parche
  ligero pesa 7,3 MB porque lleva PyOpenGL entero; es correcto,
  pero conviene seguir entregando el completo para autoinstall como
  pidió Smok.

## Orden propuesto para la v1.0.9 (cuando Smok dé el visto bueno)

Primero lo que se nota jugando: parar/fundir solo el canal propio y
liberar chunks (fallos 1 y 2), contabilidad de rasgueos mantenidos
(3) y que una canción mala no tumbe el juego (5). Después lo que
protege la instalación: forzar valores seguros de vídeo/audio (7),
guardado atómico (10) y `unicode = str` (9). El editor (4) merece
decisión aparte: arreglarlo para mando o quitarlo del menú. Nada de
esto se ha tocado aún; la v1.0.8 que Smok está probando es la
referencia y su log con `[nota]` y `[fps]` dirá si el acierto ya va
fino o si queda sincronía por ajustar.
