"""nightfall-constellation: a grainy storybook nightfall (night ink -> cobalt -> haze -> a thin ember horizon), a speckled
milky-way band, layered illustrated hills with oil pumpjacks on the far ridge and a rupee coin setting behind it; across the
sky the day's index line is a constellation whose last star has broken loose and falls as a cyan shooting star, leaving an
empty dashed ring where it hung. Deterministic (seeded), numpy + PIL, no colours of its own (all from p["pal"]).
params: out, seed, pal{name:hex}, sky[[y,pal]], ember{y0,y1,x,col}, milky{p0,p1,width}, stars_n, constellation[[x,y]],
        slot[x,y], head[x,y], ridges[{pts,col,top}], pumps[[x,y,s]], coin{x,y,r}, grain"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb


def _blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: hex_rgb(h).astype(np.float32) for k, h in p["pal"].items()}
    ys = np.arange(H, dtype=np.float32) / S
    xs = np.arange(W, dtype=np.float32) / S
    X, Y = np.meshgrid(xs, ys)

    # sky
    st = p["sky"]
    img = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        img[:, :, c] = np.interp(ys, [s[0] for s in st], [pal[s[1]][c] for s in st])[:, None]

    def add(col, a):
        nonlocal img
        a = np.clip(a, 0, 1)[:, :, None]
        img = img * (1 - a) + np.asarray(col, np.float32) * a

    # ember glow centred on the horizon, warmest under the falling star
    em = p["ember"]
    g = np.exp(-(((X - em["x"]) / 620) ** 2)) * np.exp(-(((Y - em["y1"]) / (em["y1"] - em["y0"])) ** 2))
    add(pal[em["col"]], g * 0.55)
    add(pal[em.get("hot", em["col"])], np.exp(-(((X - em["x"]) / 300) ** 2 + ((Y - em["y1"]) / 40) ** 2)) * 0.45)

    # milky way: a soft diagonal haze band with dense speckle
    (x0, y0), (x1, y1) = p["milky"]["p0"], p["milky"]["p1"]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    d = np.abs((X - x0) * dy - (Y - y0) * dx) / L
    t = ((X - x0) * dx + (Y - y0) * dy) / (L * L)
    wid = p["milky"]["width"]
    band = np.exp(-(d / wid) ** 2) * np.clip(1 - np.abs(t - 0.5) * 1.6, 0, 1)
    cloud = _blur(rng.random((H // 8, W // 8)).astype(np.float32), 3)
    cloud = np.asarray(Image.fromarray((cloud * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    add(pal["haze"], band * (0.18 + 0.5 * (cloud - 0.35).clip(0, 1)) * 0.6)
    spk = rng.random((H, W)).astype(np.float32)
    add(pal["star"], (spk > 1 - 0.035 * band) * (0.25 + 0.3 * band))

    # field stars (upper sky), speckled 25-55% plus a few sparkles
    sky_lim = p.get("star_floor", 900)
    for _ in range(int(p.get("stars_n", 420))):
        sx, sy = rng.uniform(0, 1080), rng.uniform(0, sky_lim) ** 1.0
        if rng.random() < (sy / sky_lim) ** 2:   # thinner toward the horizon
            continue
        r = rng.choice([0.6, 0.9, 1.2, 1.8], p=[.45, .3, .18, .07]) * S
        a = rng.uniform(.25, .55)
        cx, cy = int(sx * S), int(sy * S)
        rr = int(r) + 2
        yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
        k = np.clip(1 - np.hypot(xx, yy) / (r + 0.5), 0, 1) * a
        ya, yb, xa, xb = max(0, cy - rr), min(H, cy + rr + 1), max(0, cx - rr), min(W, cx + rr + 1)
        kk = k[ya - (cy - rr): yb - (cy - rr), xa - (cx - rr): xb - (cx - rr)]
        img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - kk[:, :, None]) + pal["star"] * kk[:, :, None]

    def sparkle(cx, cy, size, col, a=1.0, glow=0.0, glowcol=None):
        """four-point storybook star"""
        m = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(m)
        s, w = size * S, size * S * 0.18
        X0, Y0 = cx * S, cy * S
        dr.polygon([(X0, Y0 - s), (X0 + w, Y0 - w), (X0 + s, Y0), (X0 + w, Y0 + w), (X0, Y0 + s), (X0 - w, Y0 + w),
                    (X0 - s, Y0), (X0 - w, Y0 - w)], fill=255)
        a_ = np.asarray(m.filter(ImageFilter.GaussianBlur(0.6 * S)), np.float32) / 255
        if glow:
            gg = np.exp(-(((X - cx) ** 2 + (Y - cy) ** 2) / (glow ** 2)))
            add(pal[glowcol or col], gg * 0.55)
        add(pal[col], a_ * a)

    # constellation = the day's line; hairlines then stars
    pts = p["constellation"]
    lm = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(lm)
    dr.line([(x * S, y * S) for x, y in pts], fill=255, width=int(1.6 * S), joint="curve")
    add(pal["star"], np.asarray(lm, np.float32) / 255 * 0.42)
    for i, (x, y) in enumerate(pts):
        sparkle(x, y, 11 + (i % 3) * 3, "star", 0.95, glow=16, glowcol="haze")

    # the empty slot the last star fell from: a dashed ring
    sx, sy = p["slot"]
    rm = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(rm)
    R = 17 * S
    for k in range(12):
        a0 = k * 30
        dr.arc([sx * S - R, sy * S - R, sx * S + R, sy * S + R], a0, a0 + 16, fill=255, width=int(2 * S))
    dr.line([(pts[-1][0] * S, pts[-1][1] * S), (sx * S, sy * S)], fill=110, width=int(1.4 * S))
    add(pal["star"], np.asarray(rm, np.float32) / 255 * 0.6)

    # the falling star: tapered cyan tail from the slot to the head
    hx, hy = p["head"]
    tm = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(tm)
    n = 60
    for k in range(n):
        f = k / (n - 1)
        x = sx + (hx - sx) * f
        y = sy + (hy - sy) * f
        r = (0.6 + 9.5 * f ** 1.8) * S
        dr.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=int(30 + 225 * f ** 1.3))
    tail = np.asarray(tm.filter(ImageFilter.GaussianBlur(2.2 * S)), np.float32) / 255
    add(pal["streak0"], _blur(tail, 14 * S) * 0.9)
    add(pal["streak0"], tail)
    add(pal["streak1"], np.clip(tail - 0.55, 0, 1) * 2.2)
    sparkle(hx, hy, 46, "streak2", 1.0, glow=70, glowcol="streak0")
    sparkle(hx, hy, 20, "streak2", 1.0)

    # setting rupee coin behind the far ridge
    co = p["coin"]
    cm = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(cm)
    cx, cy, cr = co["x"] * S, co["y"] * S, co["r"] * S
    dr.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=255)
    ca = np.asarray(cm.filter(ImageFilter.GaussianBlur(1.0 * S)), np.float32) / 255
    add(pal[co["glow"]], np.exp(-(((X - co["x"]) ** 2 + (Y - co["y"]) ** 2) / ((co["r"] * 1.7) ** 2))) * 0.35)
    shade = np.clip(0.55 + 0.45 * ((Y - (co["y"] - co["r"])) / (2 * co["r"])), 0, 1)
    face = pal[co["col"]][None, None, :] * (1 - shade[:, :, None] * 0.25) + pal[co["rim"]][None, None, :] * shade[:, :, None] * 0.25
    img = img * (1 - ca[:, :, None]) + face * ca[:, :, None]
    rim = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(rim)
    ri = cr * 0.86
    dr.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], outline=255, width=int(3 * S))
    add(pal[co["rim"]], np.asarray(rim.filter(ImageFilter.GaussianBlur(0.8 * S)), np.float32) / 255 * 0.55)

    # ridges back to front, each a grainy top-lit gradient; pumpjacks on the far ridge
    def ridge_poly(pp):
        return [(x * S, y * S) for x, y in pp] + [(W, H), (0, H)]

    for j, rd in enumerate(p["ridges"]):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(ridge_poly(rd["pts"]), fill=255)
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(0.8 * S)), np.float32) / 255
        top = min(y for _, y in rd["pts"])
        lit = np.clip(1 - (Y - top) / 160, 0, 1) ** 2
        base = pal[rd["col"]][None, None, :]
        litc = pal[rd["top"]][None, None, :]
        col = base * (1 - lit[:, :, None] * 0.6) + litc * lit[:, :, None] * 0.6
        nz = (rng.random((H, W)).astype(np.float32) - 0.5) * 14
        col = col + nz[:, :, None]
        img = img * (1 - a[:, :, None]) + col * a[:, :, None]
        if j == 0:
            for (px, py, s) in p["pumps"]:
                pm = Image.new("L", (W, H), 0)
                dd = ImageDraw.Draw(pm)
                k = s * S
                X0, Y0 = px * S, py * S
                # A-frame, walking beam (tilted), horsehead, counterweight, rod
                dd.polygon([(X0 - 14 * k, Y0), (X0 - 2 * k, Y0 - 34 * k), (X0 + 2 * k, Y0 - 34 * k), (X0 + 14 * k, Y0)], fill=255)
                dd.polygon([(X0 - 9 * k, Y0), (X0 - 1.5 * k, Y0 - 26 * k), (X0 + 1.5 * k, Y0 - 26 * k), (X0 + 9 * k, Y0)], fill=0)
                dd.line([(X0 - 30 * k, Y0 - 30 * k), (X0 + 34 * k, Y0 - 40 * k)], fill=255, width=int(4 * k))
                dd.polygon([(X0 + 30 * k, Y0 - 47 * k), (X0 + 42 * k, Y0 - 43 * k), (X0 + 40 * k, Y0 - 30 * k),
                            (X0 + 33 * k, Y0 - 34 * k)], fill=255)
                dd.line([(X0 + 40 * k, Y0 - 34 * k), (X0 + 40 * k, Y0)], fill=255, width=int(1.5 * k))
                dd.ellipse([X0 - 34 * k, Y0 - 22 * k, X0 - 20 * k, Y0 - 8 * k], fill=255)
                dd.line([(X0 - 27 * k, Y0 - 15 * k), (X0 - 27 * k, Y0 - 30 * k)], fill=255, width=int(2.5 * k))
                dd.rectangle([X0 - 36 * k, Y0 - 3 * k, X0 + 46 * k, Y0], fill=255)
                add(pal["pump"], np.asarray(pm.filter(ImageFilter.GaussianBlur(0.5 * S)), np.float32) / 255)

    # riso-like grain over everything + a gentle vignette
    gr = float(p.get("grain", 6))
    img += (rng.standard_normal((H, W)).astype(np.float32) * gr)[:, :, None]
    v = 1 - 0.22 * np.clip(((X - 540) / 760) ** 2 + ((Y - 620) / 900) ** 2, 0, 1)
    img *= v[:, :, None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))
