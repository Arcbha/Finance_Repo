"""ink-screen-figure — a photo printed as a two-pass screenprint on paper: a mid-ink screen (dots) for the mid tones and a
deep-ink screen at a second angle for the shadows, slightly mis-registered; highlights stay paper. The figure is cut by a
hand-traced polygon (source px) plus the bright hair wisps found in a band around it, and can dissolve into the paper through
shrinking dots (a radial `dissolve` zone). Output: RGBA (transparent outside the figure) to lay over a paper ground.
Reusable for any portrait: change photo, polygon, place, levels.

params
  photo   "assets/x.jpg"          polygon [[x,y]…] source px (the silhouette)        wisps {band: 40, lum: 0.42} (src px, 0..1)   smooth 3 (Chaikin passes on the polygon)
  place   {src:[x,y], css:[x,y], zoom: css px per src px}
  levels  {black: 0.03, white: 0.62, gamma: 0.85, local: 0.6, local_blur: 60}  (tone shaping; local = local-contrast gain)
  mid     {color: "#…", angle: 15, pitch: 4.6, from: 0.10, to: 0.52}     (CSS px pitch; coverage ramps from→to in tone)
  deep    {color: "#…", angle: 75, pitch: 4.6, from: 0.50, to: 0.92, offset: [0.6, 0.4]}
  dissolve [{center:[x,y], radius:[rx,ry], hard: 0.35}]  (CSS px; coverage → 0 inside, eased out to the radius)
  window  {center:[x,y], radius:[rx,ry], hard: 0.6}     (CSS px; the inverse: coverage kept inside, dots shrink to 0 at the radius)
  grain 0.06   seed 11   out "figure.png"
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb, smooth, photo


def screen(X, Y, pitch, angle, cov):
    th = np.deg2rad(angle)
    u = X * np.cos(th) + Y * np.sin(th)
    v = -X * np.sin(th) + Y * np.cos(th)
    f = (np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 2          # -1..1, euclidean-like spot
    thr = 1 - 2 * np.clip(cov, 0, 1)
    ink = np.clip((f - thr) / (np.pi / pitch * 1.1) + 0.5, 0, 1)
    ink[cov <= 0.004] = 0
    return ink


def chaikin(pts, n):
    """corner-cutting: a hand-traced polygon becomes a smooth contour (no visible facets)"""
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        pts = out
    return pts


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 11))
    im = photo(ctx, p["photo"])
    # silhouette in source px
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(chaikin([tuple(xy) for xy in p["polygon"]], p.get("smooth", 3)), fill=255)
    if p.get("wisps") and p["wisps"].get("band", 0) > 0:
        wp = p["wisps"]
        band = np.asarray(m.filter(ImageFilter.MaxFilter(2 * (wp.get("band", 40) // 2) + 1))).astype(np.float32) / 255
        lum = np.asarray(im.convert("L")).astype(np.float32) / 255
        add = band * smooth((lum - wp.get("lum", 0.42)) / 0.12)
        mm = np.maximum(np.asarray(m).astype(np.float32) / 255, add)
        m = Image.fromarray((mm * 255).astype(np.uint8))
    m = m.filter(ImageFilter.GaussianBlur(p.get("feather", 2.5)))
    # tone in source px
    lv = p.get("levels", {})
    L = np.asarray(im.convert("L")).astype(np.float32) / 255
    if lv.get("local", 0):
        bl = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(lv.get("local_blur", 60)))).astype(np.float32) / 255
        L = L + (L - bl) * lv["local"]
    L = np.clip((L - lv.get("black", 0.03)) / (lv.get("white", 0.62) - lv.get("black", 0.03)), 0, 1) ** lv.get("gamma", 0.85)
    rgba = np.dstack([L * 255, L * 255, L * 255, np.asarray(m).astype(np.float32)]).astype(np.uint8)
    pl = p["place"]
    k = pl["zoom"] * s
    big = Image.fromarray(rgba, "RGBA").resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0 = round(pl["css"][0] * s - pl["src"][0] * k); y0 = round(pl["css"][1] * s - pl["src"][1] * k)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0)); canvas.paste(big, (x0, y0))
    a = np.asarray(canvas).astype(np.float32) / 255
    tone = 1 - a[..., 0]                       # 0 = highlight (paper), 1 = deepest shadow
    alpha = a[..., 3]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    tone = np.clip(tone + rng.standard_normal((H, W)).astype(np.float32) * p.get("grain", 0.06), 0, 1)
    keep = np.ones((H, W), np.float32)
    for dz in p.get("dissolve", []):
        (cx, cy), (rx, ry) = dz["center"], dz["radius"]
        r = np.sqrt(((X - cx * s) / (rx * s)) ** 2 + ((Y - cy * s) / (ry * s)) ** 2)
        keep *= smooth((r - dz.get("hard", 0.35)) / (1 - dz.get("hard", 0.35)))
    if p.get("window"):                        # keep only inside an ellipse: the body dissolves outward into the paper
        wd = p["window"]; (cx, cy), (rx, ry) = wd["center"], wd["radius"]
        r = np.sqrt(((X - cx * s) / (rx * s)) ** 2 + ((Y - cy * s) / (ry * s)) ** 2)
        keep *= 1 - smooth((r - wd.get("hard", 0.6)) / (1 - wd.get("hard", 0.6)))
    md, dp = p["mid"], p["deep"]
    cm = smooth((tone - md["from"]) / (md["to"] - md["from"])) * keep
    cd = smooth((tone - dp["from"]) / (dp["to"] - dp["from"])) * keep
    im_ = screen(X, Y, md["pitch"] * s, md["angle"], cm) * alpha
    ox, oy = dp.get("offset", [0.6, 0.4])
    id_ = screen(X - ox * s, Y - oy * s, dp["pitch"] * s, dp["angle"], cd) * alpha
    mc, dc = hex_rgb(md["color"]), hex_rgb(dp["color"])
    # premultiplied: deep over mid over transparent
    col = mc[None, None] * im_[..., None]
    A = im_
    col = dc[None, None] * id_[..., None] + col * (1 - id_[..., None])
    A = id_ + A * (1 - id_)
    out = np.zeros((H, W, 4), np.uint8)
    safe = np.maximum(A, 1e-6)[..., None]
    out[..., :3] = np.clip(col / safe, 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(A * 255, 0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
    if p.get("mask_out"):
        mk = np.zeros((H, W, 4), np.uint8); mk[..., 3] = (alpha * keep * 255).astype(np.uint8)   # alpha mask (CSS mask-image)
        Image.fromarray(mk, "RGBA").save(ctx.out(p["mask_out"]))
