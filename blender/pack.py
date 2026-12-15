"""Crop the renders and write the web images.

    python3 blender/pack.py RENDERS assets
"""

import sys
from pathlib import Path

from PIL import Image

FRAME = 340
STILL = 520
STRIP = [f"open-{i}" for i in range(7)] + [f"blink-{i}" for i in range(7)] + ["react-3"]


def pack_still(source, target):
    image = Image.open(source).convert("RGBA")
    left, top, right, bottom = image.getbbox()
    side = int(max(right - left, bottom - top) * 1.04)
    x, y = (left + right - side) // 2, (top + bottom - side) // 2
    image.crop((x, y, x + side, y + side)).resize((STILL, STILL), Image.LANCZOS).save(target, quality=90)


def pack_strip(sources, target):
    """Lay the frames side by side, all cropped to the same square so the head doesn't jump."""
    frames = [Image.open(source).convert("RGBA") for source in sources]
    boxes = [frame.getbbox() for frame in frames]
    left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
    right, bottom = max(b[2] for b in boxes), max(b[3] for b in boxes)
    side = max(right - left, bottom - top) + 6
    x, y = (left + right - side) // 2, bottom + 3 - side

    strip = Image.new("RGBA", (FRAME * len(frames), FRAME))
    for i, frame in enumerate(frames):
        strip.paste(frame.crop((x, y, x + side, y + side)).resize((FRAME, FRAME), Image.LANCZOS), (i * FRAME, 0))
    strip.save(target, quality=86, method=6)


def main(renders, assets):
    for folder in ("heads", "moods", "portraits"):
        (assets / folder).mkdir(parents=True, exist_ok=True)
    for source in renders.glob("portrait-*.png"):
        pack_still(source, assets / "portraits" / f"{source.stem.removeprefix('portrait-')}.webp")
    for source in renders.glob("mood-*.png"):
        pack_still(source, assets / "moods" / f"{source.stem.removeprefix('mood-')}.webp")
    if (renders / "icon.png").exists():
        pack_still(renders / "icon.png", assets / "icon.webp")
    for first in renders.glob("head-*-open-0.png"):
        name = first.stem.split("-")[1]
        pack_strip([renders / f"head-{name}-{frame}.png" for frame in STRIP], assets / "heads" / f"{name}.webp")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
