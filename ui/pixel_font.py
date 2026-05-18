# ui/pixel_font.py
"""
Gestor de fuentes para el sistema retro.

Prioridad:
  1. VT323-Regular.ttf si existe en assets/fonts/
  2. Descarga desde GitHub si hay internet
  3. Fuente monoespaciada del sistema (fallback garantizado)
"""

import os
import pygame

from settings import PIXEL_SCALE

_BASE      = os.path.dirname(os.path.abspath(__file__))
FONT_DIR   = os.path.join(_BASE, "..", "assets", "fonts")
VT323_PATH = os.path.join(FONT_DIR, "VT323-Regular.ttf")

_VT323_URLS = [
    "https://github.com/google/fonts/raw/refs/heads/main/ofl/vt323/VT323-Regular.ttf",
    "https://raw.githubusercontent.com/googlefonts/VT323/main/fonts/VT323-Regular.ttf",
]

_FONT_CANDIDATES = [
    "detective_font.ttf",
    "PressStart2P-Regular.ttf",
    "VT323-Regular.ttf",
]

_SIZES = {
    "title"  : 32,
    "header" : 24,
    "body"   : 20,
    "small"  : 16,
    "tiny"   : 12,
}

_SYSTEM_MONO = [
    "dejavusansmono", "liberationmono", "freemono",
    "couriernew", "courier", "consolas", "lucidaconsole",
]


def _try_download() -> bool:
    import urllib.request
    os.makedirs(FONT_DIR, exist_ok=True)
    for url in _VT323_URLS:
        try:
            urllib.request.urlretrieve(url, VT323_PATH)
            pygame.font.Font(VT323_PATH, 16)   # validar
            print(f"[FONT] VT323 descargada OK")
            return True
        except Exception as e:
            print(f"[FONT] Fallo descarga: {e}")
            if os.path.exists(VT323_PATH):
                os.remove(VT323_PATH)
    return False


def _get_font_path():
    os.makedirs(FONT_DIR, exist_ok=True)
    for font_name in _FONT_CANDIDATES:
        path = os.path.join(FONT_DIR, font_name)
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            try:
                pygame.font.Font(path, 16)
                print(f"[FONT] Usando asset: {font_name}")
                return path
            except Exception:
                os.remove(path)
    print("[FONT] Buscando VT323...")
    if _try_download():
        return VT323_PATH
    print("[FONT] Usando fuente del sistema.")
    return None


def _best_system_font():
    available = pygame.font.get_fonts()
    for name in _SYSTEM_MONO:
        if name in available:
            return name
    return "courier"


class FontManager:
    def __init__(self):
        self._ttf_path = _get_font_path()
        self._sys_name = _best_system_font()
        self._cache = {}
        for name, px in _SIZES.items():
            self._cache[name] = self._load(px)
        src = os.path.basename(self._ttf_path) if self._ttf_path else f"sistema({self._sys_name})"
        print(f"[FONT] Fuente activa: {src}")

    def _load(self, px: int):
        size = px * PIXEL_SCALE
        if self._ttf_path:
            try:
                return pygame.font.Font(self._ttf_path, size)
            except Exception:
                pass
        return pygame.font.SysFont(self._sys_name, size, bold=True)

    def __getitem__(self, name: str):
        if name not in self._cache:
            raise KeyError(f"FontManager: '{name}' no existe. "
                           f"Usa: {list(_SIZES.keys())} o fonts.px(n)")
        return self._cache[name]

    def px(self, size: int):
        if size not in self._cache:
            self._cache[size] = self._load(size)
        return self._cache[size]