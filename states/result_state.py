# states/result_state.py
"""
Pantalla de resultado adaptativa para 'Detective: Casos Numéricos'.
Controla la progresión entre los 5 casos aleatorios o despliega el fin de la partida.
"""

import math
import pygame
from core.base_state  import BaseState
from ui.retro_window  import RetroWindow
from ui.button        import PixelButton
from ui.draw_utils    import blit_text
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, PHOSPHOR_DIM,
    AMBER_ON, SUCCESS, ERROR_RED,
    RENDER_WIDTH, RENDER_HEIGHT,
    STATE_MENU, STATE_STORY  # Necesitamos STATE_STORY para el siguiente nivel
)


class ResultState(BaseState):

    def on_enter(self, data=None):
        super().on_enter(data)
        self._data = data or {}
        
        # Extraemos el estado del último caso jugado y el progreso actual
        self._success       = self._data.get("success", False)
        self._lista_metodos = self._data.get("lista_metodos", [])
        self._idx_actual    = self._data.get("idx_actual", 0)
        self._metodo_nombre = self._lista_metodos[self._idx_actual] if self._lista_metodos else "Desconocido"
        self._time          = 0.0

        # Determinamos si el jugador ha completado los 5 casos con éxito
        self._partida_ganada_total = self._success and (self._idx_actual >= len(self._lista_metodos) - 1)

        # Configuración visual de la ventana según el resultado
        if self._partida_ganada_total:
            color_win = "green"
            self._titulo_pantalla = "INVESTIGACION CONCLUIDA"
        elif self._success:
            color_win = "green"
            self._titulo_pantalla = "CASO RESUELTO"
        else:
            color_win = "amber"
            self._titulo_pantalla = "SISTEMA BLOQUEADO"

        self._win = RetroWindow(
            pygame.Rect(15, 15, RENDER_WIDTH - 30, RENDER_HEIGHT - 45),
            title=self._titulo_pantalla,
            color=color_win
        )

        # Configuración dinámica del botón de acción principal
        bx = RENDER_WIDTH // 2 - 65
        by = RENDER_HEIGHT - 24

        if self._partida_ganada_total or not self._success:
            # Fin del juego (Victoria total o Game Over) -> Volver al menú
            self._btn_accion = PixelButton(
                pygame.Rect(bx, by, 130, 11),
                label="[ENTER] MENU PRINCIPAL",
                color=color_win,
                key=pygame.K_RETURN
            )
        else:
            # Aún quedan casos por resolver -> Avanzar al siguiente nivel
            self._btn_accion = PixelButton(
                pygame.Rect(bx, by, 130, 11),
                label="[ENTER] SIGUIENTE CASO",
                color="green",
                key=pygame.K_RETURN
            )

    def handle_events(self, events):
        # 1. Obtener la posición del cursor escalada al canvas interno (320x180)
        m_pos = self.mouse_internal()

        for event in events:
            # 2. Inyectar m_pos como segundo argumento en el botón de acción
            if self._btn_accion.handle_event(event, m_pos):
                self._procesar_continuacion()
                return
                
            # 3. Procesar teclado estándar
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.transition_to(STATE_MENU)
                return

    def _procesar_continuacion(self):
        """Calcula el destino de la FSM al presionar el botón de acción."""
        if self._success:
            if self._partida_ganada_total:
                # Victoria final: Regresa al menú principal limpio
                self.transition_to(STATE_MENU)
            else:
                # Progresión: Avanzamos el índice del caso y recargamos los intentos a 3
                self._data["idx_actual"] = self._idx_actual + 1
                self._data["intentos"]   = 3
                # Volvemos a StoryState para que lea los diálogos del siguiente método
                self.transition_to(STATE_STORY, self._data)
        else:
            # Game Over: Regresa al menú principal para iniciar otra simulación
            self.transition_to(STATE_MENU)

    def update(self, dt):
        self._time += dt

    def draw(self, surface):
        surface.fill(PHOSPHOR_DIM)

        font_tiny  = self.game.fonts["tiny"]
        font_small = self.game.fonts["small"]
        font_body  = self.game.fonts["body"]

        content = self._win.draw(surface, font_tiny)
        cx = content.centerx

        # RENDERIZADO DE TEXTO SEGÚN EL ESCENARIO
        if self._partida_ganada_total:
            # Escenario 1: Victoria magistral (Acabó los 5 casos)
            blit_text(surface, font_body, "¡ARCHIVOS SALVADOS!", SUCCESS, cx, content.y + 8, anchor="midtop")
            blit_text(surface, font_tiny, "Has resuelto los 5 casos criminales", PHOSPHOR_ON, cx, content.y + 26, anchor="midtop")
            blit_text(surface, font_tiny, "aplicando con rigor los metodos", PHOSPHOR_FADE, cx, content.y + 36, anchor="midtop")
            blit_text(surface, font_tiny, f"de la materia. ¡Excelente, Detective!", PHOSPHOR_FADE, cx, content.y + 44, anchor="midtop")
            
            # Arte ASCII: Medalla / Insignia de FIME
            insignia = ["  /\\_/\\  ", " ( O.O ) ", "  > ^ <  ", " F I M E "]
            ty = content.y + 58
            for line in insignia:
                blit_text(surface, font_tiny, line, AMBER_ON, cx, ty, anchor="midtop")
                ty += 8

        elif self._success:
            # Escenario 2: Victoria parcial (Resolvió el caso actual, faltan más)
            blit_text(surface, font_small, f"EVIDENCIA CORRECTA", SUCCESS, cx, content.y + 8, anchor="midtop")
            blit_text(surface, font_tiny, f"El metodo {self._metodo_nombre}", PHOSPHOR_ON, cx, content.y + 28, anchor="midtop")
            blit_text(surface, font_tiny, "ha descifrado el bloque de datos.", PHOSPHOR_FADE, cx, content.y + 38, anchor="midtop")
            
            progreso_txt = f"Casos resueltos: {self._idx_actual + 1} de {len(self._lista_metodos)}"
            blit_text(surface, font_tiny, progreso_txt, AMBER_ON, cx, content.y + 54, anchor="midtop")

        else:
            # Escenario 3: Game Over (Se quedó sin intentos)
            blit_text(surface, font_body, "CASO COMPROMETIDO", ERROR_RED, cx, content.y + 8, anchor="midtop")
            blit_text(surface, font_tiny, f"No lograste resolver el misterio del", PHOSPHOR_FADE, cx, content.y + 28, anchor="midtop")
            blit_text(surface, font_tiny, f"metodo: {self._metodo_nombre}", ERROR_RED, cx, content.y + 38, anchor="midtop")
            blit_text(surface, font_tiny, "La terminal se ha bloqueado.", PHOSPHOR_ON, cx, content.y + 52, anchor="midtop")

        # Dibujar botón inferior
        self._btn_accion.draw(surface, font_tiny)