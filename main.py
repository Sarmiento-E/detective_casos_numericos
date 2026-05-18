# main.py — Punto de entrada del juego
"""
Detective: Casos Numéricos
Videojuego educativo de métodos numéricos con estética pixel-art retro.

Ejecución:
    python main.py

Requisitos:
    pip install pygame
"""

import os
import sys

# Asegurar que Python encuentre los módulos del proyecto
# (necesario cuando se ejecuta desde otra carpeta)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pygame


def main():
    # Inicialización mínima antes de crear Game
    # (Game.__init__ llama pygame.init() internamente,
    #  pero necesitamos display antes de importar)
    pygame.init()

    from core.game import Game
    game = Game()
    game.run()


if __name__ == "__main__":
    main()