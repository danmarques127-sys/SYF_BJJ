#!/usr/bin/env python3
"""Logos, icons, share image and brush textures, all cut from the academy's own logo files.

Run only when a file in site-src/syf-bjj/brand/ changes (needs Pillow):
    python3 tools/make_brand_assets.py
"""
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "site-src/syf-bjj/brand"
OUT = ROOT / "syf-bjj/assets/brand"
OUT.mkdir(parents=True, exist_ok=True)

logo = Image.open(SRC / "logo-horizontal.png").convert("RGBA")
round_ = Image.open(SRC / "logo-round.jpg").convert("RGB")

logo.resize((785, 301), Image.LANCZOS).save(OUT / "logo.webp", quality=90, method=6)
round_.save(OUT / "logo-round.webp", quality=88, method=6)

# Brush edge: the ragged top of the logo's black stroke, mirrored so it repeats without a seam (used as a CSS mask).
edge = logo.crop((230, 0, 930, 48)).getchannel("A")
strip = Image.new("L", (1400, 48))
strip.paste(edge, (0, 0))
strip.paste(ImageOps.mirror(edge), (700, 0))
mask = Image.new("RGBA", strip.size, (0, 0, 0, 255))
mask.putalpha(strip)
mask.save(OUT / "brush-edge.webp", lossless=True, method=6)

# Icons: the red F tile stays readable at 16 px, the round logo is used where there is room.
tile = Image.new("RGB", (236, 330), "#B01C1C")
tile.paste(logo.crop((952, 45, 1188, 375)), (0, 0), logo.crop((952, 45, 1188, 375)))
tile = ImageOps.pad(tile, (256, 256), color="#B01C1C")
tile.resize((32, 32), Image.LANCZOS).save(OUT / "icon-32.png")
tile.save(ROOT / "syf-bjj/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
for name, size in (("apple-touch-icon", 180), ("icon-192", 192), ("icon-512", 512)):
    ImageOps.pad(round_, (size, size), Image.LANCZOS, color="white").save(OUT / f"{name}.png", optimize=True)

og = Image.new("RGB", (1200, 630), "white")
big = logo.resize((1000, 383), Image.LANCZOS)
og.paste(big, (100, 123), big)
og.save(OUT / "og.jpg", quality=88)
print("brand assets written to", OUT.relative_to(ROOT))
