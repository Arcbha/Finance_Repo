"""textile-puppet — India's export goods hung like marionettes, drawn in code and printed in the cover's two-pass screen:
a stack of folded towels with a folded shirt on top, a shrimp, a chemical drum (red ink + deep ink), and a small solar panel
(one blue ink). No sun. Strings/knots/map live in the page and the `map-screen` recipe. Output RGBA (transparent = paper);
`panel_out` gets the blue layer separately so the page can stack it.

params (CSS px)
  stack   {cx, bottom, towels: [{w, h, dx, tone}], shirt: {w, top_h, front_h}}
  shrimp  {cx, cy, r, rot}      drum {cx, top, w, h}      panel {cx, cy, w, h, tilt, color, angle}
  mid / deep  as ink_screen_figure     grain 0.04   seed 7   out "art.png"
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
    sh = p.get("shadow") or {"rx": 1, "ry": 1, "tone": 0}
    e = ell(X, Y, cx + 14, st["bottom"] + 4, sh["rx"], sh["ry"])
    shadow_t = smooth(1 - e) * sh["tone"]                                              # drawn as tone on paper (alpha = coverage)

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
    cf = sh_.get("collar", 1.0)
    eo = ell(X, Y, ccx, ccy, 74 * cf, 25 * cf); ei = ell(X, Y, ccx, ccy - 4 * cf, 52 * cf, 12 * cf)
    t = np.where(eo < 1, 0.20 + 0.22 * np.clip((Y - ccy + 27 * cf) / (54 * cf), 0, 1), t)
    t = np.where(ei < 1, 0.34 + 0.30 * np.clip((Y - ccy + 16 * cf) / (24 * cf), 0, 1), t)
    t = t + np.exp(-((eo - 1) * 16) ** 2) * 0.55 + np.exp(-((ei - 1) * 14) ** 2) * 0.35
    # collar points: two big wings falling forward and out from the front of the collar
    for side in (-1, 1):
        px = side * (X - ccx) / cf; py = (Y - (ccy + 14 * cf)) / cf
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
    pk = (np.abs(X - ccx) < 10) & (Y > ccy + 30 * cf) & (Y < ty1)
    t = np.where(pk, t + 0.06, t)
    t = t + (np.exp(-((X - ccx - 10) / 1.3) ** 2) + np.exp(-((X - ccx + 10) / 1.3) ** 2)) * ((Y > ccy + 30 * cf) & (Y < ty1)) * 0.45
    for by in np.linspace(ccy + 50 * cf, ty1 - 14, 3):
        t = np.where(ell(X, Y, ccx, by, 4.8, 3.4) < 1, 0.9, t)
    # chest pocket: full outline with a stitched hem
    pq = (X > ccx - 150 * cf) & (X < ccx - 88 * cf) & (Y > ccy + 40 * cf) & (Y < ccy + 80 * cf)
    pin = (X > ccx - 150 * cf + 3) & (X < ccx - 88 * cf - 3) & (Y > ccy + 40 * cf + 3) & (Y < ccy + 80 * cf - 3)
    t = np.where(pq & ~pin, 0.62, t)
    t = np.where(pin & (Y < ccy + 40 * cf + 10), t + 0.14, t)
    over(np.clip(t, 0, 1), top)

    # ---- shrimp: a curled body of tapering segments, a tail fan, two antennae
    sp = p["shrimp"]; scx, scy, R = sp["cx"], sp["cy"], sp["r"]
    rot = np.deg2rad(sp.get("rot", 0))
    dx_, dy_ = X - scx, Y - scy
    xr = dx_ * np.cos(rot) + dy_ * np.sin(rot); yr = -dx_ * np.sin(rot) + dy_ * np.cos(rot)
    ang = np.arctan2(yr, xr); rad = np.sqrt(xr ** 2 + yr ** 2)
    a0, a1 = np.deg2rad(-200), np.deg2rad(40)                    # head at a0, tail at a1 (clockwise curl)
    f = np.clip((np.mod(ang - a0, 2 * np.pi)) / (a1 - a0 + 2 * np.pi * (a1 < a0)), 0, 1.2)
    on = np.mod(ang - a0, 2 * np.pi) <= (a1 - a0) % (2 * np.pi)
    thick = R * (1.25 - 0.85 * f)
    body = on & (np.abs(rad - R) < thick / 2)
    ab = np.clip(0.5 - (np.abs(rad - R) - thick / 2) * s, 0, 1) * on
    across = np.clip((rad - R) / np.maximum(thick / 2, 1e-3), -1, 1)
    seg = 0.5 + 0.5 * np.cos(f * 2 * np.pi * 6.5)
    t = 0.22 + 0.32 * (across + 1) / 2 + 0.28 * np.exp(-((seg - 1) * 6) ** 2) * (f > 0.2) + terry * 0.10
    over(np.clip(t, 0, 1), ab)
    # tail fan at the tail end
    ta = a1; tx, ty = R * np.cos(ta), R * np.sin(ta)
    fx, fy = xr - tx, yr - ty
    fa = np.arctan2(fy, fx) - (ta + np.pi / 2)
    fa = np.mod(fa + np.pi, 2 * np.pi) - np.pi
    fr = np.sqrt(fx ** 2 + fy ** 2)
    fan = (np.abs(fa) < 0.62) & (fr < R * 0.55)
    over(np.where(fan, 0.30 + 0.35 * (fr / (R * 0.55)) + 0.25 * (np.abs(np.sin(fa * 9)) > 0.85), 0).astype(np.float32), fan.astype(np.float32))
    # swimmerets: short strokes on the inner side of the curl
    for q in np.linspace(0.12, 0.62, 6):
        ang_q = a0 + q * ((a1 - a0) % (2 * np.pi))
        r_in = R - R * (1.25 - 0.85 * q) / 2
        for l_ in np.linspace(0, R * 0.32, 14):
            lx, ly = (r_in - l_) * np.cos(ang_q + l_ / R * 0.5), (r_in - l_) * np.sin(ang_q + l_ / R * 0.5)
            m = ((xr - lx) ** 2 + (yr - ly) ** 2 < 1.3 ** 2)
            tone = np.where(m, 0.8, tone); A = np.where(m, 1.0, A)
    # head: a darker cap + eye; antennae as thin long arcs
    hx, hy = R * np.cos(a0), R * np.sin(a0)
    hd = np.sqrt((xr - hx) ** 2 + (yr - hy) ** 2)
    head_a = np.clip(0.5 - (hd - R * 0.30) * s, 0, 1)
    over(np.clip(0.46 + 0.3 * (hd / (R * 0.3)), 0, 1).astype(np.float32), head_a)
    over(np.float32(0.95) * np.ones_like(X), (np.sqrt((xr - hx * 1.05) ** 2 + (yr - hy * 0.92 + 3) ** 2) < 3.2).astype(np.float32))
    # antennae: two long feelers trailing from the head, sweeping down and out under the curl
    for k_ in (1.0, 0.82):
        th = np.linspace(0, 1, 90)
        ang_t = a0 - th * np.deg2rad(110 * k_)
        rad_t = R * (1.15 + 0.9 * th * k_)
        for x_, y_ in zip(rad_t * np.cos(ang_t), rad_t * np.sin(ang_t)):
            m = ((xr - x_) ** 2 + (yr - y_) ** 2 < 1.3 ** 2)
            tone = np.where(m, 0.85, tone); A = np.where(m, 1.0, A)
    # ---- chemical drum: a cylinder with two rolling hoops, an elliptical lid and a bung
    dm = p["drum"]; dcx, dtop, dw, dh = dm["cx"], dm["top"], dm["w"], dm["h"]
    ery = dw * 0.16
    u = (X - (dcx - dw / 2)) / dw
    side = (np.abs(X - dcx) < dw / 2) & (Y > dtop) & (Y < dtop + dh)
    below = ell(X, Y, dcx, dtop + dh, dw / 2, ery) < 1
    top_e = ell(X, Y, dcx, dtop, dw / 2, ery) < 1
    da = (side | below | top_e).astype(np.float32)
    cyl = 0.20 + 0.75 * np.clip(np.abs(u - 0.36) / 0.64, 0, 1) ** 1.6
    hoops = sum(np.exp(-((Y - (dtop + dh * q) - ery * np.clip(1 - (2 * u - 1) ** 2, 0, 1) ** 0.5) / 2.2) ** 2) for q in (0.33, 0.66))
    t = np.where(top_e, 0.30 + 0.25 * np.clip((Y - dtop + ery) / (2 * ery), 0, 1), cyl + hoops * 0.45 + terry * 0.08)
    t = np.where(top_e & (np.abs(ell(X, Y, dcx, dtop, dw / 2, ery) - 0.92) < 0.06), 0.8, t)
    t = np.where(ell(X, Y, dcx + dw * 0.2, dtop, 5, 2.6) < 1, 0.92, t)
    over(np.clip(t, 0, 1).astype(np.float32), da)

    md, dp = p["mid"], p["deep"]
    g = rng.standard_normal((H, W)).astype(np.float32) * p.get("grain", 0.04)
    T = np.clip(tone + g, 0, 1)
    cm = smooth((T - md["from"]) / (md["to"] - md["from"])) * A
    cd = smooth((T - dp["from"]) / (dp["to"] - dp["from"])) * A
    ox, oy = dp.get("offset", [0.6, 0.4])
    ink_m = screen(Xd, Yd, md["pitch"] * s, md["angle"], cm)
    ink_d = screen(Xd - ox * s, Yd - oy * s, dp["pitch"] * s, dp["angle"], cd)
    mc, dc = hex_rgb(md["color"]), hex_rgb(dp["color"])
    col = mc[None, None] * ink_m[..., None]; a_ = ink_m
    col = dc[None, None] * ink_d[..., None] + col * (1 - ink_d[..., None]); a_ = ink_d + a_ * (1 - ink_d)
    from PIL import Image

    def save(col, a_, name):
        out = np.zeros((H, W, 4), np.uint8)
        out[..., :3] = np.clip(col / np.maximum(a_, 1e-6)[..., None], 0, 255).astype(np.uint8)
        out[..., 3] = np.clip(a_ * 255, 0, 255).astype(np.uint8)
        Image.fromarray(out, "RGBA").save(ctx.out(name))
    save(col, a_, p["out"])
    # ---- solar panel: one blue ink, tilted parallelogram, cells separated by paper lines, solid frame
    pn = p["panel"]; pcx, pcy, pw, ph = pn["cx"], pn["cy"], pn["w"], pn["h"]
    sk = np.tan(np.deg2rad(pn.get("tilt", 18)))
    pu = (X - pcx - (Y - pcy) * sk) / pw + 0.5; pv = (Y - pcy) / ph + 0.5
    inside = (pu > 0) & (pu < 1) & (pv > 0) & (pv < 1)
    frame = inside & ((pu < 0.04) | (pu > 0.96) | (pv < 0.07) | (pv > 0.93))
    gu = np.abs(np.mod(pu * 6, 1) - 0.5) > 0.44; gv = np.abs(np.mod(pv * 3, 1) - 0.5) > 0.42
    cells = inside & ~frame & ~(gu | gv)
    cov = np.where(frame, 1.0, np.where(cells, 0.55 + 0.25 * pv - 0.25 * np.exp(-((pu - pv * 0.6 - 0.15) / 0.08) ** 2), 0.0))
    cov = np.clip(cov + g * 0.5 * cells, 0, 1)
    ink_b = screen(Xd, Yd, md["pitch"] * s, pn.get("angle", 45), cov)
    ink_b = np.where(frame, 1.0, ink_b)
    bc = hex_rgb(pn["color"])
    save(bc[None, None] * ink_b[..., None], ink_b, p["panel_out"])
