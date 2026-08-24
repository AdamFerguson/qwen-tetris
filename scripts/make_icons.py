"""Generate the app icon (PNG / ICO / ICNS) into assets/icon/.

Run with:  uv run python scripts/make_icons.py

The mark: a beveled I-piece, O-piece and L-piece on a dark rounded tile,
matching the in-game block styling.
"""

import struct
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "icon"

CYAN = (0, 225, 240)
YELLOW = (240, 205, 0)
ORANGE = (240, 150, 45)


def _shade(color, factor: float):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def make_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pad = size * 0.04
    radius = size * 0.22

    # Vertical gradient background clipped to a rounded tile.
    top, bottom = (28, 32, 48), (10, 11, 16)
    gradient = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / (size - 1)
        gradient.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    gradient = gradient.resize((size, size))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=255)
    img.paste(gradient, (0, 0), mask)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [pad + 2, pad + 2, size - pad - 2, size - pad - 2],
        radius=radius - 2,
        outline=(255, 255, 255, 20),
    )

    # 4x4 grid of blocks: I (left column), O (top right), L (bottom right).
    cell = size * 0.176
    gap = size * 0.036
    grid = 4 * cell + 3 * gap
    ox = (size - grid) / 2
    oy = (size - grid) / 2 + size * 0.012

    def origin(col: int, row: int):
        return int(ox + col * (cell + gap)), int(oy + row * (cell + gap))

    def block(col: int, row: int, color):
        x, y = origin(col, row)
        rad = cell * 0.22
        width = max(2, int(cell * 0.07))
        inset = cell * 0.09
        c = (*color, 255)
        draw.rounded_rectangle([x, y, x + cell, y + cell], radius=rad, fill=c)
        hi, lo = _shade(color, 1.45), _shade(color, 0.55)
        draw.line([x + inset, y + inset, x + cell - inset, y + inset], fill=(*hi, 255), width=width)
        draw.line([x + inset, y + inset, x + inset, y + cell - inset], fill=(*hi, 255), width=width)
        draw.line([x + inset, y + cell - inset, x + cell - inset, y + cell - inset], fill=(*lo, 255), width=width)
        draw.line([x + cell - inset, y + inset, x + cell - inset, y + cell - inset], fill=(*lo, 255), width=width)

    # Shadows first so blocks never cover another block's shadow.
    for col, row in [(0, r) for r in range(4)] + [(2, 0), (3, 0), (2, 1), (3, 1), (2, 3), (3, 3), (3, 2)]:
        x, y = origin(col, row)
        draw.rounded_rectangle(
            [x + cell * 0.04, y + cell * 0.08, x + cell * 1.02, y + cell * 1.08],
            radius=cell * 0.22,
            fill=(0, 0, 0, 110),
        )
    for row in range(4):
        block(0, row, CYAN)
    for col, row in [(2, 0), (3, 0), (2, 1), (3, 1)]:
        block(col, row, YELLOW)
    for col, row in [(2, 3), (3, 3), (3, 2)]:
        block(col, row, ORANGE)
    return img


def write_icns(path: Path, entries: list[tuple[str, int]]) -> None:
    """Write an ICNS container with PNG payloads.

    ic10=32, ic11=64, ic12=256, ic13=1024, ic14=2048 (Apple's large PNG types).
    """
    high = make_icon(2048)
    chunks = b""
    for tag, size in entries:
        icon = high if size == 2048 else make_icon(1024).resize((size, size), Image.LANCZOS)
        buf = BytesIO()
        icon.save(buf, "PNG")
        data = buf.getvalue()
        chunks += tag.encode("ascii") + struct.pack(">I", len(data) + 8) + data
    path.write_bytes(b"icns" + struct.pack(">I", 8 + len(chunks)) + chunks)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    icon_1024 = make_icon(1024)

    icon_1024.save(OUT_DIR / "icon-1024.png")
    icon_1024.resize((512, 512), Image.LANCZOS).save(OUT_DIR / "icon.png")

    icon_1024.save(
        OUT_DIR / "icon.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )

    write_icns(OUT_DIR / "icon.icns", [("ic10", 32), ("ic11", 64), ("ic12", 256), ("ic13", 1024), ("ic14", 2048)])

    for name in ("icon.png", "icon-1024.png", "icon.ico", "icon.icns"):
        print(f"wrote {OUT_DIR / name}")
    sys.exit(0)


if __name__ == "__main__":
    main()
