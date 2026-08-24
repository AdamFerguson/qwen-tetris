"""Tetromino definitions and rotation math.

Each piece lives in a bounding box (3x3, or 4x4 for I, 2x2 for O).  Only the
spawn orientation is stored; the other three rotation states are derived by
rotating the cell list 90 degrees clockwise inside the box.
"""

from .constants import COLS

PIECES: tuple[str, ...] = ("I", "O", "T", "S", "Z", "J", "L")

# Spawn-state cells as (col, row) within the piece's bounding box.
_SPAWN_CELLS = {
    "I": ((0, 1), (1, 1), (2, 1), (3, 1)),
    "O": ((0, 0), (1, 0), (0, 1), (1, 1)),
    "T": ((1, 0), (0, 1), (1, 1), (2, 1)),
    "S": ((1, 0), (2, 0), (0, 1), (1, 1)),
    "Z": ((0, 0), (1, 0), (1, 1), (2, 1)),
    "J": ((0, 0), (0, 1), (1, 1), (2, 1)),
    "L": ((2, 0), (0, 1), (1, 1), (2, 1)),
}

_BOX_SIZE = {key: (4 if key == "I" else 2 if key == "O" else 3) for key in PIECES}


def rot_cw(cells, n: int):
    """Rotate cells 90 degrees clockwise inside an n x n box."""
    return tuple(sorted((n - 1 - y, x) for x, y in cells))


def rot_ccw(cells, n: int):
    """Rotate cells 90 degrees counter-clockwise inside an n x n box."""
    return tuple(sorted((y, n - 1 - x) for x, y in cells))


def _build_rotations() -> dict[str, tuple]:
    rotations = {}
    for key in PIECES:
        n = _BOX_SIZE[key]
        s0 = tuple(sorted(_SPAWN_CELLS[key]))
        s1 = rot_cw(s0, n)
        s2 = rot_cw(s1, n)
        s3 = rot_cw(s2, n)
        rotations[key] = (s0, s1, s2, s3)
    return rotations


ROTATIONS = _build_rotations()

# Simple wall-kick offsets (dx, dy) tried in order when a rotation would
# collide.  The I piece gets longer kicks because it spans 4 cells.
KICKS = {
    3: ((0, 0), (-1, 0), (1, 0), (0, -1), (-2, 0), (2, 0), (0, -2)),
    4: ((0, 0), (-1, 0), (1, 0), (0, -1), (-2, 0), (2, 0), (-3, 0), (3, 0), (0, -2)),
}


def spawn_xy(key: str) -> tuple[int, int]:
    """Board position of the top-left of the spawn bounding box.

    The top row of the box starts one row above the visible field, matching
    standard guideline spawn behavior.
    """
    n = _BOX_SIZE[key]
    return (COLS // 2 - n // 2, -1)
