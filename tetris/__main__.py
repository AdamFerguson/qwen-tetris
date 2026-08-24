"""Console entry point: ``python -m tetris`` / ``uv run tetris``."""

import sys

from .main import main


def cli() -> None:
    args = sys.argv[1:]
    max_frames: int | None = None
    screenshot: str | None = None
    i = 0
    while i < len(args):
        if args[i] == "--frames":
            max_frames = int(args[i + 1])
            i += 2
        elif args[i] == "--screenshot":
            screenshot = args[i + 1]
            i += 2
        else:
            raise SystemExit(
                f"unknown argument: {args[i]}\nusage: tetris [--frames N] [--screenshot PATH]"
            )
    main(max_frames=max_frames, screenshot=screenshot)


if __name__ == "__main__":
    cli()
