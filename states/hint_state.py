# states/hint_state.py
"""
Overlay de pistas dinámico y responsivo sobre el GameState.
Muestra información matemática según el método numérico activo.
"""

import pygame
from core.base_state  import BaseState
from ui.retro_window  import RetroWindow
from ui.button        import PixelButton
from ui.draw_utils    import blit_text
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, AMBER_ON,
    RENDER_WIDTH, RENDER_HEIGHT,
    STATE_GAME, PHOSPHOR_DIM
)
from core.math.numerical_methods import NumericalMethodsData

class HintState(BaseState):

    def on_enter(self, data=None):
        super().on_enter(data)
        self._data = data or {}
        
        # 1. Identificar qué método se está jugando actualmente en la partida
        lista_metodos = self._data.get("lista_metodos", ["Gauss-Jordan"])
        idx_actual    = self._data.get("idx_actual", 0)
        self._metodo_nombre = lista_metodos[idx_actual]
        
        # 2. Obtener los datos reales de ese método desde el Backend matemático
        self._metodo_data = NumericalMethodsData.get_method_data(self._metodo_nombre)

        # 3. Crear el overlay oscuro semitransparente de fondo
        self._overlay = pygame.Surface((RENDER_WIDTH, RENDER_HEIGHT), pygame.SRCALPHA)
        self._overlay.fill((0, 0, 0, 180))

        # 4. Dimensiones de la ventana flotante de pistas
        ww, wh = RENDER_WIDTH - 30, 95
        wx = (RENDER_WIDTH  - ww) // 2
        wy = (RENDER_HEIGHT - wh) // 2
        
        self._win = RetroWindow(
            pygame.Rect(wx, wy, ww, wh),
            title=f"AYUDA DE CAMPO - {self._metodo_nombre.upper()}",
            color="amber"
        )

        # 5. NUEVO: Botón pixelado físico para cerrar la pestaña con seguridad usando el mouse
        self._btn_close = PixelButton(
            pygame.Rect(wx + ww - 50, wy + wh - 14, 46, 10),
            label="VOLVER",
            color="green",
            key=pygame.K_RETURN
        )

        # 6. Generador de Pistas Dinámicas (Detecta las claves del método matemático)
        self._lineas_pista = self._generar_pistas_dinamicas()

    def _generar_pistas_dinamicas(self):
        """Construye un bloque de texto explicativo según el caso numérico actual."""
        m_type = self._metodo_data.get("type", "")
        lineas = []

        if m_type in ("raiz", "raiz_intervalo", "raiz_dos_puntos"):
            lineas.append(f"METODO: {self._metodo_nombre}")
            if "derivada_texto" in self._metodo_data:
                lineas.append("Formula: x_sig = x - f(x)/f'(x)")
            elif "xl" in self._metodo_data:
                lineas.append("Busca el cambio de signo: f(xl) * f(xu) < 0")
            else:
                lineas.append("Revisa las condiciones de convergencia g'(x) < 1.")
            
            sol = self._metodo_data.get("solucion", 0.0)
            lineas.append(f"Tip: La raiz se encuentra muy cerca de: {round(sol - 0.05, 2)}")

        elif m_type in ("sistema_iterativo", "sistema_directo"):
            lineas.append("SISTEMA DE ECUACIONES LINELAES 3x3")
            lineas.append("Asegurate de operar renglon por renglon.")
            if m_type == "sistema_iterativo":
                lineas.append("Sugerencia: Despeja la diagonal principal e itera.")
            else:
                lineas.append("Sugerencia: Logra la matriz identidad escalonada [I|B].")
            
            sol = self._metodo_data.get("solucion", [0, 0, 0])
            lineas.append(f"Tip: El primer elemento (x) ronda el valor: {round(sol[0], 1)}")

        elif m_type == "interpolacion":
            lineas.append("POLINOMIOS DE INTERPOLACION (LAGRANGE)")
            lineas.append("Formula: P(x) = Sumatoria de [ L_i(x) * y_i ]")
            lineas.append("Calcula con cuidado cada coeficiente L_i omitiendo su propio x_i.")
            sol = self._metodo_data.get("solucion", 0.0)
            lineas.append(f"Tip: Tu resultado final debe estar proximo a: {int(sol)}")
        
        else:
            lineas.append("ANALISIS NUMERICO AVANZADO")
            lineas.append("Verifica detalladamente los signos aritmeticos.")
            lineas.append("Tolerancia del sistema: Error < 0.01")

        return lineas

    # ── Eventos ───────────────────────────────────────────────────────────────

    def handle_events(self, events):
        # Capturamos las coordenadas del cursor escaladas al espacio de pixeles virtuales (320x180)
        m_pos = self.mouse_internal()

        for event in events:
            # Si hace clic en el botón físico de cerrar o presiona ENTER
            if self._btn_close.handle_event(event, m_pos):
                self.transition_to(STATE_GAME, self._data)
                return

            if event.type == pygame.KEYDOWN:
                # Si presiona ESCAPE, H o ESPACIO, también cierra de forma segura
                if event.key in (pygame.K_ESCAPE, pygame.K_h, pygame.K_SPACE):
                    self.transition_to(STATE_GAME, self._data)
                    return

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, dt):
        pass

    # ── Draw ──────────────────────────────────────────────────────────────────

    def draw(self, surface):
        # 1. Redibujar el GameState por debajo para mantener la pantalla de fondo congelada
        self.game.states[STATE_GAME].draw(surface)

        # 2. Imprimir el fondo oscuro atenuado
        surface.blit(self._overlay, (0, 0))

        # 3. Dibujar la ventana de la pista
        font_tiny  = self.game.fonts["tiny"]
        font_small = self.game.fonts["small"]

        content = self._win.draw(surface, font_tiny)

        # 4. Imprimir las líneas de la pista dinámica generada
        y_acumulada = content.y + 4
        for line in self._lineas_pista:
            # Seleccionar color según el contenido
            color = AMBER_ON if any(k in line for k in ["METODO", "Tip:", "POLINOMIOS", "SISTEMA"]) else PHOSPHOR_ON
            
            # Dibujamos y guardamos el rectángulo resultante del bloque completo
            text_rect = blit_text(surface, font_tiny, line, color, content.x + 6, y_acumulada, max_width=content.width - 12)
            
            y_acumulada += text_rect.height + 3

        # Dibujar el botón en la esquina inferior derecha
        self._btn_close.draw(surface, font_tiny)