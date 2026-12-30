# Cómo se juega a Frets on Fire Portable

Frets on Fire es el juego de guitarra de Unreal Voodoo: las notas bajan por un mástil de cinco colores al ritmo de la canción y hay que tocarlas cuando cruzan la línea inferior. Acertar mantiene la guitarra sonando y suma puntos y racha; fallar la silencia hasta el siguiente acierto.

## Objetivo y modos

Elige canción y dificultad —Fácil, Medio, Difícil o Experto según el chart— y termina la canción con la mejor puntuación y racha que puedas. Hay récords, editor de canciones y lista de canciones con preescucha. La dificultad Fácil viene preseleccionada en cada arranque.

## Cómo se toca, paso a paso

1. Las notas bajan por carriles de color: verde, rojo, amarillo, azul y naranja.
2. Mantén el botón del color de la nota: verde **L2**, rojo **L1**, amarillo **R1**, azul **R2**, naranja **A**. Es pisar la cuerda en el traste correcto: se mantiene, no se toca y suelta.
3. Cuando la nota cruce la línea, rasguea con **cruceta arriba o abajo** o con **X/Y**. Sin rasgueo, el color mantenido solo no cuenta en la mecánica clásica, heredada de jugar con el teclado agarrado como una guitarra en PC.
4. Atajo de esta versión: tocar el traste justo cuando la nota cruza la línea también acierta, sin rasguear. El rasgueo clásico sigue valiendo igual.
5. En acordes mantén todos los colores a la vez y rasguea una sola vez. Entre notas seguidas del mismo color no hace falta soltar: un rasgueo por nota.

## Controles

- **Cruceta**: navegar menús; izquierda/derecha salta de página en la lista de canciones; arriba/abajo rasguea en partida.
- **A**: confirma en menús; traste naranja en partida.
- **B**: vuelve; en partida pausa.
- **Start**: pausa en partida.
- **Select+Start**: sale del juego desde cualquier pantalla.
- **X/Y**: rasgueo alternativo.

## Consejos

Empieza en Fácil para aprender el rasgueo sin agobio, mira las notas que vienen y no solo la línea, y mantén los dedos sobre L2/L1/R1/R2/A como sobre los trastes. Si una canción se te atasca, baja la dificultad: los charts difíciles meten acordes y ráfagas.

## Instalación y canciones

Copia el zip completo en `ports/autoinstall` y abre PortMaster; la primera vez puede descargar el runtime Ren'Py con Wi-Fi. Trae 8 canciones libres; para añadir las tuyas, la guía separada `GUIA-CANCIONES.md` explica el importador por zip en `ports/frets-on-fire-original/import/`.

## Problemas frecuentes

- **No acierto ninguna nota**: casi seguro falta el rasgueo o el traste no estaba mantenido al cruzar la línea; prueba el atajo de tocar el traste justo.
- **La guitarra se calla**: es el castigo por fallar; vuelve a sonar al siguiente acierto.
- **Una canción importada no aparece**: debe traer `notes.mid` y audio `.ogg` de verdad; los charts solo `notes.chart` no los lee el original.
- **Algo falla**: pasa el `log.txt` entero de `ports/frets-on-fire-original/` con consola y firmware.
