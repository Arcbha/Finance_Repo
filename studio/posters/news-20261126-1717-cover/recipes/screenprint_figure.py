"""screenprint-figure — a real photo printed as a posterised multi-ink screenprint: the subject is cut out (rembg), its
light is regrouped into a few hard-edged tone planes (local contrast + edge-preserving smoothing), the planes are inked
from a ramp (dark -> light, the colorist's figure_ramp), plane borders break up into stipple grain, the shadows carry an
extra sprinkle of shadow-ink dots, and an optional painted body extension continues the figure past the photo's edge
(the reference's back and shoulders bleed off the bottom of the frame; a head-and-shoulders photo stops short).

params
  photo · anchor_src [x,y] (source px) · anchor_css [x,y] · zoom (CSS px per source px) · flip false
  ramp        list of hex, darkest first (color.json figure_ramp; token name "figure_ramp" reads it from color.json)
  cuts        tone thresholds between ramp steps (len(ramp)-1), 0-1, after the tone curve
  tone        {lo: 2, hi: 99.5 (percentiles inside the mask), gamma: 1.0, local: 0.9 (local contrast), local_r: 60 (CSS px),
               bilateral: 3 (passes), sigma_c: 22, sigma_s: 5 (CSS px) — edge-preserving planes (OpenCV),
               smooth: 5 (median size, device px, odd), blur: 1.2 (CSS px, before the cut)}
  stipple     {amp: 0.10 (tone jitter at plane borders), size: 1.0 (grain cell, CSS px), shadow: 0.22 (dark-dot density in shadows),
               shadow_below: 0.40 (tone under which shadow dots appear), clean: 0 (median size: lone specks inside a plane removed)}
  keyline     {width: 1.4 (CSS px), index: 0 (ramp step)} — a thin ink contour around the silhouette, null = none
  extend      {poly: [[x,y],...] (CSS px, the body past the photo), feather: 40 (CSS px, crossfade into the photo),
               base: 0.10, light: {from: [x0,y0], to: [x1,y1], amount: 0.45} (a linear light ramp across the extension),
               noise: 0.18, scale: 90 (CSS px), folds: {scale: 40, stretch: 6, amount: 0.12} (vertical cloth streaks),
               smooth: true (Catmull-Rom contour), lines: [{pts, width 3, width_end, index 0, smooth}] (drawn ink: seams, edges, folds),
               planes (each {poly, tone | grad: [[x0,y0],[x1,y1],t0,t1], soft, smooth}): [{poly: [[x,y]...], tone: 0.55}] (hard light planes, e.g. a lapel or sleeve)}
  paint_over  {poly: [[x,y],...], feather: 20} — inside it the painted extension replaces the photo (keeps head/collar real)
  lift        {poly: [[x,y],...], amount: 0.14, feather: 30} — darks inside the region rise toward amount (the photo part only)
  fade_edges  {bottom: 0 (CSS px of the photo's bottom edge that fades into the extension), left: 0}
  seed 5
"""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from poster_recipes._common import hex_rgb, photo, mask, clean_alpha, fbm


def _tokens(ctx, v):
    if isinstance(v, str):
        return json.loads((ctx.dir / "color.json").read_text())[v]
    return v


def _spline(pts, n=24):
    """closed Catmull-Rom through the points: an organic contour from a few CSS points"""
    P = np.array(pts, np.float32); out = []
    for i in range(len(P)):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return [tuple(q) for q in out]


def _poly(ctx, pts, smooth=False):
    s = ctx.scale
    im = Image.new("L", (ctx.W, ctx.H), 0)
    ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in (_spline(pts) if smooth else pts)], fill=255)
    return im


def _folds(rng, W, H, scale, stretch):
    """anisotropic noise: long vertical streaks, like cloth folds"""
    w, h = max(4, int(W / scale)), max(4, int(H / scale / stretch))
    n = rng.random((h, w)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(scale / 4))
    a = np.asarray(im).astype(np.float32) / 255
    return (a - a.mean()) / max(1e-3, a.std()) * 0.5


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 5))
    src = photo(ctx, p["photo"])
    a_src = clean_alpha(mask(ctx, p["photo"]), p.get("mask_blur", 3), 0.40, 0.60)
    if p.get("flip"):
        src = ImageOps.mirror(src)
        a_src = a_src[:, ::-1]
    t = p.get("tone", {})
    lum = np.asarray(ImageOps.grayscale(src)).astype(np.float32) / 255
    inside = a_src > 0.5
    lo, hi = np.percentile(lum[inside], [t.get("lo", 2), t.get("hi", 99.5)])
    lum = np.clip((lum - lo) / max(1e-3, hi - lo), 0, 1)
    # fade the photo's cut edges so the painted extension takes over without a seam
    fe = p.get("fade_edges", {})
    hs, ws = lum.shape
    wgt = np.ones_like(lum)
    k = 1.0 / p["zoom"]                                      # source px per CSS px
    if fe.get("bottom"):
        yy = np.arange(hs, dtype=np.float32)[:, None]
        wgt = np.minimum(wgt, np.clip((hs - yy) / (fe["bottom"] * k), 0, 1))
    if fe.get("left"):
        xx = np.arange(ws, dtype=np.float32)[None, :]
        wgt = np.minimum(wgt, np.clip(xx / (fe["left"] * k), 0, 1))

    # place luminance, alpha and the edge weight on the device canvas
    def put(arr, mode="L"):
        im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), mode)
        zz = p["zoom"] * s
        im = im.resize((max(1, round(im.width * zz)), max(1, round(im.height * zz))), Image.LANCZOS)
        x0 = round(p["anchor_css"][0] * s - p["anchor_src"][0] * zz)
        y0 = round(p["anchor_css"][1] * s - p["anchor_src"][1] * zz)
        c = Image.new("L", (W, H), 0)
        c.paste(im, (x0, y0))
        return np.asarray(c).astype(np.float32) / 255

    L = put(lum)
    A = put(a_src)
    E = put(wgt * (a_src > 0.02))
    po = p.get("paint_over")                                 # region where the painted body replaces the photo (e.g. a black suit)
    if po:
        pm = np.asarray(_poly(ctx, po["poly"], po.get("smooth", False)).filter(ImageFilter.GaussianBlur(po.get("feather", 20) * s))).astype(np.float32) / 255
        E = E * (1 - pm)

    # local contrast: push each pixel away from its neighbourhood mean (this is what makes light planes read as shapes)
    r = t.get("local_r", 60) * s
    Li = Image.fromarray((L * 255).astype(np.uint8))
    mean = np.asarray(Li.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    msk = np.asarray(Image.fromarray((A * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    mean = np.where(msk > 0.05, mean / np.maximum(msk, 0.05), L)
    L = np.clip(L + t.get("local", 0.9) * (L - mean), 0, 1)
    L = L ** t.get("gamma", 1.0)
    lf = p.get("lift")                                       # lift the darks inside a region (a black suit prints as dark red, not black)
    if lf:
        lm = np.asarray(_poly(ctx, lf["poly"], lf.get("smooth", False)).filter(ImageFilter.GaussianBlur(lf.get("feather", 30) * s))).astype(np.float32) / 255
        L = L * (1 - lm) + (lf["amount"] + (1 - lf["amount"]) * L) * lm

    # painted extension: the body continues past the photo (dark base + light ramp + soft noise + hard planes)
    ex = p.get("extend")
    if ex:
        P = np.asarray(_poly(ctx, ex["poly"], ex.get("smooth", True))).astype(np.float32) / 255
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        tone = np.full((H, W), ex.get("base", 0.10), np.float32)
        if ex.get("light"):
            (x0, y0), (x1, y1) = ex["light"]["from"], ex["light"]["to"]
            dx, dy = (x1 - x0) * s, (y1 - y0) * s
            u = np.clip(((X - x0 * s) * dx + (Y - y0 * s) * dy) / (dx * dx + dy * dy), 0, 1)
            tone += u ** ex["light"].get("power", 1.6) * ex["light"].get("amount", 0.45)
        tone += (fbm(rng, W, H, ex.get("scale", 90) * s, 3) - 0.5) * ex.get("noise", 0.18)
        if ex.get("folds"):
            fo = ex["folds"]
            tone += _folds(rng, W, H, fo.get("scale", 40) * s, fo.get("stretch", 6)) * fo.get("amount", 0.12)
        for pl in ex.get("planes", []):
            pm = np.asarray(_poly(ctx, pl["poly"], pl.get("smooth", True)).filter(ImageFilter.GaussianBlur(pl.get("soft", 0) * s))).astype(np.float32) / 255
            if pl.get("grad"):                               # a light ramp inside the plane: its cut falls inside → a stipple band
                (gx0, gy0), (gx1, gy1), t0, t1 = pl["grad"]
                gdx, gdy = (gx1 - gx0) * s, (gy1 - gy0) * s
                gu = np.clip(((X - gx0 * s) * gdx + (Y - gy0 * s) * gdy) / (gdx * gdx + gdy * gdy), 0, 1)
                pt = t0 + (t1 - t0) * gu
            else:
                pt = pl["tone"]
            tone = tone * (1 - pm) + pt * pm
        f = ex.get("feather", 40) * s
        # crossfade: photo where its edge weight is 1, extension elsewhere inside the polygon
        wE = np.asarray(Image.fromarray((E * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(f / 3))).astype(np.float32) / 255
        wE = np.minimum(wE, E) if f else E
        L = L * wE + tone * (1 - wE)
        A = np.maximum(A, P)

    # edge-preserving smoothing → clean planes, then a small blur so plane borders are smooth curves, not pixels
    import cv2
    L8 = (np.clip(L, 0, 1) * 255).astype(np.uint8)
    for _ in range(int(t.get("bilateral", 3))):            # edge-preserving: flat planes, crisp borders between them
        L8 = cv2.bilateralFilter(L8, 0, t.get("sigma_c", 22), t.get("sigma_s", 5) * s)
    ms = int(t.get("smooth", 5)) | 1
    if ms > 1:
        L8 = cv2.medianBlur(L8, ms)
    Lq = Image.fromarray(L8)
    if t.get("blur", 1.2):
        Lq = Lq.filter(ImageFilter.GaussianBlur(t.get("blur", 1.2) * s))
    L = np.asarray(Lq).astype(np.float32) / 255

    # stipple: a grain field jitters the tone so plane borders dissolve into dots (printed, not filtered)
    st = p.get("stipple", {})
    cell = max(1, round(st.get("size", 1.0) * s))
    g = rng.random((H // cell + 1, W // cell + 1)).astype(np.float32)
    g = np.kron(g, np.ones((cell, cell), np.float32))[:H, :W]
    Lj = L + (g - 0.5) * st.get("amp", 0.10)
    ramp = [hex_rgb(c) for c in _tokens(ctx, p["ramp"])]
    cuts = p.get("cuts") or list(np.linspace(0, 1, len(ramp) + 1)[1:-1])
    idx = np.digitize(Lj, cuts)
    if st.get("clean", 0):                                   # remove lone specks inside a plane (keep border stipple)
        base = np.digitize(L, cuts).astype(np.uint8)
        base = cv2.medianBlur(base, int(st["clean"]) | 1)
        near = np.zeros(L.shape, bool)
        for c in cuts:
            near |= np.abs(L - c) < st.get("amp", 0.10) * 0.5
        idx = np.where(near, idx, base)
    # extra shadow-ink dots in the dark planes (the reference's stipple shadows)
    g2 = rng.random((H // cell + 1, W // cell + 1)).astype(np.float32)
    g2 = np.kron(g2, np.ones((cell, cell), np.float32))[:H, :W]
    sb = st.get("shadow_below", 0.40)
    dens = np.clip((sb - L) / sb, 0, 1) * st.get("shadow", 0.22)
    idx = np.where(g2 < dens, np.maximum(idx - 2, 0), idx)
    # drawn ink lines (seams, lapel edge, folds): forced to a ramp step after the cut
    if ex and ex.get("lines"):
        for ln in ex["lines"]:
            lm = Image.new("L", (W, H), 0)
            pts = [(x * s, y * s) for x, y in ln["pts"]]
            if ln.get("smooth", True) and len(pts) > 2:
                P = np.array(pts, np.float32); dense = []
                for i in range(len(P) - 1):
                    p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
                    for tt in np.linspace(0, 1, 16, endpoint=False):
                        t2, t3 = tt * tt, tt * tt * tt
                        dense.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * tt + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
                dense.append(tuple(P[-1])); pts = dense
            w0, w1 = ln.get("width", 3) * s, ln.get("width_end", ln.get("width", 3)) * s
            dr = ImageDraw.Draw(lm)
            for i in range(len(pts) - 1):                      # tapered stroke: width runs from width → width_end
                w = w0 + (w1 - w0) * i / max(1, len(pts) - 2)
                dr.line([pts[i], pts[i + 1]], fill=255, width=max(1, round(w)))
                r_ = w / 2; dr.ellipse([pts[i][0] - r_, pts[i][1] - r_, pts[i][0] + r_, pts[i][1] + r_], fill=255)
            idx = np.where(np.asarray(lm) > 127, ln.get("index", 0), idx)
    rgb = np.stack(ramp)[idx]

    # hard silhouette (screenprint edge, 1 px of anti-aliasing)
    Ah = np.clip((A - 0.5) * 6 + 0.5, 0, 1)
    kl = p.get("keyline")
    if kl:
        w = max(1, round(kl.get("width", 1.4) * s))
        Ai = Image.fromarray((Ah * 255).astype(np.uint8))
        inner = np.asarray(Ai.filter(ImageFilter.MinFilter(2 * w + 1))).astype(np.float32) / 255
        line = np.clip(Ah - inner, 0, 1)[..., None]
        rgb = rgb * (1 - line) + ramp[kl.get("index", 0)] * line
    out = np.dstack([np.clip(rgb, 0, 255), Ah * 255]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
    Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)).save(ctx.out(p["out"].replace(".png", "-tone.png")))
