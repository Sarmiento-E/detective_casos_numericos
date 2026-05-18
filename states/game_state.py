# states/game_state.py
"""
Pantalla de juego matemático.
Por ahora es un placeholder funcional; la lógica del Caso #1
se implementará en la siguiente fase.
"""

import pygame
import random

# Lista completa de tus 8 métodos obligatorios
TODOS_LOS_METODOS = [
    "Gauss-Jordan", "Jacobi", "Gauss-Seidel", 
    "Newton-Raphson", "Secante", "Falsa Posicion", 
    "Punto Fijo", "Lagrange"
]

# Selección aleatoria de 5 para la partida actual
metodos_de_la_partida = random.sample(TODOS_LOS_METODOS, 5)

# Datos de control de flujo que viajan a través de los estados (data dict)
partida_data = {
    "lista_metodos": metodos_de_la_partida,
    "caso_actual_idx": 0,  # De 0 a 4 (los 5 niveles)
    "intentos_restantes": 3
}

from core.base_state  import BaseState
from ui.retro_window  import RetroWindow
from ui.button        import PixelButton
from ui.draw_utils    import blit_text
from settings import (
    PHOSPHOR_ON, PHOSPHOR_FADE, PHOSPHOR_DIM,
    AMBER_ON, ERROR_RED, SUCCESS,
    RENDER_WIDTH, RENDER_HEIGHT,
    STATE_HINT, STATE_RESULT,
    STATE_MENU
)

from core.math.numerical_methods import NumericalMethodsData

class GameState(BaseState):

    def on_enter(self, data=None):
        super().on_enter(data)
        self._data = data or {}
        
        # Recuperamos el progreso de la partida actual
        self._lista_metodos = self._data.get("lista_metodos", ["Gauss-Jordan"])
        self._idx_actual    = self._data.get("idx_actual", 0)
        self._intentos      = self._data.get("intentos", 3)
        
        # Identificamos el nombre del método para este nivel
        self._metodo_nombre = self._lista_metodos[self._idx_actual]
        
        # Cargamos los datos fijos (fórmulas, matrices, soluciones) desde el core
        self._metodo_data = NumericalMethodsData.get_method_data(self._metodo_nombre)
        
        # Título dinámico para la RetroWindow
        nivel_num = self._idx_actual + 1
        self._win = RetroWindow(
            pygame.Rect(4, 4, RENDER_WIDTH - 8, RENDER_HEIGHT - 22),
            title=f"CASO #{nivel_num} - {self._metodo_nombre.upper()}",
            color="green"
        )

        # Botones de control ajustados a la pantalla de juego
        self._btn_hint = PixelButton(
            pygame.Rect(RENDER_WIDTH - 70, RENDER_HEIGHT - 15, 66, 11),
            label="[H] PISTA",
            color="amber",
            key=pygame.K_h
        )
        
        # Campo para la entrada de texto del usuario (lo que teclea el jugador)
        self._user_input = ""

        self._btn_ok = PixelButton(
            pygame.Rect(RENDER_WIDTH - 140, RENDER_HEIGHT - 14, 66, 10),
            label="[ENTER] OK",
            color="green",
            key=pygame.K_RETURN
        )
        self._instruccion_metodo = self._metodo_data.get("instruccion", f"Encuentra la solucion usando {self._metodo_nombre}.")

    # ── Eventos ───────────────────────────────────────────────────────────────

    def handle_events(self, events):
        # 1. Obtenemos la posición del mouse convertida a la resolución retro (320x180)
        m_pos = self.mouse_internal()

        for event in events:
            # 2. Inyectamos m_pos para evitar el TypeError del botón pixelado
            if self._btn_hint.handle_event(event, m_pos):
                # Enviamos self._data intacto para que HintState sepa qué método estamos jugando
                self.transition_to(STATE_HINT, self._data)
                return

            # 3. Captura de teclado para la entrada del usuario
            if event.type == pygame.KEYDOWN:
                
                # Si presiona ESCAPE, vuelve al menú principal
                if event.key == pygame.K_ESCAPE:
                    self.transition_to(STATE_MENU)
                    return

                # Si presiona BACKSPACE, borra el último carácter escrito
                elif event.key == pygame.K_BACKSPACE:
                    self._user_input = self._user_input[:-1]

                # Si presiona ENTER, enviamos a evaluar la respuesta escrita
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if self._user_input.strip() != "":
                        self._evaluar_respuesta()

                # Captura de caracteres estándar (Filtro numérico)
                else:
                    # Permitimos números, puntos decimales, comas, signos de menos, espacios y corchetes (para vectores)
                    caracteres_permitidos = "0123456789.-, []"
                    if event.unicode in caracteres_permitidos and len(self._user_input) < 25:
                        self._user_input += event.unicode
    
    def _evaluar_respuesta(self):
        """Compara matemáticamente la entrada del jugador con la solución exacta del backend."""
        solucion_correcta = self._metodo_data.get("solucion")
        tipo_metodo = self._metodo_data.get("type", "")
        
        # Limpiamos la cadena de entrada quitando espacios en blanco extra
        entrada_limpia = self._user_input.strip().replace(" ", "")
        
        es_correcto = False
        
        try:
            # CASO A: El método devuelve un vector de respuestas (Sistemas de ecuaciones de 3x3)
            # Ej: El usuario escribe "[2,3,-1]" o "2,3,-1"
            if isinstance(solucion_correcta, list):
                # Quitamos corchetes decorativos si existen
                entrada_limpia = entrada_limpia.replace("[", "").replace("]", "")
                componentes = [float(x) for x in entrada_limpia.split(",")]
                
                # Validamos que tenga la misma cantidad de dimensiones (3 en este caso)
                if len(componentes) == len(solucion_correcta):
                    # Comparamos cada componente con una tolerancia flexible de 0.05
                    errores = [abs(c - s) < 0.05 for c, s in zip(componentes, solucion_correcta)]
                    if all(errores):
                        es_correcto = True
            
            # CASO B: El método devuelve una única solución numérica (Raíces o Interpolación)
            # Ej: El usuario escribe "2.2360" o "13"
            else:
                valor_usuario = float(entrada_limpia)
                # Tolerancia matemática estándar para los exámenes de la Dra. Oralia
                if abs(valor_usuario - solucion_correcta) < 0.01:
                    es_correcto = True
                    
        except ValueError:
            # Si el usuario escribió algo que no se puede convertir a número, cuenta como error de sintaxis
            es_correcto = False

        # ── MANEJO DEL RESULTADO Y MÁQUINA DE ESTADOS ────────────────────────
        if es_correcto:
            # ¡Caso Resuelto! Empacamos el éxito y mandamos a ResultState
            self._data["success"] = True
            self.transition_to(STATE_RESULT, self._data)
        else:
            # Respuesta incorrecta: Restamos un intento (una vida)
            self._intentos -= 1
            self._data["intentos"] = self._intentos # Actualizamos la mochila de datos
            self._user_input = "" # Limpiamos la caja de texto para el nuevo intento
            
            # Si se le acaban los intentos, es Game Over para este caso
            if self._intentos <= 0:
                self._data["success"] = False
                self.transition_to(STATE_RESULT, self._data)

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, dt):
        pass

    # ── Draw ──────────────────────────────────────────────────────────────────

    # states/game_state.py
    def draw(self, surface):
        surface.fill(PHOSPHOR_DIM)

        font_tiny   = self.game.fonts["tiny"]
        font_small  = self.game.fonts["small"]
        font_body   = self.game.fonts["body"]

        # Dibujar el marco de la ventana retro
        content = self._win.draw(surface, font_tiny)

        cx = content.centerx
        cy = content.y

        # 1. Mostrar la instrucción general del método (Evitamos desbordes superiores)
        # Extraemos el texto de forma segura directo del diccionario de datos
        texto_instruccion = self._metodo_data.get("instruccion", None) or \
                            f"Encuentra la raiz usando el algoritmo de {self._metodo_nombre}."
        
        blit_text(surface, font_small, texto_instruccion, AMBER_ON, content.x + 8, cy + 16, max_width=content.width - 16)

        # 2. Renderizado condicional según el tipo de método numérico
        m_type = self._metodo_data.get("type", "")

        if m_type in ("raiz", "raiz_intervalo", "raiz_dos_puntos"):
            # Mostrar la ecuación o función matemática principal f(x)
            func_txt = self._metodo_data.get("funcion_texto", "")
            if func_txt:
                # La centramos un poco más abajo de la instrucción principal
                blit_text(surface, font_body, func_txt, PHOSPHOR_ON, cx, cy + 42, anchor="midtop", max_width=content.width - 16)
            
            # Mostrar datos iniciales específicos calculando el espaciado hacia abajo
            iy = cy + 62
            if "derivada_texto" in self._metodo_data:
                blit_text(surface, font_tiny, f"Derivada f'(x) = {self._metodo_data['derivada_texto']}", PHOSPHOR_FADE, cx, iy, anchor="midtop")
                iy += 10
            if "x0" in self._metodo_data and "x1" not in self._metodo_data:
                blit_text(surface, font_tiny, f"Valor inicial x0 = {self._metodo_data['x0']}", PHOSPHOR_FADE, cx, iy, anchor="midtop")
            elif "xl" in self._metodo_data:
                blit_text(surface, font_tiny, f"Intervalo: [{self._metodo_data['xl']}, {self._metodo_data['xu']}]", PHOSPHOR_FADE, cx, iy, anchor="midtop")

        elif m_type == "sistema_iterativo":
            # Mostrar las ecuaciones del sistema lineal de 3x3
            eqs = self._metodo_data.get("ecuaciones", [])
            blit_text(surface, font_tiny, "Sistema Dominante:", PHOSPHOR_FADE, cx, cy + 40, anchor="midtop")
            iy = cy + 50
            for eq in eqs:
                blit_text(surface, font_tiny, eq, PHOSPHOR_ON, cx, iy, anchor="midtop")
                iy += 9

        elif m_type == "sistema_directo":
            # Caso Gauss-Jordan: Mostrar la matriz aumentada inicial
            matriz = self._metodo_data.get("matriz_inicial", [])
            blit_text(surface, font_tiny, "Matriz Aumentada [A | B]:", PHOSPHOR_FADE, cx, cy + 40, anchor="midtop")
            iy = cy + 52
            for row in matriz:
                row_str = f"[ {row[0]:>4.1f}  {row[1]:>4.1f}  {row[2]:>4.1f} | {row[3]:>4.1f} ]"
                blit_text(surface, font_tiny, row_str, PHOSPHOR_ON, cx, iy, anchor="midtop")
                iy += 9

        elif m_type == "interpolacion":
            # Caso Lagrange: Mostrar puntos dados y el valor a evaluar
            puntos = self._metodo_data.get("puntos", [])
            x_eval = self._metodo_data.get("x_evaluar", 0.0)
            puntos_str = " ".join([f"({p[0]},{p[1]})" for p in puntos])
            blit_text(surface, font_tiny, f"Puntos dados: {puntos_str}", PHOSPHOR_ON, cx, cy + 42, anchor="midtop")
            blit_text(surface, font_small, f"Estimar f({x_eval})", AMBER_ON, cx, cy + 56, anchor="midtop")

        # 3. Mostrar la caja de entrada para la respuesta del jugador
        input_y = content.bottom - 26
        blit_text(surface, font_tiny, "Introduce la solucion encontrada (Raiz / Vector):", PHOSPHOR_FADE, content.x + 6, input_y)
        
        # Renderizado de lo que escribe el usuario con un prompt '>'
        blit_text(surface, font_small, f"> {self._user_input}", PHOSPHOR_ON, content.x + 6, input_y + 10)

        # 4. Dibujar botones e información de intentos
        self._btn_hint.draw(surface, font_tiny)
        blit_text(surface, font_tiny, f"Intentos: {'O ' * self._intentos}", ERROR_RED if self._intentos == 1 else PHOSPHOR_ON, content.x + 6, content.bottom - 8)