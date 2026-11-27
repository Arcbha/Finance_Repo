"""gilded-idol — dresses the code-drawn marble idol (marble-idol's statue.png + geo.npz) in heavy gold, on a black ground:
  · stone treatment: posterised light steps, grit specks, hairline cracks, dust breaking off the lit edge
  · chains drawn link by link: curb (Cuban) links = oval tori twisted along the chain, z-buffered so each link rides on the
    next; rope = short links laid at 45°; every link shaded as polished gold off an environment (a warm softbox upper-left,
    a cool kick from the right), with a contact shadow on the stone
  · a sun medallion (embossed relief), an armlet that takes the arm's own normals
  · floating dust motes, a low scrim so the claim sits on near-black
params: out, statue, geo, ground, glow, gold [5 hex dark→light], warm, cool, stone_dark, chains [{kind, pts [[x,y]…], L, W, z}],
        medallion {c, r, chain}, armlet {a, b, w}, scrim {y0, y1}, seed
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb, smooth, fbm


def spline(pts, n=2000):
    P = np.asarray(pts, np.float32)
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t = np.linspace(0, 1, n // (len(P) - 3), endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2][None])
    C = np.vstack(out)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    return C, s


def gold_shade(nx, ny, nz, ramp, cool, kd=1.0):
    """polished gold: reflect the view (0,0,1) and read an environment — softbox upper-left, black floor, a cool kick right"""
    n = np.stack([nx, ny, nz], -1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    R = 2 * n[..., 2:3] * n - np.asarray([0, 0, 1], np.float32)
    key = np.asarray([-0.62, -0.62, 0.48], np.float32); key /= np.linalg.norm(key)
    box = np.exp(-np.sum((R - key) ** 2, -1) / 0.16)
    hot = np.exp(-np.sum((R - key) ** 2, -1) / 0.025)
    sky = smooth((-R[..., 1] + 0.05) / 0.7) * 0.42          # upper half brighter
    floor = smooth((R[..., 1] + 0.05) / 0.35)               # lower half reflects the black room
    band = np.exp(-((R[..., 1] - 0.02) / 0.07) ** 2) * 0.25  # dark horizon line, the metal's crisp edge
    v = np.clip(0.16 + sky + box * 0.75 + hot * 0.6 - floor * 0.3 - band, 0, 1.3) * kd
    stops = np.asarray([0.0, 0.22, 0.48, 0.74, 1.0])
    col = np.zeros(v.shape + (3,), np.float32)
    for i in range(4):
        a = np.clip((v - stops[i]) / (stops[i + 1] - stops[i]), 0, 1)[..., None]
        m = ((v >= stops[i]) & ((v < stops[i + 1]) | (i == 3)))[..., None]
        col = np.where(m, ramp[i] * (1 - a) + ramp[i + 1] * a, col)
    ck = (np.exp(-np.sum((R - np.asarray([0.86, -0.15, 0.48], np.float32)) ** 2, -1) / 0.08) * 0.55)[..., None]
    col = col * (1 - ck) + cool * ck
    dark = (smooth((0.18 - v) / 0.18) * 0.7)[..., None]     # deepest folds go toward black
    return col * (1 - dark) + np.asarray([10, 8, 7], np.float32) * dark


class Layer:
    def __init__(self, W, H):
        self.z = np.full((H, W), -1e9, np.float32)
        self.n = np.zeros((H, W, 3), np.float32)
        self.a = np.zeros((H, W), np.float32)
        self.kd = np.ones((H, W), np.float32)
        self.W, self.H = W, H

    def link(self, cx, cy, ang, a, b, w, z0, tilt, kd=1.0, ss=1):
        """an oval torus link: centre (device px), angle, semi axes a, b (outer), tube half-width w, tilt along its length"""
        r = int(max(a, b) + 3)
        x0, x1, y0, y1 = int(cx - r), int(cx + r + 1), int(cy - r), int(cy + r + 1)
        if x1 < 0 or y1 < 0 or x0 >= self.W or y0 >= self.H:
            return
        x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(self.W, x1), min(self.H, y1)
        Y, X = np.mgrid[y0c:y1c, x0c:x1c].astype(np.float32)
        dx, dy = X + 0.5 - cx, Y + 0.5 - cy
        c, s = np.cos(ang), np.sin(ang)
        u, v = dx * c + dy * s, -dx * s + dy * c
        A, B = a - w, b - w
        rr = np.sqrt((u / A) ** 2 + (v / B) ** 2) + 1e-6
        gx, gy = u / (A * A * rr), v / (B * B * rr)
        gl = np.sqrt(gx * gx + gy * gy) + 1e-6
        d = (rr - 1) / gl
        t = d / w
        inside = np.abs(t) < 1
        if not inside.any():
            return
        nz = np.sqrt(np.clip(1 - t * t, 0, 1))
        # facet the crown a little (diamond-cut curb): flatten the top third
        nz = np.where(nz > 0.93, 0.93 + (nz - 0.93) * 0.3, nz)
        lx, ly = gx / gl * t, gy / gl * t
        # tilt about the across axis
        ct, st = np.cos(tilt), np.sin(tilt)
        lx, nz2 = lx * ct + nz * st, -lx * st + nz * ct
        wx, wy = lx * c - ly * s, lx * s + ly * c
        z = z0 + w * np.sqrt(np.clip(1 - t * t, 0, 1)) + np.tan(tilt) * u * -1
        sl = (slice(y0c, y1c), slice(x0c, x1c))
        win = inside & (z > self.z[sl])
        self.z[sl] = np.where(win, z, self.z[sl])
        for k, val in enumerate((wx, wy, nz2)):
            self.n[sl][..., k] = np.where(win, val, self.n[sl][..., k])
        edge = smooth((1 - np.abs(t)) / 0.12)
        self.a[sl] = np.where(win, np.maximum(self.a[sl], edge), self.a[sl])
        self.kd[sl] = np.where(win, kd, self.kd[sl])

    def disc(self, cx, cy, R, z0, relief):
        """medallion: height field relief(rho, theta) → normals"""
        r = int(R + 3)
        sl = (slice(int(cy - r), int(cy + r)), slice(int(cx - r), int(cx + r)))
        Y, X = np.mgrid[sl[0], sl[1]].astype(np.float32)
        dx, dy = X + 0.5 - cx, Y + 0.5 - cy
        rho, th = np.sqrt(dx * dx + dy * dy) / R, np.arctan2(dy, dx)
        h = relief(rho, th) * R
        gy, gx = np.gradient(h)
        n = np.stack([-gx, -gy, np.ones_like(h)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        inside = rho < 1
        z = z0 + h
        win = inside & (z > self.z[sl])
        self.z[sl] = np.where(win, z, self.z[sl])
        for k in range(3):
            self.n[sl][..., k] = np.where(win, n[..., k], self.n[sl][..., k])
        self.a[sl] = np.where(win, np.maximum(self.a[sl], smooth((1 - rho) * R / 1.5)), self.a[sl])


def build(p, ctx):
    S = ctx.scale; W, H = ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 11))
    ground, glow = hex_rgb(p["ground"]), hex_rgb(p["glow"])
    ramp = [hex_rgb(h) for h in p["gold"]]
    warm, cool, sdark = hex_rgb(p["warm"]), hex_rgb(p["cool"]), hex_rgb(p["stone_dark"])
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / S

    # ---- ground: black with a low warm glow behind the chest, darker at the foot
    g = p.get("glow_at", [560, 640, 520])
    gk = np.exp(-((X - g[0]) ** 2 + (Y - g[1]) ** 2) / (2 * g[2] ** 2)) * 0.9
    img = ground * (1 - gk[..., None]) + glow * gk[..., None]

    # ---- the statue + stone treatment
    st = np.asarray(Image.open(ctx.layer(p["statue"])).convert("RGBA")).astype(np.float32)
    sa = st[..., 3:] / 255; sc = st[..., :3]
    geo = np.load(ctx.layer(p["geo"]))
    def up(a):
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BILINEAR))
    light = up(geo["light"]); shadow = up(geo["shadow"])
    nrm = np.stack([up(geo["n"][..., k]) for k in range(3)], -1)
    # posterise the light a touch (illustrated, not photographic): pull every tone toward 7 steps
    lum = sc.mean(-1, keepdims=True) + 1e-3
    q = np.round(lum / 255 * 7) / 7 * 255
    sc = sc * (0.9 + 0.1 * (q / lum))
    # grit: specks + pits + mottled dirt in the hollows
    hf = fbm(rng, W, H, 2.2 * S, 2)
    specks = smooth((hf - 0.74) / 0.05) * smooth((fbm(rng, W, H, 60 * S, 3) - 0.45) / 0.2)
    dirt = fbm(rng, W, H, 120 * S, 4)
    ao = up(geo["ao"])
    grime = np.clip((1 - ao) * 1.4 + (dirt - 0.5) * 0.5, 0, 1)
    sc = sc * (1 - 0.3 * specks[..., None]) * (1 - 0.28 * grime[..., None])
    sc = sc * (1 - 0.12 * grime[..., None]) + sdark * 0.12 * grime[..., None]
    # cracks: random walks, dark line + lit lip
    cr = Image.new("L", (W, H), 0); lip = Image.new("L", (W, H), 0)
    dc, dl = ImageDraw.Draw(cr), ImageDraw.Draw(lip)
    for start, steps in p.get("cracks", []):
        x, y = start[0] * S, start[1] * S; ang = rng.uniform(0, 2 * np.pi)
        for _ in range(steps):
            ang += rng.normal(0, 0.45)
            nx_, ny_ = x + np.cos(ang) * 9 * S, y + np.sin(ang) * 9 * S
            wdt = max(1, int(S * rng.uniform(0.8, 1.8)))
            dc.line([(x, y), (nx_, ny_)], fill=255, width=wdt)
            dl.line([(x + S, y + S), (nx_ + S, ny_ + S)], fill=150, width=1)
            if rng.random() < 0.08:
                b = ang + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2); bx, by = nx_, ny_
                for _ in range(int(rng.integers(3, 9))):
                    b += rng.normal(0, 0.5); ex, ey = bx + np.cos(b) * 7 * S, by + np.sin(b) * 7 * S
                    dc.line([(bx, by), (ex, ey)], fill=200, width=1); bx, by = ex, ey
            x, y = nx_, ny_
    crk = np.asarray(cr.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    lp = np.asarray(lip).astype(np.float32) / 255
    sc = sc * (1 - 0.75 * crk[..., None]) + warm * (0.10 * lp * smooth(light / 0.5))[..., None]
    # engraved hatching in the stone's shadows: the bust reads as a print, never a photograph
    hp = p.get("hatch", {"pitch": 4.2, "angle": 34, "amount": 0.42})
    th = np.radians(hp["angle"])
    wob = (fbm(rng, W, H, 40 * S, 2) - 0.5) * 2.2
    ph = ((X * np.cos(th) + Y * np.sin(th)) / hp["pitch"] + wob) % 1.0
    line = smooth((np.abs(ph - 0.5) - 0.18) / 0.12)            # 1 on the line core
    tone = sc.mean(-1) / 255
    shade = smooth((0.52 - tone) / 0.3) * (1 - smooth((0.08 - tone) / 0.06))
    th2 = np.radians(hp["angle"] - 70)
    ph2 = ((X * np.cos(th2) + Y * np.sin(th2)) / (hp["pitch"] * 1.15) + wob * 0.7) % 1.0
    line2 = smooth((np.abs(ph2 - 0.5) - 0.2) / 0.12) * smooth((0.3 - tone) / 0.15)
    sc = sc * (1 - hp["amount"] * np.maximum(line * shade, line2 * shade)[..., None])
    # dust breaking off the lit edge: erode the alpha with noise where the key grazes
    edgeN = fbm(rng, W, H, 14 * S, 3)
    m = sa[..., 0]
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 * S))).astype(np.float32) / 255
    rim_zone = smooth((0.62 - soft) / 0.25) * smooth((620 - X) / 200 + (700 - Y) / 600)
    m2 = m * (1 - smooth((rim_zone * 0.85 - edgeN) / 0.06) * (Y > 560))
    sa = m2[..., None]
    img = img * (1 - sa) + sc * sa

    # ---- scrim: the lower body sinks into the ground so the claim sits on near-black
    y0, y1 = p["scrim"]["y0"], p["scrim"]["y1"]
    k = smooth((Y - y0) / (y1 - y0))[..., None] * p["scrim"].get("amount", 0.9)
    img = img * (1 - k) + ground * k

    # ---- haze: a warm light volume behind the bust, smoke in the lower half and upper right (depth, not a flat vault);
    #      the claim's ground is kept near-black (keep-out boxes, feathered) so the type holds ≥ 7:1
    hz_p = p.get("haze")
    if hz_p:
        smoke = fbm(rng, W, H, hz_p.get("scale", 280) * S, 5)
        smoke = smooth((smoke - 0.32) / 0.5)
        wisp = smooth((fbm(rng, W, H, 120 * S, 4) - 0.5) / 0.25)
        gx_, gy_, gr_ = hz_p["glow"]
        vol = 0.75 * np.exp(-((X - gx_) ** 2 + (Y - gy_) ** 2) / (2 * gr_ ** 2))
        vol += 0.8 * smooth((Y - hz_p["low_y"]) / 380)
        ux0, uy1 = hz_p["upright"]
        vol += 0.7 * smooth((X - ux0) / 260) * smooth((uy1 - Y) / 320)
        vol = np.clip(vol, 0, 1) * (0.35 + 0.65 * smoke)
        keep = np.zeros((H, W), np.float32)
        for (x0, y0, x1, y1) in hz_p["keep"]:
            fe = hz_p.get("feather", 40)
            keep = np.maximum(keep, smooth((X - x0 + fe) / fe) * smooth((x1 + fe - X) / fe) * smooth((Y - y0 + fe) / fe) * smooth((y1 + fe - Y) / fe))
        vol *= 1 - 0.88 * keep
        bodyw = 1 - sa[..., 0] * (1 - smooth((Y - y0) / (y1 - y0)) * 0.9)     # stone keeps its light; the sunk lower body takes haze
        hcol = hex_rgb(hz_p["color"]); wcol = hex_rgb(hz_p["wisp_color"])
        k1 = (vol * bodyw * hz_p.get("amount", 1.0))[..., None]
        img = img * (1 - k1) + hcol * k1
        k2 = (vol * wisp * bodyw * hz_p.get("wisp", 0.1))[..., None]
        img = img + (wcol - img) * k2

    # ---- gold: chains, medallion, armlet → one z-buffered layer
    Lg = Layer(W, H)
    for ch in p["chains"]:
        C, s = spline(np.asarray(ch["pts"], np.float32) * S)
        Lk, Wd = ch["L"] * S, ch["W"] * S
        pitch = ch.get("pitch", 0.62) * Lk
        k = 0
        for at in np.arange(pitch / 2, s[-1] - pitch / 2, pitch):
            i = np.searchsorted(s, at)
            i = min(max(i, 1), len(C) - 1)
            tx, ty = C[i] - C[i - 1]
            ang = np.arctan2(ty, tx)
            cx, cy = C[i]
            j = (int(cy / S), int(cx / S))
            kd = 0.55 + 0.45 * float(geo["shadow"][min(j[0], geo["shadow"].shape[0] - 1), min(j[1], geo["shadow"].shape[1] - 1)]) ** 0.5
            if ch["kind"] == "curb":
                Lg.link(cx, cy, ang + (0.32 if k % 2 else -0.32), Lk / 2, Wd / 2, Wd * 0.2, ch["z"] + (1.5 if k % 2 else 0), 0.42, kd)
            else:  # rope: short links at 45°
                Lg.link(cx, cy, ang + 0.8, Lk / 2, Wd / 2, Wd * 0.17, ch["z"], 0.3, kd)
            k += 1
    md = p.get("medallion")
    if md:
        cx, cy, R = md["c"][0] * S, md["c"][1] * S, md["r"] * S
        Lg.link(cx, cy - R - 10 * S, np.pi / 2, 16 * S, 11 * S, 3.6 * S, md["z"] + 4, 0.0)          # bail
        def relief(rho, th):
            rim = smooth((rho - 0.80) / 0.04) * (1 - smooth((rho - 0.96) / 0.04)) * 0.10
            bead = 0.035 * (np.cos(th * 36) > 0.3) * (rho > 0.70) * (rho < 0.78)
            rays = 0.045 * smooth((np.cos(th * 14) - 0.35) / 0.4) * smooth((rho - 0.30) / 0.05) * (1 - smooth((rho - 0.66) / 0.05))
            sun = 0.11 * np.sqrt(np.clip(1 - (rho / 0.27) ** 2, 0, 1))
            dome = 0.05 * (1 - rho ** 2)
            return rim + bead + rays + sun + dome
        Lg.disc(cx, cy, R, md["z"], relief)
    arm = p.get("armlet")
    if arm:
        # a band across the arm: between two lines (CSS px) on the statue mask; takes the arm's normals + two raised ridges
        (ax, ay), (bx, by) = arm["a"], arm["b"]
        dx, dy = bx - ax, by - ay; ln = np.hypot(dx, dy); ux, uy = dx / ln, dy / ln
        along = (X - ax) * ux + (Y - ay) * uy
        across = -(X - ax) * uy + (Y - ay) * ux
        band = (np.abs(across) < arm["w"] / 2) & (along > 0) & (along < ln) & (m > 0.5)
        tb = across / (arm["w"] / 2)
        ridge = np.exp(-((np.abs(tb) - 0.78) / 0.09) ** 2) - 0.6 * np.exp(-((tb) / 0.25) ** 2) * 0.3
        bn = nrm.copy()
        bn[..., 0] += ridge * np.sign(tb) * 0.0 + np.gradient(ridge, axis=1) * 6
        bn[..., 1] += np.gradient(ridge, axis=0) * 6
        z = 1e6
        Lg.z = np.where(band, z, Lg.z)
        for k in range(3):
            Lg.n[..., k] = np.where(band, bn[..., k], Lg.n[..., k])
        bedge = smooth((1 - np.abs(tb)) / 0.06)
        Lg.a = np.where(band, np.maximum(Lg.a, bedge), Lg.a)
        Lg.kd = np.where(band, 0.35 + 0.65 * np.clip(light * 1.6, 0, 1), Lg.kd)

    a = Lg.a
    # contact shadow: the gold's alpha, blurred and pushed away from the key (down-right)
    sh = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * S))
    sh = np.roll(np.roll(np.asarray(sh).astype(np.float32) / 255, int(7 * S), 0), int(6 * S), 1)
    img = img * (1 - 0.62 * sh[..., None] * m[..., None])
    gcol = gold_shade(Lg.n[..., 0], Lg.n[..., 1], Lg.n[..., 2] + 1e-3, ramp, cool, 1.0)
    gcol = gcol * (0.45 + 0.55 * Lg.kd[..., None])
    # glints: the brightest crowns bloom slightly
    bright = smooth((gcol.mean(-1) - 205) / 40) * a
    img = img * (1 - a[..., None]) + gcol * a[..., None]
    bl = np.asarray(Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * S))).astype(np.float32) / 255
    img = img + ramp[4] * (0.35 * bl)[..., None]

    # ---- dust motes in the key light + fine film grain
    mo = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(mo)
    for _ in range(p.get("motes", 260)):
        x, y = rng.uniform(0, 1080), rng.uniform(110, 1150)
        lit = np.exp(-((x - 250) ** 2 + (y - 700) ** 2) / (2 * 170 ** 2)) + 0.15
        if rng.random() > lit * 1.1:
            continue
        r = rng.uniform(0.6, 2.4) * S
        dm.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=int(rng.uniform(90, 230)))
    mot = np.asarray(mo.filter(ImageFilter.GaussianBlur(0.8 * S))).astype(np.float32) / 255
    img = img * (1 - mot[..., None] * 0.8) + hex_rgb(p["mote"]) * (mot[..., None] * 0.8)

    # vignette + grain
    vg = np.clip(1 - 0.35 * (((X - 540) / 760) ** 2 + ((Y - 600) / 900) ** 2), 0.5, 1)[..., None]
    img = ground + (img - ground) * vg
    img += (rng.normal(0, 4.0, (H, W)).astype(np.float32))[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
