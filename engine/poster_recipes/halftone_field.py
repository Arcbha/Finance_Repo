"""halftone-field — a flat printed ground: a staggered dot screen whose dot size follows a tone field (base + a glow
behind the subject + soft noise + spray inside the glow), an optional soft halo from a figure layer, bottom darkening and
grain. Also writes an optional dots tile for texture inside headline letters (CSS: background-image: url(build/dots.png)).

params
  paper  [outer, inner]   ink [outer, inner]   (hex; inner = colour inside the glow)        pitch  dot pitch, CSS px (4 ≈ fine print)
  tone0  0.32   glow {center:[x,y], radius:[rx,ry], amount:0.62, spray:0.75} (CSS px)       noise 0.18
  halo   {from:"figure.png", blur:20, amount:0.6, tint:[0.10,0.28,0.55]}                     bottom 0.30 (darkening at the foot)
  grain  4   dots {out:"dots.png", color:"#ecaa46", alpha:0.30}    seed 7"""
import numpy as np
from PIL import Image, ImageFilter
from ._common import hex_rgb, fbm, save_rgb


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 7))
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    gl = p.get("glow", {"center": [W / 2 / s, H / 2 / s], "radius": [400, 450], "amount": 0.5, "spray": 0.4})
    (gx, gy), (grx, gry) = gl["center"], gl["radius"]
    glow = np.exp(-(((X - gx * s) / (grx * s)) ** 2 + ((Y - gy * s) / (gry * s)) ** 2) * 1.6)
    tone = (p.get("tone0", 0.32) + 0.05 * (Y / H) + glow * gl.get("amount", 0.55) + (fbm(rng, W, H, 260) - 0.5) * p.get("noise", 0.18)
            + (fbm(rng, W, H, 40, 2) - 0.5) * glow * gl.get("spray", 0.35))
    tone = np.clip(tone, 0.08, 0.95)
    pt = p.get("pitch", 4) * s
    xo = X + (np.floor(Y / pt) % 2) * pt / 2
    dist = np.sqrt(((xo % pt) - pt / 2) ** 2 + ((Y % pt) - pt / 2) ** 2)
    ink = np.clip((pt / 2) * np.sqrt(tone) * 1.05 - dist + 0.5, 0, 1)[..., None]
    gw = np.clip(glow * 1.25, 0, 1)[..., None]
    po, pi = (hex_rgb(c) for c in p["paper"]); io, ii = (hex_rgb(c) for c in p["ink"])
    bg = (po * (1 - gw) + pi * gw) * (1 - ink) + (io * (1 - gw) + ii * gw) * ink
    if p.get("halo"):
        h = p["halo"]
        fa = Image.open(ctx.layer(h["from"])).split()[-1].filter(ImageFilter.GaussianBlur(h.get("blur", 20) * s))
        sh = np.asarray(fa).astype(np.float32)[..., None] / 255
        bg *= 1 - sh * h.get("amount", 0.6) * np.array(h.get("tint", [0.10, 0.28, 0.55]), np.float32)
    bd = np.clip((Y - H * 0.72) / (H * 0.28), 0, 1) ** 1.6
    bg *= 1 - bd[..., None] * p.get("bottom", 0.30)
    bg += rng.standard_normal((H, W, 1)).astype(np.float32) * p.get("grain", 4.0)
    save_rgb(bg, ctx.out(p["out"]))
    if p.get("dots"):
        dt = p["dots"]
        th, tw = int(pt * 2) * 8, int(pt) * 8
        ty, tx = np.mgrid[0:th, 0:tw].astype(np.float32)
        txo = tx + (np.floor(ty / pt) % 2) * pt / 2
        ta = np.clip(pt * 0.26 - np.sqrt(((txo % pt) - pt / 2) ** 2 + ((ty % pt) - pt / 2) ** 2) + 0.5, 0, 1)
        tile = np.zeros((th, tw, 4), np.uint8)
        tile[..., :3] = hex_rgb(dt.get("color", "#ecaa46")).astype(np.uint8)
        tile[..., 3] = (ta * 255 * dt.get("alpha", 0.3)).astype(np.uint8)
        Image.fromarray(tile, "RGBA").save(ctx.out(dt["out"]))
