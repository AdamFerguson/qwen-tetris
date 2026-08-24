#!/bin/sh
# Install the built Linux binary (dist/tetris) into ~/.local/bin and add an
# app-menu entry with the game icon.
set -eu

cd "$(dirname "$0")/.."
if [ ! -x dist/tetris ]; then
    echo "dist/tetris not found - build it first:" >&2
    echo "  uv run --with pyinstaller python scripts/build.py" >&2
    exit 1
fi

BIN_DIR="$HOME/.local/bin"
APPS_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/512x512/apps"
BIN="$BIN_DIR/tetris"

mkdir -p "$BIN_DIR" "$APPS_DIR" "$ICON_DIR"
cp dist/tetris "$BIN"
cp assets/icon/icon.png "$ICON_DIR/tetris.png"

cat > "$APPS_DIR/tetris.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Tetris
Comment=Classic Tetris
Exec=$BIN
Path=$(dirname "$BIN")
Icon=tetris
Terminal=false
Categories=Game;PuzzleGame;
EOF

update-desktop-database "$APPS_DIR" 2>/dev/null || true
echo "Installed $BIN"
echo "Launch it from your app menu, or run: tetris"
