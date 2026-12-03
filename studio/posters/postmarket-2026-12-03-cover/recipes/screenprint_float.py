"""screenprint-float — the editor's two-colour screenprint re-imagined as a portrait poster plate (COVER-PLAYBOOK §7g
`reimagine`, E-086: the picture's own upscaled pixels, never a code redraw).

What it does, in the picture's own ink:
  · the upscaled screenprint is scaled to the 4:5 frame (a centre crop on the figure holding the disc aloft);
  · a flat deep-vermillion panel (color.json `deep`) is printed across the foot — the selling already underneath the day;
  · the black silhouette is cut back out of its own pixels (near-black mask, feathered) and printed over the panel, so the
    figure stands in the deep ink and the claim sits under/around him;
  · a fine ink grain keeps the panel print-flat, not digital.

params  photo (the upscaled art) · out · deep "#8C1E11" · panel 1600 (device px of the panel's top edge) · feather 1.6
        · crop 0.5 (horizontal centre of the crop on the source) · grain 2.2 · seed 7
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "engine"))
from poster_recipes._common import hex_rgb, save_rgb


def build(p, ctx):
    W, H = ctx.W, ctx.H
    src = Image.open(ctx.path(p["photo"])).convert("RGB")
    s = H / src.height                                  # the art fills the frame's height; the crop is horizontal
    big = src.resize((max(W, round(src.width * s)), H), Image.LANCZOS)
    x0 = int(round((big.width - W) * float(p.get("crop", 0.5))))
    art = big.crop((x0, 0, x0 + W, H))

    deep = hex_rgb(p.get("deep", "#8C1E11")).astype(np.float32)
    a = np.asarray(art).astype(np.float32)

    # the deep ink panel: flat, with a whisper of press mottle
    rng = np.random.default_rng(p.get("seed", 7))
    panel_top = int(p.get("panel", 1600))
    out = a.copy()
    mott = rng.standard_normal((H - panel_top, W, 1)).astype(np.float32) * float(p.get("grain", 2.2))
    out[panel_top:] = np.clip(deep + mott, 0, 255)

    # the figure: its own near-black pixels, feathered, printed back over the panel
    ink = (np.asarray(art).max(2) < 72).astype(np.uint8) * 255
    mask = Image.fromarray(ink).filter(ImageFilter.GaussianBlur(float(p.get("feather", 1.6))))
    m = np.asarray(mask).astype(np.float32)[..., None] / 255
    out = out * (1 - m) + a * m
    save_rgb(out, ctx.out(p["out"]))


if __name__ == "__main__":
    class Ctx:                     # a stand-alone 2× context for the pre-concept plate
        W, H, scale = 2160, 2700, 2
        def __init__(self, d):
            self.dir, self.build = d, d / "build"
            self.build.mkdir(exist_ok=True)
        def path(self, rel):
            p = self.dir / rel
            return p if p.exists() else ROOT / rel
        def out(self, name):
            return self.build / name

    d = Path(__file__).resolve().parents[1]
    build({"photo": "assets/cover-art-lanczos-x4.png", "out": "cover-plate.png", "deep": "#8C1E11",
           "panel": 1600, "feather": 1.6, "crop": 0.5, "grain": 2.2, "seed": 7}, Ctx(d))
    print("wrote", d / "build/cover-plate.png")
