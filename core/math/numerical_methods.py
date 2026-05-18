# core/math/numerical_methods.py
"""
Módulo de Métodos Numéricos para 'Detective: Casos Numéricos'.
Contiene los datos fijos de estudio y las iteraciones resueltas de los 8 métodos obligatorios.
"""

class NumericalMethodsData:

    @staticmethod
    def get_method_data(method_name: str) -> dict:
        """Enrutador central para obtener los datos estáticos de cualquier método."""
        methods = {
            "Gauss-Jordan": NumericalMethodsData._gauss_jordan(),
            "Jacobi": NumericalMethodsData._jacobi(),
            "Gauss-Seidel": NumericalMethodsData._gauss_seidel(),
            "Newton-Raphson": NumericalMethodsData._newton_raphson(),
            "Secante": NumericalMethodsData._secante(),
            "Falsa Posicion": NumericalMethodsData._falsa_posicion(),
            "Punto Fijo": NumericalMethodsData._punto_fijo(),
            "Lagrange": NumericalMethodsData._lagrange()
        }
        return methods.get(method_name, {})

    # ══════════════════════════════════════════════════════════════════════════
    # AREA 1: SISTEMAS DE ECUACIONES LINEALES
    # ══════════════════════════════════════════════════════════════════════════

    @staticmethod
    def _gauss_jordan():
        return {
            "name": "Gauss-Jordan",
            "type": "sistema_directo",
            "instruccion": "Convierte la matriz aumentada en la matriz identidad.",
            "matriz_inicial": [
                [2.0,  1.0, -1.0,   8.0],
                [-3.0, -1.0,  2.0, -11.0],
                [-2.0,  1.0,  2.0,  -3.0]
            ],
            "pasos": [
                {"desc": "Fila 1 entre 2", "matriz": [[1.0, 0.5, -0.5, 4.0], [-3.0, -1.0, 2.0, -11.0], [-2.0, 1.0, 2.0, -3.0]]},
                {"desc": "Eliminar Columna 1", "matriz": [[1.0, 0.5, -0.5, 4.0], [0.0, 0.5, 0.5, 1.0], [0.0, 2.0, 1.0, 5.0]]},
                {"desc": "Fila 2 entre 0.5", "matriz": [[1.0, 0.5, -0.5, 4.0], [0.0, 1.0, 1.0, 2.0], [0.0, 2.0, 1.0, 5.0]]},
                {"desc": "Eliminar Columna 2", "matriz": [[1.0, 0.0, -1.0, 3.0], [0.0, 1.0, 1.0, 2.0], [0.0, 0.0, -1.0, 1.0]]},
                {"desc": "Fila 3 entre -1", "matriz": [[1.0, 0.0, -1.0, 3.0], [0.0, 1.0, 1.0, 2.0], [0.0, 0.0, 1.0, -1.0]]},
                {"desc": "Solucion Final", "matriz": [[1.0, 0.0, 0.0, 2.0], [0.0, 1.0, 0.0, 3.0], [0.0, 0.0, 1.0, -1.0]]}
            ],
            "solucion": [2.0, 3.0, -1.0] # x=2, y=3, z=-1
        }

    @staticmethod
    def _jacobi():
        return {
            "name": "Jacobi",
            "type": "sistema_iterativo",
            "instruccion": "Calcula las primeras 3 iteraciones partiendo de [0,0,0].",
            "ecuaciones": ["10x + y - z = 11", "x + 10y + z = 12", "-x + y + 10z = 10"],
            "valores_iniciales": [0.0, 0.0, 0.0],
            "iteraciones": [
                {"iter": 1, "valores": [1.1, 1.2, 1.0]},
                {"iter": 2, "valores": [0.98, 0.99, 0.99]},
                {"iter": 3, "valores": [1.001, 1.003, 0.999]}
            ],
            "solucion": [1.0, 1.0, 1.0]
        }

    @staticmethod
    def _gauss_seidel():
        return {
            "name": "Gauss-Seidel",
            "type": "sistema_iterativo",
            "instruccion": "Calcula las iteraciones usando inmediatamente los valores nuevos.",
            "ecuaciones": ["8x + y - z = 8", "2x + 10y + z = 13", "x - y + 5z = 5"],
            "valores_iniciales": [0.0, 0.0, 0.0],
            "iteraciones": [
                {"iter": 1, "valores": [1.0, 1.1, 1.02]},
                {"iter": 2, "valores": [0.99, 1.00, 1.002]},
                {"iter": 3, "valores": [1.0002, 1.0, 0.9999]}
            ],
            "solucion": [1.0, 1.0, 1.0]
        }

    # ══════════════════════════════════════════════════════════════════════════
    # AREA 2: ECUACIONES NO LINEALES (RAÍCES)
    # ══════════════════════════════════════════════════════════════════════════

    @staticmethod
    def _newton_raphson():
        return {
            "name": "Newton-Raphson",
            "type": "raiz",
            "instruccion": "Encuentra la raiz de f(x)=0 usando x_new = x - f(x)/f'(x).",
            "funcion_texto": "f(x) = x^2 - 5",
            "derivada_texto": "f'(x) = 2x",
            "x0": 2.0,
            "iteraciones": [
                {"iter": 1, "xi": 2.25,   "error": 11.11},
                {"iter": 2, "xi": 2.2361, "error": 0.62},
                {"iter": 3, "xi": 2.2360, "error": 0.004}
            ],
            "solucion": 2.2360
        }

    @staticmethod
    def _secante():
        return {
            "name": "Secante",
            "type": "raiz_dos_puntos",
            "instruccion": "Aproxima la raiz usando los dos valores iniciales dados.",
            "funcion_texto": "f(x) = x^2 - 4x - 5",
            "x0": 6.0,
            "x1": 5.5,
            "iteraciones": [
                {"iter": 1, "xi": 5.0769, "error": 8.33},
                {"iter": 2, "xi": 5.0031, "error": 1.47},
                {"iter": 3, "xi": 5.0000, "error": 0.06}
            ],
            "solucion": 5.0
        }

    @staticmethod
    def _falsa_posicion():
        return {
            "name": "Falsa Posicion",
            "type": "raiz_intervalo",
            "instruccion": "Calcula el punto xr intermedio dentro del intervalo cerrado [xl, xu].",
            "funcion_texto": "f(x) = x^3 - 9x + 1",
            "xl": 2.5,
            "xu": 3.0,
            "iteraciones": [
                {"iter": 1, "xr": 2.8125, "error": 100.0},
                {"iter": 2, "xr": 2.9238, "error": 3.81},
                {"iter": 3, "xr": 2.9405, "error": 0.57}
            ],
            "solucion": 2.9428
        }

    @staticmethod
    def _punto_fijo():
        return {
            "name": "Punto Fijo",
            "type": "raiz",
            "instruccion": "Despeja x en la forma x = g(x) e itera el valor.",
            "funcion_texto": "f(x) = x^2 - x - 2",
            "g_texto": "g(x) = sqrt(x + 2)",
            "x0": 1.0,
            "iteraciones": [
                {"iter": 1, "xi": 1.7321, "error": 42.26},
                {"iter": 2, "xi": 1.9319, "error": 10.34},
                {"iter": 3, "xi": 1.9829, "error": 2.57}
            ],
            "solucion": 2.0
        }

    # ══════════════════════════════════════════════════════════════════════════
    # AREA 3: INTERPOLACIÓN
    # ══════════════════════════════════════════════════════════════════════════

    @staticmethod
    def _lagrange():
        return {
            "name": "Lagrange",
            "type": "interpolacion",
            "instruccion": "Estima el valor de f(x) para x = 3 usando polinomios de Lagrange.",
            "puntos": [(1.0, 3.0), (2.0, 7.0), (4.0, 21.0)],
            "x_evaluar": 3.0,
            "pasos": [
                {"desc": "L0(3) = ((3-2)*(3-4))/((1-2)*(1-4))", "valor": -0.3333},
                {"desc": "L1(3) = ((3-1)*(3-4))/((2-1)*(2-4))", "valor": 1.0000},
                {"desc": "L2(3) = ((3-1)*(3-2))/((4-1)*(4-2))", "valor": 0.3333}
            ],
            "solucion": 13.0 # f(3) = L0*y0 + L1*y1 + L2*y2 = -0.3333(3) + 1(7) + 0.3333(21) = 13
        }