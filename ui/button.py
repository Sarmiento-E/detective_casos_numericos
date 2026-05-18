# ui/button.py
"""
Botón retro pixel-art con estados: normal / hover / pressed.
Coordenadas INTERNAS (320×180).
"""

import pygame
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, AMBER_ON, BLACK, UI_DARK, PIXEL_SCALE,
    ERROR_RED
)
from ui.draw_utils import blit_text


class PixelButton:
    """
    rect  : pygame.Rect en coords INTERNAS
    label : texto del botón
    color : 'green' | 'amber' | 'red'
    key   : pygame.K_xxx para acceso por teclado (opcional)
    """

    def __init__(self, rect: pygame.Rect, label: str,
                 color: str = "green", key: int = None):
        self.rect    = rect
        self.label   = label
        self.key     = key
        self.hovered = False
        self.pressed = False
        self._set_palette(color)

    def _set_palette(self, color: str) -> None:
        if color == "amber":
            self.c_bg      = (55, 27, 0)
            self.c_hover   = (90, 50, 0)
            self.c_press   = (25, 12, 0)
            self.c_border  = AMBER_ON
            self.c_text    = AMBER_ON
        elif color == "red":
            self.c_bg      = (50, 0, 0)
            self.c_hover   = (80, 10, 10)
            self.c_press   = (25, 0, 0)
            self.c_border  = ERROR_RED
            self.c_text    = ERROR_RED
        else:  # green
            self.c_bg      = (0, 28, 0)
            self.c_hover   = (0, 50, 0)
            self.c_press   = (0, 14, 0)
            self.c_border  = PHOSPHOR_ON
            self.c_text    = PHOSPHOR_ON

    # ─────────────────────────────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event,
                     mouse_internal: tuple) -> bool:
        """
        Recibe eventos y posición del mouse en coords INTERNAS.
        Devuelve True si el botón fue activado (click o tecla).
        """
        self.hovered = self.rect.collidepoint(mouse_internal)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered:
                self.pressed = True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            clicked = self.pressed and self.hovered
            self.pressed = False
            if clicked:
                return True

        if event.type == pygame.KEYDOWN and self.key is not None:
            if event.key == self.key:
                return True

        return False

    def draw(self, surface: pygame.Surface,
             font: pygame.font.Font) -> None:
        r = self.rect

        # Sombra
        if not self.pressed:
            pygame.draw.rect(surface, BLACK, r.move(1, 1))

        # Fondo según estado
        bg = (self.c_press  if self.pressed else
              self.c_hover  if self.hovered else
              self.c_bg)
        pygame.draw.rect(surface, bg, r)
        pygame.draw.rect(surface, self.c_border, r, 1)

        # Highlight 3D en borde sup/izq si no está presionado
        if not self.pressed:
            pygame.draw.line(surface, self.c_border,
                             r.topleft, (r.right - 1, r.top))
            pygame.draw.line(surface, self.c_border,
                             r.topleft, (r.left, r.bottom - 1))

        offset = (1, 1) if self.pressed else (0, 0)
        blit_text(surface, font, self.label, self.c_text,
                  r.centerx + offset[0],
                  r.centery + offset[1],
                  anchor="center")