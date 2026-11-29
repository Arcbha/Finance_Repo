"""baize-night: the night ground of the Tata Sons board posters (midday-2026-11-29-v2). A sky ramp behind the building, one
soft pool of light (where the light falls on the stone), a green baize felt field from `felt_y` down (fine directional fibre
noise + a lamp pool on the felt) and print grain; optionally a separate RGBA grain tile laid over the drawn art so drawn and
ground share one surface. numpy + PIL, seeded.

params: out · top · bottom (hex, sky ramp) · pool (hex) · pool_at [x, y, r] CSS px · pool_alpha
        · felt_y (CSS px, where the baize starts; 0 = none) · felt (hex) · felt_dark (hex) · felt_pool_at [x, y, r] · felt_pool (hex)
        · felt_pool_alpha · fibre_alpha · vignette · grain_alpha · seed · grain_out (optional RGBA grain tile) · grain_tile_alpha
"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, smooth


def _pool(img, xx, yy, s, at, col, al):
    cx, cy, r = (v * s for v in at)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    a = (1 - smooth(d)) * al
    return img * (1 - a[..., None]) + hex_rgb(col)[None, None, :] * a[..., None]


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(int(p.get("seed", 1)))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    y = yy / H
    k = smooth(y)
    top, bot = hex_rgb(p["top"]), hex_rgb(p["bottom"])
    img = top[None, None, :] * (1 - k[..., None]) + bot[None, None, :] * k[..., None]
    if p.get("pool_at"):
        img = _pool(img, xx, yy, s, p["pool_at"], p["pool"], float(p.get("pool_alpha", 0.4)))
    fy = float(p.get("felt_y", 0)) * s
    if fy:
        felt = np.where(yy >= fy, 1.0, 0.0).astype(np.float32)
        ft = smooth((yy - fy) / (H - fy + 1e-6))
        fc = hex_rgb(p["felt"])[None, None, :] * (1 - ft[..., None]) + hex_rgb(p["felt_dark"])[None, None, :] * ft[..., None]
        img = img * (1 - felt[..., None]) + fc * felt[..., None]
        if p.get("felt_pool_at"):
            fp = _pool(img, xx, yy, s, p["felt_pool_at"], p["felt_pool"], float(p.get("felt_pool_alpha", 0.3)))
            img = img * (1 - felt[..., None]) + fp * felt[..., None]
        # baize fibre: fine noise stretched along x, only on the felt
        n = rng.standard_normal((H, W // 5 + 1)).astype(np.float32)
        fib = np.asarray(Image.fromarray(np.clip(128 + n * 50, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255 - 0.5
        img *= (1 + float(p.get("fibre_alpha", 0.06)) * fib[..., None] * felt[..., None])
    v = float(p.get("vignette", 0.0))
    if v:
        d = np.sqrt(((xx / W - 0.5) / 0.8) ** 2 + ((y - 0.5) / 0.75) ** 2)
        img *= (1 - v * smooth(d - 0.3))[..., None]
    g = rng.standard_normal((H, W)).astype(np.float32)
    g = np.asarray(Image.fromarray(np.clip(128 + g * 40, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 - 0.5
    img *= (1 + float(p.get("grain_alpha", 0.06)) * g[..., None])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))
    if p.get("grain_out"):
        g2 = rng.standard_normal((H, W)).astype(np.float32)
        g2 = np.asarray(Image.fromarray(np.clip(128 + g2 * 60, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32)
        lum = np.clip(g2, 0, 255).astype(np.uint8)
        a = (np.abs(g2 - 128) / 128 * 255 * float(p.get("grain_tile_alpha", 0.18))).clip(0, 255).astype(np.uint8)
        Image.fromarray(np.dstack([lum, lum, lum, a])).save(ctx.out(p["grain_out"]))
