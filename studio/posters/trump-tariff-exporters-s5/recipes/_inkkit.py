"""_inkkit — shared helpers for the trump-tariff-exporters slide recipes (s2, s4–s7): a lit paper world and a red-ink AM
halftone screen. Colours always arrive as params from poster.json (colorist tokens); nothing here picks a colour."""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, fbm


def lit_paper(ctx, paper, light=(0.18, 0.08), fall=0.14, cloud=0.02, fibre=0.014, grain=2.6, seed=7):
    """paper colour lit by a soft window light at `light` (fractions of W, H): neutral falloff `fall` toward the far corner,
    cloudy unevenness, fibre streaks, grain. Returns float RGB (H, W, 3)."""
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(x / W - light[0], (y / H - light[1]) * H / W)
    d = d / d.max()
    lightf = 1 - fall * d ** 1.35
    cl = (fbm(rng, W, H, 300) - 0.5) * 2 * cloud
    n = rng.random((H // 2, W // 8)).astype(np.float32)
    fib = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                     .filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    fib = (fib - 0.5) * 2 * fibre
    base = hex_rgb(paper)[None, None]
    return base * (lightf + cl + fib)[..., None] + rng.standard_normal((H, W, 1)).astype(np.float32) * grain


def tint(img, colour, alpha):
    """multiply-free tint: blend `colour` over img by alpha map (H, W) in 0..1"""
    c = hex_rgb(colour)[None, None]
    return img * (1 - alpha[..., None]) + c * alpha[..., None]


def screen(D, pitch, angle=15.0, soft=1.0, rmax=0.72):
    """AM halftone coverage for a density map D (H, W, 0..1) on device px: round dots on a rotated grid, radius ∝ sqrt(D),
    density sampled at each cell centre (crisp dots), anti-aliased over `soft` px."""
    H, W = D.shape
    a = np.deg2rad(angle)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (x * np.cos(a) + y * np.sin(a)) / pitch
    v = (-x * np.sin(a) + y * np.cos(a)) / pitch
    cu, cv = np.floor(u) + 0.5, np.floor(v) + 0.5
    cx = (cu * np.cos(a) - cv * np.sin(a)) * pitch
    cy = (cu * np.sin(a) + cv * np.cos(a)) * pitch
    Dc = D[np.clip(cy, 0, H - 1).astype(int), np.clip(cx, 0, W - 1).astype(int)]
    dist = np.hypot(u - cu, v - cv) * pitch
    r = pitch * rmax * np.sqrt(np.clip(Dc, 0, 1))
    return np.clip((r - dist) / soft + 0.5, 0, 1) * (Dc > 0.015)


def ink(img, cov, colour, strength=1.0):
    return tint(img, colour, np.clip(cov * strength, 0, 1))


def mask_from(draw_fn, W, H, blur=0):
    """grayscale density map drawn with PIL (draw_fn(ImageDraw, W, H)), 0..1"""
    from PIL import ImageDraw
    m = Image.new("L", (W, H), 0)
    draw_fn(ImageDraw.Draw(m), W, H)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m).astype(np.float32) / 255


def save(img, path):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(path)
