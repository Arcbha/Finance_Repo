"""dry-bed: a drained reservoir seen from its rim, drawn in code. A bone sky over a far dry ridge; the old reservoir's side
banks as receding terrace rings (each ring = a level the water once held) between the old water-line contour and the bed;
the bed itself a sun-cracked clay floor in true perspective. The plates are Voronoi cells in LOG-POLAR ground space around
one hub (where the stranded hero sits): cells grow with distance and stretch along the radius, so the whole crack network
fans out from the hero (the editor art's rays behind its figure, turned into drying cracks), while perspective cancels the
growth so plates read evenly sized across the bed. Seeds are duplicated across +-2pi, so there is no seam. Plates curl: a
lit rim toward the light, a dark lip into the crack. Haze toward the horizon. A separate neutral grain sheet sits over the
drawn figures. Deterministic (seeded), numpy + scipy + PIL; no colours of its own (all from p["pal"]).
params: out, grain_out, grain_alpha, seed, grain, vy (horizon, CSS px), fh (focal*camera height), f (focal),
        water[[x,y]...] (old water-line contour), bed[[x,y]...] (bed edge contour), ridge_y, rings[int],
        hub[x,y] (CSS point the cracks fan from), du (radial cell step, log units), dv (angular cell step, rad), crack_w,
        pal{sky_top, sky_low, ridge, ridge_far, bank_hi, bank_lo, ring_line, plate_hi, plate, plate_lo, crack, crack_deep, haze}"""
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from poster_recipes._common import hex_rgb


def _curve(pts, n=400):
    """Catmull-Rom through the points, returned as an (N, 2) array."""
    P = np.array(pts, np.float64)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n // (len(P) - 3), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)


def _y_at(curve, xs):
    order = np.argsort(curve[:, 0])
    return np.interp(xs, curve[order, 0], curve[order, 1])


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: hex_rgb(v) for k, v in p["pal"].items()}
    vy, fh, f = float(p["vy"]), float(p["fh"]), float(p["f"])

    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S                                   # CSS coordinates per device pixel
    img = np.zeros((H, W, 3), np.float32)

    # --- sky: bone, lightest at top
    t = np.clip(Y / vy, 0, 1)[..., None]
    img[:] = pal["sky_top"] * (1 - t) + pal["sky_low"] * t

    # --- far ridge (dry land beyond the reservoir), two soft bands
    ridge = p["ridge_y"]
    rx = np.arange(W) / S
    rline = ridge + 10 * np.sin(rx / 97.0) + 6 * np.sin(rx / 41.0 + 1.3)
    img[Y >= rline[None, :]] = pal["ridge_far"]
    rline2 = ridge + 26 + 8 * np.sin(rx / 63.0 + 0.7)
    img[Y >= rline2[None, :]] = pal["ridge"]

    # --- banks: terrace rings between the old water line and the bed edge
    wc, bc = _curve(p["water"]), _curve(p["bed"])
    wy = _y_at(wc, rx)[None, :]
    by = _y_at(bc, rx)[None, :]
    bank = (Y >= wy) & (Y < by)
    u = np.clip((Y - wy) / np.maximum(by - wy, 1), 0, 1)     # 0 at the water line, 1 at the bed
    rings = int(p.get("rings", 7))
    k = np.floor(u * rings)
    frac = u * rings - k
    tone = (k / max(rings - 1, 1))[..., None]
    band = pal["bank_hi"] * (1 - tone) + pal["bank_lo"] * tone
    band = band * (1.0 - 0.06 * frac[..., None])             # each ring darkens toward its lower lip
    line = (frac > 0.9)[..., None]
    band = np.where(line, band * 0.75 + pal["ring_line"] * 0.25, band)
    mot = np.asarray(Image.fromarray((rng.random((H // 24 + 1, W // 24 + 1)) * 255).astype(np.uint8))
                     .resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    band = band * (0.95 + 0.08 * mot[..., None])
    img = np.where(bank[..., None], band, img)

    # --- bed: log-polar Voronoi clay plates fanning from the hub, in perspective
    bed = Y >= by
    Z = np.where(Y > vy + 1, fh / np.maximum(Y - vy, 1e-3), 1e3)
    GX = (X - 540.0) * Z / f
    hx, hyc = p["hub"]
    hZ = fh / (hyc - vy)
    hX = (hx - 540.0) * hZ / f
    du, dv = float(p.get("du", 0.2)), float(p.get("dv", 0.1))
    m = bed
    dx, dz = GX[m] - hX, Z[m] - hZ
    r = np.hypot(dx, dz) + 1e-4
    th = np.arctan2(-dx, -dz)
    q = np.column_stack([np.log(r) / du, th / dv])
    lr0, lr1 = np.log(0.02), np.log(float(np.max(r)) + 0.5)
    period = 2 * np.pi / dv
    U0, U1 = lr0 / du, lr1 / du

    def plates(scale, wmul):
        """random (not gridded) seeds in log-polar units at `scale` x the cell size: irregular, dried-mud polygons"""
        nn = int((U1 - U0) * period / (scale * scale) * 1.15)
        sd = np.column_stack([rng.uniform(U0, U1, nn), rng.uniform(-period / 2, period / 2, nn)]) * [1, 1]
        tr = cKDTree(np.vstack([sd, sd + [0, period], sd - [0, period]]))
        dd, ii = tr.query(q, k=2)
        ii = ii % nn
        ww = float(p.get("crack_w", 0.07)) * wmul * (0.6 + 0.9 * rng.random(nn))[ii[:, 0]]
        return sd, nn, dd[:, 1] - dd[:, 0], ii, ww

    seeds, n, gap, idx, w = plates(1.0, 1.0)
    _, _, gap2, _, w2 = plates(0.5, 0.45)                  # a finer, fainter second network inside the plates
    zz = Z[m]
    crack = gap < w
    fine = (gap2 < w2) & ~crack
    lip = np.clip(gap / (w * 3.0), 0, 1)                    # 0 at the crack, 1 deep in the plate
    pick = rng.random(n)
    base = np.where(pick[:, None] < 0.7, pal["plate"], np.where(pick[:, None] < 0.9, pal["plate_hi"], pal["plate_lo"]))[idx[:, 0]]
    col = base * (0.97 + 0.06 * rng.random(n))[idx[:, 0]][:, None]
    to = seeds[idx[:, 1]] - seeds[idx[:, 0]]
    lit = (-(to[:, 1]) * 0.7 - (to[:, 0]) * 0.7) / (np.hypot(to[:, 0], to[:, 1]) + 1e-6)
    rim = (1 - lip) ** 2 * np.clip(lit, -1, 1)
    col = col * (1 + 0.14 * rim[:, None])
    col = np.where(fine[:, None], col * 0.72 + pal["crack"] * 0.28, col)
    col = np.where(crack[:, None], pal["crack"] * 0.35 + pal["crack_deep"] * 0.65, col)
    hz = np.clip((zz - 1.2) / (8.0 - 1.2), 0, 1)[:, None] ** 0.8
    col = col * (1 - 0.6 * hz) + pal["haze"] * (0.6 * hz)
    img[m] = col

    # --- the last damp line along the bed edge, dried dark
    edge = np.exp(-((Y - by) / 6.0) ** 2)[..., None] * bed[..., None]
    img = img * (1 - 0.25 * edge) + pal["ring_line"] * (0.25 * edge)

    gr = float(p.get("grain", 6))
    img += rng.normal(0, gr, (H, W, 1)).astype(np.float32)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))

    if p.get("grain_out"):
        g = np.clip(128 + rng.normal(0, 38, (H, W)), 0, 255).astype(np.uint8)
        a = np.full((H, W), int(p.get("grain_alpha", 20)), np.uint8)
        Image.fromarray(np.dstack([g, g, g, a]), "RGBA").save(ctx.out(p["grain_out"]))
