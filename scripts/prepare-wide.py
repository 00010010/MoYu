"""Generate the desktop paintings from the four 3840×2160 originals.

The original artwork is scaled to 2560×1440 and kept unchanged in the centre.
Two bank extensions are produced:
  wide   3440×1440, 440 pixels mirrored on each side, for a 21:9 desktop;
  shared 5120×1440, 1280 pixels mirrored on each side, for two 16:9 screens.
The same original composition remains in the centre and is never redrawn.

Usage: python scripts/prepare-wide.py
"""
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SOURCES = {
    "spring": "pond-runtime.png",
    "summer": "pond-summer-runtime.png",
    "autumn": "pond-autumn-runtime.png",
    "winter": "pond-winter-runtime.png",
}
WIDE = (3440, 1440)
SHARED = (5120, 1440)
CENTRE = (2560, 1440)
SIDE = 440
SHARED_SIDE = 1280


def extend(centre, size, side):
    left = ImageOps.mirror(centre.crop((0, 0, side, CENTRE[1])))
    right = ImageOps.mirror(
        centre.crop((CENTRE[0] - side, 0, CENTRE[0], CENTRE[1]))
    )
    output = Image.new("RGB", size)
    output.paste(left, (0, 0))
    output.paste(centre, (side, 0))
    output.paste(right, (side + CENTRE[0], 0))
    return output


for season, name in SOURCES.items():
    with Image.open(ASSETS / name) as source:
        centre = source.convert("RGB").resize(CENTRE, Image.Resampling.LANCZOS)

    for suffix, size, side in (
        ("wide", WIDE, SIDE),
        ("shared", SHARED, SHARED_SIDE),
    ):
        image = extend(centre, size, side)
        filename = f"pond-{season}-{suffix}-runtime.png"
        image.save(ASSETS / filename, format="PNG", optimize=True)
        print(f"{season}: {name} -> {filename} {size}")
