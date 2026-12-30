#!/usr/bin/env python3
"""Mando virtual logico: Menu real con motor falso e indices crudos
de la RG40XX H de Smok (A=3, B=4, Y=5, X=6, L1=7, R1=8,
Select=9, Start=10, L2=13, R2=14). Nacio del fallo v1.0.2: la A
era volver y en el menu principal cerraba el juego limpio."""
import sys, types, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "package", "frets-on-fire-original"))
pygame = types.ModuleType("pygame")
for i, n in enumerate(["K_RETURN","K_ESCAPE","K_UP","K_DOWN","K_RIGHT",
                       "K_LEFT"] + ["K_F%d" % i for i in range(1,16)] +
                      ["K_RSHIFT","K_LSHIFT","K_RCTRL","K_LCTRL",
                       "K_RALT","K_LALT"]):
    setattr(pygame, n, 100 + i)
pygame.USEREVENT = 24
sys.modules["pygame"] = pygame
class StubGL(types.ModuleType):
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return 0
for nombre in ("OpenGL", "OpenGL.GL", "OpenGL.GLU"):
    m = StubGL(nombre); m.__all__ = []
    sys.modules[nombre] = m
from fretsonfire import Player
# Sustitutos de las capas graficas: solo se prueba la logica de Menu
for nombre, attrs in (("fretsonfire.View", {"Layer": type("Layer", (), {})}),
                      ("fretsonfire.Input", {"KeyListener": type("KeyListener", (), {})}),
                      ("fretsonfire.Data", {}),
                      ("fretsonfire.Theme", {}),
                      ("fretsonfire.Dialogs", {})):
    m = types.ModuleType(nombre)
    for k, v in attrs.items(): setattr(m, k, v)
    sys.modules[nombre] = m
from fretsonfire.Menu import Menu

joy = lambda b: 0x10000 + b
# Reparto v1.0.4+: trastes L2 L1 R1 R2 A, A confirma, B vuelve
mapping = {joy(13):Player.KEY1, joy(7):Player.KEY2, joy(8):Player.KEY3,
           joy(14):Player.KEY4, joy(3):Player.KEY5|Player.ACCEPT,
           joy(4):Player.CANCEL}
class Ctrl:
    def getMapping(self, k): return mapping.get(k)
class Snd:
    def play(self): pass
class Data: acceptSound = cancelSound = selectSound = Snd()
class View:
    def __init__(self): self.popped = []
    def popLayer(self, l): self.popped.append(l)
    def pushLayer(self, l): pass
class Inp:
    controls = Ctrl()
    def removeKeyListener(self, l): pass
class Eng:
    def __init__(self): self.input = Inp(); self.data = Data(); self.view = View()
def menu(onCancel=None):
    m = Menu.__new__(Menu); m.engine = Eng(); m.currentIndex = 0
    m.viewOffset = 0; m.viewSize = 6; m.onCancel = onCancel; m.time = 0
    m.trig = False
    m.choices = [types.SimpleNamespace(
        trigger=lambda e: setattr(m, 'trig', True),
        selectNextValue=lambda: None, selectPreviousValue=lambda: None)]
    return m
casos = []
m = menu(); m.keyPressed(joy(3), '')
casos.append(("A confirma Jugar", m.trig and not m.engine.view.popped))
m = menu(); m.keyPressed(joy(4), '')
casos.append(("B vuelve, no confirma", not m.trig and bool(m.engine.view.popped)))
m = menu(onCancel=lambda: True); m.keyPressed(joy(9), '')
casos.append(("Select en raiz no cierra", not m.engine.view.popped))
m = menu(onCancel=lambda: True); m.keyPressed(pygame.K_ESCAPE, '')
casos.append(("Start/Escape en raiz no cierra", not m.engine.view.popped))
m = menu(); m.keyPressed(joy(9), '')
casos.append(("Select en submenu no hace nada", not m.engine.view.popped))
m = menu(); m.keyPressed(joy(6), '')
casos.append(("X sin mapear no cancela ni confirma",
              not m.engine.view.popped and not m.trig))
for n, ok in casos: print(("OK " if ok else "FALLO ") + n)
assert all(ok for _, ok in casos)
print("mando virtual logico: %d/%d" % (len(casos), len(casos)))
