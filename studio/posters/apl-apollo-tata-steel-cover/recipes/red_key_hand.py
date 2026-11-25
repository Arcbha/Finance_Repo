"""red_key_hand — a real photographed hand cut out and re-lit in the ground's red: its own luminance (skin texture, knuckles,
nails) mapped from a shadow red to a lit red, warmed where a light source falls on it, a gold rim on the edges facing the light,
and the wrist dissolving into the ground. For posters where a hand is lit by a glowing object (replicate: red-gold reference).

params  photo · crop_src [x0, y0, x1, y1] (optional) · erase_src [[x0, y0, x1, y1] …] (marks to drop from the mask) ·
        tip_src [x, y] (fingertip in the source) · tip_css [x, y] · rotate deg (clockwise) · zoom (CSS px per source px) ·
        colors {shadow, lit, warm, rim} (color.json tokens) · light [x, y] CSS · light_r CSS · gamma 1.0 · rim_px 5 · hi 0.0 (warm highlight stop) · floor 0.55 (brightness far from the light) ·
        fade [[x0, y0], [x1, y1]] CSS (alpha 1 at the first point → 0 at the second) · mask_blur 3"""
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from poster_recipes._common import hex_rgb as hx, smooth as sm, mask, clean_alpha, place


def build(p, ctx):
    src = Image.open(ctx.path(p["photo"])).convert("RGB")
    m = mask(ctx, p["photo"])
    if p.get("crop_src"):
        src, m = src.crop(p["crop_src"]), m.crop(p["crop_src"])
    a = clean_alpha(m, p.get("mask_blur", 3), 0.4, 0.6)
    ox, oy = (p["crop_src"][:2] if p.get("crop_src") else (0, 0))
    for x0, y0, x1, y1 in p.get("erase_src", []):
        a[max(0, y0 - oy):max(0, y1 - oy), max(0, x0 - ox):max(0, x1 - ox)] = 0
    lum = np.asarray(ImageOps.grayscale(src)).astype(np.float32) / 255
    inside = lum[a > 0.5]
    lo, hi = np.percentile(inside, 2), np.percentile(inside, 99)
    t = np.clip((lum - lo) / (hi - lo + 1e-6), 0, 1)
    # pack luminance + alpha, rotate about the fingertip, place
    pad = max(src.size)
    L = np.zeros((src.height + 2 * pad, src.width + 2 * pad, 2), np.float32)
    L[pad:pad + src.height, pad:pad + src.width, 0] = t
    L[pad:pad + src.height, pad:pad + src.width, 1] = a
    tip = (p["tip_src"][0] - ox + pad, p["tip_src"][1] - oy + pad)
    ch = [Image.fromarray((L[..., i] * 255).astype(np.uint8)).rotate(-p.get("rotate", 0), Image.BICUBIC, center=tip) for i in (0, 1)]
    rgba = Image.merge("RGBA", (ch[0], ch[0], ch[0], ch[1]))
    out = np.asarray(place(ctx, rgba, tip, p["tip_css"], p["zoom"])).astype(np.float32) / 255
    t, al = out[..., 0], out[..., 3]
    s = ctx.scale
    C = {k: hx(v) / 255.0 for k, v in p["colors"].items()}
    H, W = al.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / s
    lx, ly = p["light"]
    d = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
    Lf = np.exp(-(d / p["light_r"]) ** 1.3)                         # light falloff from the glowing arrow peak
    tg = t ** p.get("gamma", 1.0)
    rgb = C["shadow"] * (1 - tg[..., None]) + C["lit"] * tg[..., None]
    rgb = rgb + (C["warm"] - rgb) * (sm((t - 0.62) / 0.38) * p.get("hi", 0.0))[..., None]   # skin highlights (knuckles, nails) catch warm light
    rgb = rgb * (p.get("floor", 0.55) + (1 - p.get("floor", 0.55)) * (0.35 + 0.65 * Lf[..., None]))         # far from the light the hand falls toward the shadow red
    rgb = rgb + (C["warm"] - rgb) * (Lf * tg * 0.75)[..., None]       # lit skin near the light warms toward orange
    # rim: edges whose neighbour toward the light is outside the hand
    vx, vy = lx - xx, ly - yy
    n = np.sqrt(vx ** 2 + vy ** 2) + 1e-6
    r = p.get("rim_px", 5) * s
    aI = Image.fromarray((al * 255).astype(np.uint8))
    # sample alpha shifted toward the light (approximate with the light direction at the hand's centre)
    cy, cx = np.argwhere(al > 0.5).mean(0) if (al > 0.5).any() else (H / 2, W / 2)
    dxs, dys = (lx * s - cx), (ly * s - cy)
    nn = np.hypot(dxs, dys) + 1e-6
    sh = np.asarray(aI.transform(aI.size, Image.AFFINE, (1, 0, dxs / nn * r, 0, 1, dys / nn * r), Image.BILINEAR)).astype(np.float32) / 255
    rim = np.clip(al - sh, 0, 1)
    rim = np.asarray(Image.fromarray((rim * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * s))).astype(np.float32) / 255
    rim = rim * (0.25 + 0.75 * Lf)
    rgb = rgb + (C["rim"] - rgb) * np.clip(rim * 1.6, 0, 1)[..., None]
    # wrist fade
    if p.get("fade"):
        (fx0, fy0), (fx1, fy1) = p["fade"]
        ux, uy = fx1 - fx0, fy1 - fy0
        k = ((xx - fx0) * ux + (yy - fy0) * uy) / (ux * ux + uy * uy)
        al = al * (1 - sm(k))
    img = np.dstack([np.clip(rgb, 0, 1), al])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA").save(ctx.out(p["out"]))
