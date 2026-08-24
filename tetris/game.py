"""Core Tetris rules: 7-bag randomizer, scoring, gravity, lock delay, hold.

This module is pure Python with no pygame dependency so the whole rule set
can be unit-tested headlessly.
"""

import random

from .board import Board
from .constants import (
    COMBO_BONUS,
    HARD_DROP_POINTS,
    LINES_PER_LEVEL,
    LINE_SCORES,
    LOCK_DELAY_MS,
    MAX_LEVEL,
    MAX_LOCK_RESETS,
    SOFT_DROP_POINTS,
    gravity_interval,
)
from .pieces import KICKS, PIECES, ROTATIONS, spawn_xy

PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "over"

_QUEUED = 5  # pieces kept ready in the queue (3 are shown)


class Piece:
    """The currently falling piece."""

    __slots__ = ("key", "x", "y", "rot")

    def __init__(self, key: str, x: int, y: int, rot: int = 0) -> None:
        self.key = key
        self.x = x
        self.y = y
        self.rot = rot

    def cells(self) -> list[tuple[int, int]]:
        return [(self.x + cx, self.y + cy) for cx, cy in ROTATIONS[self.key][self.rot]]


class Game:
    def __init__(self, sequence: list[str] | None = None) -> None:
        """Create a new game.

        ``sequence`` (used by tests) replaces the random 7-bag with a fixed
        piece order.  It must be long enough for the number of pieces the
        test will request.
        """
        self.board = Board()
        self.status = PLAYING
        self.score = 0
        self.lines = 0
        self.level = 0
        self.combo = 0
        self.held: str | None = None
        self.can_hold = True

        self._bag: list[str] = []
        self._queue: list[str] = []
        self._fixed = list(sequence) if sequence is not None else []

        self._gravity_acc = 0.0
        self._lock_acc = 0.0
        self._lock_resets = 0
        self.current: Piece | None = None

        self._spawn()

    # ------------------------------------------------------------------
    # Piece supply (7-bag)
    # ------------------------------------------------------------------

    def _next_key(self) -> str:
        if self._fixed:
            return self._fixed.pop(0)
        if not self._bag:
            self._bag = list(PIECES)
            random.shuffle(self._bag)
        return self._bag.pop(0)

    def _ensure_queue(self, n: int) -> None:
        while len(self._queue) < n:
            self._queue.append(self._next_key())

    def queue_preview(self, n: int = 3) -> list[str]:
        self._ensure_queue(n)
        return list(self._queue[:n])

    # ------------------------------------------------------------------
    # Spawning / locking
    # ------------------------------------------------------------------

    def _spawn_key(self, key: str) -> None:
        x, y = spawn_xy(key)
        self.current = Piece(key, x, y, 0)
        self._gravity_acc = 0.0
        self._lock_acc = 0.0
        self._lock_resets = 0
        if not self.board.fits(self.current.cells()):
            self.status = GAME_OVER

    def _spawn(self) -> None:
        self._ensure_queue(1)
        self._spawn_key(self._queue.pop(0))

    def _lock_piece(self) -> None:
        piece = self.current
        cells = piece.cells()
        if not self.board.lock(cells, piece.key):
            self.status = GAME_OVER
            return

        cleared = self.board.clear_lines()
        multiplier = self.level + 1
        if cleared:
            self.lines += cleared
            self.level = min(MAX_LEVEL, self.lines // LINES_PER_LEVEL)
            self.score += LINE_SCORES[cleared] * multiplier
            if self.combo > 0:
                self.score += COMBO_BONUS * self.combo * multiplier
            self.combo += 1
        else:
            self.combo = 0

        self.can_hold = True
        self._spawn()

    # ------------------------------------------------------------------
    # Player actions
    # ------------------------------------------------------------------

    def move(self, dx: int) -> bool:
        if self.status != PLAYING:
            return False
        piece = self.current
        piece.x += dx
        if self.board.fits(piece.cells()):
            self._maybe_reset_lock()
            return True
        piece.x -= dx
        return False

    def rotate(self, direction: int = 1) -> bool:
        """Rotate the current piece.  ``direction`` is 1 (cw) or -1 (ccw)."""
        if self.status != PLAYING:
            return False
        piece = self.current
        new_rot = (piece.rot + direction) % 4
        kicks = KICKS[4 if piece.key == "I" else 3]
        for kx, ky in kicks:
            candidate = Piece(piece.key, piece.x + kx, piece.y + ky, new_rot)
            if self.board.fits(candidate.cells()):
                piece.x, piece.y, piece.rot = candidate.x, candidate.y, new_rot
                self._maybe_reset_lock()
                return True
        return False

    def soft_drop(self) -> bool:
        """Move the piece down one row.  Scores 1 point when it moves."""
        if self.status != PLAYING:
            return False
        if self._fall_one():
            self.score += SOFT_DROP_POINTS
            return True
        return False

    def ghost_cells(self) -> list[tuple[int, int]]:
        """Absolute cells where the current piece comes to rest when dropped
        straight down (the ghost preview position)."""
        piece = self.current
        rel = ROTATIONS[piece.key][piece.rot]
        y = piece.y
        while self.board.fits([(piece.x + rx, y + ry + 1) for rx, ry in rel]):
            y += 1
        return [(piece.x + rx, y + ry) for rx, ry in rel]

    def hard_drop(self) -> None:
        """Drop the piece to the floor immediately (2 points per row) and lock."""
        if self.status != PLAYING:
            return
        distance = 0
        while self._fall_one():
            distance += 1
        self.score += distance * HARD_DROP_POINTS
        self._lock_piece()

    def hold(self) -> None:
        """Swap the current piece with the held piece.  Once per drop."""
        if self.status != PLAYING or not self.can_hold:
            return
        current_key = self.current.key
        if self.held is None:
            self.held = current_key
            self._spawn()
        else:
            held_key = self.held
            self.held = current_key
            self._spawn_key(held_key)
        self.can_hold = False

    def toggle_pause(self) -> None:
        if self.status == PLAYING:
            self.status = PAUSED
        elif self.status == PAUSED:
            self.status = PLAYING

    # ------------------------------------------------------------------
    # Time-driven simulation
    # ------------------------------------------------------------------

    def tick(self, dt_ms: float) -> None:
        """Advance gravity and the lock delay by ``dt_ms`` milliseconds."""
        if self.status != PLAYING:
            return

        if self._grounded():
            self._lock_acc += dt_ms
            if self._lock_acc >= LOCK_DELAY_MS:
                self._lock_piece()
            return

        self._lock_acc = 0.0
        self._gravity_acc += dt_ms
        interval = gravity_interval(self.level)
        while self._gravity_acc >= interval:
            self._gravity_acc -= interval
            if not self._fall_one():
                break

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _fall_one(self) -> bool:
        piece = self.current
        if self.board.fits([(x, y + 1) for x, y in piece.cells()]):
            piece.y += 1
            return True
        return False

    def _grounded(self) -> bool:
        piece = self.current
        return not self.board.fits([(x, y + 1) for x, y in piece.cells()])

    def _maybe_reset_lock(self) -> None:
        """Reset the lock delay after a successful move/rotation on the
        ground, up to ``MAX_LOCK_RESETS`` times per piece."""
        if self._grounded() and self._lock_resets < MAX_LOCK_RESETS:
            self._lock_acc = 0.0
            self._lock_resets += 1
