"""editor-gold — the editor's own statue image as the cover art (editor 2026-11-27 override), more gold made FROM ITS OWN GOLD.

The photo is never redrawn: it is upscaled once (Lanczos) to the frame width and its near-black textured ground is extended
top/bottom by mirroring its own edge rows into a soft gradient to the colorist's ground. The added gold is the photo's real chain:
the thick strand and the cable strand are unrolled into straight texture strips (sampled across their centrelines), tiled
with cross-fades, and warped onto new drop curves (scaled up for a heavier strand), wrapped into a ring + rosette pendant and an
arm band. Each new piece takes the stone's local light, a soft contact shadow, the photo's grain and softness; the original
chain is laid back on top so the new strands pass under it toward the neck.

params: out, src, oy (CSS px: image top), ground, haze {color, glow [x, y, r], amount, wisp_color, wisp}, vignette,
        strips {name: {pts [[x,y] src px], w (half width, src px), period, from, to}},
        strands [{strip, pts [[x,y] src px], scale, light, pendant {r, at}}], cuffs [...same as strands...], seed
"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, smooth, fbm


def resample(pts, step=1.0):
    P = np.asarray(pts, np.float64)
    # Catmull-Rom through the points, then even arc length
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        t = np.linspace(0, 1, 200, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Q[-2][None])
    C = np.vstack(out)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    u = np.arange(0, s[-1], step)
    x = np.interp(u, s, C[:, 0]); y = np.interp(u, s, C[:, 1])
    C = np.stack([x, y], 1)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    return C, T, N


def bilinear(img, x, y):
    H, W = img.shape[:2]
    x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None] if img.ndim == 3 else x - x0
    fy = (y - y0)[..., None] if img.ndim == 3 else y - y0
    a = img[y0, x0]; b = img[y0, x0 + 1]; c = img[y0 + 1, x0]; d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _box(a, n, axis):
    pad = [(0, 0)] * a.ndim; pad[axis] = (n + 1, n)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
    hi = np.take(c, np.arange(2 * n + 1, c.shape[axis]), axis=axis)
    lo = np.take(c, np.arange(0, c.shape[axis] - 2 * n - 1), axis=axis)
    return ((hi - lo) / (2 * n + 1)).astype(np.float32)


def blur(a, r):
    """gaussian-like (three box passes, sigma ≈ r) on a float array"""
    if r <= 0.3:
        return a.astype(np.float32)
    n = max(1, int(round(np.sqrt(4 * r * r + 1) / 2 - 0.5)))
    a = a.astype(np.float32)
    for _ in range(3):
        a = _box(_box(a, n, 0), n, 1)
    return a


def build(p, ctx):
    S = ctx.scale; W, H = ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 5))
    src = Image.open(ctx.path(p["src"])).convert("RGB")
    k = W / src.width                                        # src px → device px
    A = np.asarray(src.resize((W, round(src.height * k)), Image.LANCZOS)).astype(np.float32)
    ih = A.shape[0]
    # soft gold mask of the photo's own chain (hue + saturation), closed and feathered
    mx, mn = A.max(-1), A.min(-1); sat = (mx - mn) / (mx + 1e-3)
    rg_, gb_ = A[..., 0] / (A[..., 1] + 1), A[..., 1] / (A[..., 2] + 1)
    g = ((sat > 0.42) & (rg_ > 1.08) & (rg_ < 1.75) & (gb_ > 1.45) & (mx > 55)).astype(np.float32)
    gm = Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
    gmask = np.asarray(gm.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    stone_L = blur(A.mean(-1), 18 * k)                       # the stone's local light (for matching each new piece)

    # ---- strips: unroll the photo's strands
    strips = {}
    for name, sp in p["strips"].items():
        C, T, N = resample(np.asarray(sp["pts"]) * k, 1.0)
        w = sp["w"] * k
        # snap the hand-placed centreline onto the gold: shift each sample to the gold-weighted centre across it
        for _ in range(3):
            vv = np.arange(-1.6 * w, 1.6 * w + 1, 1.0)
            Xs = C[None, :, 0] + vv[:, None] * N[None, :, 0]; Ys = C[None, :, 1] + vv[:, None] * N[None, :, 1]
            gw = bilinear(gmask, Xs, Ys) + 1e-4
            off = (gw * vv[:, None]).sum(0) / gw.sum(0)
            off = np.convolve(np.pad(off, 15, mode="edge"), np.ones(31) / 31, mode="valid")
            C = C + off[:, None] * N
            C, T, N = resample(C, 1.0)
        a0, a1 = int(sp.get("from", 0) * k), int(min(len(C), sp.get("to", 1e9) * k))
        C, N = C[a0:a1], N[a0:a1]
        v = np.arange(-w, w + 1, 1.0)
        X = C[None, :, 0] + v[:, None] * N[None, :, 0]
        Y = C[None, :, 1] + v[:, None] * N[None, :, 1]
        rgb = bilinear(A, X, Y); gl = np.clip(bilinear(gmask, X, Y) * 1.2, 0, 1)
        # fill the gaps inside the strand with the neighbouring gold (normalised blur), keep the link edges from the mask
        num = np.stack([blur(rgb[..., c] * gl, 2.5 * k) for c in range(3)], -1); den = blur(gl, 2.5 * k)[..., None] + 1e-4
        fill = num / den
        av = np.abs(v)[:, None]
        core = smooth((p.get("core", 0.55) * w - av) / (0.12 * w))
        rgb = rgb * (1 - p.get("fill", 0.0)) + (rgb * gl[..., None] + fill * (1 - gl[..., None])) * p.get("fill", 0.0)
        al = np.maximum(core * 1.0, gl ** 2.2 * smooth((0.9 * w - av) / (0.15 * w)))
        L = bilinear(stone_L, X, Y).mean()
        strips[name] = (rgb, al, w, float(L))

    def tiled(strip, length):
        rgb, al, w, L = strip
        n = rgb.shape[1]; fade = max(8, n // 8)
        reps = []
        out_rgb = np.zeros((rgb.shape[0], int(length) + 2, 3), np.float32); out_a = np.zeros(out_rgb.shape[:2], np.float32)
        pos, flip = 0, False
        while pos < length + 2:
            r_, a_ = (rgb[:, ::-1], al[:, ::-1]) if flip else (rgb, al)
            seg = min(n, out_rgb.shape[1] - pos)
            ramp = np.ones(seg, np.float32)
            if pos > 0:
                ramp[:fade] = np.linspace(0, 1, fade)[:seg] if seg >= fade else np.linspace(0, 1, seg)
            out_rgb[:, pos:pos + seg] = out_rgb[:, pos:pos + seg] * (1 - ramp[None, :, None]) + r_[:, :seg] * ramp[None, :, None]
            out_a[:, pos:pos + seg] = out_a[:, pos:pos + seg] * (1 - ramp[None]) + a_[:, :seg] * ramp[None]
            pos += n - fade; flip = not flip
        return out_rgb, out_a

    canvas_rgb = A.copy()
    gold_rgb = np.zeros_like(A); gold_a = np.zeros(A.shape[:2], np.float32); shadow = np.zeros(A.shape[:2], np.float32)

    def lay(strip_name, pts, scale, light, closed=False):
        rgb, al, w, Ls = strips[strip_name]
        C, T, N = resample(np.asarray(pts) * k, 1.0)
        length = len(C)
        sr, sa_ = tiled(strips[strip_name], length / scale + 4)
        Wd = w * scale
        x0, x1 = int(C[:, 0].min() - Wd - 4), int(C[:, 0].max() + Wd + 4)
        y0, y1 = int(C[:, 1].min() - Wd - 4), int(C[:, 1].max() + Wd + 4)
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(A.shape[1], x1), min(A.shape[0], y1)
        Yg, Xg = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        best = np.full(Xg.shape, 1e9, np.float32); bu = np.zeros(Xg.shape, np.float32); bv = np.zeros(Xg.shape, np.float32)
        for i in range(0, length, 1):
            dx, dy = Xg - C[i, 0], Yg - C[i, 1]
            d2 = dx * dx + dy * dy
            m = d2 < best
            if m.any():
                best = np.where(m, d2, best); bu = np.where(m, i, bu); bv = np.where(m, dx * N[i, 0] + dy * N[i, 1], bv)
        inside = np.sqrt(best) < Wd + 1
        us = bu / scale; vs = bv / scale + w
        r = bilinear(sr, us, vs); a = bilinear(sa_, us, vs) * inside
        # the stone's light where it lands vs where it came from
        Ld = stone_L[y0:y1, x0:x1]
        gain = np.clip((Ld / max(Ls, 1)) ** 0.35 * light, 0.55, 1.1)
        r = r * gain[..., None]
        # round the strand: a tube cross-section lit from the upper left (the photo's key), darker rims, a darker far side
        bi = bu.astype(int)
        t = np.clip(bv / Wd, -1, 1)
        lx, ly = p.get("key2d", [-0.6, -0.8])
        ndl = (N[bi, 0] * lx + N[bi, 1] * ly) * t
        tube = np.clip(0.86 + 0.32 * ndl - 0.38 * t ** 4, 0.35, 1.15)
        r = r * tube[..., None]
        sl = (slice(y0, y1), slice(x0, x1))
        gold_rgb[sl] = gold_rgb[sl] * (1 - a[..., None]) + r * a[..., None]
        gold_a[sl] = np.maximum(gold_a[sl], a)
        return C

    for st in p["strands"]:
        C = lay(st["strip"], st["pts"], st["scale"], st.get("light", 1.0))
        pd = st.get("pendant")
        if pd:
            cx, cy, R = pd["c"][0], pd["c"][1], pd["r"]
            th = np.linspace(-np.pi / 2, 1.5 * np.pi, 120)
            ring = np.stack([cx + R * np.cos(th), cy + R * np.sin(th)], 1)
            lay(pd["strip"], ring, pd["scale"], pd.get("light", 1.0))
            # rosette: the thick strip folded into a disc (u → angle, v → radius)
            rgb, al, w, Ls = strips[pd["rosette"]]
            sr, sa_ = tiled(strips[pd["rosette"]], 600)
            Rr = (R - pd.get("inset", 4)) * k
            cxk, cyk = cx * k, cy * k
            y0, y1, x0, x1 = int(cyk - Rr - 2), int(cyk + Rr + 3), int(cxk - Rr - 2), int(cxk + Rr + 3)
            Yg, Xg = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dx, dy = Xg - cxk, Yg - cyk; rho = np.sqrt(dx * dx + dy * dy) / Rr; ang = (np.arctan2(dy, dx) + np.pi) / (2 * np.pi)
            reps = pd.get("petals", 3)
            us = (ang * reps % 1) * min(sr.shape[1] - 2, 2 * np.pi * Rr / reps / pd.get("rscale", 1.3)) 
            vs = (1 - np.clip(rho, 0, 1)) * (2 * w)
            r = bilinear(sr, us, vs); a = np.clip(bilinear(sa_, us, vs) * 1.6, 0, 1) * smooth((1 - rho) / 0.06)
            Ld = stone_L[y0:y1, x0:x1]
            r = r * np.clip((Ld / max(Ls, 1)) ** 0.8 * pd.get("light", 1.0), 0.35, 1.15)[..., None]
            sl = (slice(y0, y1), slice(x0, x1))
            gold_rgb[sl] = gold_rgb[sl] * (1 - a[..., None]) + r * a[..., None]
            gold_a[sl] = np.maximum(gold_a[sl], a)
    # clones: the photo's whole chain (both strands, real link pixels) mesh-warped into longer, heavier drops —
    # pinned at the neck (f = 0 at the chain's top), dropped and widened toward the bottom (f → 1), so links thicken as they hang
    # the chain only: the gold mask inside a band round the two strands' centrelines (no stray sepia stone)
    from PIL import ImageDraw
    bandim = Image.new("L", (A.shape[1], A.shape[0]), 0); bd = ImageDraw.Draw(bandim)
    for sp in p["strips"].values():
        C_, _, _ = resample(np.asarray(sp["pts"]) * k, 2.0)
        bd.line([tuple(c) for c in C_], fill=255, width=int(2 * (sp["w"] + 3) * k), joint="curve")
        for c in (C_[0], C_[-1]):
            r_ = (sp["w"] + 3) * k; bd.ellipse([c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_], fill=255)
    band = np.asarray(bandim.filter(ImageFilter.GaussianBlur(2 * k))).astype(np.float32) / 255
    gclose = np.asarray(Image.fromarray((gmask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))).astype(np.float32) / 255
    gsoft = np.clip(np.maximum(gmask, gclose * 0.9) * 1.25, 0, 1) * band
    for cl in p.get("clones", []):
        top_y, bot_y, cx = cl["top"] * k, cl["bottom"] * k, cl["cx"] * k
        drop, widen = cl["drop"] * k, cl["widen"]
        f = lambda y: smooth((y - top_y) / (bot_y - top_y)) ** cl.get("ease", 1.0)
        y0 = int(top_y - 10 * k); y1 = int(bot_y + drop + 20 * k)
        x0, x1 = int(cl["x0"] * k), int(cl["x1"] * k)
        hw = (x1 - x0) / 2 * (1 + widen) + 10 * k
        X0, X1 = max(0, int(cx - hw)), min(A.shape[1], int(cx + hw))
        Yd, Xd = np.mgrid[y0:y1, X0:X1].astype(np.float32)
        ys = Yd.copy()
        for _ in range(25):
            ys = Yd - drop * f(ys)
        xs = cx + (Xd - cx) / (1 + widen * f(ys))
        inb = (xs >= x0) & (xs <= x1) & (ys >= top_y - 10 * k) & (ys <= bot_y + 5 * k)
        r = bilinear(A, xs, ys); a = bilinear(gsoft, xs, ys) * inb
        Ld = stone_L[y0:y1, X0:X1]; Ls = bilinear(stone_L, xs, ys)
        r = r * np.clip((Ld / np.maximum(Ls, 1)) ** cl.get("light_exp", 0.5), 0.5, 1.1)[..., None]
        sl = (slice(y0, y1), slice(X0, X1))
        gold_rgb[sl] = gold_rgb[sl] * (1 - a[..., None]) + r * a[..., None]
        gold_a[sl] = np.maximum(gold_a[sl], a)
    for cf in p.get("cuffs", []):
        lay(cf["strip"], cf["pts"], cf["scale"], cf.get("light", 1.0))

    # contact shadow (down-right, away from the key), then the new gold, then the photo's own chain back on top
    sh = blur(gold_a, 3.5 * k)
    sh = np.roll(np.roll(sh, int(3 * k), 0), int(2.5 * k), 1)
    canvas_rgb = canvas_rgb * (1 - 0.6 * sh[..., None])
    # match the photo: soften a touch and lay the same grain over the new gold

    grain = rng.normal(0, p.get("grain", 5.0), gold_a.shape).astype(np.float32)
    grain = blur(grain, 0.6 * k)[..., None]
    canvas_rgb = canvas_rgb * (1 - gold_a[..., None]) + (gold_rgb + grain * 1.6) * gold_a[..., None]
    orig_gold = np.clip(gmask * 1.2, 0, 1)[..., None]
    canvas_rgb = canvas_rgb * (1 - orig_gold) + A * orig_gold

    # ---- the frame: extend the photo's own ground top and bottom (mirrored rows → gradient into the colorist's ground)
    oy = int(p["oy"] * S)
    out = np.zeros((H, W, 3), np.float32)
    ground = hex_rgb(p["ground"])
    top = canvas_rgb[:oy][::-1] if oy > 0 else None
    out[oy:oy + ih] = canvas_rgb[:max(0, min(ih, H - oy))]
    if oy > 0:
        t = np.linspace(1, 0, oy)[:, None, None]          # 1 at the frame top
        top = np.stack([blur(top[..., c], 6 * S) for c in range(3)], -1)        # the ground's tone, not its sparks
        top = top + rng.normal(0, 4.5, top.shape[:2]).astype(np.float32)[..., None]
        out[:oy] = top * (1 - smooth(t) * 0.8) + ground * smooth(t) * 0.8
    rest = H - (oy + ih)
    if rest > 0:
        bot = canvas_rgb[ih - rest:][::-1]
        t = np.linspace(0, 1, rest)[:, None, None]
        bot = np.stack([blur(bot[..., c], 6 * S) for c in range(3)], -1) + rng.normal(0, 4.5, bot.shape[:2]).astype(np.float32)[..., None]
        out[oy + ih:] = bot * (1 - smooth(t) * 0.8) + ground * smooth(t) * 0.8
    # feather the seams (mirrored rows already match; a light blur across the joins)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / S
    hz = p.get("haze")
    if hz:
        gx, gy, gr = hz["glow"]
        glow = np.exp(-((X - gx) ** 2 + ((Y - gy) * 0.8) ** 2) / (2 * gr ** 2))
        smoke = smooth((fbm(rng, W, H, 300 * S, 5) - 0.3) / 0.5)
        vol = (glow * (0.55 + 0.45 * smoke) * hz["amount"])[..., None]
        lum = out.mean(-1, keepdims=True)
        dark = smooth((60 - lum) / 40)                      # haze lifts the ground, never the lit stone
        out = out + (hex_rgb(hz["color"]) - out) * vol * dark * 0.9
        out = out + (hex_rgb(hz["wisp_color"]) - out) * (vol * dark * hz.get("wisp", 0.05) * smoke[..., None])
    vg = p.get("vignette", 0.5)
    vk = smooth((np.sqrt(((X - 540) / 620) ** 2 + ((Y - 700) / 760) ** 2) - 0.75) / 0.6)[..., None] * vg
    out = out * (1 - vk) + ground * vk
    for (cx, cy, rx, ry, amt) in p.get("keep", []):          # the claim sits on the darkest ground: soft elliptical shade
        d = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
        kk = smooth((1.0 - d) / 0.6)[..., None] * amt
        out = out * (1 - kk) + ground * kk
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
