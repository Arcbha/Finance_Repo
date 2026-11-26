"""paper-ground — flat poster paper: one paper colour, soft cloudy unevenness (±tone), fibre streaks and fine grain.
Neutral variation only (multiplies the paper toward darker/lighter), so no new colour enters.
params  paper "#…"   light {center:[0.5,0.45] (fractions), amount: 0.12}   slope [sx, sy] 0.08   cloud 0.035   fibre 0.025   grain 3.0   seed 5   out "paper.png" """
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
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    lc = p.get("light", {"center": [0.5, 0.45], "amount": 0.0})          # paper light: a soft pool of light, falling off to the edges
    r2 = ((X / W - lc["center"][0]) / 0.75) ** 2 + ((Y / H - lc["center"][1]) / 0.75) ** 2
    lit = lc.get("amount", 0.0) * (0.35 - r2)
    sl = p.get("slope", [0.0, 0.0])                                       # a raking light across the sheet (fraction of paper per frame)
    lit = lit + sl[0] * (0.5 - X / W) + sl[1] * (0.5 - Y / H)
    img = base * (1 + cloud + fib + lit)[..., None] + rng.standard_normal((H, W, 1)).astype(np.float32) * p.get("grain", 3.0)
    save_rgb(img, ctx.out(p["out"]))
