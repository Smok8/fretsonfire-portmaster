#!/usr/bin/env python3
"""Prueba en host del Frets on Fire original: inyecta teclas con
tiempos fijos (menu -> lista de canciones -> dificultad -> partida
-> pausa -> salir) mientras un script externo captura la pantalla
Xvfb. Uso: ver COMO-SE-HIZO.md."""
import os
import sys
import threading
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
GAMEDIR = os.path.join(os.path.dirname(AQUI), "package", "frets-on-fire-original")
sys.path.insert(0, GAMEDIR)
os.chdir(GAMEDIR)


def inyectar():
    import pygame
    # (espera, tecla) ; Return confirma en menus (B en la RG)
    secuencia = [
        (6, pygame.K_RETURN),   # Jugar
        (4, pygame.K_DOWN),     # bajar en la lista
        (2, pygame.K_RETURN),   # elegir cancion
        (3, pygame.K_RETURN),   # dificultad
        (14, pygame.K_F1),      # traste 1
        (1, pygame.K_RETURN),   # rasgueo
        (6, pygame.K_ESCAPE),   # pausa
        (3, pygame.K_ESCAPE),   # seguir / volver
    ]
    for espera, tecla in secuencia:
        time.sleep(espera)
        print("[prueba] tecla", tecla, flush=True)
        pygame.event.post(pygame.event.Event(
            pygame.KEYDOWN, key=tecla, unicode=""))
        time.sleep(0.2)
        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=tecla))


threading.Thread(target=inyectar, daemon=True).start()
import main  # noqa: E402
sys.exit(main.main())
