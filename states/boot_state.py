# states/boot_state.py
"""
Secuencia de arranque estilo BIOS/DOS.
Texto que aparece línea a línea como si cargara un sistema antiguo.
"""

import pygame
from core.base_state import BaseState
from ui.draw_utils   import blit_text
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, PHOSPHOR_DIM,
    AMBER_ON, STATE_MENU, RENDER_WIDTH, RENDER_HEIGHT
)

# ── Secuencia de líneas: (texto, color_key, delay_post_linea_seg) ─────────────
_LINES = [
    ("DETECTIVE NUMERIC SYSTEMS  BIOS v2.4",    "amber",  0.05),
    ("Copyright (C) 1987  FIME Research Corp.", "fade",   0.05),
    ("",                                         "green",  0.10),
    ("Iniciando diagnostico de hardware...",     "green",  0.15),
    ("  CPU : Z80A @ 4.00 MHz         [ OK ]",  "fade",   0.07),
    ("  RAM : 640K convencional        [ OK ]",  "fade",   0.07),
    ("  Monitor CRT Fosforo P31        [ OK ]",  "fade",   0.07),
    ("  Coprocesador matematico 8087   [ OK ]",  "fade",   0.07),
    ("",                                         "green",  0.08),
    ("Cargando NUMERIC.SYS ...",                 "green",  0.20),
    ("Cargando DETECTIVE.EXE ...",               "green",  0.20),
    ("",                                         "green",  0.10),
    ("  Modulo Interpolacion     CARGADO",        "fade",   0.05),
    ("  Metodos No Lineales      CARGADO",        "fade",   0.05),
    ("  Sistemas Lineales        CARGADO",        "fade",   0.05),
    ("  Integracion Numerica     CARGADO",        "fade",   0.05),
    ("  Ecuaciones Diferenciales CARGADO",        "fade",   0.05),
    ("",                                         "green",  0.15),
    ("TODOS LOS SISTEMAS NOMINALES.",             "green",  0.10),
    ("Presiona cualquier tecla para continuar.", "amber",  0.0 ),
]

_COLOR = {
    "amber" : AMBER_ON,
    "green" : PHOSPHOR_ON,
    "fade"  : PHOSPHOR_FADE,
}

_LINE_HEIGHT = 9   # píxeles internos entre líneas


class BootState(BaseState):

    def on_enter(self, data=None):
        super().on_enter(data)
        self._done_lines = []   # (texto, color_key) ya completadas
        self._line_idx   = 0    # índice de la línea en progreso
        self._char_idx   = 0    # caracteres escritos de la línea actual
        self._timer      = 0.0
        self._char_delay = 0.018
        self._finished   = False

    # ── Eventos ───────────────────────────────────────────────────────────────

    def handle_events(self, events):
        for event in events:
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                if self._finished:
                    self.transition_to(STATE_MENU)
                else:
                    self._skip_to_end()

    def _skip_to_end(self):
        self._done_lines = [(t, c) for t, c, _ in _LINES]
        self._line_idx   = len(_LINES)
        self._finished   = True

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, dt):
        if self._finished:
            return

        if self._line_idx >= len(_LINES):
            self._finished = True
            return

        text, color_key, post_delay = _LINES[self._line_idx]
        self._timer += dt

        if self._char_idx < len(text):
            # Escribir siguiente carácter
            if self._timer >= self._char_delay:
                self._char_idx += 1
                self._timer     = 0.0
        else:
            # Línea completa → esperar post_delay y avanzar
            if self._timer >= post_delay:
                self._done_lines.append((text, color_key))
                self._line_idx += 1
                self._char_idx  = 0
                self._timer     = 0.0

    # ── Draw ──────────────────────────────────────────────────────────────────

    def draw(self, surface):
        surface.fill(PHOSPHOR_DIM)

        font = self.game.fonts["tiny"]
        x    = 4
        y    = 4

        # Líneas completadas
        for text, ck in self._done_lines:
            if text:
                blit_text(surface, font, text, _COLOR.get(ck, PHOSPHOR_ON), x, y)
            y += _LINE_HEIGHT
            # Si se sale de pantalla, empezar scroll básico (solo recortar)
            if y > RENDER_HEIGHT - _LINE_HEIGHT:
                break

        # Línea en progreso
        if self._line_idx < len(_LINES):
            text, ck, _ = _LINES[self._line_idx]
            partial = text[:self._char_idx]
            if partial:
                blit_text(surface, font, partial,
                          _COLOR.get(ck, PHOSPHOR_ON), x, y)