#!/usr/bin/env python3
"""Prueba aislada del contador FPS v1.0.6.

Extrae GameEngine.renderFpsCounter del codigo real y lo ejecuta
con GL, fuente, vista, temporizador y log falsos. Comprueba el
texto, los colores por tramo, el apagado desde configuracion y
que el log solo recibe una linea [fps] cada cinco segundos.
"""
import ast
import os
import types

AQUI = os.path.dirname(os.path.abspath(__file__))
RUTA = os.path.join(os.path.dirname(AQUI), "package",
                    "frets-on-fire-original", "fretsonfire",
                    "GameEngine.py")
arbol = ast.parse(open(RUTA, encoding="utf-8").read())
metodo = None
for nodo in ast.walk(arbol):
    if isinstance(nodo, ast.FunctionDef) and nodo.name == "renderFpsCounter":
        metodo = nodo
        break
assert metodo is not None
modulo = ast.Module(body=[metodo], type_ignores=[])
ast.fix_missing_locations(modulo)

llamadas = []
logs = []


def registrar(nombre):
    return lambda *args: llamadas.append((nombre, args))


entorno = {
    "Log": types.SimpleNamespace(info=lambda texto: logs.append(texto)),
    "GL_CURRENT_BIT": 1,
    "GL_ENABLE_BIT": 2,
    "GL_TEXTURE_2D": 3,
    "GL_BLEND": 4,
    "GL_SRC_ALPHA": 5,
    "GL_ONE_MINUS_SRC_ALPHA": 6,
    "GL_QUADS": 7,
}
for nombre in ("glPushAttrib", "glDisable", "glEnable", "glBlendFunc",
               "glColor4f", "glBegin", "glVertex2f", "glEnd",
               "glColor3f", "glPopAttrib"):
    entorno[nombre] = registrar(nombre)
exec(compile(modulo, RUTA, "exec"), entorno)
render = entorno["renderFpsCounter"]


class Fuente:
    def getStringSize(self, texto, scale=0.002):
        return (len(texto) * 0.012, 0.03)

    def render(self, texto, pos, scale=0.002):
        llamadas.append(("texto", (texto, pos, scale)))


class Vista:
    def setOrthogonalProjection(self, normalize=True):
        llamadas.append(("proyeccion", (normalize,)))

    def resetProjection(self):
        llamadas.append(("restaurar", ()))


def motor(fps, ticks, mostrar=True):
    return types.SimpleNamespace(
        timer=types.SimpleNamespace(fpsEstimate=fps, ticks=ticks),
        fpsLogTick=0,
        config=types.SimpleNamespace(
            get=lambda seccion, clave: mostrar),
        data=types.SimpleNamespace(font=Fuente()),
        view=Vista(),
    )


casos = []
for fps, color in ((60, (0.35, 1.0, 0.35)),
                   (42, (1.0, 0.85, 0.25)),
                   (24, (1.0, 0.35, 0.30))):
    llamadas.clear(); logs.clear()
    e = motor(fps, 6000)
    render(e)
    textos = [a for n, a in llamadas if n == "texto"]
    colores = [a for n, a in llamadas if n == "glColor3f"]
    casos.append(("FPS %d visible y color correcto" % fps,
                  textos and textos[0][0] == "FPS %d" % fps
                  and colores == [color]
                  and logs == ["[fps] %.1f" % fps]
                  and e.fpsLogTick == 6000))

llamadas.clear(); logs.clear()
e = motor(60, 6000, mostrar=False)
render(e)
casos.append(("apagado en opciones no dibuja, pero registra",
              not [1 for n, a in llamadas if n == "texto"]
              and logs == ["[fps] 60.0"]))

llamadas.clear(); logs.clear()
e = motor(59.8, 4999)
render(e)
casos.append(("sin linea de log antes de cinco segundos",
              logs == [] and e.fpsLogTick == 0))

for nombre, ok in casos:
    print(("OK " if ok else "FALLO ") + nombre)
assert all(ok for _, ok in casos)
print("contador FPS: %d/%d" % (len(casos), len(casos)))
