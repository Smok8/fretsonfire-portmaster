#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Siembra/actualiza fretsonfire.ini para la RG.

Los indices crudos de boton se resuelven desde SDL_GAMECONTROLLERCONFIG
(que pasa PortMaster), nunca se asumen: en la RG40XX H de Smok
A fisica=3, B=4, Y=5, X=6, L1=7, R1=8, Select=9, Start=10,
L2=13, R2=14, pero otro firmware puede numerar distinto.

Reparto (fisico, izquierda a derecha), el que propuso Smok:
  trastes 1-5 : L2(verde) L1(rojo) R1(amarillo) R2(azul) A(naranja)
  rasgueo     : cruceta arriba/abajo (pulgar izquierdo)
  menus       : cruceta mueve, A confirma, B vuelve (lo normal)
  pausa       : Start solo en partida (Escape en GuitarScene)
  menu raiz   : volver no cierra; se sale solo con la opcion Salir
El juego original codifica los botones de joystick como
0x10000 + boton y la cruceta como 0x30000 + posicion.
"""
import configparser
import os
import re
import sys

RUTA = sys.argv[1]
CONFIG = os.environ.get("SDL_GAMECONTROLLERCONFIG", "")


def boton(nombre, defecto):
    m = re.search(r"(?:^|,)%s:b(\d+)" % re.escape(nombre), CONFIG)
    return int(m.group(1)) if m else defecto


def joy(nombre, defecto):
    return str(0x10000 + boton(nombre, defecto))


def boton_o_eje(nombre, defecto):
    """Boton bN o gatillo analogico aN segun el firmware.

    En la RG40XX H los gatillos vienen como botones; en otros
    firmwares (ROCKNIX) pueden venir como ejes. El juego codifica
    un eje en alto como 0x20000 + (eje << 4) + 1 y lo dispara al
    pasar de 0.8, que es justo el recorrido de un gatillo.
    """
    m = re.search(r"(?:^|,)%s:b(\d+)" % re.escape(nombre), CONFIG)
    if m:
        return str(0x10000 + int(m.group(1))), "boton %s" % m.group(1)
    m = re.search(r"(?:^|,)%s:[+-]?a(\d+)" % re.escape(nombre), CONFIG)
    if m:
        eje = int(m.group(1))
        return str(0x20000 + (eje << 4) + 1), "eje %d" % eje
    print("[controles] AVISO: %s no viene en SDL_GAMECONTROLLERCONFIG; "
          "uso boton por defecto %d" % (nombre, defecto))
    return str(0x10000 + defecto), "defecto %d" % defecto


def hat(x, y):
    return str(0x30000 + (y + 1) * 3 + (x + 1))


ini = configparser.ConfigParser()
ini.optionxform = str
if os.path.isfile(RUTA):
    try:
        ini.read(RUTA, encoding="iso-8859-1")
    except Exception as e:
        print("[controles] ini corrupto (%r); se aparta y regenera" % e)
        try:
            os.replace(RUTA, RUTA + ".corrupto")
        except OSError:
            pass
        ini = configparser.ConfigParser()
        ini.optionxform = str


def poner(seccion, clave, valor, solo_si_falta=False):
    if not ini.has_section(seccion):
        ini.add_section(seccion)
    if solo_si_falta and ini.has_option(seccion, clave):
        return
    ini.set(seccion, clave, str(valor))


# Ajustes que manda el jugador en Opciones: solo primera vez.
poner("game", "language", "Spanish", True)
poner("game", "autopreview", "True", True)
poner("player", "name", "Smok", True)
# Valores seguros forzados en cada arranque: en Opciones ya no
# se ofrecen, y un ini viejo con MSAA 8x, otra resolucion, FPS 1
# o buffer enorme dejaba el juego injugable sin forma de volver.
poner("game", "uploadscores", "False")
poner("video", "fullscreen", "True")
poner("video", "resolution", "640x480")
poner("video", "multisamples", "0")
poner("video", "fps", "60")
poner("engine", "highpriority", "False")
poner("audio", "frequency", "44100")
poner("audio", "bits", "16")
poner("audio", "stereo", "True")
poner("audio", "buffersize", "2048")
# Escala de texto: se respeta pero recortada a lo legible.
try:
    _escala = float(ini.get("video", "fontscale"))
except Exception:
    _escala = 1.0
poner("video", "fontscale", str(max(0.8, min(1.2, _escala))))
# Delay A/V: el reloj de posicion ya descuenta el buffer, asi
# que el 100 ms heredado dejaba la musica por delante de las
# notas. Migracion unica a 25 ms; despues manda Opciones.
if not ini.has_option("game", "delay_v109"):
    poner("audio", "delay", "25")
    poner("game", "delay_v109", "1")
# Contador FPS: fue herramienta de diagnostico (v1.0.6-v1.0.10) y
# Smok confirmo jugable la v1.0.10; la v1.0.11 final va sin
# contador en pantalla. Migracion unica a apagado; despues manda
# Opciones > Configuracion de video > Mostrar FPS si alguien lo
# quiere volver a encender. El log sigue anotando [fps] cada 5 s.
if not ini.has_option("game", "fps_v1011"):
    poner("video", "showfps", "False")
    poner("game", "fps_v1011", "1")
# Facil preseleccionada en cada arranque (Smok); en la
# sesion puede elegir otra dificultad tras la cancion.
poner("player", "difficulty", "2")

# Controles: se reescriben en cada arranque desde el mando real.
# Ojo con los nombres SDL en Nintendo: SDL a = B fisica (abajo),
# SDL b = A fisica (derecha), SDL x = Y fisica, SDL y = X fisica.
_lt, _lt_txt = boton_o_eje("lefttrigger", 13)
_rt, _rt_txt = boton_o_eje("righttrigger", 14)
poner("player", "key_1", _lt)                       # L2 verde
poner("player", "key_2", joy("leftshoulder", 7))   # L1 rojo
poner("player", "key_3", joy("rightshoulder", 8))  # R1 amarillo
poner("player", "key_4", _rt)                       # R2 azul
poner("player", "key_5", joy("b", 3))              # A fisica naranja
poner("player", "key_action1", hat(0, 1))          # cruceta arriba rasguea
poner("player", "key_action2", hat(0, -1))         # cruceta abajo rasguea
poner("player", "key_pick_alt1", joy("y", 6))          # X fisica rasguea
poner("player", "key_pick_alt2", joy("x", 5))          # Y fisica rasguea
poner("player", "key_accept", joy("b", 3))          # A fisica: confirmar
poner("player", "key_cancel", joy("a", 4))          # B fisica: volver
poner("player", "key_up", hat(0, 1))
poner("player", "key_down", hat(0, -1))
poner("player", "key_left", hat(-1, 0))
poner("player", "key_right", hat(1, 0))

os.makedirs(os.path.dirname(RUTA), exist_ok=True)
_temporal = RUTA + ".tmp"
with open(_temporal, "w", encoding="iso-8859-1") as f:
    ini.write(f)
    f.flush()
    os.fsync(f.fileno())
os.replace(_temporal, RUTA)
print("[controles] ini actualizado:", RUTA)
print("[controles] A confirma/naranja=%s B vuelve=%s Start=pausa trastes L2=%s L1=%s R1=%s R2=%s A=%s rasgueo cruceta arriba/abajo o X/Y"
      % (boton("b", 3), boton("a", 4),
         _lt_txt, boton("leftshoulder", 7),
         boton("rightshoulder", 8), _rt_txt,
         boton("b", 3)))
