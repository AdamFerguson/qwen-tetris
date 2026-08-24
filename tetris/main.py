"""Entry point: pygame window, input handling, and the main loop."""

import sys
from pathlib import Path

import pygame

from .constants import ARR_MS, DAS_MS, SOFT_DROP_MS, WIN_H, WIN_W
from .game import GAME_OVER, Game, PLAYING
from .highscores import HighScoreStore
from . import render


def _window_icon() -> pygame.Surface | None:
    """Load the game icon (bundled by PyInstaller, or from the repo)."""
    candidates: list[Path] = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(Path(meipass) / "icon.png")
    candidates.append(Path(__file__).resolve().parent.parent.parent / "assets" / "icon" / "icon.png")
    for path in candidates:
        if path.is_file():
            try:
                return pygame.image.load(str(path)).convert_alpha()
            except pygame.error:
                return None
    return None


def main(max_frames: int | None = None, screenshot: str | None = None) -> None:
    """Run the game.

    ``max_frames`` (used by tests / --screenshot) stops the loop after N
    frames; ``screenshot`` saves the window once a few frames in.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Tetris")
    icon = _window_icon()
    if icon is not None:
        pygame.display.set_icon(icon)
    clock = pygame.time.Clock()

    game = Game()
    store = HighScoreStore()
    top_scores = store.load()
    new_rank: int | None = None
    running = True
    frame = 0
    prev_status = game.status

    # Key-repeat bookkeeping for DAS/ARR behavior.
    left_down: int | None = None
    left_next = 0
    right_down: int | None = None
    right_next = 0
    soft_last: int | None = None

    while running:
        dt = clock.tick(60)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                    game.toggle_pause()
                elif event.key == pygame.K_r:
                    game = Game()
                    new_rank = None
                    left_down = right_down = None
                    left_next = right_next = 0
                    soft_last = None
                elif game.status == PLAYING:
                    if event.key == pygame.K_LEFT:
                        game.move(-1)
                        left_down = now
                        left_next = now + DAS_MS
                    elif event.key == pygame.K_RIGHT:
                        game.move(1)
                        right_down = now
                        right_next = now + DAS_MS
                    elif event.key == pygame.K_DOWN:
                        game.soft_drop()
                        soft_last = now
                    elif event.key in (pygame.K_UP, pygame.K_x):
                        game.rotate(1)
                    elif event.key == pygame.K_z:
                        game.rotate(-1)
                    elif event.key == pygame.K_SPACE:
                        game.hard_drop()
                    elif event.key in (pygame.K_c, pygame.K_LSHIFT, pygame.K_RSHIFT):
                        game.hold()

        # Held-key auto repeat (DAS then ARR), and soft-drop repeat.
        keys = pygame.key.get_pressed()
        if game.status == PLAYING:
            if keys[pygame.K_LEFT] and left_down is not None and now >= left_next:
                game.move(-1)
                left_next += ARR_MS
                if left_next < now:
                    left_next = now
            elif not keys[pygame.K_LEFT]:
                left_down = None
            if keys[pygame.K_RIGHT] and right_down is not None and now >= right_next:
                game.move(1)
                right_next += ARR_MS
                if right_next < now:
                    right_next = now
            elif not keys[pygame.K_RIGHT]:
                right_down = None
            if keys[pygame.K_DOWN] and soft_last is not None and now - soft_last >= SOFT_DROP_MS:
                game.soft_drop()
                soft_last = now
            elif not keys[pygame.K_DOWN]:
                soft_last = None

        game.tick(dt)

        if game.status == GAME_OVER and prev_status != GAME_OVER:
            new_rank = store.record(game.score, game.lines, game.level)
            top_scores = store.load()
        prev_status = game.status

        if screenshot is not None and frame == 20:
            pygame.image.save(screen, screenshot)

        render.draw_all(screen, game, top_scores, new_rank)
        pygame.display.flip()

        frame += 1
        if max_frames is not None and frame >= max_frames:
            running = False

    pygame.quit()
