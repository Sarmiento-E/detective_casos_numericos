# states/story_state.py
"""
Pantalla de historia/diálogo con efecto de escritura carácter a carácter.
Lee dinámicamente el caso asignado de los 5 aleatorios para pintar la narrativa.
"""

import math
import pygame
from core.base_state  import BaseState
from ui.retro_window  import RetroWindow
from ui.draw_utils    import blit_text
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, PHOSPHOR_DIM,
    AMBER_ON, RENDER_WIDTH, RENDER_HEIGHT,
    STATE_GAME, STATE_MENU
)

# Traemos el cerebro matemático para tomar las instrucciones de la historia
from core.math.numerical_methods import NumericalMethodsData


class StoryState(BaseState):

    CHAR_DELAY = 0.020   # Velocidad de escritura en segundos entre caracteres

    def on_enter(self, data=None):
        super().on_enter(data)
        self._data = data or {}

        # 1. Recuperar el método actual del progreso de la partida
        self._lista_metodos = self._data.get("lista_metodos", ["Gauss-Jordan"])
        self._idx_actual    = self._data.get("idx_actual", 0)
        self._metodo_nombre = self._lista_metodos[self._idx_actual]
        
        # Cargamos los datos del método para extraer su objetivo específico en la historia
        metodo_data = NumericalMethodsData.get_method_data(self._metodo_nombre)
        objetivo_txt = metodo_data.get("instruccion", "Resolver el problema matemático.")

        # 2. Construcción DINÁMICA de los diálogos de la investigación corporativa
        nivel_num = self._idx_actual + 1
        
        self._dialogues = [
            ("DETECTIVE", "Ciudad de Monterrey. Madrugada lluviosa."),
            ("DETECTIVE", "Una alerta de intrusion llega a tu oficina..."),
            ("JEFE GARCIA",        f"\"Detective, el caso #{nivel_num} esta listo.\""),
            ("JEFE GARCIA",        "\"Los analistas alteraron la base de datos\""),      # Rompemos aquí
            ("JEFE GARCIA",        f"\"usando el algoritmo de:\""),                     # Rompemos aquí
            ("JEFE GARCIA",        f"\" {self._metodo_nombre} .\""),
            ("SISTEMA",            f"CONEXION ESTABLECIDA - CASO #{nivel_num}"),
            ("SISTEMA",            f"Metodo: {self._metodo_nombre.upper()}"),
            ("SISTEMA",            f"Mision: {objetivo_txt}"),
            ("DETECTIVE", "Enciendes el modulo de calculo..."),
            ("DETECTIVE", "[ Presiona ENTER para continuar ]")
        ]

        # 3. Controladores de la máquina de escribir
        self._idx = 0              # Índice del diálogo actual
        self._char_idx = 0         # Carácter por el que va escribiendo la línea
        self._timer = 0.0          # Cronómetro del frame
        self._displayed = ""       # Texto que se renderiza actualmente en pantalla

        # Marco inferior de la terminal de diálogo
        self._win = RetroWindow(
            pygame.Rect(6, RENDER_HEIGHT - 64, RENDER_WIDTH - 12, 58),
            title="COMUNICACIONES ENCRIPTADAS",
            color="green"
        )

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Regresar al menú con ESCAPE
                if event.key == pygame.K_ESCAPE:
                    self.transition_to(STATE_MENU)
                    return

                # Avanzar el texto con ENTER o ESPACIO
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    self._avanzar_dialogo()
                    return

            # Avanzar también con clics del mouse
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._avanzar_dialogo()
                return

    def _avanzar_dialogo(self):
        """Avanza al siguiente cuadro de texto o autocompleta la línea actual."""
        speaker, body = self._dialogues[self._idx]
        
        # Si aún está escribiendo la línea, el ENTER la autocompleta de inmediato
        if self._char_idx < len(body):
            self._char_idx = len(body)
            self._displayed = body
        else:
            # Si ya terminó de escribirse, pasa a la siguiente línea de diálogo
            self._idx += 1
            self._char_idx = 0
            self._displayed = ""
            
            # Si se acabaron los diálogos, saltamos a la pantalla de juego matemático
            if self._idx >= len(self._dialogues):
                self.transition_to(STATE_GAME, self._data)

    def update(self, dt):
        if self._idx >= len(self._dialogues):
            return

        speaker, body = self._dialogues[self._idx]
        self._timer += dt

        # Efecto marquesina/máquina de escribir carácter a carácter
        if self._char_idx < len(body):
            if self._timer >= self.CHAR_DELAY:
                self._char_idx += 1
                self._displayed = body[:self._char_idx]
                self._timer = 0.0

    def draw(self, surface):
        surface.fill(PHOSPHOR_DIM)

        # 1. Dibujar el fondo decorativo (La oficina del detective)
        self._draw_scene(surface)

        if self._idx >= len(self._dialogues):
            return

        # 2. Dibujar la ventana de la terminal de texto
        font_tiny  = self.game.fonts["tiny"]
        font_small = self.game.fonts["small"]

        content = self._win.draw(surface, font_tiny)

        # 3. Mostrar quién está hablando (Speaker)
        speaker, _ = self._dialogues[self._idx]
        color_speaker = AMBER_ON if "GARCIA" in speaker else PHOSPHOR_ON
        blit_text(surface, font_tiny, f"FROM: {speaker}", color_speaker, content.x + 8, content.y + 2)
        ancho_maximo_texto = content.width - 16

        # 4. Mostrar el mensaje con el efecto máquina de escribir multilínea automático
        blit_text(surface, font_small, self._displayed, PHOSPHOR_ON, content.x + 8, content.y + 14, max_width=ancho_maximo_texto)
        # ───────────────────────────────────────────────────────────────────

        # 5. Indicador numérico de página de diálogos [1/10]
        prog = f"[{self._idx + 1}/{len(self._dialogues)}]"
        blit_text(surface, font_tiny, prog, PHOSPHOR_FADE, content.right - 4, content.y + 2, anchor="topright")

        # 6. Indicador parpadeante de "Siguiente" al terminar la línea
        _, body = self._dialogues[self._idx]
        if self._char_idx >= len(body):
            if math.sin(pygame.time.get_ticks() / 150) > 0:
                blit_text(surface, font_tiny, ">>", AMBER_ON, content.right - 10, content.bottom - 8, anchor="midtop")
    
    def _draw_scene(self, surface):
        """Dibuja un entorno ASCII retro en la mitad superior de la pantalla."""
        font = self.game.fonts["tiny"]
        scene_lines = [
            "  _____________________      _________________ ",
            " |  OFICINA DETECTIVE  |    |  TERMINAL LFP   |",
            " |  [Monitor]  [Phone] |    |  BATTERY: 100%  |",
            " |_____________________|    |_________________|",
            "     |   Escritorio  |           |         |   ",
            "==============================================="
        ]
        ty = 10
        for line in scene_lines:
            blit_text(surface, font, line, PHOSPHOR_FADE, RENDER_WIDTH // 2, ty, anchor="midtop")
            ty += 9