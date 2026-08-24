"""All pygame drawing for the game window."""

import pygame

from .constants import (
    ACCENT,
    BG,
    BOARD_BG,
    BOARD_H,
    BOARD_W,
    BOARD_X,
    BOARD_Y,
    CELL,
    COLS,
    CONTROLS,
    GRID_LINE,
    GHOST,
    LEFT_W,
    LEFT_X,
    PANEL_BG,
    PANEL_CELL,
    PANEL_TOP,
    PIECE_COLORS,
    RIGHT_W,
    RIGHT_X,
    ROWS,
    TEXT,
    TEXT_DIM,
    WIN_H,
    WIN_W,
)
from .game import Game
from .pieces import ROTATIONS

_FONT_CACHE: dict[int, pygame.font.Font] = {}


def _font(size: int) -> pygame.font.Font:
    if size not in _FONT_CACHE:
        _FONT_CACHE[size] = pygame.font.Font(None, size)
    return _FONT_CACHE[size]


def _shade(color, factor: float):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def _text(surf, text, x, y, size, color, align: str = "left") -> None:
    surface = _font(size).render(text, True, color)
    rect = surface.get_rect()
    if align == "center":
        rect.center = (x, y)
    elif align == "right":
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    surf.blit(surface, rect)


def _draw_block(surf, color, x, y, size: int) -> None:
    """A cell with a simple bevel for a bit of depth."""
    pygame.draw.rect(surf, color, (x, y, size, size))
    hi, lo = _shade(color, 1.45), _shade(color, 0.55)
    pygame.draw.line(surf, hi, (x + 1, y + 1), (x + size - 2, y + 1))
    pygame.draw.line(surf, hi, (x + 1, y + 1), (x + 1, y + size - 2))
    pygame.draw.line(surf, lo, (x + 1, y + size - 2), (x + size - 2, y + size - 2))
    pygame.draw.line(surf, lo, (x + size - 2, y + 2), (x + size - 2, y + size - 2))


def _draw_ghost(surf, x, y, size: int) -> None:
    pygame.draw.rect(surf, GHOST, (x + 1, y + 1, size - 2, size - 2), 2, border_radius=4)


def _panel_box(surf, rect: pygame.Rect) -> None:
    pygame.draw.rect(surf, BOARD_BG, rect, border_radius=6)
    pygame.draw.rect(surf, GRID_LINE, rect, width=1, border_radius=6)


def _draw_piece_centered(surf, key: str, rot: int, rect: pygame.Rect, size: int, dim: bool = False) -> None:
    cells = ROTATIONS[key][rot]
    color = PIECE_COLORS[key]
    if dim:
        color = _shade(color, 0.45)
    width = max(x for x, _ in cells) + 1
    height = max(y for _, y in cells) + 1
    ox = rect.x + (rect.w - width * size) // 2
    oy = rect.y + (rect.h - height * size) // 2
    for cx, cy in cells:
        _draw_block(surf, color, ox + cx * size, oy + cy * size, size)


def _draw_board(surf, game: Game) -> None:
    frame = pygame.Rect(BOARD_X - 5, BOARD_Y - 5, BOARD_W + 10, BOARD_H + 10)
    pygame.draw.rect(surf, PANEL_BG, frame, border_radius=8)
    pygame.draw.rect(surf, BOARD_BG, (BOARD_X, BOARD_Y, BOARD_W, BOARD_H))

    for i in range(1, COLS):
        x = BOARD_X + i * CELL
        pygame.draw.line(surf, GRID_LINE, (x, BOARD_Y), (x, BOARD_Y + BOARD_H))
    for i in range(1, ROWS):
        y = BOARD_Y + i * CELL
        pygame.draw.line(surf, GRID_LINE, (BOARD_X, y), (BOARD_X + BOARD_W, y))

    for y in range(ROWS):
        for x, key in enumerate(game.board.grid[y]):
            if key is not None:
                _draw_block(surf, PIECE_COLORS[key], BOARD_X + x * CELL, BOARD_Y + y * CELL, CELL)

    piece = game.current
    if piece is not None:
        cells = piece.cells()

        for x, y in game.ghost_cells():
            if y >= 0:
                _draw_ghost(surf, BOARD_X + x * CELL, BOARD_Y + y * CELL, CELL)

        for x, y in cells:
            if y >= 0:
                _draw_block(surf, PIECE_COLORS[piece.key], BOARD_X + x * CELL, BOARD_Y + y * CELL, CELL)


def _draw_panels(surf, game: Game, top_scores: list) -> None:
    _text(surf, "HOLD", LEFT_X, PANEL_TOP, 26, TEXT_DIM)
    hold_box = pygame.Rect(LEFT_X, PANEL_TOP + 28, LEFT_W, 120)
    _panel_box(surf, hold_box)
    if game.held is not None:
        _draw_piece_centered(surf, game.held, 0, hold_box, PANEL_CELL, dim=not game.can_hold)

    _text(surf, "NEXT", RIGHT_X, PANEL_TOP, 26, TEXT_DIM)
    for i, key in enumerate(game.queue_preview(3)):
        box = pygame.Rect(RIGHT_X, PANEL_TOP + 28 + i * 92, RIGHT_W, 84)
        _panel_box(surf, box)
        _draw_piece_centered(surf, key, 0, box, PANEL_CELL)

    _text(surf, "SCORE", RIGHT_X, 352, 26, TEXT_DIM)
    _text(surf, str(game.score), RIGHT_X, 378, 34, TEXT)
    _text(surf, "LEVEL", RIGHT_X, 430, 26, TEXT_DIM)
    _text(surf, str(game.level), RIGHT_X, 456, 34, TEXT)
    _text(surf, "LINES", RIGHT_X, 500, 26, TEXT_DIM)
    _text(surf, str(game.lines), RIGHT_X, 526, 34, TEXT)
    _text(surf, "BEST", RIGHT_X, 572, 26, TEXT_DIM)
    best = top_scores[0].score if top_scores else 0
    _text(surf, f"{best:,}" if best else "\u2013", RIGHT_X, 598, 34, ACCENT)

    y = 212
    for key, desc in CONTROLS:
        _text(surf, key, LEFT_X, y, 20, TEXT)
        _text(surf, desc, LEFT_X + 62, y, 20, TEXT_DIM)
        y += 26


def _draw_overlay(surf, title: str, lines: list[str]) -> None:
    shade = pygame.Surface((BOARD_W, BOARD_H), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 175))
    surf.blit(shade, (BOARD_X, BOARD_Y))
    cx = BOARD_X + BOARD_W // 2
    _text(surf, title, cx, BOARD_Y + 200, 52, ACCENT, "center")
    y = BOARD_Y + 262
    for line in lines:
        _text(surf, line, cx, y, 24, TEXT, "center")
        y += 34


def _draw_game_over(surf, game: Game, top_scores: list, new_rank: int | None) -> None:
    shade = pygame.Surface((BOARD_W, BOARD_H), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 175))
    surf.blit(shade, (BOARD_X, BOARD_Y))
    cx = BOARD_X + BOARD_W // 2

    _text(surf, "GAME OVER", cx, BOARD_Y + 128, 52, ACCENT, "center")
    _text(surf, f"Score: {game.score:,}", cx, BOARD_Y + 182, 28, TEXT, "center")

    y = BOARD_Y + 224
    if new_rank is not None:
        _text(surf, f"NEW HIGH SCORE!  #{new_rank}", cx, y, 24, (130, 235, 140), "center")
        y += 36
    _text(surf, "TOP SCORES", cx, y, 24, TEXT_DIM, "center")
    y += 30
    for i, entry in enumerate(top_scores[:5]):
        _text(surf, f"{i + 1}.   {entry.score:,}", cx, y, 24, TEXT, "center")
        y += 28

    _text(surf, "Press R to restart, Q to quit", cx, BOARD_Y + 548, 24, TEXT_DIM, "center")


def draw_all(screen, game: Game, top_scores: list = (), new_rank: int | None = None) -> None:
    screen.fill(BG)
    _draw_board(screen, game)
    _draw_panels(screen, game, list(top_scores))
    if game.status == "paused":
        _draw_overlay(screen, "PAUSED", ["Press P to resume"])
    elif game.status == "over":
        _draw_game_over(screen, game, list(top_scores), new_rank)
