"""grain-overlay — a transparent sheet of printed speckle laid over the art (ink specks + paper voids), so flat inks read as a
screenprint instead of vector fills. Deterministic (seeded).

params  dark "#1A0505" · dark_density 0.035 · dark_alpha 0.55 · light "#F3E2C8" · light_density 0.02 · light_alpha 0.35
        size 1.0 (speck cell, CSS px) · clump 0.6 (0 = even, 1 = clumped in soft blotches) · seed 3"""
import numpy as np
from PIL import Image
from poster_recipes._common import hex_rgb, fbm


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 3))
    cell = max(1, round(p.get("size", 1.0) * s))
    h, w = H // cell + 1, W // cell + 1
    cl = fbm(rng, w, h, max(8, w / 6), 3)
    cl = 1 + (cl - 0.5) * 2 * p.get("clump", 0.6)
    out = np.zeros((h, w, 4), np.float32)
    r1, r2 = rng.random((h, w)), rng.random((h, w))
    dk = r1 < p.get("dark_density", 0.035) * cl
    lt = (r2 < p.get("light_density", 0.02) * cl) & ~dk
    out[dk, :3] = hex_rgb(p.get("dark", "#1A0505")); out[dk, 3] = 255 * p.get("dark_alpha", 0.55)
    out[lt, :3] = hex_rgb(p.get("light", "#F3E2C8")); out[lt, 3] = 255 * p.get("light_alpha", 0.35)
    out = np.kron(out, np.ones((cell, cell, 1), np.float32))[:H, :W]
    Image.fromarray(out.astype(np.uint8), "RGBA").save(ctx.out(p["out"]))
