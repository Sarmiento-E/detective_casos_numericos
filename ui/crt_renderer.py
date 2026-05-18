# ui/crt_renderer.py
"""
CRTRenderer: convierte el render interno (320x180) a pantalla completa
con efectos de monitor CRT antiguo.

Modificado para eliminar las sombras molestas de las esquinas.
"""

import pygame
import random
import math
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    RENDER_WIDTH, RENDER_HEIGHT, PIXEL_SCALE,
    CRT_SCANLINE_ALPHA, CRT_FLICKER_SPEED,
    CRT_VIGNETTE_RADIUS, PHOSPHOR_DIM
)


class CRTRenderer:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen

        # Surface interna donde los estados dibujan (baja resolución)
        self.surface = pygame.Surface((RENDER_WIDTH, RENDER_HEIGHT))

        # Capas estáticas (se construyen una vez)
        self._scanlines = self._build_scanlines()
        self._vignette  = self._build_vignette()
        self._border    = self._build_border()

        # Estado de flicker
        self._flicker_t     = 0.0
        self._flicker_alpha = 0

    def render(self, dt: float) -> None:
        """
        Llamar al FINAL de cada frame, después de que el estado
        haya terminado de dibujar en self.surface.
        """
        self._update_flicker(dt)

        # 1. Escalar sin interpolación (efecto pixel-perfect)
        scaled = pygame.transform.scale(
            self.surface, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        # 2. Flicker de brillo
        if self._flicker_alpha > 0:
            flk = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flk.fill((20, 40, 10, self._flicker_alpha))
            scaled.blit(flk, (0, 0))

        # 3. Volcar a pantalla
        self.screen.blit(scaled, (0, 0))

        # 4. Scanlines (Mantienen el estilo retro sin estorbar las esquinas)
        self.screen.blit(self._scanlines, (0, 0))

        # self.screen.blit(self._vignette, (0, 0))
        # self.screen.blit(self._border, (0, 0))

    def _update_flicker(self, dt: float) -> None:
        self._flicker_t += dt
        if self._flicker_t >= CRT_FLICKER_SPEED:
            self._flicker_t = 0.0
            self._flicker_alpha = random.choice([0, 0, 0, 4, 8, 4])

    def _build_scanlines(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        color = (0, 0, 0, CRT_SCANLINE_ALPHA)
        for y in range(0, SCREEN_HEIGHT, 2):
            pygame.draw.line(surf, color, (0, y), (SCREEN_WIDTH, y))
        return surf

    def _build_vignette(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        return surf

    def _build_border(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        return surf