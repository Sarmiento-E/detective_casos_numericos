# ui/draw_utils.py
"""
Funciones de dibujo centralizadas para el sistema de coordenadas internas.

IMPORTANTE — Dos espacios de coordenadas:
  • Interno  (320×180): donde los estados dibujan
  • Pantalla (1280×720): lo que el jugador ve

Todas las funciones aquí trabajan en espacio INTERNO.
Los fonts ya están cargados a tamaño real (px × PIXEL_SCALE); al renderizar
en el surface interno y escalar x4, el resultado se ve nítido y pixelado.
"""

import pygame
from settings import PIXEL_SCALE

# ui/draw_utils.py

def blit_text(surface: pygame.Surface,
              font: pygame.font.Font,
              text: str,
              color: tuple,
              x: int, y: int,
              anchor: str = "topleft",
              max_width: int = None) -> pygame.Rect:
    """
    Renderiza texto manejando saltos de línea automáticos (Word Wrap).
    Retorna el pygame.Rect que engloba TODO el bloque de texto dibujado.
    """
    if max_width is None:
        rendered = font.render(text, False, color)
        iw = max(1, rendered.get_width() // PIXEL_SCALE)
        ih = max(1, rendered.get_height() // PIXEL_SCALE)
        small = pygame.transform.scale(rendered, (iw, ih))
        rect = small.get_rect()
        setattr(rect, anchor, (x, y))
        surface.blit(small, rect)
        return rect

    # Algoritmo de Envoltura de Palabras (Word Wrap)
    words = text.split(' ')
    lines = []
    current_line = []

    for word in words:
        test_line = ' '.join(current_line + [word]) if current_line else word
        test_render = font.render(test_line, False, color)
        test_width = test_render.get_width() // PIXEL_SCALE

        if test_width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))

    # Renderizar las líneas resultantes acumulando el tamaño total
    current_y = y
    total_rect = None
    
    for line_text in lines:
        rendered_line = font.render(line_text, False, color)
        iw = max(1, rendered_line.get_width() // PIXEL_SCALE)
        ih = max(1, rendered_line.get_height() // PIXEL_SCALE)
        small_line = pygame.transform.scale(rendered_line, (iw, ih))
        
        line_rect = small_line.get_rect()
        setattr(line_rect, anchor, (x, current_y))
        surface.blit(small_line, line_rect)
        
        if total_rect is None:
            total_rect = line_rect.copy()
        else:
            total_rect.union_ip(line_rect)
        current_y += ih + 2 

    return total_rect if total_rect else pygame.Rect(x, y, 0, 0)

def draw_rect_border(surface: pygame.Surface,
                     color: tuple,
                     rect: pygame.Rect,
                     width: int = 1) -> None:
    """Borde de rectángulo en espacio interno."""
    pygame.draw.rect(surface, color, rect, width)


def draw_hline(surface: pygame.Surface,
               color: tuple,
               x1: int, x2: int, y: int,
               dashed: bool = False) -> None:
    if dashed:
        for x in range(x1, x2, 2):
            surface.set_at((x, y), color)
    else:
        pygame.draw.line(surface, color, (x1, y), (x2, y))


def draw_vline(surface: pygame.Surface,
               color: tuple,
               x: int, y1: int, y2: int,
               dashed: bool = False) -> None:
    if dashed:
        for y in range(y1, y2, 2):
            surface.set_at((x, y), color)
    else:
        pygame.draw.line(surface, color, (x, y1), (x, y2))


def mouse_to_internal(mouse_pos: tuple) -> tuple:
    """Convierte coordenadas de pantalla → espacio interno (÷ PIXEL_SCALE)."""
    return (mouse_pos[0] // PIXEL_SCALE, mouse_pos[1] // PIXEL_SCALE)