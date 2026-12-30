#!/usr/bin/env python3
"""Prueba host v1.0.10: regresion AttributeError Sound.sound.

En la RG (log v1.0.9) entrar a la cancion moria en
GuitarScene.run -> Song.play -> guitarTrack.play ->
Channel.play(sound.sound) con 'Sound' object has no attribute
'sound', y el juego saltaba a resultados como si hubiera
terminado. Causa: StreamingSound pasaba self.sound (el Sound
de compat, sin .sound) y Channel.play volvia a desempaquetar.
"""
import os, sys, types
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "package", "frets-on-fire-original")
sys.path.insert(0, RAIZ)

# pygame falso con mixer estilo compat: Sound SIN atributo .sound
pygame = types.ModuleType("pygame")
mixer = types.ModuleType("pygame.mixer")
llamadas = []

class SoundCompat:
    def __init__(self, fichero):
        self.fichero = fichero
        self._chunk = 999
    def play(self, loops=0): llamadas.append(("sound.play", self.fichero))
    def stop(self): llamadas.append(("sound.stop", self.fichero))
    def set_volume(self, v): pass
    def fadeout(self, ms): pass
    def close(self): llamadas.append(("sound.close", self.fichero))

class CanalCompat:
    def __init__(self, id): self._id = id
    def play(self, sonido, loops=0, maxtime=0, fade_ms=0):
        # Como compat.Channel.play: exige sonido._chunk
        llamadas.append(("canal.play", self._id, sonido.fichero,
                         sonido._chunk))
    def stop(self): llamadas.append(("canal.stop", self._id))
    def set_volume(self, v): llamadas.append(("canal.vol", self._id, v))
    def fadeout(self, ms): llamadas.append(("canal.fade", self._id, ms))

mixer.Sound = SoundCompat
mixer.Channel = CanalCompat
mixer.pre_init = lambda *a, **k: None
mixer.init = lambda *a, **k: None
mixer.quit = lambda: None
mixer.get_init = lambda: (44100, -16, 2)
mixer.get_num_channels = lambda: 16
mixer.pause = mixer.unpause = lambda: None
pygame.mixer = mixer
sys.modules["pygame"] = pygame
sys.modules["pygame.mixer"] = mixer

from fretsonfire import Audio
casos = []
def caso(nombre, ok):
    casos.append(bool(ok))
    print(("OK " if ok else "FALLO ") + nombre)

# Camino exacto del log: guitarra canal 1 y ritmo canal 2
guitarra = Audio.StreamingSound(None, Audio.Channel(1), "guitar.ogg")
ritmo = Audio.StreamingSound(None, Audio.Channel(2), "song.ogg")
llamadas.clear()
guitarra.play(); ritmo.play()
caso("guitarra suena en canal 1 sin AttributeError",
     ("canal.play", 1, "guitar.ogg", 999) in llamadas)
caso("ritmo suena en canal 2 sin AttributeError",
     ("canal.play", 2, "song.ogg", 999) in llamadas)

# Channel.play acepta tambien el Sound ya desempaquetado
llamadas.clear()
Audio.Channel(3).play(SoundCompat("preview.ogg"))
caso("Channel.play acepta Sound de compat directo",
     ("canal.play", 3, "preview.ogg", 999) in llamadas)

# Y el Sound del juego entero (sfxChannel y similares)
llamadas.clear()
Audio.Channel(15).play(Audio.Sound("screwup.ogg"))
caso("Channel.play acepta Sound del juego",
     ("canal.play", 15, "screwup.ogg", 999) in llamadas)

# stop/volumen/fadeout siguen en su canal; close libera
llamadas.clear()
guitarra.setVolume(0.1); guitarra.fadeout(300); guitarra.stop()
guitarra.close()
caso("volumen/fade/stop en canal 1",
     ("canal.vol", 1, 0.1) in llamadas
     and ("canal.fade", 1, 300) in llamadas
     and ("canal.stop", 1) in llamadas)
caso("close libera el chunk", ("sound.close", "guitar.ogg") in llamadas)

print("prueba v1.0.10: %d/%d" % (sum(casos), len(casos)))
sys.exit(0 if all(casos) else 1)
