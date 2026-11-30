"""riso — a photo printed as a two-ink risograph: each ink its own halftone screen at its own angle, slightly misregistered,
on paper, with ink grain. Print texture instead of vector flatness (editor 2026-11-30, E-077).

params  photo · colors [paper, ink1 (shadows), ink2 (mids)] (color.json tokens) · cell 9 (CSS px) · offset [3, 2] (misregister,
        CSS px) · contrast 1.1 · focus [x, y] · out"""
import math
import numpy as np
from PIL import Image, ImageOps, ImageFilter
from ._common import photo, hex_rgb


def screen(t, cell, ang, H, W, dx=0, dy=0):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = x + dx, y + dy
    a = math.radians(ang)
    u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    cu, cv = (u % cell) - cell / 2, (v % cell) - cell / 2
    return np.hypot(cu, cv) < cell * 0.5 * np.sqrt(np.clip(t, 0, 1)) * 1.12


def build(p, ctx):
    src = ImageOps.fit(photo(ctx, p["photo"]), (ctx.W, ctx.H), Image.LANCZOS, centering=tuple(p.get("focus", [0.5, 0.5])))
    lum = np.asarray(ImageOps.grayscale(src)).astype(np.float32) / 255
    lum = np.clip((lum - 0.5) * p.get("contrast", 1.1) + 0.5, 0, 1)
    cell = p.get("cell", 9) * ctx.scale
    ox, oy = (v * ctx.scale for v in p.get("offset", [3, 2]))
    paper, i1, i2 = (hex_rgb(c) for c in p["colors"])
    s1 = screen(np.clip((0.55 - lum) * 1.9, 0, 1), cell, 15, ctx.H, ctx.W)
    s2 = screen(np.clip(1 - np.abs(lum - 0.45) * 2.2, 0, 1), cell, 75, ctx.H, ctx.W, ox, oy)
    rng = np.random.default_rng(p.get("seed", 3))
    grain = (rng.random((ctx.H, ctx.W)) * 0.18 + 0.82)[..., None]
    out = paper.copy() * np.ones((ctx.H, ctx.W, 1), np.float32)
    for s, ink, k in ((s2, i2, 0.85), (s1, i1, 0.92)):       # inks multiply like real overprint
        m = (s[..., None] * k * grain)
        out = out * (1 - m) + (out * ink / 255) * m
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.35 * ctx.scale))
    img.save(ctx.out(p["out"]))
