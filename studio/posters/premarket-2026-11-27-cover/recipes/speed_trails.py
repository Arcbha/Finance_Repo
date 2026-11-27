"""speed-trails: long-exposure speed streaks over a cold pre-open sky; a run of rising candles with one-sided motion trails
(the month's rally) and one thin glowing pressure sliver ahead (oil / rates). Deterministic, numpy + PIL, no colours of its own.
params: out, seed, pal{name:hex}, sky[[y,pal]], angle, streak_band, streak_cols, candles[[cx,top,bot,wick_top,wick_bot,w,alpha,trail]],
        sliver{x,y0,y1,w}, glow[x,y], grain"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb


def _blur(a, r):
    return np.asarray(Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H   # already device px
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: np.array(hex_rgb(h), float) for k, h in p["pal"].items()}
    ys = np.arange(H) / S
    stops = p["sky"]
    img = np.zeros((H, W, 3), float)
    for c in range(3):
        col = np.interp(ys, [s[0] for s in stops], [pal[s[1]][c] for s in stops])
        img[:, :, c] = col[:, None]
    gx0, gy0 = p.get("glow", [760, 1180])
    gx = np.arange(W)[None, :] / S
    g = np.exp(-(((gx - gx0) / 520) ** 2 + ((ys[:, None] - gy0) / 230) ** 2))
    img += g[:, :, None] * (pal["fog"] - img) * 0.55

    def add(colour, a):
        nonlocal img
        img = img * (1 - a[:, :, None]) + np.asarray(colour, float) * a[:, :, None]

    ang = float(p.get("angle", -8))
    BW, BH = int(W * 1.6), int(H * 1.6)
    cols = [pal[k] for k in p["streak_cols"]]
    cy0, cy1 = p["streak_band"]
    off_y = (BH - H) / 2 / S
    A = np.zeros((BH, BW), np.float32)
    C = np.zeros((BH, BW, 3), np.float32)
    for _ in range(int(p.get("n_streaks", 150))):
        y = rng.uniform(cy0, cy1) + off_y
        th = float(rng.choice([1, 1.5, 2, 3, 5, 9, 16], p=[.2, .2, .2, .17, .12, .08, .03])) * S
        L = int(rng.uniform(.25, 1.0) * BW * 0.9)
        x1 = int(rng.uniform(.35, 1.0) * BW)
        x0 = max(0, x1 - L)
        a = rng.uniform(.25, .9) * (1 if th < 6 * S else .5)
        c = cols[int(rng.integers(len(cols)))]
        yy = int(y * S)
        ramp = np.linspace(0, 1, x1 - x0) ** 1.6
        h = max(1, int(th))
        for r in range(h):
            f = 1 - abs((r + .5) / h * 2 - 1) ** 2
            row = ramp * a * f
            A[yy + r, x0:x1] = np.maximum(A[yy + r, x0:x1], row)
            C[yy + r, x0:x1] = c
    Bd = np.zeros((BH, BW), np.float32)
    Cb = np.zeros((BH, BW, 3), np.float32)
    for _ in range(int(p.get("n_bands", 9))):
        y = int((rng.uniform(cy0, cy1) + off_y) * S)
        th = int(rng.uniform(30, 110) * S)
        x0 = int(rng.uniform(.1, .5) * BW)
        ramp = np.linspace(0, 1, BW - x0) ** 2.0 * rng.uniform(.12, .32)
        Bd[y:y + th, x0:] = np.maximum(Bd[y:y + th, x0:], ramp[None, :])
        Cb[y:y + th, x0:] = cols[int(rng.integers(len(cols)))]

    def layer(alpha, colour, blur, gain):
        im = Image.fromarray(np.dstack([colour, alpha[:, :, None] * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        im = im.rotate(-ang, resample=Image.BICUBIC, center=(BW / 2, BH / 2))
        x0, y0 = (BW - W) // 2, (BH - H) // 2
        arr = np.asarray(im.crop((x0, y0, x0 + W, y0 + H)), float)
        a = arr[:, :, 3] / 255 * gain
        img_ = img * (1 - a[:, :, None]) + arr[:, :, :3] * a[:, :, None]
        return img_

    img = layer(Bd, Cb, S * 16, 1.0)
    img = layer(A, C, S * 9, .55)
    img = layer(A, C, S * .9, 1.0)

    gain_c, core = pal["gain"], pal["core"]
    lay = np.zeros((H, W), np.float32)
    hero = np.zeros((H, W), np.float32)
    step = 6
    for cx, top_, bot, wt, wb, w, alpha, trail in p["candles"]:
        cl = np.zeros((H, W), np.float32)
        cl[int(top_ * S):int(bot * S), int((cx - w / 2) * S):int((cx + w / 2) * S)] = 1
        ww = max(2, int(3 * S)); wx = int(cx * S)
        cl[int(wt * S):int(wb * S), wx - ww // 2:wx + ww // 2] = 1
        acc = cl.copy()
        n = int(trail * S / step)
        for k in range(1, n):
            sh = np.zeros_like(cl)
            sh[:, :W - k * step] = cl[:, k * step:]
            acc = np.maximum(acc, sh * (1 - k / n) ** 1.8 * .7)
        acc = _blur(acc, S * (1 if trail < 100 else 2))
        lay = np.maximum(lay, acc * alpha)
        if alpha >= 1:
            hero = cl
    hb = _blur(lay, S * 26)
    add(gain_c, hb * .45)
    add(gain_c, lay.astype(float))
    cm = np.zeros((H, W), np.float32)
    _, top_, bot, _, _, w, _, _ = p["candles"][-1]
    cx = p["candles"][-1][0]
    cm[int((top_ + 12) * S):int((bot - 12) * S), int((cx - w / 2 + 12) * S):int((cx + w / 2 - 12) * S)] = 1
    add(core, _blur(cm, S * 12).astype(float) * .85)

    sv = p["sliver"]
    m = np.zeros((H, W), np.float32)
    m[:, int((sv["x"] - sv["w"] / 2) * S):int((sv["x"] + sv["w"] / 2) * S)] = 1
    fade = np.clip(np.minimum((ys - sv["y0"]) / 40, (sv["y1"] - ys) / 40), 0, 1)
    m *= fade[:, None].astype(np.float32)
    add(pal["counter"], _blur(m, S * 22).astype(float) * .6)
    add(pal["counter"], m.astype(float))
    img += rng.normal(0, float(p.get("grain", 3)), (H, W, 1))
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(ctx.build / p["out"])
