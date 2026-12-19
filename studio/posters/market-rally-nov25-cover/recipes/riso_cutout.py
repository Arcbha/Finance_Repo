"""riso_cutout — a flat geometric cut-out creature printed as single-ink risograph (replicate of the editor's riso poster
reference, 2026-11-25). Shapes are drawn in order into an ink map; every ink pixel then loses specks to the paper by a
density field (base × shape factor + fbm blotches + radial spots + a vertical ramp), and edges get a 1–2 px ragged bite.
Transparent where the paper shows: the page's ground colour is the paper.

params  colors {name: "#hex"} (color.json tokens; "paper" = erase to the ground) ·
        shapes [{kind: poly|circle|ellipse|horn|line, ink: <colors key>|paper, grain: factor 1.0, ...}]
          poly {pts: [[x, y] …]} · circle {c: [x, y], r} · ellipse {box: [x0, y0, x1, y1]} ·
          horn {spine: [[x, y] ×4] (cubic Bézier, base → tip), w0, w1} · line {pts, w} (round caps)
        grain {base 0.04, fbm 0.10, fbm_scale 260, clump 2.2 (device px), spots [{at, r, add}], ramp {y0, y1, add}} ·
        edge 0.35 (raggedness) · seed 11 — all coordinates CSS px"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb, fbm, smooth


def bezier(p, n=96):
    p = np.asarray(p, np.float32); t = np.linspace(0, 1, n, dtype=np.float32)[:, None]
    return ((1 - t) ** 3) * p[0] + 3 * ((1 - t) ** 2) * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3], t[:, 0]


def horn_poly(sh):
    c, t = bezier(sh["spine"])
    d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    w = (sh["w0"] * (1 - t) ** sh.get("taper", 1.0) + sh.get("w1", 0) * t)[:, None] / 2
    return np.concatenate([c + nrm * w, (c - nrm * w)[::-1]])


def shape_pts(sh):
    """every shape as a CSS polygon (or a polyline for `line`)"""
    k = sh["kind"]
    t = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    if k == "poly":
        return np.asarray(sh["pts"], np.float32)
    if k == "circle":
        (x, y), r = sh["c"], sh["r"]; return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)
    if k == "ellipse":
        x0, y0, x1, y1 = sh["box"]; return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(t), (y0 + y1) / 2 + (y1 - y0) / 2 * np.sin(t)], 1)
    if k == "horn":
        return horn_poly(sh)
    return np.asarray(sh["pts"], np.float32)


def transform(pts, tf):
    if not tf:
        return pts
    a = np.radians(tf.get("rotate", 0)); k = tf.get("scale", 1.0); cx, cy = tf["about"]
    d = (pts - [cx, cy]) * k
    return np.stack([cx + d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), cy + d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)], 1) + tf.get("move", [0, 0])


def draw_shape(sh, W, H, s, tf=None):
    m = Image.new("L", (W, H), 0); g = ImageDraw.Draw(m)
    pts = transform(shape_pts(sh), None if sh.get("fixed") else tf) * s
    pts = [tuple(v) for v in pts]
    if sh["kind"] == "line":
        w = sh["w"] * s * (1 if sh.get("fixed") or not tf else tf.get("scale", 1.0))
        g.line(pts, fill=255, width=round(w))
        for x, y in (pts[0], pts[-1]):
            g.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    else:
        g.polygon(pts, fill=255)
    return np.asarray(m) > 127


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 11))
    names = [k for k in p["colors"]]
    ink = np.zeros((H, W), np.int16)          # 0 = paper, i+1 = colour i
    fac = np.ones((H, W), np.float32)
    for sh in p["shapes"]:
        m = draw_shape(sh, W, H, s, p.get("transform"))
        ink[m] = 0 if sh["ink"] == "paper" else names.index(sh["ink"]) + 1
        fac[m] = sh.get("grain", 1.0)
    gp = p.get("grain", {})
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / s
    dens = gp.get("base", 0.04) * fac
    blot = smooth((fbm(rng, W, H, gp.get("fbm_scale", 260) * s, 4) - gp.get("fbm_t0", 0.45)) / gp.get("fbm_w", 0.25))
    dens += gp.get("fbm", 0.10) * fac * blot
    if gp.get("streak"):                       # riso drum streaks: long noise, rotated
        st = gp["streak"]; big = int(max(W, H) * 1.5)
        n = rng.random((st.get("cells", [6, 40])[0], st.get("cells", [6, 40])[1])).astype(np.float32)
        n = Image.fromarray((n * 255).astype(np.uint8)).resize((big, big), Image.BICUBIC).rotate(st.get("angle", 30), Image.BICUBIC)
        o = (big - W) // 2, (big - H) // 2
        n = np.asarray(n.crop((o[0], o[1], o[0] + W, o[1] + H))).astype(np.float32) / 255
        dens += st.get("add", 0.15) * fac * smooth((n - st.get("t0", 0.55)) / 0.2)
    for sp in gp.get("spots", []):
        d = np.hypot(xx - sp["at"][0], yy - sp["at"][1]) / sp["r"]
        dens += sp["add"] * (1 - smooth(d)) * np.minimum(fac, 1.0)
    if gp.get("ramp"):
        r = gp["ramp"]; dens += r["add"] * smooth((yy - r["y0"]) / (r["y1"] - r["y0"])) * np.minimum(fac, 1.0)
    # clumped specks: coarse noise, upsampled, ranked to uniform, compared with the density
    cl = gp.get("clump", 2.2)
    n = rng.random((int(H / cl) + 1, int(W / cl) + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    n = np.asarray(Image.fromarray(n.astype(np.uint8)).filter(ImageFilter.GaussianBlur(gp.get("soft", 0.6) * s))).astype(np.float32)
    u = np.empty(n.size, np.float32); u[np.argsort(n, axis=None, kind="stable")] = np.linspace(0, 1, n.size, dtype=np.float32)
    speck = u.reshape(H, W) < np.clip(dens, 0, 0.9)
    # ragged edges: blur each ink's mask and threshold against fine noise
    fine = rng.random((H, W)).astype(np.float32)
    out = np.zeros((H, W, 4), np.float32)
    e = p.get("edge", 0.35)
    for i, nm in enumerate(names):
        m = (ink == i + 1).astype(np.float32)
        if not m.any():
            continue
        b = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1 * s))).astype(np.float32) / 255
        keep = b > 0.5 + (fine - 0.5) * e
        keep &= ~speck if nm != "black" else True
        out[keep, :3] = hex_rgb(p["colors"][nm]); out[keep, 3] = 255
    Image.fromarray(out.astype(np.uint8), "RGBA").save(ctx.out(p["out"]))
