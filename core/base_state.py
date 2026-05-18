# core/base_state.py
"""
Clase base abstracta que TODOS los estados heredan.
Define la interfaz obligatoria: handle_events / update / draw.
"""

import pygame
from abc import ABC, abstractmethod
from ui.draw_utils import blit_text, mouse_to_internal
from settings import PHOSPHOR_DIM


class BaseState(ABC):

    def __init__(self, game):
        self.game       = game     # Referencia al objeto Game
        self.next_state = None     # (nombre, datos) del siguiente estado
        self.done       = False    # True = pedir transición

    # ── Interfaz obligatoria ──────────────────────────────────────────────────

    @abstractmethod
    def handle_events(self, events: list) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """surface = self.game.crt.surface  (320×180, espacio interno)"""
        pass

    # ── Ciclo de vida ─────────────────────────────────────────────────────────

    def on_enter(self, data: dict = None) -> None:
        """Se llama UNA VEZ al activarse el estado."""
        self.done       = False
        self.next_state = None

    def on_exit(self) -> None:
        """Se llama UNA VEZ al desactivarse el estado."""
        pass

    # ── Helpers ───────────────────────────────────────────────────────────────

    def transition_to(self, state_name: str, data: dict = None) -> None:
        """Solicita transición al siguiente estado."""
        self.next_state = (state_name, data)
        self.done       = True

    def mouse_internal(self) -> tuple:
        """Posición del mouse en coordenadas INTERNAS (÷ PIXEL_SCALE)."""
        return mouse_to_internal(pygame.mouse.get_pos())

    def blit(self, surface: pygame.Surface,
             text: str, font_name: str,
             color: tuple, x: int, y: int,
             anchor: str = "topleft") -> pygame.Rect:
        """Atajo para dibujar texto en espacio interno."""
        return blit_text(surface, self.game.fonts[font_name],
                         text, color, x, y, anchor)

    def clear(self, surface: pygame.Surface, color=None) -> None:
        """Limpia el surface con color de fondo."""
        surface.fill(color if color is not None else PHOSPHOR_DIM)