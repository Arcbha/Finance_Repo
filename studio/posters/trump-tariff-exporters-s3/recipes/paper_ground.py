"""paper-ground — flat poster paper: one paper colour, soft cloudy unevenness (±tone), fibre streaks and fine grain.
Neutral variation only (multiplies the paper toward darker/lighter), so no new colour enters.
params  paper "#…"   cloud 0.035   fibre 0.025   grain 3.0   seed 5   out "paper.png"
        light {x, y, r, amp}  (CSS; lit paper: full paper at the light, falling off by up to amp toward the far corners, neutral) """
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
    if p.get("light"):
        lt = p["light"]; s = ctx.scale
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / s
        d = np.clip(np.sqrt((X - lt["x"]) ** 2 + (Y - lt["y"]) ** 2) / lt["r"], 0, 1.6)
        img = img * (1 - lt["amp"] * d ** 1.4 / 1.6 ** 1.4)[..., None]
    save_rgb(img, ctx.out(p["out"]))
