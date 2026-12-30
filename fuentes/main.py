#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Arranque PortMaster del Frets on Fire ORIGINAL (Unreal Voodoo,
revival Python 3 sildur/fretsonfire 1.6.1, GPL-2.0+).

Este archivo no es el juego: solo prepara el entorno de la consola
(pygame_sdl2 del runtime Ren'Py, gl4es para el OpenGL fijo 1.x,
sustitutos de font/mixer/numpy/PIL en compat.py) y entrega el
control al main original, fretsonfire.FretsOnFire.main().
"""
import ctypes
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
os.chdir(AQUI)


def log(*args):
    print("[arranque]", *args, flush=True)


def precargar_gl():
    """Precarga gl4es por ruta absoluta para que SDL y PyOpenGL
    compartan una sola instancia (la leccion de Frogatto: dos
    copias de gl4es en el proceso = segfault silencioso)."""
    for var in ("FOF_LIBGL", "FOF_LIBGLU"):
        ruta = os.environ.get(var, "")
        if ruta and os.path.isfile(ruta):
            try:
                ctypes.CDLL(ruta, mode=ctypes.RTLD_GLOBAL)
                log(var, "precargada:", ruta)
            except Exception as e:
                log(var, "NO precargo", ruta, e)


def diagnostico(pygame):
    log("python", sys.version.replace("\n", " "))
    for nombre in ("numpy", "PIL", "skia"):
        try:
            m = __import__(nombre)
            log(nombre, "presente", getattr(m, "__version__", "?"))
        except Exception as e:
            log(nombre, "ausente:", e)
    for modulo, atributo in (("display", "set_mode"), ("image", "load"),
                             ("mixer", "init"), ("font", "Font"),
                             ("joystick", "init"), ("transform", "scale"),
                             ("key", "name"), ("mouse", "set_visible")):
        try:
            getattr(getattr(pygame, modulo), atributo)
            log("pygame." + modulo, "presente")
        except Exception as e:
            log("pygame." + modulo, "ausente:", e)
    log("constantes GL de pygame:",
        [n for n in dir(pygame) if n.startswith("GL_")])
    try:
        with open("/proc/self/maps") as f:
            libs = sorted({linea.split()[-1] for linea in f
                           if any(k in linea for k in
                                  ("libGL", "libEGL", "libGLES", "libSDL2"))})
        log("libs GL/SDL mapeadas:", libs)
    except Exception:
        pass


def main():
    precargar_gl()
    try:
        import pygame_sdl2
        pygame_sdl2.import_as_pygame()
        log("pygame via pygame_sdl2 (runtime Ren'Py)")
    except Exception as e:
        log("sin pygame_sdl2 (%s); uso pygame del sistema" % e)
    import pygame
    diagnostico(pygame)

    # El contexto real es EGL (SDL mali + gl4es), no GLX. Hay que
    # decirselo a PyOpenGL antes de que compat lo importe: si elige
    # GLX, glXGetCurrentContext devuelve 0 en la RG y el primer
    # glVertexPointer del menu explota en contextdata (v1.0.1).
    if os.environ.get("FOF_GLES"):
        os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
        log("PYOPENGL_PLATFORM=", os.environ["PYOPENGL_PLATFORM"])

    import compat
    compat.instalar(pygame)

    # pygame.init() del juego intentaria font/mixer ausentes en
    # pygame_sdl2; inicializamos solo lo que existe.
    _init_real = pygame.init

    def init_seguro():
        resultados = []
        for nombre in ("display", "joystick"):
            try:
                getattr(pygame, nombre).init()
                resultados.append(nombre)
            except Exception as e:
                log("pygame.%s.init fallo: %s" % (nombre, e))
        log("pygame.init seguro:", resultados)
        return (len(resultados), 0)

    if os.environ.get("FOF_GLES") or compat.FORCE:
        pygame.init = init_seguro

    # Start = pausa (Escape del original), Select+Start = salir
    # (QUIT, lo trata el propio juego) y registro del contexto GL
    # real tras crear la ventana, para el primer log en la RG.
    import re
    _cfg = os.environ.get("SDL_GAMECONTROLLERCONFIG", "")
    def _boton_o_eje(nombre, defecto):
        m = re.search(r"(?:^|,)%s:b(\d+)" % nombre, _cfg)
        if m:
            return int(m.group(1)), None
        m = re.search(r"(?:^|,)%s:[+-]?a(\d+)" % nombre, _cfg)
        if m:
            log(nombre, "viene como eje", m.group(1),
                "(firmware con gatillos analogicos)")
            return None, int(m.group(1))
        log("AVISO:", nombre, "no viene en SDL_GAMECONTROLLERCONFIG;",
            "uso boton por defecto", defecto)
        return defecto, None
    boton_start, eje_start = _boton_o_eje("start", 10)
    boton_select, eje_select = _boton_o_eje("back", 9)
    _get_real = pygame.event.get
    _pulsados = set()
    _ejes_pulsados = set()

    def get_traducido(*args, **kwargs):
        eventos = _get_real(*args, **kwargs)
        salida = []
        for ev in eventos:
            boton = getattr(ev, "button", None)
            if ev.type == pygame.JOYAXISMOTION and \
                    getattr(ev, "axis", None) in (eje_start, eje_select):
                nombre = "start" if ev.axis == eje_start else "select"
                if ev.value > 0.8 and nombre not in _ejes_pulsados:
                    _ejes_pulsados.add(nombre)
                    if {"start", "select"} <= _ejes_pulsados or \
                            (nombre == "start" and boton_select in _pulsados) or \
                            (nombre == "select" and boton_start in _pulsados):
                        log("Select+Start: salir")
                        salida.append(pygame.event.Event(pygame.QUIT))
                        continue
                    if nombre == "start":
                        salida.append(pygame.event.Event(
                            pygame.KEYDOWN, key=pygame.K_ESCAPE,
                            unicode=""))
                        continue
                elif ev.value < 0.5 and nombre in _ejes_pulsados:
                    _ejes_pulsados.discard(nombre)
                    if nombre == "start":
                        salida.append(pygame.event.Event(
                            pygame.KEYUP, key=pygame.K_ESCAPE,
                            unicode=""))
                        continue
                continue
            if ev.type == pygame.JOYBUTTONDOWN:
                _pulsados.add(boton)
                if {boton_select, boton_start} <= _pulsados or \
                        (boton == boton_start and "select" in _ejes_pulsados) or \
                        (boton == boton_select and "start" in _ejes_pulsados):
                    log("Select+Start: salir")
                    salida.append(pygame.event.Event(pygame.QUIT))
                    continue
            elif ev.type == pygame.JOYBUTTONUP:
                _pulsados.discard(boton)
            if ev.type in (pygame.JOYBUTTONDOWN, pygame.JOYBUTTONUP) \
                    and boton == boton_start:
                tipo = (pygame.KEYDOWN if ev.type == pygame.JOYBUTTONDOWN
                        else pygame.KEYUP)
                salida.append(pygame.event.Event(
                    tipo, key=pygame.K_ESCAPE, unicode=""))
            else:
                salida.append(ev)
        return salida

    pygame.event.get = get_traducido
    _set_mode_real = pygame.display.set_mode

    def set_mode_registrado(*args, **kwargs):
        superficie = _set_mode_real(*args, **kwargs)
        try:
            log("driver de video SDL:", pygame.display.get_driver())
        except Exception as e:
            log("driver de video SDL desconocido:", e)
        try:
            from OpenGL.GL import glGetString, GL_VENDOR, GL_RENDERER, \
                GL_VERSION, glGetIntegerv, GL_VIEWPORT, glViewport
            log("GL vendor/renderer/version:",
                glGetString(GL_VENDOR), glGetString(GL_RENDERER),
                glGetString(GL_VERSION))
            vp = list(glGetIntegerv(GL_VIEWPORT))
            log("GL_VIEWPORT tras ventana:", vp,
                "superficie:", superficie.get_size())
            if vp[2] - vp[0] <= 0 or vp[3] - vp[1] <= 0:
                sw, sh = superficie.get_size()
                glViewport(0, 0, int(sw), int(sh))
                log("GL_VIEWPORT fijado a", sw, sh)
            try:
                from OpenGL import platform as _plataforma_gl
                _ctx = _plataforma_gl.GetCurrentContext()
                log("contexto GL actual (PyOpenGL):", _ctx,
                    hex(_ctx) if isinstance(_ctx, int) else "")
            except Exception as e:
                log("contexto GL actual no legible:", e)
        except Exception as e:
            log("GL sin identificar todavia:", e)
        try:
            with open("/proc/self/maps") as f:
                libs = sorted({linea.split()[-1] for linea in f
                               if any(k in linea for k in
                                      ("libGL", "libEGL", "libGLES"))})
            log("libs GL mapeadas tras ventana:", libs)
        except Exception:
            pass
        return superficie

    pygame.display.set_mode = set_mode_registrado

    from fretsonfire.FretsOnFire import main as main_original
    return main_original(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
