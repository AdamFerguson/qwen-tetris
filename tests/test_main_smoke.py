"""Headless smoke test: boot the real pygame window (dummy driver) and run
the full main loop with a few input events pumped through it."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from tetris import main as main_module  # noqa: E402
from tetris.constants import WIN_H, WIN_W  # noqa: E402


def test_main_loop_runs_frames_without_error():
    # Initialize the video system first so events can be posted.
    pygame.display.init()
    pygame.display.set_mode((WIN_W, WIN_H))

    keys = (
        pygame.K_LEFT,
        pygame.K_RIGHT,
        pygame.K_UP,
        pygame.K_z,
        pygame.K_DOWN,
        pygame.K_SPACE,
        pygame.K_c,
        pygame.K_p,  # pause
        pygame.K_p,  # resume
        pygame.K_r,  # restart
    )
    for key in keys:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

    main_module.main(max_frames=120)
