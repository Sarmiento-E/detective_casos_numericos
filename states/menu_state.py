# states/menu_state.py
"""
Menú principal estilo terminal DOS.
"""

import math
import pygame
import random
from core.base_state  import BaseState
from ui.retro_window  import RetroWindow
from ui.button        import PixelButton
from ui.draw_utils    import blit_text
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, PHOSPHOR_DIM,
    AMBER_ON, RENDER_WIDTH, RENDER_HEIGHT,
    STATE_STORY
)


class MenuState(BaseState):

    def on_enter(self, data=None):
        super().on_enter(data)
        self._time = 0.0

        # Ventana principal centrada
        ww, wh = 200, 120
        wx = (RENDER_WIDTH  - ww) // 2
        wy = (RENDER_HEIGHT - wh) // 2
        self._win = RetroWindow(
            pygame.Rect(wx, wy, ww, wh),
            title="DETECTIVE.EXE",
            color="green"
        )

        # Botones dentro de la ventana
        bx = wx + 20
        by_start = wy + 55
        self._btn_start = PixelButton(
            pygame.Rect(bx, by_start, 160, 13),
            label="[ENTER] INICIAR CASO",
            color="green",
            key=pygame.K_RETURN
        )
        self._btn_quit = PixelButton(
            pygame.Rect(bx, by_start + 20, 160, 13),
            label="[ ESC ] SALIR",
            color="amber",
            key=pygame.K_ESCAPE
        )

    # ── Eventos ───────────────────────────────────────────────────────────────

    def handle_events(self, events):
        # Obtenemos la posición del mouse adaptada a la resolución retro (320x180)
        m_pos = self.mouse_internal()

        for event in events:
            # ── AGREGAMOS m_pos COMO SEGUNDO ARGUMENTO ───────────────────────
            if self._btn_start.handle_event(event, m_pos):
                self._iniciar_partida()
                return # Salimos del ciclo para evitar colisiones de eventos
            
            if self._btn_quit.handle_event(event, m_pos):
                self.game.quit()
                return
            # ─────────────────────────────────────────────────────────────────
            
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.game.quit()
                return

    def _iniciar_partida(self):
        """Prepara los 5 métodos aleatorios fijos y salta a la historia."""
        import random # Aseguramos que esté disponible aquí también
        
        # Pool con los 8 métodos obligatorios de la Ing. Oralia Zamora
        todos_los_metodos = [
            "Gauss-Jordan", "Jacobi", "Gauss-Seidel", 
            "Newton-Raphson", "Secante", "Falsa Posicion", 
            "Punto Fijo", "Lagrange"
        ]
        
        # Seleccionamos 5 sin repetir para esta partida
        metodos_elegidos = random.sample(todos_los_metodos, 5)
        
        # Estructura de datos que viajará entre pantallas (FSM Data)
        partida_data = {
            "lista_metodos": metodos_elegidos, # Ejemplo: ["Jacobi", "Secante", ...]
            "idx_actual": 0,                   # Empezamos en el método 0 (Caso 1)
            "intentos": 3                      # Vidas/intentos por caso
        }
        
        # Transición al estado de historia mandando el paquete de datos
        self.transition_to(STATE_STORY, partida_data)

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, dt):
        self._time += dt

    # ── Draw ──────────────────────────────────────────────────────────────────

    def draw(self, surface):
        surface.fill(PHOSPHOR_DIM)
        self._draw_grid(surface)

        font_tiny  = self.game.fonts["tiny"]
        font_small = self.game.fonts["small"]
        font_body  = self.game.fonts["body"]

        # Cabecera del sistema
        blit_text(surface, font_tiny,
                  "SISTEMA DE INVESTIGACION NUMERICA v1.0",
                  PHOSPHOR_FADE, 4, 3)
        blit_text(surface, font_tiny,
                  "FIME - UANL  (C)1987",
                  PHOSPHOR_FADE, 4, 10)

        # Ventana principal
        content = self._win.draw(surface, font_tiny)

        # Contenido de la ventana
        blit_text(surface, font_body,
                  "CASOS NUMERICOS",
                  AMBER_ON,
                  content.centerx, content.y + 4,
                  anchor="midtop")

        blit_text(surface, font_tiny,
                  "Metodos Numericos - Zamora et al.",
                  PHOSPHOR_FADE,
                  content.centerx, content.y + 18,
                  anchor="midtop")

        blit_text(surface, font_tiny,
                  "Selecciona una opcion:",
                  PHOSPHOR_ON,
                  content.x + 5, content.y + 30)

        # Botones
        self._btn_start.draw(surface, font_tiny)
        self._btn_quit.draw(surface, font_tiny)

        # Parpadeo "LISTO" en esquina inferior
        if math.sin(self._time * 3) > 0:
            blit_text(surface, font_tiny,
                      "SISTEMA LISTO",
                      PHOSPHOR_ON,
                      4, RENDER_HEIGHT - 8)

        # Instrucción al pie
        blit_text(surface, font_tiny,
                  "F10=Menu  ESC=Salir  ENTER=Seleccionar",
                  PHOSPHOR_FADE,
                  RENDER_WIDTH - 4, RENDER_HEIGHT - 8,
                  anchor="topright")

    def _draw_grid(self, surface):
        """Cuadrícula de fondo muy tenue."""
        for x in range(0, RENDER_WIDTH, 8):
            pygame.draw.line(surface, (0, 10, 0),
                             (x, 0), (x, RENDER_HEIGHT))
        for y in range(0, RENDER_HEIGHT, 8):
            pygame.draw.line(surface, (0, 10, 0),
                             (0, y), (RENDER_WIDTH, y))