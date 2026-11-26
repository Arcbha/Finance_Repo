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
               smooth: 5 (median size, device px, odd), blur: 1.2 (CSS px, before the cut)}
  stipple     {amp: 0.10 (tone jitter at plane borders), size: 1.0 (grain cell, CSS px), shadow: 0.22 (dark-dot density in shadows),
               shadow_below: 0.40 (tone under which shadow dots appear)}
  keyline     {width: 1.4 (CSS px), index: 0 (ramp step)} — a thin ink contour around the silhouette, null = none
  extend      {poly: [[x,y],...] (CSS px, the body past the photo), feather: 40 (CSS px, crossfade into the photo),
               base: 0.10, light: {from: [x0,y0], to: [x1,y1], amount: 0.45} (a linear light ramp across the extension),
               noise: 0.18, scale: 90 (CSS px), planes: [{poly: [[x,y]...], tone: 0.55}] (hard light planes, e.g. a lapel or sleeve)}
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


def _poly(ctx, pts):
    s = ctx.scale
    im = Image.new("L", (ctx.W, ctx.H), 0)
    ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in pts], fill=255)
    return im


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

    # local contrast: push each pixel away from its neighbourhood mean (this is what makes light planes read as shapes)
    r = t.get("local_r", 60) * s
    Li = Image.fromarray((L * 255).astype(np.uint8))
    mean = np.asarray(Li.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    msk = np.asarray(Image.fromarray((A * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    mean = np.where(msk > 0.05, mean / np.maximum(msk, 0.05), L)
    L = np.clip(L + t.get("local", 0.9) * (L - mean), 0, 1)
    L = L ** t.get("gamma", 1.0)

    # painted extension: the body continues past the photo (dark base + light ramp + soft noise + hard planes)
    ex = p.get("extend")
    if ex:
        P = np.asarray(_poly(ctx, ex["poly"])).astype(np.float32) / 255
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        tone = np.full((H, W), ex.get("base", 0.10), np.float32)
        if ex.get("light"):
            (x0, y0), (x1, y1) = ex["light"]["from"], ex["light"]["to"]
            dx, dy = (x1 - x0) * s, (y1 - y0) * s
            u = np.clip(((X - x0 * s) * dx + (Y - y0 * s) * dy) / (dx * dx + dy * dy), 0, 1)
            tone += u ** ex["light"].get("power", 1.6) * ex["light"].get("amount", 0.45)
        tone += (fbm(rng, W, H, ex.get("scale", 90) * s, 3) - 0.5) * ex.get("noise", 0.18)
        for pl in ex.get("planes", []):
            pm = np.asarray(_poly(ctx, pl["poly"]).filter(ImageFilter.GaussianBlur(pl.get("soft", 0) * s))).astype(np.float32) / 255
            tone = tone * (1 - pm) + pl["tone"] * pm
        f = ex.get("feather", 40) * s
        # crossfade: photo where its edge weight is 1, extension elsewhere inside the polygon
        wE = np.asarray(Image.fromarray((E * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(f / 3))).astype(np.float32) / 255
        wE = np.minimum(wE, E) if f else E
        L = L * wE + tone * (1 - wE)
        A = np.maximum(A, P)

    # edge-preserving smoothing → clean planes, then a small blur so plane borders are smooth curves, not pixels
    Lq = Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8))
    ms = int(t.get("smooth", 5)) | 1
    if ms > 1:
        Lq = Lq.filter(ImageFilter.MedianFilter(ms))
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
    # extra shadow-ink dots in the dark planes (the reference's stipple shadows)
    g2 = rng.random((H // cell + 1, W // cell + 1)).astype(np.float32)
    g2 = np.kron(g2, np.ones((cell, cell), np.float32))[:H, :W]
    sb = st.get("shadow_below", 0.40)
    dens = np.clip((sb - L) / sb, 0, 1) * st.get("shadow", 0.22)
    idx = np.where(g2 < dens, np.maximum(idx - 2, 0), idx)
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
