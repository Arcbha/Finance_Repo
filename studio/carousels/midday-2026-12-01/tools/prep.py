#!/usr/bin/env python3
"""showroom.jpg -> build/showroom-duo.jpg : tight crop, two-ink duotone from color.json (deep -> base)."""
import json
from pathlib import Path
from PIL import Image, ImageOps
D = Path(__file__).resolve().parents[1]
C = json.loads((D / "color.json").read_text())
im = Image.open(D / "assets/showroom.jpg").convert("L")
W, H = im.size
im = im.crop((int(W*.27), int(H*.30), int(W*.93), int(H*.70)))       # glass front + Maruti Suzuki lettering, drops the dealer sign
im = ImageOps.autocontrast(im, cutoff=1)
im = im.resize((1872, int(1872*im.size[1]/im.size[0])))
out = ImageOps.colorize(im, black=C["deep"], white=C["base"], mid=C["counter"], midpoint=118)
out.save(D / "build/showroom-duo.jpg", quality=92)
print(out.size)
