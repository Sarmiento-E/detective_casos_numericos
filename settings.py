# settings.py — Constantes globales del juego

# ── Ventana ───────────────────────────────────────────────────────────────────
TITLE         = "DETECTIVE: CASOS NUMERICOS  v1.0"
SCREEN_WIDTH  = 1280
SCREEN_HEIGHT = 720
FPS           = 60

# ── Resolución interna: se dibuja a 320x180 y se escala x4 ───────────────────
RENDER_WIDTH  = 320
RENDER_HEIGHT = 180
PIXEL_SCALE   = 4

# ── Paleta Phosphor Green ─────────────────────────────────────────────────────
BLACK         = (  0,   0,   0)
PHOSPHOR_DIM  = (  0,  20,   0)
PHOSPHOR_MID  = ( 20,  80,  20)
PHOSPHOR_ON   = ( 57, 255,  20)
PHOSPHOR_GLOW = (100, 255,  80)
PHOSPHOR_FADE = ( 30, 120,  30)

# ── Paleta Ámbar ──────────────────────────────────────────────────────────────
AMBER_DIM     = ( 40,  20,   0)
AMBER_MID     = (150,  80,   0)
AMBER_ON      = (255, 176,   0)
AMBER_GLOW    = (255, 220,  80)
AMBER_FADE    = (120,  70,   0)

# ── UI ────────────────────────────────────────────────────────────────────────
UI_BLACK      = (  8,   8,   8)
UI_DARK       = ( 24,  24,  24)
UI_PANEL      = ( 32,  32,  32)
UI_BORDER     = ( 80,  80,  80)
UI_LIGHT      = (160, 160, 160)
UI_WHITE      = (200, 200, 200)

# ── Semánticos ────────────────────────────────────────────────────────────────
SUCCESS       = ( 57, 255,  20)
ERROR_RED     = (255,  50,  50)
HINT_COLOR    = (255, 220,   0)
CURSOR_COLOR  = ( 57, 255,  20)

# ── Sepia ─────────────────────────────────────────────────────────────────────
SEPIA_DARK    = ( 20,  12,   5)
SEPIA_MID     = ( 60,  40,  20)
SEPIA_LIGHT   = (120,  90,  55)

# ── Estados FSM ───────────────────────────────────────────────────────────────
STATE_BOOT    = "boot"
STATE_MENU    = "menu"
STATE_STORY   = "story"
STATE_GAME    = "game"
STATE_HINT    = "hint"
STATE_RESULT  = "result"

# ── Juego ─────────────────────────────────────────────────────────────────────
MAX_HINTS         = 3
NUMERIC_TOLERANCE = 0.001

# ── CRT ───────────────────────────────────────────────────────────────────────
CRT_SCANLINE_ALPHA  = 60
CRT_FLICKER_SPEED   = 0.15
CRT_VIGNETTE_RADIUS = 0.75