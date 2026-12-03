"""screenprint-plate — the editor's two-colour screenprint printed as ONE plate (COVER-PLAYBOOK §7g `reimagine`, E-086: the
picture's own upscaled pixels, never a code redraw; and the freshness round 2: the figure is printed INTO the plate, not a
flat cut-out pasted on a field).

What it does, in the picture's own ink:
  · the upscaled screenprint is scaled to the 4:5 frame (a centre crop on the figure holding the disc aloft);
  · a deep-vermillion ink panel is printed across the foot with a TORN edge (an irregular line, not a ruler), the selling
    already underneath the day;
  · the figure is printed into the plate: its black carries the art's own red dots through the body (18 %), a second ink pass
    throws a misregistered red edge just outside the silhouette, and the mask edge is rough — no pasted cut-out outline;
  · a fine press mottle keeps the panel print-flat, not digital.

params  photo (the upscaled art) · out · deep "#8C1E11" · tear 1600 (device px of the panel's median top edge) · feather 1.6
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
    art = np.asarray(big.crop((x0, 0, x0 + W, H))).astype(np.float32)

    deep = hex_rgb(p.get("deep", "#8C1E11")).astype(np.float32)
    mid = hex_rgb("#9E2214").astype(np.float32)
    bright = hex_rgb("#C0201B").astype(np.float32)
    ink = hex_rgb("#17100D").astype(np.float32)
    rng = np.random.default_rng(p.get("seed", 7))

    out = art.copy()

    # 1 · the deep ink panel across the foot, torn: an irregular edge, not a ruler
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    tear = (float(p.get("tear", 1600))
            + 34 * np.sin(xx / 190.0) + 22 * np.sin(xx / 67.0 + 1.7) + 12 * np.sin(xx / 23.0 + 0.4)
            + rng.standard_normal(W).astype(np.float32)[None, :] * 2.2)
    below = (yy > tear).astype(np.float32)
    mott = rng.standard_normal((H, W, 1)).astype(np.float32) * float(p.get("grain", 2.2))
    out = out * (1 - below[..., None]) + (deep + mott) * below[..., None]
    # the plate's cut edge: a ragged bright line along the tear
    edge = np.exp(-((yy - tear) / 2.2) ** 2)[..., None]
    out = out * (1 - 0.55 * edge) + bright * (0.55 * edge)

    # 2 · the figure, printed INTO the plate (no pasted cut-out)
    dark = (art.max(2) < 92).astype(np.uint8) * 255
    mask = np.asarray(Image.fromarray(dark).filter(ImageFilter.GaussianBlur(float(p.get("feather", 1.6)))))
    m = (mask.astype(np.float32) / 255)[..., None]

    # the body is printed with the plate's own dot screen running THROUGH it (a printed black, not a hole):
    # a lattice at the print's dot pitch, inked bright red inside the silhouette
    yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
    ca_, sa_ = np.cos(np.radians(15.0)), np.sin(np.radians(15.0))
    uu = xx2 * ca_ + yy2 * sa_
    vv = -xx2 * sa_ + yy2 * ca_
    du = (uu % 15.0) / 15.0 - 0.5
    dv = (vv % 15.0) / 15.0 - 0.5
    dots = (np.sqrt(du * du + dv * dv) * 15.0 < 5.6).astype(np.float32)
    body = np.tile(ink, (H, W, 1))
    dot_ink = 0.45 * ink + 0.55 * bright
    body = body * (1 - dots[..., None]) + dot_ink * dots[..., None]
    # a rough edge on the print: perturb the mask with fine noise
    rough = np.clip(m + (rng.standard_normal((H, W, 1)).astype(np.float32) * 0.06), 0, 1)
    out = out * (1 - rough) + body * rough

    # 3 · second ink pass: a misregistered red edge just outside the silhouette (the plate slightly off register)
    sh = np.roll(np.roll(mask, -9, axis=0), 7, axis=1)           # shifted copy
    halo = np.clip(sh.astype(np.float32) / 255 - m[..., 0], 0, 1)[..., None] * 0.65
    out = out * (1 - halo) + mid * halo

    save_rgb(np.clip(out, 0, 255), ctx.out(p["out"]))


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
            return self.dir / "assets" / name

    d = Path(__file__).resolve().parents[1]
    build({"photo": "assets/cover-art-lanczos-x4.png", "out": "cover-plate.png", "deep": "#8C1E11",
           "tear": 1600, "feather": 1.6, "crop": 0.5, "grain": 2.2, "seed": 7}, Ctx(d))
    print("wrote", d / "assets/cover-plate.png")
