#!/bin/bash
# Frets on Fire ORIGINAL v1.0.11 - codigo original de Unreal Voodoo
# (revival Python 3 sildur/fretsonfire 1.6.1, GPL-2.0+) corriendo
# tal cual sobre pygame_sdl2 del runtime Ren'Py de PortMaster, con
# gl4es traduciendo su OpenGL fijo 1.x a GLES2 de la Mali.
# No es un motor nuevo ni una copia: es el juego original, con su
# menu, su escenario, su editor y sus dificultades.
# Controles: trastes L2 L1 R1 R2 A, rasgueo cruceta arriba/abajo,
# A confirma, B vuelve, Start pausa en partida, salir desde Salir
# (volver en el menu principal no cierra el juego).

XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi
source "$controlfolder/control.txt"
[ -f "${controlfolder}/mod_${CFW_NAME}.txt" ] && source "${controlfolder}/mod_${CFW_NAME}.txt"
get_controls

GAMEDIR=/$directory/ports/frets-on-fire-original
CONFDIR="$GAMEDIR/conf"
mkdir -p "$CONFDIR/.fretsonfire/songs"
cd "$GAMEDIR" || exit 1
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1
echo "=== Frets on Fire ORIGINAL v1.0.11 (upstream 1.6.1) ==="
echo "CFW_NAME=$CFW_NAME directory=$directory DISPLAY=${DISPLAY_WIDTH}x${DISPLAY_HEIGHT}"
export SDL_GAMECONTROLLERCONFIG="${SDL_GAMECONTROLLERCONFIG:-$sdl_controllerconfig}"
echo "SDL_GAMECONTROLLERCONFIG=$SDL_GAMECONTROLLERCONFIG"
export HOME="$CONFDIR"
export LANG="es_ES.UTF-8" LC_ALL="es_ES.UTF-8" LANGUAGE="es"
export PYTHONPYCACHEPREFIX="$CONFDIR/pycache"
export PYTHONUNBUFFERED=1

# --- Graficos: OpenGL fijo 1.x original sobre GLES2 con gl4es ---
# Al contrario que en el Trivial (2D), aqui SI queremos la ventana
# OpenGL de pygame_sdl2: nada de PYGAME_SDL2_AVOID_GL.
unset PYGAME_SDL2_AVOID_GL
export FOF_GLES=1
export FOF_LIBGL="$GAMEDIR/gl4es.aarch64/libGL.so.1"
export FOF_LIBEGL="$GAMEDIR/gl4es.aarch64/libEGL.so.1"
export PYOPENGL_USE_ACCELERATE=0
# El contexto real es EGL (SDL mali + gl4es), no GLX: sin esto
# PyOpenGL elige la plataforma GLX, glXGetCurrentContext devuelve
# 0 y el primer glVertexPointer del menu muere en contextdata.
export PYOPENGL_PLATFORM=egl
export LIBGL_STACKTRACE=1
export LIBGL_NOBANNER=1 LIBGL_LOG=0 LIBGL_DEBUG=0
# Preguntar a PortMaster que modo ES/framebuffer quiere este CFW.
if [ -f "${controlfolder}/libgl_${CFW_NAME}.txt" ]; then
  source "${controlfolder}/libgl_${CFW_NAME}.txt"
elif [ -f "${controlfolder}/libgl_default.txt" ]; then
  source "${controlfolder}/libgl_default.txt"
fi
echo "tras libgl: LIBGL_ES=${LIBGL_ES:-} LIBGL_FB=${LIBGL_FB:-} LD_LIBRARY_PATH=$LD_LIBRARY_PATH"
# gl4es.aarch64 NUNCA en LD_LIBRARY_PATH: su cargador encontraria
# su propio libEGL envoltorio en vez del EGL real del firmware y
# se llamaria a si mismo hasta segfault silencioso (leccion
# Frogatto v1.1-v1.6). SDL y PyOpenGL reciben rutas absolutas.
LD_LIBRARY_PATH="$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v "gl4es" | paste -sd: -)"
export LD_LIBRARY_PATH
if [ "$CFW_NAME" = "knulli" ]; then
  # Knulli/H700: entorno conocido bueno, sin fiarse de la deteccion
  # libgl (sin glxinfo cae a GBM y la pantalla queda negra).
  export LIBGL_ES=2
  export LIBGL_FB=2
  export SDL_VIDEODRIVER=mali
  echo "Knulli: LIBGL_FB=2 SDL_VIDEODRIVER=mali forzados"
fi
export SDL_VIDEO_GL_DRIVER="$GAMEDIR/gl4es.aarch64/libGL.so.1"
export SDL_VIDEO_EGL_DRIVER="$GAMEDIR/gl4es.aarch64/libEGL.so.1"
# gl4es debe usar el EGL/GLES REALES del firmware, nunca el envoltorio.
find_sys_lib() {
  local name="$1" d
  for d in /usr/lib64 /usr/lib /lib64 /lib \
           /usr/lib/aarch64-linux-gnu /usr/local/lib; do
    if [ -e "$d/$name" ]; then echo "$d/$name"; return 0; fi
  done
  return 1
}
SYS_EGL="$(find_sys_lib libEGL.so.1 || find_sys_lib libmali.so || true)"
SYS_GLES="$(find_sys_lib libGLESv2.so.2 || find_sys_lib libGLESv2.so || find_sys_lib libmali.so || true)"
[ -n "$SYS_EGL" ] && export LIBGL_EGL="$SYS_EGL"
[ -n "$SYS_GLES" ] && export LIBGL_GLES="$SYS_GLES"
echo "LIBGL_ES=$LIBGL_ES LIBGL_FB=$LIBGL_FB SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-}"
echo "SDL_VIDEO_GL_DRIVER=$SDL_VIDEO_GL_DRIVER"
echo "SDL_VIDEO_EGL_DRIVER=$SDL_VIDEO_EGL_DRIVER"
echo "LIBGL_EGL=${LIBGL_EGL:-} LIBGL_GLES=${LIBGL_GLES:-}"
echo "LD_LIBRARY_PATH=$LD_LIBRARY_PATH"

# --- Runtime Ren'Py: Python 3.12 + pygame_sdl2 ---
runtime="renpy_8.3.4"
if [ ! -f "$controlfolder/libs/${runtime}.squashfs" ]; then
  if [ -f "$controlfolder/harbourmaster" ]; then
    $ESUDO $controlfolder/harbourmaster --quiet --no-check runtime_check "${runtime}.squashfs"
  fi
fi
renpydir="$GAMEDIR/renpy"
PYTHON_BIN=""
if [ -f "$controlfolder/libs/${runtime}.squashfs" ]; then
  $ESUDO mkdir -p "$renpydir"
  $ESUDO umount "$renpydir" 2>/dev/null
  $ESUDO mount "$controlfolder/libs/${runtime}.squashfs" "$renpydir"
  for cand in "$renpydir/lib/py3-linux-aarch64/python" \
              "$renpydir/lib/py3-linux-aarch64/python3" \
              "$renpydir/bin/python3" "$renpydir/bin/python" \
              "$renpydir/python3" "$renpydir/python"; do
    if [ -x "$cand" ]; then PYTHON_BIN="$cand"; break; fi
  done
  if [ -z "$PYTHON_BIN" ]; then
    PYTHON_BIN=$(find "$renpydir" -maxdepth 4 -type f -name "python3*" 2>/dev/null | head -n 1)
  fi
  PYGAME_DIR=$(find "$renpydir" -maxdepth 5 -type d -name "pygame_sdl2" 2>/dev/null | head -n 1)
  echo "runtime montado: PYTHON_BIN=$PYTHON_BIN PYGAME_DIR=$PYGAME_DIR"
  if [ -n "$PYGAME_DIR" ]; then
    export PYTHONPATH="$(dirname "$PYGAME_DIR"):$renpydir/lib/python3.9:$renpydir/lib/python3.12:$PYTHONPATH"
  fi
  export PYTHONHOME="$renpydir"
  export LD_LIBRARY_PATH="$renpydir/lib/py3-linux-aarch64:$LD_LIBRARY_PATH"
  export FOF_RENPY="$renpydir"
fi
if [ -z "$PYTHON_BIN" ] || [ ! -x "$PYTHON_BIN" ]; then
  echo "AVISO: sin Python del runtime Ren'Py, pruebo el python3 del sistema"
  PYTHON_BIN=$(command -v python3 || true)
  unset PYTHONHOME
fi
if [ -z "$PYTHON_BIN" ]; then
  pm_message "Frets on Fire necesita el runtime Ren'Py de PortMaster. Abre PortMaster con Wi-Fi para descargarlo."
  sleep 5
  pm_finish 2>/dev/null
  exit 1
fi
echo "Usando Python: $PYTHON_BIN"
"$PYTHON_BIN" -c "import sys; print(sys.version)" 2>&1

# Configuracion y controles desde el mando real de esta consola.
"$PYTHON_BIN" "$GAMEDIR/actualizar_controles.py" \
  "$CONFDIR/.fretsonfire/fretsonfire.ini" 2>&1
# Canciones en zip dejadas en import/: se aplanan a conf/.../songs/
"$PYTHON_BIN" "$GAMEDIR/importar_canciones.py" 2>&1

# Sin gptokeyb: el juego lee el mando nativo. Select+Start sale
# desde cualquier pantalla (main.py) y tambien la opcion Salir.
echo "sin gptokeyb: mando nativo, Select+Start sale"
pm_platform_helper "$PYTHON_BIN" 2>/dev/null
"$PYTHON_BIN" "$GAMEDIR/main.py" -v
EXIT=$?
echo "Frets on Fire ORIGINAL exit code: $EXIT"
if [[ "$PM_CAN_MOUNT" != "N" ]]; then
  $ESUDO umount "$renpydir" 2>/dev/null
fi
pm_finish 2>/dev/null
exit $EXIT
