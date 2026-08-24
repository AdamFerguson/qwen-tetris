"""Build a native Tetris app with PyInstaller.

Usage:
    uv run --with pyinstaller python scripts/build.py

Output (in dist/):
- Linux:   tetris          single-file executable
- macOS:   Tetris.app      (+ Tetris.dmg when hdiutil is available)
- Windows: Tetris.exe      single-file executable

PyInstaller cannot cross-compile, so build on the target OS.  The GitHub
Actions workflow (.github/workflows/build.yml) builds all three.
"""

import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ICON_DIR = ROOT / "assets" / "icon"
ICON_PNG = ICON_DIR / "icon.png"


def main() -> None:
    system = platform.system()
    if system == "Windows":
        name, icon, add_data_sep, extra = "Tetris", ICON_DIR / "icon.ico", ";", ["--onefile", "--windowed"]
        output = DIST / "Tetris.exe"
    elif system == "Darwin":
        name, icon, add_data_sep, extra = "Tetris", ICON_DIR / "icon.icns", ":", ["--windowed"]
        output = DIST / "Tetris.app"
    else:
        name, icon, add_data_sep, extra = "tetris", None, ":", ["--onefile"]
        output = DIST / "tetris"

    if not ICON_PNG.is_file():
        subprocess.check_call([sys.executable, "scripts/make_icons.py"])

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean",
        "--name", name,
        "--distpath", str(DIST),
        "--workpath", str(DIST / "build"),
        "--specpath", str(DIST / "build"),
        "--collect-all", "pygame",  # bundles pygame-ce + its SDL2
        "--add-data", f"{ICON_PNG}{add_data_sep}.",
        *extra,
        str(ROOT / "app_main.py"),
    ]
    if icon is not None:
        cmd += ["--icon", str(icon)]

    print(f"Building for {system}...")
    subprocess.check_call(cmd, cwd=ROOT)

    print(f"Built {output}")
    if system == "Darwin" and shutil.which("hdiutil"):
        dmg = DIST / "Tetris.dmg"
        subprocess.check_call([
            "hdiutil", "create", "-volname", "Tetris",
            "-srcfolder", str(output), "-ov", "-format", "UDZO", str(dmg),
        ])
        print(f"Created {dmg}")
    if system == "Linux":
        print("Install it with:  sh scripts/install_linux.sh")


if __name__ == "__main__":
    main()
