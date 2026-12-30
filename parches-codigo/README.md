# Parches de codigo

Base: sildur/fretsonfire 1.6.1 (sdist PyPI fretsonfire-1.6.1,
SHA-256 9f2091e947d8662cc854f4890536e3a7bb26d95fcfb53129ebea0f808804b28f),
carpeta src/fretsonfire, sin data/songs (las canciones originales son
propietarias y se retiran; en el paquete van 8 canciones libres de
Debian que no forman parte de este parche).

Aplicar desde la carpeta que contiene fretsonfire/:

  git apply parche-frets-original-v1.0.patch

Verificado con git apply --check --reverse sobre el arbol exacto que
construyo la v1.0. Incluye los PNG re-rasterizados glow/loading/neck.
El resto del port (main.py, compat.py, actualizar_controles.py,
fuente_datos.py, lanzador, PyOpenGL 3.1.7 vendored con cargador por
rutas absolutas y gl4es aarch64 de Frogatto) va como fuentes en este
pack; ver COMO-SE-HIZO.md.

v1.0.1: aplicar despues parche-v1.0.1-viewport.patch (viewport GL a
cero en gl4es/Mali). Verificado con git apply --check --reverse
sobre el arbol exacto que construyo la v1.0.1.

v1.0.2: aplicar despues parche-v1.0.2-contexto-egl.patch
(PYOPENGL_PLATFORM=egl + contextdata sin explotar con contexto a 0;
log RG40XX H 2026-12-30). Verificado con git apply --check
--reverse sobre el arbol exacto que construyo la v1.0.2.

- `parche-v1.0.3-controles-portada-canciones.patch`: suplementario sobre v1.0.2 (A confirma, Select vuelve, raiz no cierra, importador de canciones), verificado con `git apply --check --reverse` sobre el arbol v1.0.3.

- `parche-v1.0.5-cruceta-rendimiento.patch`: suplementario sobre v1.0.4 (crash boton sin mapear, cruceta diagonal por cardinales, nice no acumulativo), verificado con `git apply --check --reverse` sobre el arbol v1.0.5. Ademas: Select+Start y Facil preseleccionada en fuentes/main.py y fuentes/actualizar_controles.py, PNG rapido en fuentes/compat.py y fondos editor/stage_background/keyboard/loading reescalados a <=640 px en el paquete.

- `parche-v1.0.6-contador-fps.patch`: suplementario sobre v1.0.5
  (contador FPS visible reutilizando Timer.fpsEstimate, clave
  video.showfps activada de serie y fila Mostrar FPS en
  Configuracion de video), verificado con
  `git apply --check --reverse` sobre el arbol v1.0.6. Ademas:
  siembra showfps solo si falta en fuentes/actualizar_controles.py
  y prueba aislada en herramientas/prueba_fps.py.

- parche-v1.0.7-optimizacion.patch: mallas por arrays, temporizador, escenario, ventana de acierto (sobre v1.0.6, verificado en reversa).

- parche-v1.0.8-optimizacion-notas.patch: menos trabajo por nota,
  registro [nota] y rasgueo X/Y (sobre v1.0.7, verificado en reversa).
- parche-v1.0.9-auditoria.patch: auditoria completa, canales de
  audio propios, importador seguro, valores seguros, gatillos
  analogicos (sobre v1.0.8, verificado en reversa).
- parche-v1.0.10-regresion-sonido.patch: doble desempaquetado de
  sonido corregido (sobre v1.0.9, verificado en reversa).
- parche-v1.0.11-notas.patch: tocar el traste justo acierta sin
  racha previa, aviso en cuenta atras, registro [tecla]/[traste]
  (sobre v1.0.10, verificado en reversa).
- parche-v1.0.11-sin-fps.patch: cierre final, contador FPS
  apagado por migracion unica fps_v1011 y default False; Smok
  confirmo jugable la v1.0.10 en RG40XX H/Knulli (menu 58,8 fps,
  partida 32-47). Verificado con git apply --check --reverse
  sobre el arbol exacto de la v1.0.11 final. Aplicar en orden
  v1.0 -> v1.0.1 -> v1.0.2 -> v1.0.3 -> v1.0.5 -> v1.0.6 ->
  v1.0.7 -> v1.0.8 -> v1.0.9 -> v1.0.10 -> v1.0.11-notas ->
  v1.0.11-sin-fps. port.json con "version": 4 fijo. Nada subido
  
