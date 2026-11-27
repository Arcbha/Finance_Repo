"""garage-close: a flat storybook pit garage at the close, seen in one-point perspective (the editor's bookmarked garage
grammar, rebuilt in code). A ceiling of light panels whose near rows have already gone dark and whose last far rows still
glow; a rolling shutter half-way down the back wall with the evening's ember showing under it and spilling across a
periwinkle floor; a neon line (the day's index) bolted to the shutter, falling. Riso grain over everything.
Deterministic (seeded), numpy + PIL; no colours of its own (all from p["pal"]).
params: out, grain_out (optional neutral alpha grain sheet), grain_alpha, seed, grain, vp[x,y], back[x0,y0,x1,y1],
        shutter_y, rows[int], cols[int], lit_from (row index from the back that still glows),
        pal{ceil, ceil_dark, grid, panel_off, panel_lit, panel_hot, wall_l, wall_r, wall_line,
        back, slat, slat_line, ember, ember_hot, floor_far, floor_near, floor_line}"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: tuple(int(v) for v in hex_rgb(h)) for k, h in p["pal"].items()}
    vx, vy = p["vp"]
    bx0, by0, bx1, by1 = p["back"]
    sy = p["shutter_y"]

    im = Image.new("RGB", (W, H), pal["back"])
    d = ImageDraw.Draw(im)

    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    # ceiling, walls, floor (one-point perspective)
    d.polygon(P([(0, 0), (1080, 0), (bx1, by0), (bx0, by0)]), fill=pal["ceil"])
    d.polygon(P([(0, 0), (bx0, by0), (bx0, by1), (0, 1350 + (1350 - by1) * 0)]), fill=pal["wall_l"])
    d.polygon(P([(1080, 0), (bx1, by0), (bx1, by1), (1080, 1350)]), fill=pal["wall_r"])
    floor = [(bx0, by1), (bx1, by1), (1080 + 900, 1350 + 600), (-900, 1350 + 600)]
    d.polygon(P(floor), fill=pal["floor_far"])

    # ceiling grid: depth rows z (near = 1) projected toward the vanishing point; columns as rays
    rows, cols = int(p.get("rows", 9)), int(p.get("cols", 8))
    zb = (vy - 0) / (vy - by0)                    # depth of the back wall in units of the near edge

    def cy(z):
        return vy - (vy - 0) / z

    def cx(u, z):                                  # u in [-1, 1] across the near edge (wider than frame)
        return vx + u * 760 / z

    zs = list(np.geomspace(1.0, zb, rows + 1))
    us = list(np.linspace(-1.0, 1.0, cols + 1))
    lit_from = int(p.get("lit_from", 2))
    for i in range(rows):
        z0, z1 = zs[i], zs[i + 1]
        from_back = rows - 1 - i
        for j in range(cols):
            if (i + j) % 2:                          # checker of panels like a drop ceiling of lights
                continue
            m = 0.12                                 # panel inset inside its cell
            ua, ub = us[j] + (us[j + 1] - us[j]) * m, us[j + 1] - (us[j + 1] - us[j]) * m
            za, zc = z0 + (z1 - z0) * m, z1 - (z1 - z0) * m
            quad = [(cx(ua, za), cy(za)), (cx(ub, za), cy(za)), (cx(ub, zc), cy(zc)), (cx(ua, zc), cy(zc))]
            if from_back < lit_from:
                col = pal["panel_hot"] if from_back == 0 else pal["panel_lit"]
            else:
                col = pal["panel_off"]
            d.polygon(P(quad), fill=col)
    for z in zs:
        d.line(P([(cx(-1.4, z), cy(z)), (cx(1.4, z), cy(z))]), fill=pal["grid"], width=max(1, int(3 * S / z)))
    for u in us:
        d.line(P([(cx(u, 1.0), cy(1.0)), (cx(u, zb), cy(zb))]), fill=pal["grid"], width=2 * S)

    # side-wall panel seams + a skirting line
    for k in range(1, 5):
        t = k / 5
        x = bx0 * t ** 0.6
        d.line(P([(x, by0 * x / bx0), (x, by1 + (1350 - by1) * (1 - x / bx0))]), fill=pal["wall_line"], width=2 * S)
        x2 = 1080 - (1080 - bx1) * t ** 0.6
        d.line(P([(x2, by0 * (1080 - x2) / (1080 - bx1)), (x2, by1 + (1350 - by1) * (1 - (1080 - x2) / (1080 - bx1)))]),
               fill=pal["wall_line"], width=2 * S)

    # back wall: rolling shutter down to sy, the evening's ember under it
    d.rectangle(P([(bx0, by0), (bx1, by1)]), fill=pal["back"])
    d.rectangle(P([(bx0 + 14, sy), (bx1 - 14, by1)]), fill=pal["ember"])
    d.rectangle(P([(bx0 + 14, by1 - (by1 - sy) * 0.42), (bx1 - 14, by1)]), fill=pal["ember_hot"])
    d.rectangle(P([(bx0 + 14, by0 + 8), (bx1 - 14, sy)]), fill=pal["slat"])
    yy = by0 + 8
    while yy < sy - 4:
        d.line(P([(bx0 + 14, yy), (bx1 - 14, yy)]), fill=pal["slat_line"], width=2 * S)
        yy += 15
    d.rectangle(P([(bx0 + 14, sy - 10), (bx1 - 14, sy)]), fill=pal["slat_line"])       # bottom bar of the shutter
    d.rectangle(P([(bx0, by0), (bx0 + 14, by1)]), fill=pal["wall_line"])
    d.rectangle(P([(bx1 - 14, by0), (bx1, by1)]), fill=pal["wall_line"])

    img = np.asarray(im, np.float32)
    ys = np.arange(H, dtype=np.float32)[:, None] / S
    xs = np.arange(W, dtype=np.float32)[None, :] / S

    def add(col, a):
        nonlocal img
        a = np.clip(a, 0, 1)[:, :, None]
        img = img * (1 - a) + np.asarray(col, np.float32) * a

    fl = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fl).polygon(P(floor), fill=255)
    fm = np.asarray(fl, np.float32) / 255
    # floor brightens toward the viewer (periwinkle), plus the ember spill from under the shutter
    near = np.clip((ys - by1) / (1350 - by1), 0, 1)
    add(pal["floor_near"], fm * near ** 0.9 * 0.85)
    spill = np.exp(-((xs - vx) / (180 + (ys - by1).clip(0) * 1.05)) ** 2) * np.exp(-((ys - by1) / 210) ** 2)
    add(pal["ember"], fm * spill * 0.5)
    # floor seams toward the vanishing point
    seams = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(seams)
    for u in np.linspace(-1.6, 1.6, 9):
        sd.line(P([(vx + u * (bx1 - bx0) / 2 * 0.62, by1), (vx + u * 1300, 1350 + 300)]), fill=255, width=2 * S)
    add(pal["floor_line"], fm * np.asarray(seams.filter(ImageFilter.GaussianBlur(0.6 * S)), np.float32) / 255 * 0.55)

    # glow of the last lit panels and of the ember gap
    glow = np.exp(-((xs - vx) / 330) ** 2) * np.exp(-((ys - (by0 - 18)) / 60) ** 2)
    add(pal["panel_lit"], glow * 0.22)
    # near ceiling falls to dark (the lights going out toward the viewer) so the title sits on night
    cm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cm).polygon(P([(0, 0), (1080, 0), (bx1, by0), (bx0, by0)]), fill=255)
    cmask = np.asarray(cm, np.float32) / 255
    add(pal["ceil_dark"], cmask * np.clip(1 - (ys - 380) / 220, 0, 1) * 0.55)

    # riso grain + soft vignette
    gr = float(p.get("grain", 7))
    img += (rng.standard_normal((H, W)).astype(np.float32) * gr)[:, :, None]
    v = 1 - 0.18 * np.clip(((xs - 540) / 780) ** 2 + ((ys - 760) / 900) ** 2, 0, 1)
    img *= v[:, :, None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ctx.out(p["out"]))

    # a separate grain sheet (neutral, alpha) that sits over the drawn figures too
    if p.get("grain_out"):
        n = rng.standard_normal((H, W)).astype(np.float32)
        g = np.clip(128 + n * 60, 0, 255).astype(np.uint8)
        a = np.full((H, W), int(p.get("grain_alpha", 22)), np.uint8)
        Image.fromarray(np.dstack([g, g, g, a]), "RGBA").save(ctx.out(p["grain_out"]))
