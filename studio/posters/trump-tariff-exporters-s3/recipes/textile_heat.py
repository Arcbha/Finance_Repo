"""textile-heat — a stack of folded towels with a folded shirt on top, drawn in code (no photo), printed with the cover's
two-pass screenprint (ink_screen_figure.screen: mid ink at one angle, deep ink at a second, mis-registered; highlights = paper),
in front of a large heat-haze sun: one-ink disc whose lower half is cut by wavy paper bands and whose dot rows are warped
by a vertical shimmer (the cover's sun seal grown into the heat itself). Output RGBA (transparent = paper).

params (CSS px)
  stack   {cx, bottom, towels: [{w, h, dx, tone}], shirt: {w, top_h, front_h}}
  sun     {cx, cy, r, tone, haze: {start, period, grow, wave}, warp: {amp, period}}
  shadow  {rx, ry, tone}
  mid / deep   as ink_screen_figure (color, angle, pitch, from, to, offset)
  grain 0.04   seed 7   out "art.png"
"""
import importlib.util
from pathlib import Path
import numpy as np
from poster_recipes._common import hex_rgb, smooth, fbm

_f = Path(__file__).with_name("ink_screen_figure.py")
_s = importlib.util.spec_from_file_location("isf_s3", _f); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
screen = _m.screen


def rrect_alpha(X, Y, x0, y0, x1, y1, r, s, wob=None):
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    qx = np.abs(X - cx) - (hx - r); qy = np.abs(Y - cy) - (hy - r)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
    if wob is not None:
        d = d + wob
    return np.clip(0.5 - d * s, 0, 1)


def ell(X, Y, cx, cy, rx, ry):
    return np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 7))
    Yd, Xd = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = Xd / s, Yd / s                                     # CSS coordinates
    tone = np.zeros((H, W), np.float32)
    A = np.zeros((H, W), np.float32)                          # object alpha
    lowfreq = (fbm(rng, W, H, 60) - 0.5)                      # soft fabric wobble for the edges
    terry = (fbm(rng, W, H, 4, octaves=2) - 0.5)              # loop texture
    st = p["stack"]; cx = st["cx"]

    def over(t, a):
        nonlocal tone, A
        tone = t * a + tone * (1 - a); A = a + A * (1 - a)

    # soft cast shadow on the paper under the stack
    sh = p["shadow"]
    e = ell(X, Y, cx + 14, st["bottom"] + 4, sh["rx"], sh["ry"])
    sa = smooth(1 - e) * sh["tone"]
    shadow_t = sa                                              # drawn as tone on paper (alpha = coverage)

    # towels, bottom to top
    y = st["bottom"]; tops = []
    for i, tw in enumerate(st["towels"]):
        h, w = tw["h"], tw["w"]
        x0 = cx + tw["dx"] - w / 2; x1 = x0 + w; y1 = y; y0 = y - h
        a = rrect_alpha(X, Y, x0, y0, x1, y1, h * 0.44, s, wob=lowfreq * 6)
        v = np.clip((Y - y0) / h, 0, 1); u = np.clip((X - x0) / w, 0, 1)
        # rounded fold: light just above the middle, rolling dark into the top and (more) the bottom
        roll = np.where(v > 0.36, np.clip((v - 0.36) / 0.64, 0, 1) ** 1.6 * 0.62, ((0.36 - v) / 0.36) ** 2 * 0.30)
        t = tw["tone"] + roll + (1 - u) * 0.10 + terry * 0.20 + 0.035 * np.sin(2 * np.pi * Y / 3.4)
        for b0, b1 in ((0.09, 0.15), (0.85, 0.91)):           # woven dobby border, two thin rules each
            band = smooth((u - b0) * 400) * smooth((b1 - u) * 400)
            rule = np.exp(-((u - b0) * w / 1.6) ** 2) + np.exp(-((u - b1) * w / 1.6) ** 2)
            t = t + band * 0.16 + rule * 0.22
        if tops:                                                # the towel above casts a band of shadow on this one
            pass
        over(np.clip(t, 0, 1), a)
        tops.append((x0, x1, y0)); y = y0 + h * 0.06
    # contact shadows: just below each towel's top edge the towel above sits on it -> handled by the roll; add crease line
    # shirt on top: front fold + top face in light perspective
    sh_ = st["shirt"]; sw = sh_["w"]
    fy1 = y + 2; fy0 = fy1 - sh_["front_h"]
    a = rrect_alpha(X, Y, cx - sw / 2, fy0, cx + sw / 2, fy1, sh_["front_h"] * 0.45, s, wob=lowfreq * 4)
    v = np.clip((Y - fy0) / sh_["front_h"], 0, 1)
    t = 0.16 + np.where(v > 0.4, np.clip((v - 0.4) / 0.6, 0, 1) ** 1.5 * 0.55, ((0.4 - v) / 0.4) ** 2 * 0.2) + (1 - np.clip((X - cx + sw / 2) / sw, 0, 1)) * 0.08
    over(np.clip(t, 0, 1), a)
    ty1 = fy0 + 6; ty0 = ty1 - sh_["top_h"]
    k = np.clip((Y - ty0) / (ty1 - ty0), 0, 1)                  # 0 at the back edge, 1 at the front
    half = sw / 2 * (0.93 + 0.07 * k) - 6
    top = smooth((half - np.abs(X - cx)) * s * 0.5) * smooth((Y - ty0) * s * 0.5) * smooth((ty1 - Y) * s * 0.5)
    t = 0.08 + (1 - k) * 0.08 + terry * 0.05
    t = t + 0.09 * (np.mod(X - cx, 13) < 2.2)                    # shirting pinstripe
    # soft side folds (the sleeves tucked under), no hard walls
    for side in (-1, 1):
        xc = cx + side * half * 0.84
        t = t + np.exp(-((X - xc) / 3.0) ** 2) * 0.30 + smooth((np.abs(X - cx) - half * 0.84) / 40) * 0.14
    ccx, ccy = cx, ty0 + sh_["top_h"] * 0.30
    # collar: a folded band (ring), the inside of the neck in shade, darker toward the front edge
    eo = ell(X, Y, ccx, ccy, 74, 25); ei = ell(X, Y, ccx, ccy - 4, 52, 12)
    t = np.where(eo < 1, 0.20 + 0.22 * np.clip((Y - ccy + 27) / 54, 0, 1), t)
    t = np.where(ei < 1, 0.34 + 0.30 * np.clip((Y - ccy + 16) / 24, 0, 1), t)
    t = t + np.exp(-((eo - 1) * 16) ** 2) * 0.55 + np.exp(-((ei - 1) * 14) ** 2) * 0.35
    # collar points: two big wings falling forward and out from the front of the collar
    for side in (-1, 1):
        px = side * (X - ccx); py = Y - (ccy + 14)
        # triangle (4,0) (78,10) (14,46)
        def sgn(ax, ay, bx, by):
            return (px - bx) * (ay - by) - (ax - bx) * (py - by)
        d1 = sgn(4, 0, 78, 10); d2 = sgn(78, 10, 14, 46); d3 = sgn(14, 46, 4, 0)
        inside = ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
        t = np.where(inside, 0.16 + 0.10 * np.clip(py / 46, 0, 1), t)
        L = np.sqrt((78 - 14) ** 2 + (10 - 46) ** 2)
        edge = inside & (np.abs(d2) / L < 2.4)
        t = np.where(edge, 0.80, t)
        sh2 = (~inside) & (np.abs(d2) / L < 6) & (px > 10) & (px < 80) & (py > 0) & (py < 52)
        t = np.where(sh2, t + 0.25, t)
    # placket + buttons
    pk = (np.abs(X - ccx) < 10) & (Y > ccy + 30) & (Y < ty1)
    t = np.where(pk, t + 0.06, t)
    t = t + (np.exp(-((X - ccx - 10) / 1.3) ** 2) + np.exp(-((X - ccx + 10) / 1.3) ** 2)) * ((Y > ccy + 30) & (Y < ty1)) * 0.45
    for by in np.linspace(ccy + 50, ty1 - 14, 3):
        t = np.where(ell(X, Y, ccx, by, 4.8, 3.4) < 1, 0.9, t)
    # chest pocket: full outline with a stitched hem
    pq = (X > ccx - 150) & (X < ccx - 88) & (Y > ccy + 40) & (Y < ccy + 80)
    pin = (X > ccx - 147) & (X < ccx - 91) & (Y > ccy + 43) & (Y < ccy + 77)
    t = np.where(pq & ~pin, 0.62, t)
    t = np.where(pin & (Y < ccy + 50), t + 0.14, t)
    over(np.clip(t, 0, 1), top)
    shirt_top = ty0

    # ---- the sun (one ink, behind the objects), heat-haze cuts + warped screen
    sn = p["sun"]
    wp = sn["warp"]
    heat = smooth((Y - (sn["cy"] - sn["r"])) / (2 * sn["r"]))
    Xh = X + wp.get("edge", 0) * heat ** 1.5 * np.sin(2 * np.pi * Y / wp.get("edge_period", 22))   # the silhouette shimmers
    r = ell(Xh, Y, sn["cx"], sn["cy"], sn["r"], sn["r"])
    disc = np.clip((1 - r) * sn["r"] * s * 0.5 + 0.5, 0, 1)
    hz = sn["haze"]
    yy = np.clip((Y - (sn["cy"] + hz["start"] * sn["r"])) / ((1 - hz["start"]) * sn["r"]), 0, 1)
    wav = Y + hz["wave"] * np.sin(2 * np.pi * X / 118 + Y / 37)
    cut = np.mod(wav, hz["period"]) / hz["period"] < (0.10 + hz["grow"] * yy) * (Y > sn["cy"] + hz["start"] * sn["r"])
    halo = smooth((1.28 - r) / 0.28) * (r >= 1) * sn["halo"]
    sun_t = np.maximum(disc * (sn["tone"] - 0.10 * smooth((r - 0.4) / 0.6)) * (~cut), halo)
    sun_t = sun_t * (1 - A)                                      # objects sit in front

    md, dp = p["mid"], p["deep"]
    g = rng.standard_normal((H, W)).astype(np.float32) * p.get("grain", 0.04)
    T = np.clip(tone + g, 0, 1)
    cm = smooth((T - md["from"]) / (md["to"] - md["from"])) * A
    cd = smooth((T - dp["from"]) / (dp["to"] - dp["from"])) * A
    # shadow on paper: deep ink only, sparse
    cd = np.maximum(cd, smooth(np.clip(shadow_t + g * 0.5, 0, 1) / 0.6) * 0.55 * (1 - A))
    ox, oy = dp.get("offset", [0.6, 0.4])
    ink_m = screen(Xd, Yd, md["pitch"] * s, md["angle"], cm)
    ink_d = screen(Xd - ox * s, Yd - oy * s, dp["pitch"] * s, dp["angle"], cd)
    # sun: the mid screen with its rows warped by a vertical shimmer, stronger near the hot stack below
    Xw = Xd + wp["amp"] * s * heat * np.sin(2 * np.pi * Y / wp["period"])
    cs = smooth(np.clip(sun_t + g * 0.6, 0, 1) / max(md["to"], 1e-3))
    ink_s = screen(Xw, Yd, md["pitch"] * s, md["angle"], cs)
    ink_m = np.maximum(ink_m, ink_s)
    mc, dc = hex_rgb(md["color"]), hex_rgb(dp["color"])
    col = mc[None, None] * ink_m[..., None]
    a_ = ink_m
    col = dc[None, None] * ink_d[..., None] + col * (1 - ink_d[..., None])
    a_ = ink_d + a_ * (1 - ink_d)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(col / np.maximum(a_, 1e-6)[..., None], 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(a_ * 255, 0, 255).astype(np.uint8)
    from PIL import Image
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
