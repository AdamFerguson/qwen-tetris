"""Bootstrap used as the PyInstaller entry point (package-relative imports
in a bare entry script are not supported by PyInstaller)."""

from tetris.__main__ import cli

cli()
