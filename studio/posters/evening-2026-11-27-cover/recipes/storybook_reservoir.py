"""storybook-reservoir: a drained reservoir at golden dusk, painted in code in a storybook editorial-illustration grammar
(flat-painterly layers, each one a soft gradient fill with a stipple of its shade colour sprayed toward its dark side,
depth by value: far = pale and hazy, near = deep and saturated; a speckled star field with a milky band; one global grain).
Scene, back to front: banded dusk sky + first stars · low banded sun + glow rings · ribbon clouds · far and mid hills ·
the reservoir bowl (bleached rim zone, the September water line as a jade glow, terrace rings of the levels it fell through,
a faint jade 'memory' stipple under the line) · the sun-cracked bed (Voronoi plates in ground perspective) · a last jade
puddle · two tiny figures looking up at the line · the stranded rowing boat with a coral lantern on a pole and its warm
light pool · a flock leaving · the dark near rim with dry reeds.
Colours: none of its own. Every colour is a named token read from the poster's color.json (the colorist's) via p["tok"],
a map  name -> dotted path in color.json  (e.g. "sky0": "cover.ground.0").
Deterministic (seeded). numpy + PIL.
params: out, seed, tok{name: path}"""
import json
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _rgba(s):
    s = s.strip()
    if s.startswith("#"):
        h = s.lstrip("#")
        return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32), 1.0
    v = s[s.index("(") + 1:s.index(")")].split(",")
    return np.array([float(x) for x in v[:3]], np.float32), float(v[3])


def _tokens(ctx, tok):
    cj = json.loads((ctx.dir / "color.json").read_text())
    out = {}
    for k, path in tok.items():
        v = cj
        for part in path.split("."):
            v = v[int(part)] if isinstance(v, list) else v[part]
        out[k] = _rgba(v)
    return out


def _cr(pts, n=600):
    P = np.array(pts, np.float64)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    seg = max(2, n // (len(P) - 3))
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, seg, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)


def _yat(curve, xs):
    o = np.argsort(curve[:, 0])
    return np.interp(xs, curve[o, 0], curve[o, 1])


def build(p, ctx):
    S = ctx.scale
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 1127))
    T = _tokens(ctx, p["tok"])
    C = lambda k: T[k][0]

    ys = (np.arange(H, dtype=np.float32) + 0.5) / S
    xs = (np.arange(W, dtype=np.float32) + 0.5) / S
    X, Y = np.meshgrid(xs, ys)
    img = np.zeros((H, W, 3), np.float32)

    # fine stipple dots (1.5 css px) and a coarser one, reused everywhere
    def dots(cell):
        r = rng.random((H // cell + 1, W // cell + 1)).astype(np.float32)
        return np.repeat(np.repeat(r, cell, 0), cell, 1)[:H, :W]
    D1, D2 = dots(2), dots(4)

    def lowfreq(scale, oct=3):
        out = np.zeros((H, W), np.float32); a = 1.0; tot = 0
        for o in range(oct):
            s = max(2, int(W / (scale * S) * 2 ** o))
            n = rng.random((int(H / W * s) + 2, s + 2)).astype(np.float32)
            n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
            out += n * a; tot += a; a *= 0.5
        return out / tot
    N1 = lowfreq(140)
    N2 = lowfreq(40)

    def poly(pts, blur=0.9):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=255)
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * S / 2))
        return np.asarray(m).astype(np.float32) / 255

    def ellipse(cx, cy, rx, ry, blur=0.9):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=255)
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * S / 2))
        return np.asarray(m).astype(np.float32) / 255

    def lines(polys, width, blur=0.6):
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        for pl in polys:
            d.line([(x * S, y * S) for x, y in pl], fill=255, width=max(1, int(round(width * S))), joint="curve")
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * S / 2))
        return np.asarray(m).astype(np.float32) / 255

    def paint(m, col, a=1.0):
        nonlocal img
        m = (m * a)[..., None]
        img = img * (1 - m) + (col if np.ndim(col) == 3 else np.asarray(col, np.float32)[None, None, :]) * m

    def vgrad(stops):
        """stops: [(y_css, colour)] → an (H, W, 3) field varying with y"""
        yy = np.array([s[0] for s in stops], np.float32)
        out = np.zeros((H, 3), np.float32)
        for c in range(3):
            out[:, c] = np.interp(ys, yy, [s[1][c] for s in stops])
        return np.broadcast_to(out[:, None, :], (H, W, 3)).copy()

    def stipple(m, shade, col, dens=1.0, fine=True, a=0.6):
        D = D1 if fine else D2
        dot = (D < np.clip(shade, 0, 1) * dens).astype(np.uint8) * 255
        dot = np.asarray(Image.fromarray(dot).filter(ImageFilter.GaussianBlur(0.75))).astype(np.float32) / 255
        dot = np.clip(dot * 1.35, 0, 1)
        paint(m * dot, col, a)

    def band(t0, t1, t):
        return np.clip((t - t0) / max(1e-6, t1 - t0), 0, 1)

    # ------------------------------------------------------------------ sky
    sky = vgrad([(0, C("sky0")), (300, C("sky0")), (470, C("sky1")), (590, C("sky2")), (650, C("sky3")), (705, C("sky4"))])
    img[:] = sky
    # painterly mottling: stipple of the next-lighter band into each band edge
    stipple(np.ones((H, W)), band(250, 470, Y) * (1 - band(470, 560, Y)) * 0.5, C("sky1"), 0.9)
    stipple(np.ones((H, W)), band(430, 590, Y) * (1 - band(590, 640, Y)) * 0.55, C("sky2"), 0.9)
    stipple(np.ones((H, W)), band(560, 650, Y) * 0.6, C("sky3"), 0.9)
    stipple(np.ones((H, W)), band(620, 700, Y) * 0.5, C("sky4"), 0.9)

    # milky band: a soft lighter swathe across the top-right corner, packed with speckle
    ax, ay, bx, by = 560.0, -40.0, 1120.0, 470.0
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L, (bx - ax) / L
    dist = (X - ax) * nx + (Y - ay) * ny
    along = ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L / L
    wob = (N2 - 0.5) * 80
    milk = np.exp(-((dist + wob) / 95.0) ** 2) * np.clip(along * 3, 0, 1) * np.clip((1.15 - along) * 3, 0, 1)
    milk *= 1 - band(380, 520, Y)
    paint(milk * 0.45, C("sky1"))
    star_zone = 1 - band(330, 560, Y)
    stipple(np.ones((H, W)), milk * 0.08 + (N1 > 0.55) * 0.0, C("star1"), 1.0, True, 0.9)
    stipple(np.ones((H, W)), np.full((H, W), 0.004) * star_zone, C("star1"), 1.0, False, 0.85)
    stipple(np.ones((H, W)), milk * 0.05 * star_zone, C("star0"), 1.0, False, 0.7)
    # dark lanes inside the band (the reference's dust lanes, as speckle-free gaps)
    lane = np.exp(-((dist + wob * 0.6 - 18) / 16.0) ** 2) * milk
    paint(np.clip(lane * 1.2, 0, 0.7), C("sky0"))
    stipple(np.ones((H, W)), lane * 0.06, C("star1"), 1.0, True, 0.8)

    # sparkle stars: a 4-point cross with a soft glow
    def sparkle(cx, cy, r, glow=True):
        if glow:
            g = np.exp(-(((X - cx) ** 2 + (Y - cy) ** 2) / (r * 0.9) ** 2))
            paint(g * 0.55, C("star0"), 0.35)
        dx, dy = np.abs(X - cx), np.abs(Y - cy)
        arm = np.maximum(np.clip(1 - dx / r, 0, 1) * np.clip(1 - dy / (r * 0.09 + 0.6), 0, 1),
                         np.clip(1 - dy / r, 0, 1) * np.clip(1 - dx / (r * 0.09 + 0.6), 0, 1))
        core = np.clip(1 - np.hypot(dx, dy) / (r * 0.16), 0, 1)
        paint(np.clip(arm ** 1.6 + core, 0, 1), C("star1"))
    for cx, cy, r in p.get("sparkles", []):
        sparkle(cx, cy, r)

    # ------------------------------------------------------------------ sun (low, banded, behind the far hills)
    sx, sy, sr = p.get("sun", [800, 690, 58])
    rr = np.hypot(X - sx, Y - sy)
    for k, (rad, col, a) in enumerate([(sr * 3.4, "sky4", 0.35), (sr * 2.4, "sky4", 0.5), (sr * 1.6, "star0", 0.55)]):
        ring = np.clip((rad - rr) / 3, 0, 1)
        paint(ring, C(col), a)
        stipple(ring * (1 - np.clip((rad - rr) / (rad * 0.35), 0, 1)), np.full((H, W), 0.35), C("sky3"), 1, True, 0.6)
    paint(np.clip((sr - rr) / 1.2, 0, 1), C("sun"))
    stipple(np.clip((sr - rr) / 1.2, 0, 1), np.clip((rr - sr * 0.4) / sr, 0, 1) * 0.45, C("star0"), 1, True, 0.9)

    # ------------------------------------------------------------------ ribbon clouds (storybook: rounded tops, flat base, banded)
    def cloud(x0, x1, base, h, seed_off, light="sky4", body="sky3", under="sky2"):
        r2 = np.random.default_rng(p.get("seed", 1127) + seed_off)
        m = np.zeros((H, W), np.float32)
        x = x0
        while x < x1:
            rad = r2.uniform(0.55, 1.0) * h
            m = np.maximum(m, ellipse(x, base - rad * 0.55, rad * 1.25, rad, 0))
            x += rad * r2.uniform(1.1, 1.6)
        m *= (Y < base).astype(np.float32)
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(S * 0.6))).astype(np.float32) / 255
        t = np.clip((base - Y) / (h * 1.6), 0, 1)
        col = vgrad([(base - h * 1.8, C(light)), (base - h * 0.6, C(body)), (base, C(under))])
        paint(m, col)
        stipple(m, (1 - t) * 0.55, C(under), 1)
        stipple(m, t * 0.35, C(light), 1)
    for c in p.get("clouds", []):
        cloud(*c)

    # ------------------------------------------------------------------ hills
    def hill(pts, top_col, bot_col, y0, y1, st_col, st=0.4, bottom=1350, rim=None):
        cv = _cr(pts, 800)
        ytop = _yat(cv, xs)
        m = ((Y >= ytop[None, :]) & (Y <= bottom)).astype(np.float32)
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(S * 0.5))).astype(np.float32) / 255
        paint(m, vgrad([(y0, C(top_col)), (y1, C(bot_col))]))
        depth = np.clip((Y - ytop[None, :]) / 40.0, 0, 1)
        stipple(m, depth * st * (0.3 + 0.8 * N2) * 0.6, C(st_col), 1)
        if rim:
            edge = m * np.clip(1 - (Y - ytop[None, :]) / 3.0, 0, 1)
            paint(edge, C(rim), 0.7)
        return ytop
    for h in p.get("hills", []):
        hill(**h)

    # ------------------------------------------------------------------ reservoir bowl
    R = _cr(p["rim"], 900); WL = _cr(p["water"], 900); B = _cr(p["bed"], 900)
    yR, yW, yB = _yat(R, xs)[None, :], _yat(WL, xs)[None, :], _yat(B, xs)[None, :]
    yB = yB + (5 * np.sin(xs / 41.0) + 3 * np.sin(xs / 23.0 + 1.0) + 1.5 * np.sin(xs / 13.0 + 2.0))[None, :]
    bowl = np.clip((Y - yR) * S / 1.5, 0, 1)
    # the bleached zone between rim and the old water line: sun-ochre, dry scrub dots
    paint(bowl, vgrad([(700, C("land0")), (900, C("land1")), (1250, C("land2"))]))
    stipple(bowl * (Y < yW), np.clip((Y - yR) / np.maximum(yW - yR, 1), 0, 1) * 0.3 * (0.4 + N2), C("land1"), 1)
    # side walls darker toward the frame edges (they face away from the low sun)
    side = np.clip(np.abs(X - 540) / 540, 0, 1) ** 1.6
    paint(bowl * side * 0.55, C("land2"))
    stipple(bowl, side * 0.25 * (0.4 + N2), C("land3"), 1)
    stipple(bowl, side * 0.15 * (Y > yW), C("land3"), 1, False)
    # terrace rings: the levels the water fell through
    tW = np.clip((Y - yW) / np.maximum(yB - yW, 1), 0, 1)
    under = bowl * (Y >= yW) * (Y <= yB + 2)
    n = p.get("rings", 7)
    ringphase = (tW * n) % 1.0
    ringdark = np.clip((ringphase - 0.72) / 0.28, 0, 1)
    paint(under * ringdark, C("land2"), 0.28)
    stipple(under, ringdark * 0.3, C("land3"), 1)
    ring_lines = [WL * (1 - k / n) + B * (k / n) for k in range(1, n)]
    paint(lines([rl for rl in ring_lines], 1.0, 0.8) * under, C("land3"), 0.35)
    # jade memory: a faint stipple of the old water under the line, fading downward
    mem = under * np.clip(1 - tW * 2.2, 0, 1)
    stipple(mem, mem * 0.32, C("jade_line"), 1, True, T["jadeA"][1] + 0.25)
    # scrub dots above the line (little round bushes, storybook)
    r3 = np.random.default_rng(p.get("seed", 1127) + 7)
    for _ in range(36):
        bx_ = r3.uniform(0, 1080)
        yr, yw = float(_yat(R, [bx_])[0]), float(_yat(WL, [bx_])[0])
        if yw - yr < 10:
            continue
        by_ = r3.uniform(yr + 4, yw - 6)
        rr_ = 1.4 + (by_ - 700) / 70 + r3.uniform(0, 1.2)
        paint(ellipse(bx_, by_, rr_ * 1.4, rr_, 0.5), C("land2"), 0.9)
        paint(ellipse(bx_ + rr_ * 0.4, by_ - rr_ * 0.35, rr_ * 0.6, rr_ * 0.4, 0.4), C("land0"), 0.7)
        paint(ellipse(bx_ - rr_ * 1.2, by_ + rr_ * 0.9, rr_ * 1.8, rr_ * 0.3, 0.6), C("land3"), 0.4)

    # ------------------------------------------------------------------ the bed: sun-cracked plates in perspective
    bedm = np.clip((Y - yB) * S / 1.5, 0, 1)
    vy, F = p.get("vy", 690.0), p.get("f", 900.0)
    y0b = int(max(0, (min(p["bed"], key=lambda q: q[1])[1] - 4) * S))
    sub = (slice(y0b, H), slice(0, W))
    Ys, Xs = Y[sub], X[sub]
    z = F / np.maximum(Ys - vy, 1.0)
    gu, gv = (Xs - 540) * z / F * 10, z * 10
    # jittered-grid Voronoi (F1, F2 over the 3x3 neighbour cells), cell = 1 ground unit
    gu, gv = gu / 1.35, gv / 1.35
    ci, cj = np.floor(gu).astype(np.int64), np.floor(gv).astype(np.int64)
    def hsh(a, b, k):
        h = (a * 374761393 + b * 668265263 + k * 144269) & 0x7fffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff
        return (h & 0xffff).astype(np.float32) / 65535.0
    d1 = np.full(gu.shape, 1e9, np.float32); d2 = d1.copy(); idn = np.zeros(gu.shape, np.float32)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = ci + di, cj + dj
            sx_ = a + hsh(a, b, 1); sy_ = b + hsh(a, b, 2)
            dd_ = np.hypot(gu - sx_, (gv - sy_) * 1.0)
            closer = dd_ < d1
            d2 = np.where(closer, d1, np.minimum(d2, dd_))
            idn = np.where(closer, hsh(a, b, 3), idn)
            d1 = np.where(closer, dd_, d1)
    edge = (d2 - d1) / 2 * 1.35
    cellr = idn
    wgnd = 0.07 + 0.05 * (N2[sub] - 0.5)
    crack = np.clip(1 - edge / wgnd, 0, 1)
    crack = np.clip(crack * 3 - 0.9, 0, 1)
    lip = np.clip(1 - edge / (wgnd * 3.2), 0, 1)
    bed = np.zeros((H, W, 3), np.float32)
    far = np.clip((Ys - float(min(q[1] for q in p["bed"]))) / 320, 0, 1)[..., None]
    base = C("land0")[None, None] * (1 - far) * 0.0 + (C("land0")[None, None] * (1 - far) + C("land1")[None, None] * far)
    base = base * (1 - 0.18 * cellr[..., None]) + C("land1")[None, None] * 0.18 * cellr[..., None]
    base = base * (1 - lip[..., None] * 0.5) + C("land2")[None, None] * lip[..., None] * 0.5
    base = base * (1 - crack[..., None]) + C("land3")[None, None] * crack[..., None]
    deep = np.clip(crack * 1.5 - 0.6, 0, 1) * np.clip((Ys - 950) / 200, 0, 1)
    base = base * (1 - deep[..., None]) + C("land4")[None, None] * deep[..., None]
    full = img.copy(); full[sub] = base
    m3 = bedm[..., None]
    img = img * (1 - m3) + full * m3
    shade_bed = np.zeros((H, W), np.float32)
    shade_bed[sub] = (lip * 0.3 + far[..., 0] * 0.12) * (0.5 + 0.8 * N2[sub])
    stipple(bedm, shade_bed, C("land2"), 1)
    # glow on the far bed from the low sun (lighter speckle toward the far edge)
    glowb = np.zeros((H, W), np.float32)
    glowb[sub] = (1 - far[..., 0]) * np.exp(-((Xs - sx) / 300) ** 2) * 0.55
    stipple(bedm, glowb, C("sky4"), 1)
    # near-bed darkening
    paint(bedm * np.clip((Y - 1120) / 180, 0, 1) * 0.35, C("land3"))
    stipple(bedm, np.clip((Y - 1120) / 160, 0, 1) * 0.25, C("land3"), 1)

    # September's water line: jade glow + a fine bright core
    wl_pts = [tuple(q) for q in WL[::3]]
    paint(lines([wl_pts], 16, 9) * bowl, C("jadeA"), T["jadeA"][1])
    paint(lines([wl_pts], 5, 2.2) * bowl, C("jade_line"), 0.7)
    paint(lines([wl_pts], 2.2, 0.5) * bowl, C("star0"), 0.9)

    # ------------------------------------------------------------------ last puddle
    px, py, prx, pry = p.get("puddle", [890, 1120, 52, 10])
    pm = ellipse(px, py, prx, pry, 0.7)
    paint(pm, vgrad([(py - pry, C("jade_line")), (py + pry, C("jade"))]))
    paint(ellipse(px - 8, py - 2, prx * 0.55, 1.4, 0.4), C("star0"), 0.8)
    paint(ellipse(px, py + pry + 1, prx * 1.05, 2.5, 1.0) * (1 - pm), C("land3"), 0.6)

    # ------------------------------------------------------------------ tiny figures looking up at the line
    def person(fx, fy, h, point=False, child=False, flip=False):
        s = h / 40.0
        sg = -1 if flip else 1
        body = [(fx - 6 * s, fy - 6 * s), (fx - 5 * s, fy - 24 * s), (fx - 2 * s, fy - 28 * s), (fx + 3 * s, fy - 28 * s),
                (fx + 6 * s, fy - 23 * s), (fx + 7 * s, fy - 6 * s)]
        paint(poly(body, 0.5), C("ink"))
        paint(poly([(fx - 4 * s, fy - 7 * s), (fx - 1 * s, fy - 7 * s), (fx - 1.6 * s, fy), (fx - 4.4 * s, fy)], 0.4), C("ink"))
        paint(poly([(fx + 1.5 * s, fy - 7 * s), (fx + 4.5 * s, fy - 7 * s), (fx + 4.8 * s, fy), (fx + 2 * s, fy)], 0.4), C("ink"))
        hx, hy = fx + sg * 1.5 * s, fy - 33 * s
        paint(ellipse(hx, hy, 4.6 * s, 5.0 * s, 0.4), C("ink"))
        # rim light from the low sun on the right side
        paint(poly([(fx + 5 * s, fy - 24 * s), (fx + 6.4 * s, fy - 23 * s), (fx + 7 * s, fy - 7 * s), (fx + 5.6 * s, fy - 7 * s)], 0.4), C("sun"), 0.8)
        paint(ellipse(hx + 3 * s, hy - 1 * s, 1.3 * s, 3.2 * s, 0.3), C("sun"), 0.7)
        if point:
            arm = [(fx - 4 * s, fy - 25 * s), (fx - 15 * s, fy - 44 * s)]
            paint(lines([arm], 2.6 * s, 0.3), C("ink"))
        paint(ellipse(fx + 6 * s, fy + 0.5, 11 * s, 1.6 * s, 1.0), C("land3"), 0.55)
    for f in p.get("people", []):
        person(**f)

    # ------------------------------------------------------------------ the boat
    bt = p["boat"]
    ang = math.radians(bt.get("tilt", -4)); cx0, cy0 = bt["pivot"]

    def rot(pts):
        ca, sa = math.cos(ang), math.sin(ang)
        return [(cx0 + (x - cx0) * ca - (y - cy0) * sa, cy0 + (x - cx0) * sa + (y - cy0) * ca) for x, y in pts]
    # cast shadow on the bed (toward the viewer, away from the low sun)
    paint(ellipse(bt["shadow"][0], bt["shadow"][1], bt["shadow"][2], bt["shadow"][3], 6), C("land4"), 0.5)
    paint(ellipse(bt["shadow"][0] + 20, bt["shadow"][1] - 4, bt["shadow"][2] * 0.8, bt["shadow"][3] * 0.5, 2.5), C("land4"), 0.45)
    gun = _cr(bt["gunwale"], 300); keel = _cr(bt["keel"], 300); inner = _cr(bt["inner"], 300)
    paint(lines([rot(list(map(tuple, keel)))], 10, 5), C("land4"), 0.55)
    hull = rot(list(map(tuple, gun)) + list(map(tuple, keel[::-1])))
    hm = poly(hull, 0.6)
    gy0, gy1 = min(q[1] for q in bt["gunwale"]), max(q[1] for q in bt["keel"])
    paint(hm, vgrad([(gy0, C("hull")), (gy0 + (gy1 - gy0) * 0.45, C("hull")), (gy1, C("hull_shade"))]))
    # plank strakes: fine lines between gunwale and keel, each with a stipple shadow under it
    pl = []
    for k in range(1, 4):
        t = k / 4
        pl.append(rot([tuple(g * (1 - t) + kk * t) for g, kk in zip(gun, keel)]))
    paint(lines(pl, 1.2, 0.5) * hm, C("hull_shade"), 0.9)
    yy_rel = np.clip((Y - gy0) / (gy1 - gy0), 0, 1)
    paint(hm * yy_rel ** 1.5 * 0.35, C("sky2"))
    stipple(hm, yy_rel ** 1.6 * 0.25, C("sky2"), 1, True, 0.35)
    stipple(hm, (1 - yy_rel) * 0.25, C("sky3"), 1, True, 0.5)
    stipple(hm, np.clip((X - bt["gunwale"][-1][0] + 120) / 120, 0, 1) * 0.0 + np.clip((bt["gunwale"][0][0] + 90 - X) / 90, 0, 1) * 0.5, C("sky1"), 1)
    # a band stripe under the gunwale
    stripe = rot([tuple(g + np.array([0, 12])) for g in gun] + [tuple(g + np.array([0, 22])) for g in gun[::-1]])
    paint(poly(stripe, 0.4) * hm, C("coral"), 0.0)
    if bt.get("transom"):
        paint(poly(rot(bt["transom"]), 0.4), C("hull_shade"))
        stipple(poly(rot(bt["transom"]), 0.4), np.full((H, W), 0.45), C("sky2"), 1, True, 0.5)
    # interior (seen from above)
    inn = rot(list(map(tuple, gun)) + list(map(tuple, inner[::-1])))
    im_ = poly(inn, 0.5)
    paint(im_, vgrad([(gy0 - 10, C("land2")), (gy0 + 60, C("boat_in"))]))
    paint(lines([rot([tuple(g * (1 - t) + q * t) for g, q in zip(gun, inner)]) for t in (0.33, 0.66)], 1.2, 0.4) * im_, C("land4"), 0.6)
    stipple(im_, np.full((H, W), 0.25), C("land4"), 1)
    for th in bt.get("thwarts", []):
        paint(poly(rot(th), 0.4), C("land1"))
        paint(lines([rot(th[:2])], 2.0, 0.3), C("land0"), 0.8)
    # rails
    paint(lines([rot(list(map(tuple, gun)))], 4.5, 0.5), C("hull"))
    paint(lines([rot(list(map(tuple, inner)))], 3.5, 0.5), C("land1"))
    paint(lines([rot(list(map(tuple, gun)))], 1.4, 0.3), C("star0"), 0.9)
    # oar lying on the bed
    paint(lines([bt["oar"]], 5, 0.5), C("land3"))
    paint(ellipse(bt["oar"][1][0], bt["oar"][1][1], 16, 6, 0.5), C("land3"))
    paint(lines([bt["oar"]], 1.6, 0.3), C("land0"), 0.7)

    # ------------------------------------------------------------------ lantern on a pole + its warm light
    lx, ly = rot([tuple(bt["lantern"])])[0]
    k = bt.get("lscale", 1.6)
    pole = rot([tuple(q) for q in bt["pole"]])
    g = np.exp(-(((X - lx) ** 2 + (Y - ly) ** 2) / 160.0 ** 2))
    paint(g * T["coralA"][1] * 1.4, C("coral"), 0.55)
    g2 = np.exp(-(((X - lx) ** 2 + (Y - ly) ** 2) / 60.0 ** 2))
    paint(g2, C("sun"), 0.35)
    stipple(np.ones((H, W)), np.exp(-(((X - lx) ** 2 + ((Y - ly) * 0.8) ** 2) / 150.0 ** 2)) * 0.35, C("sun"), 1, True, 0.7)
    # light pool on the hull and bed under it
    pool = np.exp(-(((X - lx) / 170.0) ** 2 + ((Y - (ly + 120)) / 42.0) ** 2))
    paint(pool * 0.32, C("sun"))
    paint(lines([pole], 5, 0.4), C("land4"))
    paint(lines([[pole[1], (pole[1][0] + 22, pole[1][1] + 2)]], 3, 0.3), C("land4"))
    paint(lines([[(lx, pole[1][1] + 2), (lx, ly - 15)]], 1.6, 0.3), C("land4"))
    # lantern body: cap, glass, base
    paint(poly([(lx - 8 * k, ly - 16 * k), (lx + 8 * k, ly - 16 * k), (lx + 4 * k, ly - 21 * k), (lx - 4 * k, ly - 21 * k)], 0.4), C("land4"))
    paint(poly([(lx - 10 * k, ly - 15 * k), (lx + 10 * k, ly - 15 * k), (lx + 12 * k, ly + 9 * k), (lx - 12 * k, ly + 9 * k)], 0.4), C("coral"))
    paint(ellipse(lx, ly - 2 * k, 6 * k, 8.5 * k, 0.6), C("sun"))
    paint(ellipse(lx, ly - 1 * k, 2.6 * k, 4.2 * k, 0.4), C("star0"))
    paint(poly([(lx - 13 * k, ly + 9 * k), (lx + 13 * k, ly + 9 * k), (lx + 10 * k, ly + 14 * k), (lx - 10 * k, ly + 14 * k)], 0.4), C("land4"))
    for xx_ in (-9.5, 9.5):
        paint(lines([[(lx + xx_ * 0.95 * k, ly - 14 * k), (lx + xx_ * 1.15 * k, ly + 8 * k)]], 1.4, 0.2), C("land4"))
    # a little coral pennant at the pole top
    tx, ty = pole[1]
    paint(poly([(tx, ty - 3), (tx, ty + 20), (tx - 44, ty + 11)], 0.4), C("coral"))

    # ------------------------------------------------------------------ the flock leaving the dry lake
    for bx_, by_, bs in p.get("birds", []):
        wl_ = [(bx_ - 9 * bs, by_ - 3 * bs), (bx_ - 4 * bs, by_ - 2.5 * bs), (bx_, by_), (bx_ + 4 * bs, by_ - 3.2 * bs), (bx_ + 10 * bs, by_ - 4.5 * bs)]
        paint(lines([wl_], 1.5 * bs, 0.3), C("ink"))
        paint(ellipse(bx_, by_, 1.8 * bs, 1.1 * bs, 0.2), C("ink"))

    # ------------------------------------------------------------------ near rim + dry reeds
    for fg in p.get("fore", []):
        cv = _cr(fg["pts"], 800)
        yt = _yat(cv, xs)[None, :]
        m = np.clip((Y - yt) * S / 1.5, 0, 1)
        paint(m, vgrad([(fg["y0"], C(fg["top"])), (fg["y1"], C(fg["bot"]))]))
        stipple(m, np.clip((Y - yt) / 30, 0, 1) * 0.5 * (0.6 + N2), C(fg["st"]), 1)
        paint(m * np.clip(1 - (Y - yt) / 2.5, 0, 1), C(fg.get("rim", "land1")), 0.6)
    r4 = np.random.default_rng(p.get("seed", 1127) + 11)
    for cl in p.get("reeds", []):
        x0, x1, base_y, hmax, count = cl
        for _ in range(count):
            bx_ = r4.uniform(x0, x1); hh = r4.uniform(0.35, 1.0) * hmax
            lean = r4.uniform(-0.35, 0.35) * hh
            w = r4.uniform(2.2, 4.4)
            by_ = base_y + r4.uniform(-4, 8)
            blade = [(bx_ - w, by_), (bx_ + w, by_), (bx_ + lean + 0.4, by_ - hh)]
            col = "ink" if r4.random() < 0.6 else "land4"
            paint(poly(blade, 0.35), C(col))
            if r4.random() < 0.18:   # a seed head
                paint(ellipse(bx_ + lean * 0.92, by_ - hh * 0.92, 2.2, 7, 0.3), C("land3"))

    # ------------------------------------------------------------------ global grain + soft vignette
    gr = (rng.random((H, W)).astype(np.float32) - 0.5) * p.get("grain", 10)
    img += gr[..., None]
    vig = np.clip(((X - 540) / 760) ** 2 + ((Y - 760) / 980) ** 2, 0, 1)
    img = img * (1 - 0.16 * vig[..., None]) + C("ink")[None, None] * 0.16 * vig[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
