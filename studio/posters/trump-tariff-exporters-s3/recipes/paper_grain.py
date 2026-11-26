"""paper-grain — a printed poster sheet: one paper tone, slow cloud, fine tooth grain, sparse fibres. Deterministic (seed).

params: out, paper (hex from color.json), cloud (0..0.1 brightness swing), grain (levels of tooth noise), fibre (0..0.05), seed,
        light {center [x, y] 0..1, radius (0..1 of the diagonal), amount}: a lit sheet, falling off toward the edges
"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, fbm, save_rgb


def build(p, ctx):
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 1))
    base = hex_rgb(p["paper"])
    cloud = (fbm(rng, W, H, 900, 4) - 0.5) * 2 * p.get("cloud", 0.03)
    tooth = rng.normal(0, 1, (H, W)).astype(np.float32)
    tooth = np.asarray(Image.fromarray(np.clip(tooth * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255 - 0.5
    fib = np.zeros((H, W), np.float32)
    n = int(W * H * p.get("fibre", 0.02) / 900)
    xs, ys = rng.integers(0, W, n), rng.integers(0, H, n)
    ang, ln = rng.random(n) * np.pi, rng.integers(6, 26, n)
    for x, y, a, l in zip(xs, ys, ang, ln):
        for t in range(l):
            xx, yy = int(x + np.cos(a) * t), int(y + np.sin(a) * t)
            if 0 <= xx < W and 0 <= yy < H:
                fib[yy, xx] = 1
    fib = np.asarray(Image.fromarray((fib * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
    k = 1 + cloud
    if p.get("light"):
        L = p["light"]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot(xx / W - L["center"][0], (yy / H - L["center"][1]) * H / W) / L.get("radius", 0.7)
        k = k - L["amount"] * np.clip(r, 0, 1.6) ** 2
    k = k + tooth * p.get("grain", 3.0) / 64 - fib * 0.05
    save_rgb(base[None, None, :] * k[..., None], ctx.out(p["out"]))
