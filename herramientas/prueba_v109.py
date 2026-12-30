#!/usr/bin/env python3
"""Pruebas host v1.0.9: fallos de la auditoria 2026-12-30."""
import os, sys, types, zipfile, tempfile, subprocess, configparser
os.environ["FOF_FORCE_SHIMS"] = "1"
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "package", "frets-on-fire-original")
sys.path.insert(0, RAIZ)
pygame = types.ModuleType("pygame")
for i, n in enumerate(["K_RETURN","K_ESCAPE","K_UP","K_DOWN","K_RIGHT",
                       "K_LEFT"] + ["K_F%d" % i for i in range(1,16)] +
                      ["K_RSHIFT","K_LSHIFT","K_RCTRL","K_LCTRL",
                       "K_RALT","K_LALT"]):
    setattr(pygame, n, 100 + i)
pygame.USEREVENT = 24
sys.modules["pygame"] = pygame
casos = []
def caso(nombre, ok):
    casos.append((nombre, bool(ok)))
    print(("OK " if ok else "FALLO ") + nombre)

# 1. Rasgueos mantenidos: soltar cruceta no apaga X
from fretsonfire import Player
c = Player.Controls.__new__(Player.Controls)
c.flags = 0; c.heldKeys = {}
c.controlMapping = {1: Player.ACTION1, 2: Player.ACTION1,
                    3: Player.KEY5 | Player.ACCEPT}
c.keyPressed(1); c.keyPressed(2)
caso("rasgueo activo con cruceta+X", c.getState(Player.ACTION1))
caso("soltar cruceta no apaga X",
     c.keyReleased(1) is None and c.getState(Player.ACTION1))
caso("soltar X apaga rasgueo",
     c.keyReleased(2) == Player.ACTION1 and not c.getState(Player.ACTION1))
c.keyPressed(3)
caso("A = KEY5|ACCEPT a la vez",
     c.getState(Player.KEY5) and c.getState(Player.ACCEPT))
c.keyReleased(3)
caso("soltar A apaga ambos", not c.flags)

# 2. Audio shim: canal propio, fadeout propio, free chunk
import compat
llamadas = []
class LibFalsa:
    def __getattr__(self, nombre):
        def f(*args):
            llamadas.append((nombre, args))
            if nombre in ("Mix_LoadWAV", "Mix_LoadMUS"):
                return 12345
            if nombre == "Mix_PlayChannel":
                return args[0] if args[0] >= 0 else 7
            return 0
        return f
compat.ctypes.CDLL = lambda *a, **k: LibFalsa()
compat._instalar_audio(pygame)
pygame.mixer.init(44100, -16, 2, 2048)
s1 = pygame.mixer.Sound("guitar.ogg"); s1.play()
s2 = pygame.mixer.Sound("rhythm.ogg")
pygame.mixer.Channel(2).play(s2)
llamadas.clear(); s1.fadeout(500)
caso("fadeout solo canal propio",
     llamadas == [("Mix_FadeOutChannel", (7, 500))])
llamadas.clear(); s1.close()
caso("close para y libera chunk",
     ("Mix_HaltChannel", (7,)) in llamadas and
     any(n == "Mix_FreeChunk" for n, _ in llamadas))
llamadas.clear(); s2.stop()
caso("stop solo canal propio", llamadas == [("Mix_HaltChannel", (2,))])

# 3. Importador: .. saneado, audio obligatorio, no sobrescribe
import importar_canciones as imp
with tempfile.TemporaryDirectory() as td:
    imp.IMPORT = os.path.join(td, "import")
    imp.DESTINO = os.path.join(td, "songs")
    imp.HECHAS = os.path.join(imp.IMPORT, "hechas")
    os.makedirs(imp.IMPORT); os.makedirs(imp.DESTINO)
    ruta = os.path.join(imp.IMPORT, "pack.zip")
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr("../notes.mid", b"MThd" + b"\0" * 20)
        z.writestr("../guitar.ogg", b"OggS" + b"\0" * 20)
        z.writestr("sin-audio/notes.mid", b"MThd" + b"\0" * 20)
        z.writestr("mala/notes.mid", b"XXXX" + b"\0" * 20)
        z.writestr("mala/guitar.ogg", b"OggS" + b"\0" * 20)
    caso("importa solo la valida", imp.main() == 0)
    caso(".. no escribe fuera", os.path.isdir(os.path.join(imp.DESTINO, "pack"))
         and not os.path.exists(os.path.join(td, "notes.mid")))
    caso("sin-audio y mala saltadas",
         sorted(os.listdir(imp.DESTINO)) == ["pack"])
    # segunda vez: no sobrescribe, entra como pack-2
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr("pack/notes.mid", b"MThd" + b"\0" * 20)
        z.writestr("pack/song.ogg", b"OggS" + b"\0" * 20)
    imp.main()
    caso("no sobrescribe existente",
         sorted(os.listdir(imp.DESTINO)) == ["pack", "pack-2"])

# 4. actualizar_controles: ejes, ini corrupto, valores seguros
with tempfile.TemporaryDirectory() as td:
    ini_ruta = os.path.join(td, "fretsonfire.ini")
    with open(ini_ruta, "w") as f:
        f.write("esto no es un ini [[[\n")
    env = dict(os.environ, SDL_GAMECONTROLLERCONFIG=(
        "0300,Pad,platform:Linux,a:b4,b:b3,x:b5,y:b6,"
        "leftshoulder:b7,rightshoulder:b8,back:b9,start:b10,"
        "lefttrigger:a2,righttrigger:a5,dpup:h0.1,dpdown:h0.4,"
        "dpleft:h0.8,dpright:h0.2,"))
    r = subprocess.run([sys.executable,
                        os.path.join(RAIZ, "actualizar_controles.py"),
                        ini_ruta], env=env, capture_output=True, text=True)
    ini = configparser.ConfigParser(); ini.optionxform = str
    ini.read(ini_ruta)
    caso("ini corrupto regenerado", r.returncode == 0 and
         os.path.exists(ini_ruta + ".corrupto"))
    caso("gatillo eje L2 codificado",
         ini.get("player", "key_1") == str(0x20000 + (2 << 4) + 1))
    caso("gatillo eje R2 codificado",
         ini.get("player", "key_4") == str(0x20000 + (5 << 4) + 1))
    caso("valores seguros forzados",
         ini.get("video", "multisamples") == "0" and
         ini.get("video", "resolution") == "640x480" and
         ini.get("audio", "delay") == "25")

# 5. SongInfo con records corruptos no explota
from fretsonfire import Song
with tempfile.TemporaryDirectory() as td:
    carpeta = os.path.join(td, "cancion"); os.makedirs(carpeta)
    ruta = os.path.join(carpeta, "song.ini")
    with open(ruta, "w") as f:
        f.write("[song]\nname = X\nscores = zz-no-hex\n")
    info = Song.SongInfo(ruta)
    caso("records corruptos ignorados", info.highScores == {})

# 6. Loader: excepcion contenida
from fretsonfire.Resource import Loader
from queue import Queue
import threading
class Destino: pass
d = Destino()
loader = Loader(d, "song", lambda: 1 / 0, Queue(),
                threading.BoundedSemaphore(1))
loader.load()
caso("cancion mala no tumba (loader)",
     loader.finish() is None and d.song is None and loader.exception)

assert all(ok for _, ok in casos), casos
print("prueba v1.0.9: %d/%d" % (len(casos), len(casos)))
