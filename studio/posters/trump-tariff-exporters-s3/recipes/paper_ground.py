"""paper-ground — flat poster paper: one paper colour, soft cloudy unevenness (±tone), fibre streaks and fine grain.
Neutral variation only (multiplies the paper toward darker/lighter), so no new colour enters.
params  paper "#…"   cloud 0.035   fibre 0.025   grain 3.0   seed 5   out "paper.png" """
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, fbm, save_rgb


def build(p, ctx):
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 5))
    base = hex_rgb(p["paper"])[None, None]
    cloud = (fbm(rng, W, H, 300) - 0.5) * 2 * p.get("cloud", 0.035)
    n = rng.random((H // 2, W // 8)).astype(np.float32)
    fib = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                     .filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    fib = (fib - 0.5) * 2 * p.get("fibre", 0.025)
    img = base * (1 + cloud + fib)[..., None] + rng.standard_normal((H, W, 1)).astype(np.float32) * p.get("grain", 3.0)
    save_rgb(img, ctx.out(p["out"]))
