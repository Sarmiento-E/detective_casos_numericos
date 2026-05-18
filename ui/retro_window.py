# ui/retro_window.py
"""
Ventana modal estilo MS-DOS / Windows 3.1.
Todas las coordenadas son INTERNAS (320×180).

  ┌─[ TÍTULO ]─────────────────┐
  │                             │
  │   área de contenido         │
  │                             │
  └─────────────────────────────┘
"""

import pygame
from settings import (
    UI_DARK, UI_PANEL, UI_BORDER, UI_LIGHT,
    PHOSPHOR_ON, PHOSPHOR_FADE,
    AMBER_ON, AMBER_FADE,
    BLACK, PIXEL_SCALE
)
from ui.draw_utils import blit_text


class RetroWindow:
    """
    rect  : pygame.Rect en coords INTERNAS
    title : texto de la barra de título
    color : 'green' | 'amber' | 'gray'
    """

    BORDER = 1   # grosor borde exterior (píxeles internos)
    TITLE_H = 7  # altura barra de título (píxeles internos)

    def __init__(self, rect: pygame.Rect,
                 title: str = "",
                 color: str = "green"):
        self.rect  = rect
        self.title = title
        self._set_palette(color)

    def _set_palette(self, color: str) -> None:
        if color == "amber":
            self.c_accent  = AMBER_ON
            self.c_title_bg = (70, 35, 0)
            self.c_title_fg = AMBER_ON
        elif color == "gray":
            self.c_accent  = UI_LIGHT
            self.c_title_bg = (50, 50, 50)
            self.c_title_fg = UI_LIGHT
        else:  # green
            self.c_accent  = PHOSPHOR_ON
            self.c_title_bg = (0, 35, 0)
            self.c_title_fg = PHOSPHOR_ON

    def draw(self, surface: pygame.Surface,
             font: pygame.font.Font = None) -> pygame.Rect:
        """
        Dibuja la ventana.
        Devuelve el Rect del área de contenido interior (para el caller).
        """
        r = self.rect

        # Sombra (1px desplazado)
        shadow = r.move(1, 1)
        pygame.draw.rect(surface, BLACK, shadow)

        # Fondo del panel
        pygame.draw.rect(surface, UI_PANEL, r)

        # Borde doble estilo DOS
        pygame.draw.rect(surface, self.c_accent, r, self.BORDER)
        inner = r.inflate(-2, -2)
        pygame.draw.rect(surface, UI_DARK, inner, self.BORDER)

        # Barra de título
        title_r = pygame.Rect(
            r.x + self.BORDER,
            r.y + self.BORDER,
            r.width - self.BORDER * 2,
            self.TITLE_H
        )
        pygame.draw.rect(surface, self.c_title_bg, title_r)
        pygame.draw.line(
            surface, self.c_accent,
            (title_r.x, title_r.bottom),
            (title_r.right, title_r.bottom)
        )

        # Texto del título centrado en la barra
        if self.title and font:
            blit_text(surface, font, f" {self.title} ",
                      self.c_title_fg,
                      title_r.centerx, title_r.centery,
                      anchor="center")

        # Rect disponible para contenido
        content = pygame.Rect(
            r.x + self.BORDER + 1,
            r.y + self.BORDER + self.TITLE_H + 1,
            r.width  - (self.BORDER + 1) * 2,
            r.height - self.BORDER - self.TITLE_H - 2
        )
        return content