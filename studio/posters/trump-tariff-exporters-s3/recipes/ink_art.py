"""ink-art — one-hue INK ILLUSTRATION from a photo and from drawn tone maps (svg-tone), in posterised steps:
  L0 deep ink solid · L1 deep ink + fine mid-ink hatching · L2 mid ink solid with a deep grain · L3 mid-ink hatching on paper · L4 bare paper.
Tone fields are median-smoothed first, so every step is a crisp, hard-edged shadow shape; a difference-of-blurs pass adds the
drawn lines (lids, creases, folds) and the silhouette gets an ink contour. Bare paper is left transparent and reported in
mask_out, so the page can knock the title out behind the figure with the paper itself.

Lighting is the only drama: `light` fields (band / side / radial, CSS px) darken or lift the tone. They never move a feature.

params:
  out, mask_out, paper, inks {name: {deep, mid}}, levels [s1, s2, s3, s4], hatch {pitch, angle1, angle3, cov1, cov3, wobble},
  grain (0..0.15), seed,
  stack: z-ordered list of
    {kind: "photo", photo, polygon [[x, y] src], anchor_src, anchor_css, zoom, ink, levels_in {black, white, gamma},
     local {amount, radius}, light [...], lines {thr, width}, contour (device px), smooth (median px)}
    {kind: "tone", file (build/ png from svg-tone), ink, lines {...} | null, contour, smooth, gain, lift}
"""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb, smooth, fbm


def _box(a, n, axis):
    if n < 1:
        return a
    pad = [(0, 0)] * a.ndim; pad[axis] = (n + 1, n)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
    hi = np.take(c, np.arange(2 * n + 1, c.shape[axis]), axis=axis)
    lo = np.take(c, np.arange(0, c.shape[axis] - 2 * n - 1), axis=axis)
    return ((hi - lo) / (2 * n + 1)).astype(np.float32)


def _blur(a, r):
    """gaussian-like blur (three box passes, sigma ≈ r), float in/out"""
    if r <= 0:
        return a
    n = max(1, int(round(np.sqrt(4 * r * r + 1) / 2 - 0.5)))
    a = a.astype(np.float32)
    for _ in range(3):
        a = _box(_box(a, n, 0), n, 1)
    return a


def _median(a, n):
    if n < 3:
        return a
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.MedianFilter(n))).astype(np.float32) / 255


def _erode(m, n):
    im = Image.fromarray(np.clip(m * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.MinFilter(n))).astype(np.float32) / 255


def _step(t, s, w=0.014):
    return smooth((t - s + w) / (2 * w))


def _hatch(W, H, pitch, angle, cov, wob):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.deg2rad(angle)
    ph = (x * np.cos(a) + y * np.sin(a)) / pitch + wob
    d = np.abs(ph - np.floor(ph) - 0.5) * pitch          # distance to the line centre, device px
    return np.clip(cov * pitch / 2 - d + 0.5, 0, 1)


def _lightfield(p_light, W, H, s):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = x / s, y / s
    f = np.ones((H, W), np.float32)
    for L in p_light or []:
        if L["type"] == "band":            # horizontal shadow band (brow + eyes under the hard top light)
            f *= 1 - L["amount"] * np.exp(-((y - L["y"]) / L["h"]) ** 2) * (1 if "x0" not in L else smooth((x - L["x0"]) / 40) * smooth((L["x1"] - x) / 40))
        elif L["type"] == "side":          # light falls off across x (split light)
            f *= 1 - L["amount"] * smooth((x - L["x0"]) / (L["x1"] - L["x0"]))
        elif L["type"] == "top":           # light falls off down the frame
            f *= 1 - L["amount"] * smooth((y - L["y0"]) / (L["y1"] - L["y0"]))
        elif L["type"] == "radial":        # a pool of light (amount > 0 lifts, < 0 darkens)
            r = np.hypot((x - L["c"][0]) / L["r"][0], (y - L["c"][1]) / L["r"][1])
            f *= 1 + L["amount"] * (1 - smooth(r))
    return f


def _photo_tone(it, ctx):
    s = ctx.scale
    im = Image.open(ctx.path(it["photo"])).convert("RGB")
    k = it["zoom"] * s
    sw, sh = round(im.width * k), round(im.height * k)
    x0 = round(it["anchor_css"][0] * s - it["anchor_src"][0] * k)
    y0 = round(it["anchor_css"][1] * s - it["anchor_src"][1] * k)
    sm = im.resize((sw, sh), Image.LANCZOS)
    a = np.asarray(sm).astype(np.float32) / 255
    L = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    lv = it.get("levels_in", {})
    L = np.clip((L - lv.get("black", 0)) / (lv.get("white", 1) - lv.get("black", 0)), 0, 1) ** lv.get("gamma", 1.0)
    lc = it.get("local", {})
    if lc:
        L = np.clip(L + lc["amount"] * (L - _blur(L, lc["radius"] * s)), 0, 1)
    # silhouette
    mk = Image.new("L", (sw, sh), 0)
    poly = [tuple(q) for q in it["polygon"]]
    for _ in range(it.get("chaikin", 3)):                      # smooth the traced outline into curves
        poly = [pt for a, b in zip(poly, poly[1:] + poly[:1]) for pt in ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))]
    ImageDraw.Draw(mk).polygon([(px * k, py * k) for px, py in poly], fill=255)
    mk = mk.filter(ImageFilter.GaussianBlur(1.2))
    T = np.zeros((ctx.H, ctx.W), np.float32); A = np.zeros((ctx.H, ctx.W), np.float32)
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(ctx.W, x0 + sw), min(ctx.H, y0 + sh)
    T[cy0:cy1, cx0:cx1] = L[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    A[cy0:cy1, cx0:cx1] = np.asarray(mk).astype(np.float32)[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] / 255
    T *= _lightfield(it.get("light"), ctx.W, ctx.H, s)
    return np.clip(T, 0, 1), A


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 3))
    s1, s2, s3, s4 = p["levels"]
    hp = p["hatch"]
    wob = (fbm(rng, W, H, 260, 3) - 0.5) * hp.get("wobble", 0.5)
    H1 = _hatch(W, H, hp["pitch"] * s / 2, hp["angle1"], hp["cov1"], wob)
    H3 = _hatch(W, H, hp["pitch"] * s / 2, hp["angle3"], hp["cov3"], wob)
    gn = _blur(rng.random((H, W)).astype(np.float32), 0.55)
    g = p.get("grain", 0.08)
    spk_deep = (gn > 1 - g * 0.6).astype(np.float32) * 0.8       # paper/mid specks in the deep ink
    spk_mid = (gn < g).astype(np.float32)                         # deep specks in the mid ink
    paper = hex_rgb(p["paper"]) / 255

    rgb = np.zeros((H, W, 3), np.float32); inkA = np.zeros((H, W), np.float32); M = np.zeros((H, W), np.float32)
    stats = {}
    for it in p["stack"]:
        if it["kind"] == "photo":
            T, A = _photo_tone(it, ctx)
        else:
            im = np.asarray(Image.open(ctx.layer(it["file"])).convert("RGBA")).astype(np.float32) / 255
            T, A = im[..., 0].copy(), im[..., 3]
            T = np.clip(T * it.get("gain", 1.0) + it.get("lift", 0.0), 0, 1)
        T0 = T
        if it.get("work"):                                    # shape the tone at a coarse scale: big clean planes, no skin texture
            f = it["work"]
            lo = Image.fromarray(np.clip(T * 255, 0, 255).astype(np.uint8)).resize((max(1, int(W * f)), max(1, int(H * f))), Image.LANCZOS)
            lo = lo.filter(ImageFilter.MedianFilter(it.get("smooth", 3)))
            T = np.asarray(lo.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        else:
            T = _median(T, it.get("smooth", 5))
        T = _blur(T, it.get("soften", 1.0))
        if it.get("debug"):
            Image.fromarray(np.clip(T * 255, 0, 255).astype(np.uint8)).save(ctx.out(f"debug-{it.get('name', 'x')}.png"))
        ln = it.get("lines")
        line = np.zeros_like(T)
        if ln:
            src = T0 if ln.get("from_raw") else T
            d = _blur(src, ln.get("fine", 1.2) * s / 2) - _blur(src, ln.get("wide", 5) * s / 2)
            line = smooth((-d - ln["thr"]) / ln.get("soft", 0.025)) * (A > 0.5)
            if ln.get("open"):                                   # drop specks: erode then dilate the line mask
                n = int(ln["open"]) * 2 + 1
                im = Image.fromarray((np.clip(line, 0, 1) * 255).astype(np.uint8))
                line = np.asarray(im.filter(ImageFilter.MinFilter(n)).filter(ImageFilter.MaxFilter(n))).astype(np.float32) / 255
        if it.get("contour"):
            line = np.maximum(line, np.clip(A - _erode(A, int(it["contour"]) * 2 + 1), 0, 1))
        ink = p["inks"][it["ink"]]
        deep, mid = hex_rgb(ink["deep"]) / 255, hex_rgb(ink["mid"]) / 255
        q1, q2, q3, q4 = it.get("levels", (s1, s2, s3, s4))
        w1, w2, w3, w4 = _step(T, q1), _step(T, q2), _step(T, q3), _step(T, q4)
        l0, l1, l2, l3 = 1 - w1, w1 - w2, w2 - w3, w3 - w4          # l4 = w4 (paper)
        l0 = np.clip(l0 + line, 0, 1); k = 1 - np.clip(line, 0, 1)
        l1, l2, l3 = l1 * k, l2 * k, l3 * k
        c0 = deep[None, None] * (1 - spk_deep[..., None]) + mid[None, None] * spk_deep[..., None]
        c1 = deep[None, None] * (1 - H1[..., None]) + mid[None, None] * H1[..., None]
        c2 = mid[None, None] * (1 - spk_mid[..., None] * 0.7) + deep[None, None] * spk_mid[..., None] * 0.7
        cov = l0 + l1 + l2 + l3 * H3                               # ink coverage (the rest is bare paper)
        col = (c0 * l0[..., None] + c1 * l1[..., None] + c2 * l2[..., None] + mid[None, None] * (l3 * H3)[..., None]) / np.maximum(cov, 1e-4)[..., None]
        a = A * np.clip(cov, 0, 1)
        new_ink = a + (1 - A) * inkA
        rgb = (col * a[..., None] + rgb * ((1 - A) * inkA)[..., None]) / np.maximum(new_ink, 1e-4)[..., None]
        inkA, M = new_ink, A + (1 - A) * M
        inside = A > 0.5
        if inside.any():
            stats[it.get("name", it["kind"])] = {f"L{i}": round(float(v[inside].mean()), 3) for i, v in enumerate([l0, l1, l2, l3, w4])}
    # print tooth: the paper's grain shows through the ink
    tooth = 1 + (_blur(rng.normal(0, 1, (H, W)).astype(np.float32), 0.6)) * 0.035
    out = np.dstack([np.clip(rgb * tooth[..., None], 0, 1) * 255, np.clip(inkA, 0, 1) * 255]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
    Image.fromarray((np.clip(M, 0, 1) * 255).astype(np.uint8), "L").save(ctx.out(p["mask_out"]))
    (ctx.out(p["out"] + ".stats.json")).write_text(json.dumps(stats, indent=1) + "\n")
    _ = paper
