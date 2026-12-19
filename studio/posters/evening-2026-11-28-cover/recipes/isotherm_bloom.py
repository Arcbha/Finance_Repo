"""isotherm-bloom: a thermal-camera ground. A dark gradient carries faint isotherm contour rings (a heat map read through a
thermal lens); one heat source at `center` blooms in posterised false-colour bands (stepped like a thermal camera's palette,
never a smooth glow), stretched upward above `ceiling_y` (heat rising through the line it broke) and held flat below it.
An optional warm column (`column`: x, y0, y1, width) feeds the bloom from below (the thermometer's tube).
Deterministic (seeded), numpy + PIL; every colour comes from p["pal"] (color.json tokens).
params: out, grain_out, grain_alpha, seed, grain, center[x,y], ceiling_y, sx, sy_up, sy_down, column[x,y0,y1,w] (opt), lobes[[dx,dy,amp],…] (opt),
        levels[list of 0..1 thresholds], pal{ground_top, ground_mid, ground_bot, contour, bands[list, same length as levels]},
        contour_step, contour_from, contour_to"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb


def _noise(rng, H, W, cell, S):
    """smooth value noise at `cell` CSS px (bilinear upsample of a coarse random grid)."""
    gh, gw = H // (cell * S) + 3, W // (cell * S) + 3
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    im = Image.fromarray(g, "F").resize((gw * cell * S, gh * cell * S), Image.BICUBIC)
    return np.asarray(im)[:H, :W]


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = p["pal"]
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) / S          # CSS px

    # ground: three-stop vertical gradient
    t0, tm, tb = (hex_rgb(pal[k]) for k in ("ground_top", "ground_mid", "ground_bot"))
    f = (ys / 1350.0)[:, :, None]
    img = np.where(f < 0.55, t0 + (tm - t0) * (f / 0.55), tm + (tb - tm) * ((f - 0.55) / 0.45))

    # heat field
    cx, cy = p["center"]
    cyl = float(p["ceiling_y"])
    sx, su, sd = float(p["sx"]), float(p["sy_up"]), float(p["sy_down"])
    warp = _noise(rng, H, W, 90, S) * 18 + _noise(rng, H, W, 34, S) * 6
    dx = (xs - cx + warp * 0.8) / sx
    sy = np.where(ys < cy, su, sd)
    dy = (ys - cy + warp) / sy
    heat = np.exp(-(dx ** 2 + dy ** 2))
    # rising tongues above the ceiling: heat leaks up in two lobes
    for ox, oy, a in p.get("lobes", ((40, -150, 0.55), (110, -230, 0.38))):
        heat = np.maximum(heat, a * np.exp(-(((xs - cx - ox + warp) / (sx * 0.55)) ** 2 + ((ys - cy - oy + warp) / (su * 0.5)) ** 2)))
    if p.get("column"):
        x, y0, y1, w = p["column"]
        inside = np.clip((ys - y0) / 40, 0, 1) * np.clip((y1 - ys) / 40, 0, 1)
        heat = np.maximum(heat, 0.42 * inside * np.exp(-((xs - x + warp * 0.3) / w) ** 2))
    # broad ambient field for the faint isotherm rings across the frame
    amb = np.exp(-(((xs - cx) / 620) ** 2 + ((ys - cy) / 520) ** 2)) * 0.6 + _noise(rng, H, W, 260, S) * 0.08

    # faint isotherm contour lines (thermal map texture)
    step = float(p.get("contour_step", 0.045))
    lo, hi = float(p.get("contour_from", 0.05)), float(p.get("contour_to", 0.6))
    ph = (amb / step) % 1.0
    gm = np.hypot(*np.gradient(amb / step)) + 1e-6
    line = np.clip(1 - np.minimum(ph, 1 - ph) / (gm * 1.3), 0, 1) * ((amb > lo) & (amb < hi))
    img = img + (hex_rgb(pal["contour"]) - img) * (line[:, :, None] * 0.85)

    # posterised bloom bands (thermal palette steps)
    for lv, col in zip(p["levels"], pal["bands"]):
        m = (heat >= lv).astype(np.float32)
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9 * S))) / 255.0
        img = img + (hex_rgb(col) - img) * m[:, :, None]

    gr = float(p.get("grain", 5))
    img += (rng.standard_normal((H, W)).astype(np.float32) * gr)[:, :, None]
    v = 1 - 0.22 * np.clip(((xs - 540) / 760) ** 2 + ((ys - 700) / 900) ** 2, 0, 1)
    img *= v[:, :, None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))

    bright = float((heat >= p["levels"][min(3, len(p["levels"]) - 1)]).mean())
    print(f"  bloom (band 4+) = {bright * 100:.1f}% of the frame")

    if p.get("grain_out"):
        n = rng.standard_normal((H, W)).astype(np.float32)
        g = np.clip(128 + n * 60, 0, 255).astype(np.uint8)
        a = np.full((H, W), int(p.get("grain_alpha", 20)), np.uint8)
        Image.fromarray(np.dstack([g, g, g, a]), "RGBA").save(ctx.out(p["grain_out"]))
