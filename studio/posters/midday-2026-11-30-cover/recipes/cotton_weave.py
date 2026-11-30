"""cotton_weave — a neutral-grey canvas-cotton map (plain weave + slubs + soft drape folds) for an overlay blend over a code-drawn
fabric object (the tote bag on midday-2026-11-30-cover). Greys only: it adds the cloth, never a colour (iron gate).

params  out · pitch 3.2 (CSS px per thread) · folds [[x, width, depth], …] (CSS px; vertical drape folds, depth −1…1, <0 = shadow)
        · slub 0.5 (thread thickness noise) · seed 11"""
import numpy as np
from PIL import Image, ImageFilter


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 11))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    pitch = p.get("pitch", 3.2) * s
    # thread-by-thread thickness noise (slubs): one random value per warp column and weft row, smoothed along the thread
    nwx, nwy = int(W / pitch) + 2, int(H / pitch) + 2
    warp_j = rng.normal(0, 1, nwx).astype(np.float32)
    weft_j = rng.normal(0, 1, nwy).astype(np.float32)
    ci, ri = (x / pitch).astype(int), (y / pitch).astype(int)
    fx, fy = (x / pitch) % 1, (y / pitch) % 1
    over = ((ci + ri) % 2 == 0)                       # plain weave: warp over weft on the checker
    warp = np.sin(np.pi * fx) ** 0.8                   # thread profile across its width
    weft = np.sin(np.pi * fy) ** 0.8
    sl = p.get("slub", 0.5)
    warp = warp * (1 + 0.18 * sl * warp_j[np.clip(ci, 0, nwx - 1)])
    weft = weft * (1 + 0.18 * sl * weft_j[np.clip(ri, 0, nwy - 1)])
    cloth = np.where(over, 0.6 * warp + 0.4 * weft * 0.7, 0.6 * weft + 0.4 * warp * 0.7)
    tone = 128 + (cloth - 0.5) * 34
    # long slubs: low-frequency streaks along the weft
    streak = Image.fromarray((rng.random((H // 8, W // 64)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    tone += (np.asarray(streak, np.float32) / 255 - 0.5) * 10
    # drape folds: vertical soft ridges
    for fx_, fw, fd in p.get("folds", []):
        g = np.exp(-((x / s - fx_) / fw) ** 2)
        tone += g * fd * 40
    # fine fibre noise
    tone += rng.normal(0, 4, (H, W)).astype(np.float32)
    img = Image.fromarray(np.clip(tone, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.35 * s))
    img.convert("RGB").save(ctx.out(p["out"]))
