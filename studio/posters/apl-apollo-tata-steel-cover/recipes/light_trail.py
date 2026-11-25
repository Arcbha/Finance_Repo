"""light_trail — a glowing arrow drawn as emitted light (RGB on black; composite with mix-blend-mode: screen). It rises along a
smooth curve, peaks, then turns sharply into a straight plunge that ends in an open chevron head. The light trails the whole path:
dim and orange at the start, white-hot at the peak, bright to the head. Faint parallel streaks under the rise = motion trail.

params  rise [[x, y] …] CSS control points (left → peak; the last point is the peak) · end [x, y] CSS (arrow tip after the plunge) ·
        colors {core, gold, glow, trail} (color.json tokens) · core_w 7 · glow_w 22 · head_len 74 · head_w 1.25 (× core_w) · head_deg 34 ·
        start_i 0.25 (intensity at the start) · peak_bloom 160 · head_bloom 110 · streaks [[offset_css, alpha], …] · keep {poly, feather, strength} (attenuate inside the headline) · exposure 1.3"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb as hx


def keep_mask(kb, W, H, s):
    """the headline zone as a soft mask (device px): a polygon (CSS) blurred by `feather` CSS px"""
    from PIL import ImageDraw
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x * s, y * s) for x, y in kb["poly"]], fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(kb.get("feather", 80) * s / 2))).astype(np.float32) / 255


def catmull(pts, n=60):
    pts = np.asarray(pts, np.float32)
    P = np.vstack([pts[0] * 2 - pts[1], pts, pts[-1] * 2 - pts[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return np.asarray(out)


def stroke(W, H, pts, widths, cols, s):
    """polyline with per-segment width (CSS) and colour (0–1 RGB) on black, device px"""
    im = Image.new("RGB", (W, H), (0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i in range(len(pts) - 1):
        w = max(1, int(round(widths[i] * s)))
        c = tuple(int(v * 255) for v in np.clip(cols[i], 0, 1))
        a, b = pts[i] * s, pts[i + 1] * s
        dr.line([tuple(a), tuple(b)], fill=c, width=w)
        r = w / 2
        dr.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=c)
    return np.asarray(im).astype(np.float32) / 255


def blur(a, px):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(px))).astype(np.float32) / 255


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    C = {k: hx(v) / 255.0 for k, v in p["colors"].items()}
    rise = catmull(p["rise"])
    peak = rise[-1]
    end = np.asarray(p["end"], np.float32)
    drop = np.linspace(peak, end, 40)[1:]
    pts = np.vstack([rise, drop])
    nr = len(rise)
    # intensity along the path: start_i → 1 at the peak (eased), 0.92 → 1 along the plunge
    u = np.linspace(0, 1, nr)
    I = np.concatenate([p.get("start_i", 0.25) + (1 - p.get("start_i", 0.25)) * u ** 1.6, np.linspace(0.92, 1.0, len(drop))])

    def col(i):  # trail orange → gold → white-hot core
        k = i[:, None]
        c = np.where(k < 0.7, C["trail"] + (C["gold"] - C["trail"]) * np.clip(k / 0.7, 0, 1),
                     C["gold"] + (C["core"] - C["gold"]) * np.clip((k - 0.7) / 0.3, 0, 1) ** 2)
        return c

    seg = 0.5 * (I[:-1] + I[1:])
    cw, gw = p.get("core_w", 7), p.get("glow_w", 22)
    out = np.zeros((H, W, 3), np.float32)
    # outer glow, inner glow, core
    out += blur(stroke(W, H, pts, gw * 2.2 * (0.5 + 0.5 * seg), C["glow"][None, :] * seg[:, None] * 0.55, s), 26 * s)
    out += blur(stroke(W, H, pts, gw * (0.6 + 0.4 * seg), col(seg) * (0.35 + 0.65 * seg[:, None]) * 0.8, s), 7 * s)
    out += stroke(W, H, pts, cw * (0.55 + 0.45 * seg), col(seg) * (0.5 + 0.5 * seg[:, None]), s)
    # motion streaks under the rise
    if len(p.get("streaks", [])):
        d = np.gradient(rise, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6
        nrm *= np.sign(nrm[:, 1:2] + 1e-6)          # point downward (screen y+)
        for off, al in p["streaks"]:
            sp = rise + nrm * off
            k = np.clip(1 - u[:-1] * 1.1, 0, 1) * np.clip(u[:-1] * 4, 0, 1)   # fades in from the edge, out before the hand
            out += blur(stroke(W, H, sp, np.full(len(sp) - 1, 10.0), (C["trail"] * 0.4 + C["gold"] * 0.6)[None, :] * (al * k)[:, None], s), 9 * s)
    # arrowhead: open chevron pointing along the plunge
    v = (end - peak) / np.linalg.norm(end - peak)
    L, a = p.get("head_len", 74), np.radians(p.get("head_deg", 34))
    rot = lambda vec, t: np.array([vec[0] * np.cos(t) - vec[1] * np.sin(t), vec[0] * np.sin(t) + vec[1] * np.cos(t)])
    for t in (a, -a):
        q = end - rot(v, t) * L
        hp = np.linspace(end, q, 12)
        out += blur(stroke(W, H, hp, np.full(11, gw), C["gold"][None, :].repeat(11, 0) * 0.8, s), 7 * s)
        out += stroke(W, H, hp, np.full(11, cw * p.get("head_w", 1.25)), C["core"][None, :].repeat(11, 0), s)
    # blooms at the peak and at the head
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / s
    for (bx, by), r, k in ((peak, p.get("peak_bloom", 160), 1.0), (end - v * 20, p.get("head_bloom", 110), 0.8)):
        d2 = (xx - bx) ** 2 + (yy - by) ** 2
        out += (np.exp(-d2 / (2 * (r * 0.18) ** 2))[..., None] * C["core"] * 0.9 * k +
                np.exp(-d2 / (2 * (r * 0.5) ** 2))[..., None] * C["gold"] * 0.45 * k +
                np.exp(-d2 / (2 * (r * 1.2) ** 2))[..., None] * C["glow"] * 0.25 * k)
    if p.get("keep"):                               # the light never washes the headline (contrast >= 7): soft-attenuate inside the type boxes
        kin = keep_mask(p["keep"], W, H, s)
        out = out * (1 - p["keep"].get("strength", 0.9) * kin[..., None])
    m = out.max(2, keepdims=True)                   # hue-preserving tone-map: gold stays gold, only the hottest cores reach white
    out = out * ((1 - np.exp(-m * p.get("exposure", 1.3))) / np.maximum(m, 1e-4)) + np.clip(m - 1.2, 0, None) * 0.25
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
