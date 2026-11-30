#!/usr/bin/env python3
"""Duotone of the port photo, pair from color.json (no colour typed here)."""
import json
from pathlib import Path
from PIL import Image, ImageOps
D = Path(__file__).resolve().parents[1]
C = json.loads((D / "color.json").read_text())
lo, hi = C["slides"]["4"]["counter"], C["explainer"]["ground"][0]
im = Image.open(D / "assets/ship.jpg").convert("L").crop((0, 250, 2000, 1333))
g = ImageOps.autocontrast(im, cutoff=1)
ImageOps.colorize(g, lo, hi).save(D / "build/ship-duo.png")
