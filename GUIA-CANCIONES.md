# Guía para agregar canciones a Frets on Fire Portable

Guía para guardar y consultar luego, pensada para el port de PortMaster
v1.0.11. La idea es sencilla: el juego ya trae 8 canciones
libres listas para tocar, y para añadir más solo hay que dejar archivos
en una carpeta de la tarjeta y arrancar el juego una vez, porque el
propio port trae un importador que hace el trabajo pesado.

## 1. Qué es una canción para este juego

Frets on Fire no lee un MP3 suelto ni un vídeo: cada canción es una
**carpeta** con estos archivos dentro, con esos nombres exactos en
minúsculas:

| Archivo | ¿Obligatorio? | Para qué sirve |
| --- | --- | --- |
| `notes.mid` | Sí | Las notas que bajan por el mástil, con sus dificultades. Sin este archivo no hay canción para el juego. |
| `guitar.ogg` | Sí | La pista de guitarra. Es la que se baja de volumen cuando fallas una nota, como en el original. |
| `song.ogg` | No | El acompañamiento (batería, bajo, voz). Si la canción no lo trae, suena solo la guitarra. |
| `song.ini` | Recomendado | Título y artista que se ven en la lista. Si falta, el importador crea uno básico con el nombre de la carpeta. |
| `label.png` / `album.png` | No | La carátula del cassette en la lista de canciones. |

Dos avisos importantes antes de descargar nada:

- **El juego original solo lee `notes.mid`.** Muchos charts modernos de
  Clone Hero traen `notes.chart` en vez de `notes.mid`, y esos el
  original no los lee: el importador los deja donde estaban y lo anota
  en el registro. Si un chart trae los dos archivos, perfecto, se usa
  el `.mid`.
- **El audio tiene que ser `.ogg`.** Si un chart trae el audio en
  `.opus`, `.mp3` o `.wav`, hay que convertirlo a `guitar.ogg` en el
  PC antes de meterlo, porque el importador solo copia los nombres de
  la tabla de arriba.

## 2. La forma fácil: el importador (recomendada)

Esta es la vía pensada para no pelearse con carpetas anidadas, que es
lo típico de los packs viejos de la época.

1. Consigue canciones en formato Frets on Fire / FoFiX, normalmente
   como un `.zip` por canción o un `.zip` con varias canciones dentro.
   El importador acepta las dos cosas, y también la típica doble
   carpeta (`Cancion/Cancion/notes.mid`), que aplana solo.
2. Copia los `.zip` tal cual, sin descomprimir, en esta carpeta de la
   tarjeta:

   ```
   ports/frets-on-fire-original/import/
   ```

   Si la carpeta `import/` no existe todavía, créala tú con ese
   nombre exacto, o arranca el juego una vez y la crea él solo.
3. Arranca el juego. Antes de abrir el menú, el importador abre cada
   zip, busca dentro las carpetas que contienen `notes.mid`, copia
   cada canción a su sitio y mueve el zip ya importado a
   `import/hechas/`, para no repetir el trabajo en el siguiente
   arranque.
4. Entra en **Jugar** y las canciones nuevas estarán en la lista,
   junto a las 8 que ya venían.

Detalles que conviene saber del importador:

- Si un zip no trae ninguna canción válida (por ejemplo, solo
  `notes.chart`), **se queda en `import/`** y el registro explica por
  qué. No se borra nada.
- Si el zip trae `song.ogg` pero no `guitar.ogg` (formato Clone Hero
  sin pistas separadas), el importador copia ese audio también como
  `guitar.ogg`, para que la canción suene y se pueda tocar.
- Si falta `song.ini`, crea uno básico con el nombre de la carpeta
  como título. Luego puedes editarlo a mano si quieres poner el
  artista bien.
- Los zip importados quedan en `import/hechas/`. Puedes borrarlos de
  ahí cuando compruebes que las canciones aparecen, para recuperar
  espacio en la tarjeta; las canciones ya copiadas no se tocan.
- Si importas una canción con el mismo nombre de carpeta que una que
  ya tenías, **no se sobrescribe la tuya**: la nueva entra con
  sufijo `-2` (y `-3` si hace falta). El importador además exige
  `notes.mid` y Ogg con cabeceras válidas, y sanea los nombres para
  que ningún zip escriba fuera de la carpeta de canciones.

## 3. La forma manual: copiar carpetas

Si ya tienes las carpetas de canción descomprimidas (por ejemplo, de
tu Frets on Fire de PC de la época), puedes copiarlas directamente,
una carpeta por canción, en:

```
ports/frets-on-fire-original/conf/.fretsonfire/songs/
```

Cada carpeta debe contener directamente `notes.mid`, `guitar.ogg` y,
si lo tiene, `song.ini`, sin una carpeta intermedia dentro. Es decir,
esto está bien:

```
conf/.fretsonfire/songs/Mi cancion/notes.mid
conf/.fretsonfire/songs/Mi cancion/guitar.ogg
conf/.fretsonfire/songs/Mi cancion/song.ini
```

Y esto no, porque sobra un nivel:

```
conf/.fretsonfire/songs/Mi cancion/Mi cancion/notes.mid
```

Ojo con el punto de `.fretsonfire`: es una carpeta oculta en Linux, así
que si copias desde el PC puede que tengas que mostrar los archivos
ocultos para verla. Si no aparece, arranca el juego una vez y la crea.

## 4. De dónde sacar canciones hoy

Tienes razón en que hoy cuesta encontrarlas, porque los foros de la
época están casi todos caídos y muchos enlaces viejos están muertos.
Estas son las fuentes que siguen vivas, de más limpia a más
comunitaria:

### Packs libres de Debian (los que ya van dentro)

Las 8 canciones que trae el port salen de aquí, y son libres de verdad,
con licencia clara:

- Muldjord (CC BY-SA 3.0):
  https://packages.debian.org/en/forky/all/fretsonfire-songs-muldjord
- Sectoid (MIT):
  https://packages.debian.org/de/trixie/all/fretsonfire-songs-sectoid

En la página, descarga el paquete `.deb` de arquitectura `all`, ábrelo
como si fuera un zip en el PC, saca las carpetas de canción que hay
dentro y mételas en un `.zip` en `import/`, o cópialas a mano a
`conf/.fretsonfire/songs/`. Como ya van dentro del port, esto solo te
hace falta si quieres recuperarlas tras borrar algo.

### La wiki de la comunidad

La wiki de Frets on Fire sigue viva y explica el formato y dónde
buscar canciones personalizadas:

- https://fretsonfire.wiki/add-custom-songs-frets-on-fire/
- La base clásica de canciones es
  http://fretsonfire.wikidot.com/custom-songs , pero requiere registro
  y muchos enlaces viejos están muertos, así que paciencia: prueba el
  enlace, y si no va, pasa al siguiente.

### Tus discos de Guitar Hero de PS2

Esta es probablemente la vía con más canciones conocidas y con las
dificultades bien hechas, si conservas los discos. El Frets on Fire
clásico de PC trae importador propio: en el PC, con el disco en el
lector o su imagen montada, entra en **Editor de canciones > Importar
canciones de Guitar Hero** y el juego extrae las canciones a carpetas
con el formato exacto. Después copias esas carpetas tal cual a
`conf/.fretsonfire/songs/`, o las metes en un zip en `import/`. Es para
tu uso personal con tus discos, igual que en su época.

### Charts de la comunidad (Clone Hero y similares)

Sitios como https://www.enchor.us/ o https://customsongscentral.com/
tienen miles de charts para uso personal, pero con dos pegas para
nuestro port:

- Solo sirven si el chart trae **`notes.mid`**. Si solo trae
  `notes.chart`, el juego original no lo lee y el importador lo
  dejará en `import/` sin importar.
- El audio a veces viene en `.opus`; en ese caso hay que convertirlo
  a `guitar.ogg` en el PC antes de meterlo.
- Muchos charts de la comunidad traen solo la dificultad Difícil o
  Experto, sin Fácil ni Media. No es un fallo del port: es que el
  chart se hizo así. Si una canción no te deja elegir Fácil, es eso.

## 5. Organizar, respaldar y no perder nada

- Tus canciones, tu configuración y tus récords viven en
  `ports/frets-on-fire-original/conf/`. Instalar una versión nueva del
  port encima, por autoinstall, **no borra** esa carpeta, así que no
  pierdes ni canciones ni récords al actualizar.
- Para hacer copia de seguridad de tu colección, basta copiar la
  carpeta `conf/.fretsonfire/songs/` entera a tu PC o a tu Nextcloud.
  Para restaurarla, se copia de vuelta al mismo sitio.
- El nombre que se ve en la lista sale del `song.ini`, no del nombre
  de la carpeta. Si una canción sale con un nombre raro, edita su
  `song.ini` con un editor de texto y deja algo así:

  ```ini
  [song]
  name = Título de la canción
  artist = Nombre del artista
  ```

- Si la lista de canciones se hace muy larga y lenta al moverte,
  recuerda que mantener la cruceta pulsada recorre la lista sola, y
  que la preescucha ahora espera a que te quedes quieto sobre una
  canción antes de cargar su audio, para no cargar nada mientras te
  mueves.

## 6. Si una canción no aparece o no suena

Revisa en este orden, que es el orden en que suelen fallar las cosas:

1. **Mira el registro.** Tras arrancar, el archivo
   `ports/frets-on-fire-original/log.txt` trae líneas `[canciones]`
   que dicen qué se importó, qué zip se movió a `import/hechas/` y
   qué zip se quedó en `import/` y por qué.
2. **¿El zip sigue en `import/`?** Entonces no traía `notes.mid`
   dentro (probablemente solo `notes.chart`), o el zip está dañado.
   Ábrelo en el PC y comprueba que dentro hay una carpeta con
   `notes.mid` y `guitar.ogg`.
3. **¿La canción aparece pero no suena?** Comprueba que el audio se
   llama exactamente `guitar.ogg` y que es un Ogg de verdad, no un
   MP3 renombrado. Si venía en `.opus`, conviértelo a Ogg en el PC.
4. **¿Suena pero no bajan notas, o solo hay una dificultad?** Es el
   chart: o el `notes.mid` está vacío para esa dificultad, o el chart
   solo se hizo en Difícil. Prueba otra dificultad u otra canción.
5. **¿La copiaste a mano y no aparece?** Casi seguro sobra un nivel
   de carpeta, como en el ejemplo malo de la sección 3, o la carpeta
   quedó fuera de `conf/.fretsonfire/songs/`. La vía del importador
   evita este fallo, porque aplana solo.
6. **¿El título sale raro?** Edita el `song.ini` de esa canción como
   en la sección 5.

Y si nada de eso lo explica, pasa el `log.txt` entero, que con las
líneas `[canciones]` se ve exactamente qué hizo el importador sin
adivinar.
