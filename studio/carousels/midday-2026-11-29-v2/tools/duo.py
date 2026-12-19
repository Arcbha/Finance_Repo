#!/usr/bin/env python3
"""Duotone crops for midday-2026-11-29-v2 — colours from color.json duotone pairs (iron gate: none typed here)."""
import json
from pathlib import Path
from PIL import Image, ImageOps
D = Path(__file__).resolve().parents[1]
C = json.loads((D / "color.json").read_text())
DARK, STONE = C["slides"]["7"]["duotone"], C["slides"]["4"]["duotone"]
JOBS = [  # (source, crop box or None, pair, out)
    ("bombay-house-hq.jpg", None, STONE, "bh-stone.png"),
    ("chandrasekaran-2011.jpg", (110, 0, 1110, 1150), DARK, "chandra-dark.png"),
    ("noel-tata-banner.jpg", (1180, 0, 1820, 741), DARK, "noel-dark.png"),
]
for src, box, pair, out in JOBS:
    im = Image.open(D / "assets" / src).convert("RGB")
    if box: im = im.crop(box)
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    ImageOps.colorize(g, pair["shadow"], pair["highlight"]).save(D / "build" / out)
    print(out, im.size)
