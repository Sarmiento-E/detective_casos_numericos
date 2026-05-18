# ui/text_input.py
"""
Campo de entrada numérica estilo terminal con cursor parpadeante.
Coordenadas INTERNAS (320x180).
"""

import pygame
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, ERROR_RED,
    SUCCESS, UI_DARK, UI_BORDER, CURSOR_COLOR,
    PIXEL_SCALE, BLACK
)
from ui.draw_utils import blit_text


class TerminalInput:
    """
    rect      : pygame.Rect en coords internas
    prefix    : texto fijo antes del input  (ej: "X = ")
    max_chars : longitud máxima
    numeric   : si True, solo permite dígitos, punto y signo negativo
    """

    CURSOR_BLINK = 0.5   # segundos entre parpadeos

    def __init__(self, rect: pygame.Rect, prefix: str = "",
                 max_chars: int = 12, numeric: bool = True):
        self.rect      = rect
        self.prefix    = prefix
        self.max_chars = max_chars
        self.numeric   = numeric

        self.text      = ""
        self.active    = False
        self.valid     = None   # None=sin evaluar | True=OK | False=error

        self._cursor_t = 0.0
        self._cursor_v = True

    # ── Propiedades ───────────────────────────────────────────────────────────

    @property
    def value(self):
        """Devuelve float si es parseable, None si no."""
        try:
            return float(self.text)
        except ValueError:
            return None

    def clear(self) -> None:
        self.text  = ""
        self.valid = None

    def set_valid(self, ok: bool) -> None:
        self.valid = ok

    # ── Eventos ───────────────────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event,
                     mouse_internal: tuple) -> bool:
        """Devuelve True cuando el usuario presiona ENTER."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(mouse_internal)

        if not self.active:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return True

            elif event.key == pygame.K_BACKSPACE:
                self.text  = self.text[:-1]
                self.valid = None

            elif event.key == pygame.K_ESCAPE:
                self.active = False

            else:
                ch = event.unicode
                if not ch:
                    return False
                if self.numeric:
                    allowed = set("0123456789.-")
                    if ch not in allowed:
                        return False
                    if ch == "." and "." in self.text:
                        return False
                    if ch == "-" and len(self.text) > 0:
                        return False
                if len(self.text) < self.max_chars:
                    self.text += ch
                    self.valid = None

        return False

    def update(self, dt: float) -> None:
        self._cursor_t += dt
        if self._cursor_t >= self.CURSOR_BLINK:
            self._cursor_t = 0.0
            self._cursor_v = not self._cursor_v

    # ── Dibujo ────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        r = self.rect

        # Color de borde según estado
        if self.valid is True:
            border_c = SUCCESS
        elif self.valid is False:
            border_c = ERROR_RED
        elif self.active:
            border_c = PHOSPHOR_ON
        else:
            border_c = UI_BORDER

        pygame.draw.rect(surface, UI_DARK, r)
        pygame.draw.rect(surface, border_c, r, 1)

        cursor = "_" if (self.active and self._cursor_v) else " "
        full   = f"{self.prefix}{self.text}{cursor}"

        blit_text(surface, font, full, PHOSPHOR_ON,
                  r.x + 2, r.centery, anchor="midleft")