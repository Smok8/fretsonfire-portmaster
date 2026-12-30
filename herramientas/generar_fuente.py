#!/usr/bin/env python3
"""Regenera fuente_datos.py desde las .ttf originales del juego.

Uso en el host (con Pillow):
  python3 generar_fuente.py <carpeta data del juego> <salida.py>

Pre-renderiza default/title a 22 y title/international a 108 px
(los tamanos que usa Data.py; international tambien a 22 porque
SysFont debe devolver una fuente con acentos), charset ASCII +
Latin-1 + simbolos usados por las traducciones, alfa 8 bits por
glifo, todo en JSON+zlib+base85.
"""
import base64
import json
import os
import sys
import zlib

from PIL import Image, ImageDraw, ImageFont

CHARSET = ([chr(c) for c in range(32, 127)]
           + [chr(c) for c in range(161, 256)]
           + list("¡¿€«»“”‘’–—…•★☆←→↑↓"))
FUENTES = [("default.ttf", 22), ("title.ttf", 108),
           ("international.ttf", 22), ("international.ttf", 108)]


def main():
    data, salida = sys.argv[1], sys.argv[2]
    crudo = {}
    for nombre, tam in FUENTES:
        fuente = ImageFont.truetype(os.path.join(data, nombre), tam)
        asc, desc = fuente.getmetrics()
        altura = asc + desc
        glifos = {}
        for ch in CHARSET:
            ancho = max(1, int(round(fuente.getlength(ch))))
            img = Image.new("L", (ancho, altura), 0)
            ImageDraw.Draw(img).text((0, 0), ch, font=fuente, fill=255)
            glifos[ch] = [ancho, altura,
                          base64.b85encode(
                              zlib.compress(img.tobytes(), 9)).decode()]
        crudo["%s|%d" % (nombre, tam)] = {"altura": altura,
                                          "glifos": glifos}
    datos = base64.b85encode(
        zlib.compress(json.dumps(crudo).encode(), 9)).decode()
    lineas = [datos[i:i + 100] for i in range(0, len(datos), 100)]
    with open(salida, "w") as f:
        f.write("# Fuente bitmap pre-renderizada en el host desde las .ttf\n"
                "# originales de Frets on Fire (default/title/international,\n"
                "# 22 y 108 px). pygame_sdl2 no trae pygame.font.\n"
                "import base64, json, zlib\n_DATOS = (\n")
        for linea in lineas:
            f.write("    %r\n" % linea)
        f.write(")\n\n"
                "def cargar():\n"
                "    crudo=json.loads(zlib.decompress(base64.b85decode(_DATOS)))\n"
                "    salida={}\n"
                "    for clave,fuente in crudo.items():\n"
                "        nombre,tam=clave.split(\"|\")\n"
                "        glifos={ch:(g[0],g[1],zlib.decompress(base64.b85decode(g[2])))\n"
                "                for ch,g in fuente[\"glifos\"].items()}\n"
                "        salida[(nombre,int(tam))]={\"altura\":fuente[\"altura\"],\"glifos\":glifos}\n"
                "    return salida\n")
    print("escrito", salida)


if __name__ == "__main__":
    main()
