"""thermal-cooker: an Indian pressure cooker on a gas ring, seen through a thermal camera. The object is not drawn with lines:
it is a heat field (body, lid, handle, whistle weight, burner ring, a curling steam plume) quantised into stepped false-colour
bands, with faint isotherm rings in the cold ground. The steam leaves the whistle and curls up toward `plume_end`.
Deterministic (seeded), numpy + PIL; every colour comes from p["pal"] (color.json tokens).
params: out, seed, grain, center[x,y] (lid centre), width, body_h, plume[[x,y],...] (control points, whistle → end),
        levels[list], pal{ground_top, ground_bot, contour, bands[list]}, contour_step"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb


def _noise(rng, H, W, cell, S):
    gh, gw = H // (cell * S) + 3, W // (cell * S) + 3
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    return np.asarray(Image.fromarray(g, "F").resize((gw * cell * S, gh * cell * S), Image.BICUBIC))[:H, :W]


def _bez(pts, n=400):
    """Catmull-Rom curve through the control points."""
    pts = np.array(pts, np.float32)
    out = []
    P = np.vstack([pts[0], pts, pts[-1]])
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in np.linspace(0, 1, n // (len(P) - 3), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    out.append(P[-2])
    return np.array(out)


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = p["pal"]
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) / S
    warp = _noise(rng, H, W, 70, S) * 14 + _noise(rng, H, W, 26, S) * 5

    t0, tb = hex_rgb(pal["ground_top"]), hex_rgb(pal["ground_bot"])
    img = t0 + (tb - t0) * (ys / 1350.0)[:, :, None]

    cx, cy = p["center"]
    hw, bh = p["width"] / 2, p["body_h"]
    heat = np.zeros((H, W), np.float32)

    def box(x0, x1, y0, y1, r):                            # soft rounded box membership 0..1
        dx = np.maximum(np.maximum(x0 + r - xs, xs - (x1 - r)), 0)
        dy = np.maximum(np.maximum(y0 + r - ys, ys - (y1 - r)), 0)
        return np.clip((r - np.hypot(dx, dy)) / 3 + 0.5, 0, 1)

    # body: hotter toward the base (the flame), cooler at the shoulder
    body = box(cx - hw, cx + hw, cy + 10, cy + bh, 46)
    grad = 0.5 + 0.38 * np.clip((ys - cy) / bh, 0, 1) + 0.04 * warp / 14
    heat = np.maximum(heat, body * grad)
    # lid (flattened ellipse) and the lid's rim band
    lid = np.clip(1 - (((xs - cx) / (hw + 18)) ** 2 + ((ys - cy) / 30) ** 2), 0, 1) ** 0.25
    heat = np.maximum(heat, lid * 0.6)
    # long handle to the right, cooling away from the lid
    hx0, hx1 = cx + hw - 10, cx + hw + 175
    hand = box(hx0, hx1, cy - 24, cy + 8, 14)
    heat = np.maximum(heat, hand * (0.48 - 0.3 * np.clip((xs - hx0) / (hx1 - hx0), 0, 1)))
    # the lid's own handle, stacked above the body handle (the pressure cooker's tell)
    lh = box(cx + hw - 40, cx + hw + 160, cy - 52, cy - 30, 11)
    heat = np.maximum(heat, lh * (0.4 - 0.24 * np.clip((xs - cx - hw + 40) / 200, 0, 1)))
    # whistle stem + weight: the hottest point
    stem = box(cx - 10, cx + 10, cy - 58, cy - 10, 5)
    wt = box(cx - 24, cx + 24, cy - 104, cy - 56, 12)
    heat = np.maximum(heat, np.maximum(stem * 0.86, wt * 0.95))
    # burner ring under the base
    ring = np.exp(-(((xs - cx) / (hw * 0.9)) ** 2 + ((ys - (cy + bh + 26)) / 16) ** 2))
    heat = np.maximum(heat, ring * 0.92)

    # steam plume: gaussians along a curve, widening, cooling, turbulent
    curve = _bez(p["plume"])
    n = len(curve)
    for i, (px, py) in enumerate(curve[::3]):
        f = i * 3 / n
        w = 16 + 70 * f
        amp = 0.95 * (1 - f) ** 1.25 + 0.08
        g = np.exp(-(((xs - px + warp * (0.4 + 1.6 * f)) / w) ** 2 + ((ys - py + warp * (0.4 + 1.6 * f)) / w) ** 2))
        heat = np.maximum(heat, amp * g)

    # faint isotherm rings in the cold ground
    amb = np.exp(-(((xs - cx) / 560) ** 2 + ((ys - cy) / 520) ** 2)) * 0.6 + _noise(rng, H, W, 240, S) * 0.07
    step = float(p.get("contour_step", 0.05))
    ph = (amb / step) % 1.0
    gm = np.hypot(*np.gradient(amb / step)) + 1e-6
    line = np.clip(1 - np.minimum(ph, 1 - ph) / (gm * 1.3), 0, 1) * (amb > 0.05) * (heat < p["levels"][0])
    img = img + (hex_rgb(pal["contour"]) - img) * (line[:, :, None] * 0.9)

    for lv, col in zip(p["levels"], pal["bands"]):
        m = (heat >= lv).astype(np.float32)
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9 * S))) / 255.0
        img = img + (hex_rgb(col) - img) * m[:, :, None]

    img += (rng.standard_normal((H, W)).astype(np.float32) * float(p.get("grain", 5)))[:, :, None]
    v = 1 - 0.25 * np.clip(((xs - 700) / 800) ** 2 + ((ys - 450) / 1000) ** 2, 0, 1)
    img *= v[:, :, None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))
    print(f"  bright (band 4+) = {(heat >= p['levels'][3]).mean() * 100:.1f}% of the frame")
