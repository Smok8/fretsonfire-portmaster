#!/usr/bin/env python3
"""Portada comercial v1.0.4: logo en llamas + tipo con teclado,
«Portable» en el mismo estilo llama a la izquierda y, en la esquina
inferior izquierda, la version portada (1.6.1, no la nuestra) y
el creador original (Unreal Voodoo). Sin ORIGINAL, sin version
nuestra y sin caracteristicas, como pidio Smok."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(os.path.dirname(AQUI), "cover-frets-v102.png")
SALIDA = os.path.join(os.path.dirname(AQUI), "cover-frets-v104.png")
TTF = os.path.join(os.path.dirname(AQUI), "package",
                   "frets-on-fire-original", "fretsonfire", "data",
                   "default.ttf")

im = Image.open(BASE).convert("RGB")
W, H = im.size

# --- Portable, estilo llama ---
texto = "Portable"
fuente = ImageFont.truetype(TTF, 44)
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(capa)
bbox = d.textbbox((0, 0), texto, font=fuente, stroke_width=2)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
# a la izquierda: FIRE ocupa la derecha del logo (x~400-625, y~35-145)
x = 14  # Portable a la izquierda, como pidio Smok
y = 146
# mascara del texto
mascara = Image.new("L", (W, H), 0)
dm = ImageDraw.Draw(mascara)
dm.text((x - bbox[0], y - bbox[1]), texto, font=fuente, fill=255,
        stroke_width=2)
# degradado vertical amarillo -> naranja -> rojo
grad = Image.new("RGB", (1, th + 8))
for i in range(th + 8):
    t = i / max(1, th + 7)
    if t < 0.45:
        r, g, b = 255, int(235 - 120 * (t / 0.45)), int(120 - 110 * (t / 0.45))
    else:
        r, g, b = 255, int(115 - 85 * ((t - 0.45) / 0.55)), 10
    grad.putpixel((0, i), (r, g, b))
grad_full = Image.new("RGB", (W, H), (0,0,0))
grad_full.paste(grad.resize((W, th + 8)), (0, y - 4))
grad = grad_full
# resplandor
glow = Image.new("RGBA", (W, H), (255, 90, 0, 0))
glow.putalpha(mascara.filter(ImageFilter.GaussianBlur(9)))
im.paste(Image.alpha_composite(im.convert("RGBA"), glow).convert("RGB"),
         (0, 0))
# contorno oscuro + relleno degradado
contorno = Image.new("RGBA", (W, H), (60, 5, 0, 0))
contorno.putalpha(mascara.filter(ImageFilter.MaxFilter(5)))
im.paste(Image.alpha_composite(im.convert("RGBA"), contorno).convert("RGB"),
         (0, 0))
im.paste(grad, (0, 0), mascara)

# --- esquina inferior izquierda: version portada + creador ---
d = ImageDraw.Draw(im)
f_peq = ImageFont.truetype(TTF, 21)
linea = "v1.6.1 · Unreal Voodoo"
d.text((14, H - 34), linea, font=f_peq, fill=(255, 190, 110),
       stroke_width=1, stroke_fill=(40, 5, 0))

im.save(SALIDA)
print(SALIDA, im.size)
