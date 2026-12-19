"""paper-flat — a flat printed paper ground: one paper colour, a whisper of a second paper tone in soft blotches, and
fine grain. The reference paper is almost dead flat (std < 1 per channel), so grain stays small.

params  paper [base, blotch] (hex, from color.json) · blotch 0.35 (how much of the second tone) · scale 420 (blotch size, CSS px)
        grain 2.2 (std of the per-pixel noise, 0-255) · seed 11"""
import numpy as np
from poster_recipes._common import hex_rgb, fbm, save_rgb


def build(p, ctx):
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 11))
    a, b = (hex_rgb(c) for c in p["paper"])
    t = np.clip((fbm(rng, W, H, p.get("scale", 420) * ctx.scale) - 0.5) * 2.2 + 0.5, 0, 1)[..., None] * p.get("blotch", 0.35)
    bg = a * (1 - t) + b * t
    bg += rng.standard_normal((H, W, 1)).astype(np.float32) * p.get("grain", 2.2)
    save_rgb(bg, ctx.out(p["out"]))
