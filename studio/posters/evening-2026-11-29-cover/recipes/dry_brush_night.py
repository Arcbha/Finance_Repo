"""dry-brush-night: a storybook night ground painted with a dry brush. A dark sky gradient carries a few long diagonal
brush streaks (bristle lines: thin parallel strands with broken coverage); a velvet hill rises as a curve (`hill`: list of
[x, y] control points, CSS px, joined by a smooth spline) and is mottled with a coarse nap; one cold light pool (`pool`:
x, y, rx, ry) is laid on the hill where the glint lands; an RGBA grain layer (dry-brush speckle, not digital noise) goes
on top of everything.
Deterministic (seeded), numpy + PIL; every colour from p["pal"] (color.json tokens).
params: out, grain_out, grain_alpha, seed, hill[[x,y],…], pool[x,y,rx,ry,alpha], streaks[[x0,y0,x1,y1,width,alpha],…],
        pal{sky_top, sky_bot, streak, hill_hi, hill, hill_lo, pool}"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, smooth


def _noise(rng, H, W, cell, S):
    gh, gw = H // (cell * S) + 3, W // (cell * S) + 3
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    im = Image.fromarray(g, "F").resize((gw * cell * S, gh * cell * S), Image.BICUBIC)
    return np.asarray(im)[:H, :W]


def _hill_y(pts, xs):
    pts = np.array(sorted(pts), np.float32)
    return np.interp(xs, pts[:, 0], pts[:, 1])


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: hex_rgb(v) for k, v in p["pal"].items()}
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) / S

    # sky: top → bottom gradient, broken by a soft large-scale wash
    f = (ys / 1350.0)[:, :, None]
    wash = _noise(rng, H, W, 160, S)[:, :, None] * 0.06
    img = pal["sky_top"] + (pal["sky_bot"] - pal["sky_top"]) * np.clip(f * 1.15 + wash, 0, 1)

    # dry-brush streaks: bundles of thin strands along a line, broken coverage
    for (x0, y0, x1, y1, wd, al) in p.get("streaks", []):
        d = np.array([x1 - x0, y1 - y0], np.float32)
        L = float(np.hypot(*d)); u = d / L; nrm = np.array([-u[1], u[0]], np.float32)
        along = (xs - x0) * u[0] + (ys - y0) * u[1]
        across = (xs - x0) * nrm[0] + (ys - y0) * nrm[1]
        inside = smooth(along / 60) * smooth((L - along) / 160) * smooth(1 - np.abs(across) / (wd / 2))
        strands = 0.5 + 0.5 * np.sin(across * 1.9 + _noise(rng, H, W, 40, S) * 2.0)
        broken = smooth((_noise(rng, H, W, 18, S) + 0.3) * 1.6)
        a = np.clip(inside * strands * broken * al, 0, 1)[:, :, None]
        img = img * (1 - a) + pal["streak"] * a

    # hill: velvet with a coarse nap, lit at the crest
    hy = _hill_y(p["hill"], xs[0])[None, :]
    wob = _noise(rng, H, W, 26, S) * 3.0
    inhill = smooth((ys - hy - wob + 1.5) / 3.0)[:, :, None]
    depth = np.clip((ys - hy) / 260.0, 0, 1)[:, :, None]
    nap = _noise(rng, H, W, 9, S)[:, :, None] * 0.18 + _noise(rng, H, W, 60, S)[:, :, None] * 0.22
    hcol = pal["hill_hi"] + (pal["hill"] - pal["hill_hi"]) * smooth(depth * 3.0)
    hcol = hcol + (pal["hill_lo"] - hcol) * np.clip(depth * 0.9 + nap, 0, 1)
    img = img * (1 - inhill) + hcol * inhill

    # cold light pool on the hill
    px, py, rx, ry, pa = p["pool"]
    r = np.sqrt(((xs - px) / rx) ** 2 + ((ys - py) / ry) ** 2)
    g = (np.exp(-r * r * 2.2) * (0.75 + 0.25 * smooth(_noise(rng, H, W, 14, S) + 0.5)))[:, :, None] * pa
    g = g * (0.35 + 0.65 * inhill)
    img = img * (1 - g) + pal["pool"] * g

    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))

    if p.get("grain_out"):
        n = rng.random((H, W)).astype(np.float32)
        clump = smooth(_noise(rng, H, W, 5, S) + 0.4)
        spk = ((n > 0.86) * clump).astype(np.float32)
        dark = ((n < 0.10) * (1 - clump)).astype(np.float32)
        a = np.clip(spk + dark, 0, 1) * float(p.get("grain_alpha", 22))
        v = np.where(spk > 0, 238, 6).astype(np.uint8)
        im = Image.fromarray(np.dstack([v, v, v, a.astype(np.uint8)]), "RGBA")
        im.save(ctx.out(p["grain_out"]))
