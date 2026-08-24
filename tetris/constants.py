"""Shared constants: layout, colors, and gameplay tuning values."""

# --- Playfield geometry ---
COLS = 10
ROWS = 20
CELL = 30  # pixels per cell

BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL

# --- Window / layout ---
WIN_W = 680
WIN_H = 660

BOARD_X = 190
BOARD_Y = 30

LEFT_X = 30
LEFT_W = 130
RIGHT_X = 520
RIGHT_W = 130
PANEL_TOP = 30
PANEL_CELL = 24  # cell size used in side panels

# --- Colors ---
BG = (12, 12, 18)
BOARD_BG = (18, 20, 28)
GRID_LINE = (34, 37, 48)
PANEL_BG = (24, 26, 36)
TEXT = (205, 210, 225)
TEXT_DIM = (122, 127, 148)
ACCENT = (245, 200, 60)
GHOST = (74, 78, 98)

PIECE_COLORS = {
    "I": (0, 225, 240),
    "O": (240, 205, 0),
    "T": (160, 70, 230),
    "S": (80, 220, 90),
    "Z": (240, 80, 80),
    "J": (80, 120, 245),
    "L": (240, 150, 45),
}

# --- Gameplay tuning ---
DAS_MS = 160          # delay after first move before auto-repeat
ARR_MS = 45           # auto-repeat rate while a direction key is held
SOFT_DROP_MS = 40     # repeat rate for held-down soft drop
LOCK_DELAY_MS = 500   # time a grounded piece waits before locking
MAX_LOCK_RESETS = 15  # successful moves/rotations that may reset the lock delay

LINE_SCORES = (0, 100, 300, 500, 800)  # by number of lines cleared at once
COMBO_BONUS = 50
SOFT_DROP_POINTS = 1
HARD_DROP_POINTS = 2
LINES_PER_LEVEL = 10
MAX_LEVEL = 15


def gravity_interval(level: int) -> int:
    """Milliseconds per gravity step, using the classic guideline curve."""
    lvl = max(1, level)  # the formula's level 1 is the slowest pace
    t = (0.8 - (lvl - 1) * 0.007) ** (lvl - 1)
    return max(5, int(1000 * t))


CONTROLS = [
    ("<- ->", "move"),
    ("down", "soft drop"),
    ("up / X", "rotate cw"),
    ("Z", "rotate ccw"),
    ("space", "hard drop"),
    ("C", "hold"),
    ("P / Esc", "pause"),
    ("R", "restart"),
]
