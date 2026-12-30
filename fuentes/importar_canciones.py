#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Importador de canciones para Frets on Fire en PortMaster.

Deja zip en ports/frets-on-fire-original/import/ y al arrancar se
buscan carpetas con notes.mid + audio Ogg (guitar.ogg o song.ogg),
se aplanan y se copian a conf/.fretsonfire/songs/<nombre>/.
v1.0.9: nombre saneado (una carpeta ".." ya no escribe fuera),
audio obligatorio y cabeceras comprobadas, copia a temporal y
renombrado atomico, y si ya existe una cancion con ese nombre no
se sobrescribe: entra como <nombre>-2, -3...
"""
import os
import re
import shutil
import sys
import tempfile
import zipfile

GAMEDIR = os.path.dirname(os.path.abspath(__file__))
IMPORT = os.path.join(GAMEDIR, "import")
DESTINO = os.path.join(GAMEDIR, "conf", ".fretsonfire", "songs")
HECHAS = os.path.join(IMPORT, "hechas")
PERMITIDOS = ("notes.mid", "guitar.ogg", "song.ogg", "rhythm.ogg",
              "song.ini", "label.png", "album.png", "script.txt")


def log(*args):
    print("[canciones]", *args, flush=True)


def sanear(nombre, respaldo):
    nombre = os.path.basename(str(nombre).replace("\\", "/"))
    nombre = re.sub(r"[^A-Za-z0-9 _\-\(\)\[\].']", "_", nombre)
    nombre = nombre.strip(" .")
    if nombre in ("", ".", ".."):
        nombre = respaldo
    return nombre[:80].strip(" .") or respaldo


def cabecera_ok(z, origen, magia):
    try:
        with z.open(origen) as f:
            return f.read(len(magia)) == magia
    except Exception:
        return False


def destino_libre(base):
    destino = os.path.join(DESTINO, base)
    n = 2
    while os.path.exists(destino):
        destino = os.path.join(DESTINO, "%s-%d" % (base, n))
        n += 1
    return destino


def importar_zip(ruta):
    importadas = 0
    respaldo = sanear(os.path.splitext(os.path.basename(ruta))[0],
                       "cancion-importada")
    with zipfile.ZipFile(ruta) as z:
        nombres = z.namelist()
        carpetas = sorted({os.path.dirname(n) for n in nombres
                           if os.path.basename(n).lower() == "notes.mid"})
        for carpeta in carpetas:
            archivos = {}
            for n in nombres:
                if os.path.dirname(n) == carpeta and not n.endswith("/"):
                    archivos[os.path.basename(n).lower()] = n
            if "guitar.ogg" not in archivos and "song.ogg" in archivos:
                archivos["guitar.ogg"] = archivos["song.ogg"]
            if "guitar.ogg" not in archivos:
                log("saltada", carpeta or respaldo,
                    ": sin guitar.ogg ni song.ogg")
                continue
            if not cabecera_ok(z, archivos["notes.mid"], b"MThd"):
                log("saltada", carpeta or respaldo,
                    ": notes.mid no es un MIDI valido")
                continue
            if not cabecera_ok(z, archivos["guitar.ogg"], b"OggS"):
                log("saltada", carpeta or respaldo,
                    ": el audio no es Ogg (convierte .opus en el PC)")
                continue
            base = sanear(os.path.basename(carpeta), respaldo)
            destino = destino_libre(base)
            temporal = tempfile.mkdtemp(prefix=".tmp-", dir=DESTINO)
            try:
                for nombre, origen in archivos.items():
                    if nombre in PERMITIDOS:
                        with z.open(origen) as src, open(
                                os.path.join(temporal, nombre),
                                "wb") as dst:
                            shutil.copyfileobj(src, dst)
                if "song.ini" not in archivos:
                    with open(os.path.join(temporal, "song.ini"), "w",
                              encoding="utf-8") as f:
                        f.write("[song]\nname = %s\nartist = \n"
                                % os.path.basename(destino))
                os.rename(temporal, destino)
            except Exception:
                shutil.rmtree(temporal, ignore_errors=True)
                raise
            log("importada:", os.path.basename(destino), "->", destino)
            importadas += 1
    return importadas


def main():
    os.makedirs(IMPORT, exist_ok=True)
    os.makedirs(DESTINO, exist_ok=True)
    zips = [f for f in sorted(os.listdir(IMPORT))
            if f.lower().endswith(".zip")
            and os.path.isfile(os.path.join(IMPORT, f))]
    if not zips:
        log("sin zip en import/; canciones en conf/.fretsonfire/songs/")
        return 0
    for nombre in zips:
        ruta = os.path.join(IMPORT, nombre)
        try:
            n = importar_zip(ruta)
        except Exception as e:
            log("ERROR con", nombre, ":", e, "(se deja en import/)")
            continue
        if n:
            os.makedirs(HECHAS, exist_ok=True)
            destino_zip = os.path.join(HECHAS, nombre)
            if os.path.exists(destino_zip):
                base, ext = os.path.splitext(nombre)
                i = 2
                while os.path.exists(destino_zip):
                    destino_zip = os.path.join(
                        HECHAS, "%s-%d%s" % (base, i, ext))
                    i += 1
            shutil.move(ruta, destino_zip)
            log(nombre, ":", n, "cancion(es), zip a import/hechas/")
        else:
            log(nombre, ": sin cancion valida (notes.mid + Ogg); "
                "notes.chart no lo lee el original; se deja en import/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
