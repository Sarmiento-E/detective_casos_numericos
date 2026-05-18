# core/game.py
"""
Clase Game: Game Loop principal + Máquina de Estados Finitos (FSM).

Flujo de estados:
  boot → menu → story → game → result
                           ↕
                          hint  (overlay, regresa a game)
"""

import pygame
import sys
import os

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    STATE_BOOT, STATE_MENU, STATE_STORY,
    STATE_GAME, STATE_HINT, STATE_RESULT,
    PIXEL_SCALE,
)
from ui.crt_renderer import CRTRenderer
from ui.pixel_font   import FontManager


class Game:
    """
    Núcleo del juego.
    - Inicializa Pygame y la ventana
    - Gestiona el CRTRenderer (pipeline visual)
    - Mantiene el diccionario de estados
    - Ejecuta el loop principal
    """

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)

        self.screen  = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock   = pygame.time.Clock()
        self.running = True

        # ── Sistema visual retro ──────────────────────────────────────────────
        self.crt   = CRTRenderer(self.screen)
        font_path = "assets/fonts/PressStart2P-Regular.ttf"

        self.fonts = {}

        if os.path.exists(font_path):
            try:
                self.fonts = {
                    "tiny":  pygame.font.Font(font_path, 24),
                    "small": pygame.font.Font(font_path, 36),
                    "body":  pygame.font.Font(font_path, 48),
                }
                print("[INFO] Fuente Press Start 2P calibrada y cargada correctamente.")
            except Exception as e:
                print(f"[ERROR] No se pudo parsear el archivo TTF: {e}")
                self._cargar_fuente_fallback()
        else:
            print(f"[ALERTA] Archivo no encontrado en: {os.path.abspath(font_path)}")
            self._cargar_fuente_fallback()

        # ── Registrar todos los estados ───────────────────────────────────────
        self.states = {}
        self._register_states()

        # ── Estado inicial: pantalla BIOS ─────────────────────────────────────
        self.current_state_name = STATE_BOOT
        self.current_state      = self.states[STATE_BOOT]
        self.current_state.on_enter()

    def _cargar_fuente_fallback(self) -> None:
        """Carga fuentes del sistema escaladas si el archivo TTF original falla."""
        self.fonts = {
            "tiny":  pygame.font.SysFont("Consolas", 24),
            "small": pygame.font.SysFont("Consolas", 36),
            "body":  pygame.font.SysFont("Consolas", 48),
        }

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _register_states(self) -> None:
        """
        Importa y registra cada estado.
        Para añadir una pantalla nueva: importarla aquí y añadirla al dict.
        """
        from states.boot_state   import BootState
        from states.menu_state   import MenuState
        from states.story_state  import StoryState
        from states.game_state   import GameState
        from states.hint_state   import HintState
        from states.result_state import ResultState

        self.states = {
            STATE_BOOT   : BootState(self),
            STATE_MENU   : MenuState(self),
            STATE_STORY  : StoryState(self),
            STATE_GAME   : GameState(self),
            STATE_HINT   : HintState(self),
            STATE_RESULT : ResultState(self),
        }

    # ── Máquina de Estados ────────────────────────────────────────────────────

    def change_state(self, new_name: str, data: dict = None) -> None:
        """
        Transición entre estados:
          1. on_exit()  del estado actual
          2. Cambia referencia
          3. on_enter() del nuevo estado
        """
        print(f"[FSM] {self.current_state_name!r} → {new_name!r}  data={data}")
        self.current_state.on_exit()
        self.current_state_name = new_name
        self.current_state      = self.states[new_name]
        self.current_state.on_enter(data)

    # ── Game Loop ─────────────────────────────────────────────────────────────

    def run(self) -> None:
        """Loop principal: Events → Update → Draw → CRT → Flip."""
        while self.running:
            dt     = self.clock.tick(FPS) / 1000.0   # segundos
            events = pygame.event.get()

            # Salida global
            for event in events:
                if event.type == pygame.QUIT:
                    self.quit()
                if event.type == pygame.KEYDOWN:
                    # Alt+F4
                    if (event.key == pygame.K_F4 and
                            pygame.key.get_mods() & pygame.KMOD_ALT):
                        self.quit()

            # ── Delegar al estado activo ──────────────────────────────────────
            self.current_state.handle_events(events)
            self.current_state.update(dt)

            # Los estados dibujan en el surface interno del CRT (320×180)
            self.current_state.draw(self.crt.surface)

            # CRT aplica efectos y vuelca a pantalla completa
            self.crt.render(dt)

            # ── Revisar transición ────────────────────────────────────────────
            if self.current_state.done:
                next_name, next_data = self.current_state.next_state
                self.change_state(next_name, next_data)

            pygame.display.flip()

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()