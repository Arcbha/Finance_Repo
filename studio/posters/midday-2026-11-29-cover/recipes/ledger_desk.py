"""ledger-desk: the dark desk a bahi-khata lies on (midday-2026-11-29). A vertical ground ramp, one soft cloth-red pool at an
edge (the colorist's 'soft pool'), a raking desk-lamp lift, a fine wood-grain streak field and print grain. numpy + PIL, seeded.

params: out · top · bottom (hex) · pool (hex) · pool_at [x, y, r] CSS px · pool_alpha · lamp_at [x, y, r] · lamp (hex) · lamp_alpha
        · streak_alpha · grain_alpha · seed · grain_out (optional: a separate RGBA grain tile for the page to lay on top)
"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, smooth


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(int(p.get("seed", 1)))
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    top, bot = hex_rgb(p["top"]), hex_rgb(p["bottom"])
    k = smooth(y ** float(p.get("ramp_gamma", 1.0)))
    img = top[None, None, :] * (1 - k[..., None]) + bot[None, None, :] * k[..., None]
    img = np.broadcast_to(img, (H, W, 3)).copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for key, col, al in (("pool_at", "pool", "pool_alpha"), ("lamp_at", "lamp", "lamp_alpha")):
        if not p.get(key):
            continue
        cx, cy, r = (v * s for v in p[key])
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        a = (1 - smooth(d)) * float(p.get(al, 0.5))
        c = hex_rgb(p[col])
        img = img * (1 - a[..., None]) + c[None, None, :] * a[..., None]
    # wood streaks: horizontal low-frequency noise stretched along x, very faint
    sa = float(p.get("streak_alpha", 0.0))
    if sa:
        n = rng.standard_normal((H // 6 + 1, 24)).astype(np.float32)
        st = np.asarray(Image.fromarray(((n - n.min()) / (np.ptp(n) + 1e-6) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC),
                        np.float32) / 255 - 0.5
        img *= (1 + sa * st[..., None])
    v = float(p.get("vignette", 0.0))
    if v:
        d = np.sqrt(((x - 0.5) / 0.75) ** 2 + ((y - 0.52) / 0.72) ** 2)
        img *= (1 - v * smooth(d - 0.35))[..., None]
    g = rng.standard_normal((H, W)).astype(np.float32)
    g = np.asarray(Image.fromarray(np.clip(128 + g * 40, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 - 0.5
    img *= (1 + float(p.get("grain_alpha", 0.06)) * g[..., None])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))
