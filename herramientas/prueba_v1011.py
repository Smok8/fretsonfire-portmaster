#!/usr/bin/env python3
"""Prueba host v1.0.11: tocar el traste sin rasgueo ni racha.

Log v1.0.10 de Smok: partida a 32-47 fps, ni una linea
[rasgueo] ni [nota]. El original solo dejaba tocar (tap) con
racha > 0 y nota tappable, asi que pulsar el traste al llegar
la nota no hacia nada ni sumaba. Ahora la pulsacion del traste
correcto acierta igual que un rasgueo, sin castigar si no
coincide, y cada tecla/traste/rasgueo queda en el log.
"""
import os, sys, types
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "package", "frets-on-fire-original")
sys.path.insert(0, RAIZ)

pygame = types.ModuleType("pygame")
for i, n in enumerate(["K_RETURN", "K_ESCAPE", "K_UP", "K_DOWN",
                       "K_RIGHT", "K_LEFT"] +
                      ["K_F%d" % i for i in range(1, 16)] +
                      ["K_RSHIFT", "K_LSHIFT", "K_RCTRL", "K_LCTRL",
                       "K_RALT", "K_LALT"]):
    setattr(pygame, n, 100 + i)
pygame.USEREVENT = 24
sys.modules["pygame"] = pygame
class StubGL(types.ModuleType):
    def __getattr__(self, n):
        if n.startswith("__"):
            raise AttributeError(n)
        return 0
for nombre in ("OpenGL", "OpenGL.GL", "OpenGL.GLU"):
    m = StubGL(nombre); m.__all__ = []
    sys.modules[nombre] = m

# Config/Song minimos para que Player real importe
config = types.ModuleType("fretsonfire.Config")
config.define = lambda *a, **k: None
config.get = lambda s, k: "0"
sys.modules["fretsonfire.Config"] = config
song_mod = types.ModuleType("fretsonfire.Song")
song_mod.EASY_DIFFICULTY = 2
song_mod.difficulties = {}
class Note:
    def __init__(self, number): self.number = number
song_mod.Note = Note
song_mod.TextEvent = song_mod.PictureEvent = object
song_mod.loadSong = lambda *a, **k: None
sys.modules["fretsonfire.Song"] = song_mod
lang = types.ModuleType("fretsonfire.Language")
lang._ = lambda s: s
sys.modules["fretsonfire.Language"] = lang

from fretsonfire import Player
KEYS = [Player.KEY1, Player.KEY2, Player.KEY3, Player.KEY4, Player.KEY5]

class GuitarFalsa:
    """controlsMatchNotes con la logica real de Guitar.py."""
    def __init__(self, requeridos):
        self.requeridos = requeridos
    def getRequiredNotes(self, song, pos):
        return [(pos, Note(n)) for n in self.requeridos]
    def controlsMatchNotes(self, controls, notes):
        if not notes:
            return False
        req = [n.number for _, n in notes]
        for n, k in enumerate(KEYS):
            if n in req and not controls.getState(k):
                return False
            if n not in req and controls.getState(k) and n > max(req):
                return False
        return True

registros = []
log = types.ModuleType("fretsonfire.Log")
log.info = lambda s: registros.append(s)
log.debug = log.notice = log.warn = log.error = lambda s: None
sys.modules["fretsonfire.Log"] = log
for nombre, attrs in (
        ("fretsonfire.Scene", {"SceneServer": object, "SceneClient": object}),
        ("fretsonfire.Menu", {"Menu": object}),
        ("fretsonfire.Guitar", {"Guitar": object, "KEYS": KEYS}),
        ("fretsonfire.Dialogs", {}), ("fretsonfire.Data", {}),
        ("fretsonfire.Theme", {}), ("fretsonfire.View", {}),
        ("fretsonfire.Audio", {}), ("fretsonfire.Stage", {}),
        ("fretsonfire.Settings", {})):
    m = types.ModuleType(nombre)
    for k, v in attrs.items():
        setattr(m, k, v)
    sys.modules[nombre] = m

from fretsonfire.GuitarScene import GuitarSceneClient

joy = lambda b: 0x10000 + b
hat = lambda x, y: 0x30000 + (y + 1) * 3 + (x + 1)
# Reparto RG: L2=13 L1=7 R1=8 R2=14 A=3 trastes; cruceta/X/Y rasgueo
MAPA = {joy(13): Player.KEY1, joy(7): Player.KEY2, joy(8): Player.KEY3,
        joy(14): Player.KEY4, joy(3): Player.KEY5 | Player.ACCEPT,
        joy(4): Player.CANCEL, joy(6): Player.ACTION1,
        joy(5): Player.ACTION2,
        hat(0, 1): Player.UP | Player.ACTION1,
        hat(0, -1): Player.DOWN | Player.ACTION2}

class Controles:
    def __init__(self): self.flags = 0; self.held = {}
    def keyPressed(self, key):
        c = MAPA.get(key)
        if c:
            self.flags |= c
            return c
        return None
    def keyReleased(self, key):
        c = MAPA.get(key)
        if c:
            self.flags &= ~c
            return c
        return None
    def getState(self, control):
        return self.flags & control

def escena(requeridos):
    e = GuitarSceneClient.__new__(GuitarSceneClient)
    e.controls = Controles()
    e.guitar = GuitarFalsa(requeridos)
    e.song = types.SimpleNamespace(period=500.0)
    e.player = types.SimpleNamespace(streak=0, score=0)
    e.keyBurstTimeout = None
    e.keyBurstPeriod = 90
    e.engine = types.SimpleNamespace(
        timer=types.SimpleNamespace(time=1000.0))
    e.picks = []
    e.doPick = lambda: e.picks.append(True)
    e.getSongPosition = lambda: 10000.0
    return e

casos = []
def caso(nombre, ok):
    casos.append(bool(ok))
    print(("OK " if ok else "FALLO ") + nombre)

# 1. Primera nota, racha 0, solo tocar el traste verde (L2)
e = escena([0]); e.keyPressed(joy(13), '')
caso("traste correcto sin racha ni rasgueo acierta", len(e.picks) == 1)
caso("queda registro [tecla] y [traste]",
     any(r.startswith("[tecla]") for r in registros) and
     any(r.startswith("[traste]") and "coincide=True" in r
         for r in registros))

# 2. Traste equivocado: no acierta y no castiga (sin doPick)
e = escena([0]); e.keyPressed(joy(7), '')
caso("traste equivocado no acierta ni castiga", len(e.picks) == 0)

# 3. Rasgueo clasico cruceta arriba con traste mantenido
e = escena([1]); e.controls.flags = Player.KEY2
e.keyPressed(hat(0, 1), '')
caso("rasgueo cruceta con traste acierta (doPick)", len(e.picks) == 1)
caso("queda registro [rasgueo]",
     any(r.startswith("[rasgueo]") for r in registros))

# 4. Rasgueo X con traste mantenido
e = escena([2]); e.controls.flags = Player.KEY3
e.keyPressed(joy(6), '')
caso("rasgueo X con traste acierta (doPick)", len(e.picks) == 1)

# 5. Acorde: dos trastes, acierta al pulsar el segundo
e = escena([0, 2]); e.keyPressed(joy(13), '')
primero = len(e.picks)
e.keyPressed(joy(8), '')
caso("acorde acierta al completar los trastes",
     primero == 0 and len(e.picks) == 1)

# 6. Soltar el traste de mas completa el acierto
e = escena([0]); e.controls.flags = Player.KEY1 | Player.KEY3
e.keyReleased(joy(8))
caso("soltar traste de mas acierta", len(e.picks) == 1)

assert all(casos), casos
print("prueba v1.0.11: %d/%d" % (len(casos), len(casos)))
