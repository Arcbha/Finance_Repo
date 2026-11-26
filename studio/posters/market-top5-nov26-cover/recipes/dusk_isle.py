"""dusk-isle — a flat-vector dusk world: banded sky, sun halo, layered lit clouds, ONE floating island-city under a glass dome,
and N ballast objects hanging from the island on taut ropes (the story's pressures pulling against its rise).

Deterministic (seeded), drawn with PIL at `ss`× the device size and downsampled (clean vector edges), light neutral grain.

params
  out        build file (RGB, device size)
  seed       int, star field + window lights + cloud jitter
  ss         supersampling factor over the device scale (2)
  pal        {name: "#hex"} — every colour, from the poster's color.json (the colorist); the recipe types none of its own:
             sky0..sky5, cloud_lit0..2, cloud_shadow0..2, island0, island1, plate, glass (cream for glass/stars), rim,
             window, green, gold, gold_top, gold_end, counter, oil, rope (silver, silver_top, silver_end: neutral greys)
  sky        [[y_css, palname], …] vertical stops, top → horizon
  sun        {"c": [x, y], "r": disc radius, "halo": [r1, r2]}
  island     {"cx", "deck_y", "rx", "ry", "rim", "dome_rx", "dome_ry"}
  ballast    [{"kind": "stamp|drop|ingots|tag", "at": [x, y] (object centre), "s" (scale about the centre), "anchor": [x, y] (rope start on the rock; omit = drifting), tag: "rot", "string"}]
  grain      neutral noise amplitude in 8-bit levels (3)
  ceiling    {"y0", "y1", "alpha", "glints": [x…], "gap_x" (bracket x offset from the mast)} a glass slab across the frame + the gap bracket to the mast tip
  island.mast {"top", "flag_w", "flag_h"}: a mast through the dome apex with a pennant (the hero's flag)
  hide_hero  true = draw the world without the island group (to measure the hero share by difference)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from poster_recipes._common import hex_rgb


def build(p, ctx):
    ss = int(p.get("ss", 2))
    K = ctx.scale * ss
    W, H = ctx.W * ss, ctx.H * ss
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: tuple(int(v) for v in hex_rgb(h)) for k, h in p["pal"].items()}

    anchors = {}
    T = [0.0, 0.0, 1.0]                                  # object transform: scale s about (cx, cy), for the ballast

    def tf(x, y):
        return ((T[0] + (x - T[0]) * T[2]) * K, (T[1] + (y - T[1]) * T[2]) * K)

    def P(pts):
        return [tf(x, y) for x, y in pts]

    def box(x0, y0, x1, y1):
        a, b = tf(x0, y0), tf(x1, y1)
        return [a[0], a[1], b[0], b[1]]

    def A(name, a):
        return pal[name] + (int(a * 255),)

    # ---------------------------------------------------------------- sky
    ys = np.arange(H, dtype=np.float32) / K
    stops = p["sky"]
    sy = np.array([s[0] for s in stops], np.float32)
    rows = np.stack([np.interp(ys, sy, [pal[s[1]][c] for s in stops]) for c in range(3)], 1)
    sky = np.repeat(rows[:, None, :], W, axis=1).astype(np.uint8)
    img = Image.fromarray(sky, "RGB")
    del sky
    d = ImageDraw.Draw(img, "RGBA")

    # sun halo: a glow field computed at CSS resolution, kept under the title zone
    sun = p["sun"]
    cw, chh = ctx.W // ctx.scale, ctx.H // ctx.scale
    yy, xx = np.mgrid[0:chh, 0:cw].astype(np.float32)
    dist = np.hypot(xx - sun["c"][0], (yy - sun["c"][1]) * 1.25)
    g = np.exp(-(dist / sun["halo"][1]) ** 2) * np.clip((yy - 620) / 260, 0, 1) ** 1.4
    gm = Image.fromarray((np.clip(g, 0, 1) * 235).astype(np.uint8), "L").resize((W, H), Image.BICUBIC)
    img.paste(pal["sky4"], (0, 0), gm)
    g2 = np.exp(-(dist / sun["halo"][0]) ** 2) * np.clip((yy - 700) / 200, 0, 1)
    gm = Image.fromarray((np.clip(g2, 0, 1) * 220).astype(np.uint8), "L").resize((W, H), Image.BICUBIC)
    img.paste(pal["sky5"], (0, 0), gm)
    del gm, g, g2, dist, yy, xx
    d = ImageDraw.Draw(img, "RGBA")

    # stars: top third, cream under 40 % alpha
    for _ in range(int(p.get("stars", 70))):
        x, y = rng.uniform(0, cw), rng.uniform(0, 430) ** 1.0
        r = rng.uniform(0.8, 2.1)
        a = rng.uniform(0.12, 0.38) * (1 - y / 520)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=A("glass", a))

    # sun: flat rings + disc
    cx, cy = sun["c"]
    for rr, a in ((sun["r"] * 1.55, 0.18), (sun["r"] * 1.25, 0.28)):
        d.ellipse(box(cx - rr, cy - rr, cx + rr, cy + rr), fill=A("sky5", a))
    rr = sun["r"]
    d.ellipse(box(cx - rr, cy - rr, cx + rr, cy + rr), fill=pal["sky5"])

    # ---------------------------------------------------------------- clouds
    def cloud(bumps, top_c, bot_c, rim_c, rim_w, shade_c=None, shade_w=0, alpha=1.0, flat=None, rect=None, ovals=None):
        xs = [b[0] - b[2] * (ovals or 1.0) for b in bumps] + [b[0] + b[2] * (ovals or 1.0) for b in bumps]
        ys_ = [b[1] - b[2] for b in bumps] + [b[1] + b[2] for b in bumps]
        x0, x1 = min(xs) - 4, max(xs) + 4
        y0, y1 = min(ys_) - 4, (flat if flat else max(ys_ + ([rect[1] + (rect[2] - rect[0]) * 0.9] if rect else []))) + 4
        bx = (int(x0 * K), int(y0 * K), int(x1 * K) + 1, int(y1 * K) + 1)
        sz = (bx[2] - bx[0], bx[3] - bx[1])
        m = Image.new("L", sz, 0)
        md = ImageDraw.Draw(m)
        for bxx, byy, br in bumps:
            ex = br * (ovals or 1.0)
            md.ellipse([(bxx - ex) * K - bx[0], (byy - br) * K - bx[1], (bxx + ex) * K - bx[0], (byy + br) * K - bx[1]], fill=255)
        if rect:                                         # body: a wide ellipse (curved flanks, no straight seams)
            md.ellipse([rect[0] * K - bx[0], rect[1] * K - bx[1], rect[2] * K - bx[0], rect[1] * K - bx[1] + (rect[2] - rect[0]) * K * 0.9], fill=255)
        if flat:
            md.rectangle([0, flat * K - bx[1], sz[0], sz[1]], fill=0)
        # vertical gradient body
        t = np.linspace(0, 1, sz[1], dtype=np.float32)[:, None]
        body = (np.array(top_c, np.float32) * (1 - t) + np.array(bot_c, np.float32) * t)
        body = np.repeat(body[:, None, :], sz[0], axis=1).astype(np.uint8)
        layer = Image.fromarray(body, "RGB")
        if shade_c and shade_w:
            up = Image.new("L", sz, 0); up.paste(m, (0, -int(shade_w * K)))
            sh = ImageChops.subtract(m, up)
            layer.paste(shade_c, (0, 0), sh)
        dn = Image.new("L", sz, 0); dn.paste(m, (0, int(rim_w * K)))
        rim = ImageChops.subtract(m, dn)
        layer.paste(rim_c, (0, 0), rim)
        if alpha < 1:
            m = m.point(lambda v: int(v * alpha))
        img.paste(layer, bx[:2], m)

    def bank(x0, x1, top, base, rmin, rmax, seed, **kw):
        r = np.random.default_rng(seed)
        bumps, x = [], x0
        while x < x1 + rmax:
            br = r.uniform(rmin, rmax)
            bumps.append((x, top + (rmax - br) * r.uniform(0.6, 1.2) + br, br))
            x += br * r.uniform(0.75, 1.1)
        for k in (1, 2, 3):                              # body: stacked rows of bigger lobes (organic flanks, no seams)
            xx = x0 + rmax * (0.5 * (k % 2))
            while xx < x1 + rmax * 0.2:
                bumps.append((xx, top + rmax * (0.9 + 1.0 * k), rmax * 1.15))
                xx += rmax * 1.1
        cloud(bumps, flat=base, **kw)

    pc = p["clouds"]
    # thin lit wisps in the violet-rose band (layered soft bands)
    for wsp in pc.get("wisps", []):
        x0, y0, w, h = wsp
        bumps = [(x0 + w * f, y0 + h * 0.5 + (1 - math.sin(math.pi * f)) * h * 0.25, h * (0.5 + 0.5 * math.sin(math.pi * f)))
                 for f in np.linspace(0.12, 0.88, 5)]
        cloud(bumps, pal["cloud_lit2"], pal["sky2"], pal["cloud_lit1"], 2.0, alpha=0.5, ovals=3.2)
    # far horizon bank
    bank(-40, 1120, pc["far_top"], pc["far_base"], 14, 34, 3, top_c=pal["cloud_lit0"], bot_c=pal["cloud_lit1"],
         rim_c=pal["sky5"], rim_w=2.5)

    # ---------------------------------------------------------------- mid clouds (beside + behind the ballast)
    for cl in pc.get("mid", []):
        bank(cl["x0"], cl["x1"], cl["top"], cl["base"], cl["rmin"], cl["rmax"], cl["seed"], top_c=pal["cloud_lit1"],
             bot_c=pal["cloud_lit2"], rim_c=pal["cloud_lit0"], rim_w=3, shade_c=pal["cloud_shadow0"], shade_w=0)

    def hero():                                          # the island, its city + dome, and the ballast (hide_hero skips it: hero-share measure)
        nonlocal d
        # ---------------------------------------------------------------- island
        isl = p["island"]
        icx, dy, rx, ry, rim_h = isl["cx"], isl["deck_y"], isl["rx"], isl["ry"], isl["rim"]
        tip = isl["tip"]
        rock = [(icx - rx + 4, dy + 22)] + [tuple(q) for q in isl["rock"]] + [(icx + rx - 4, dy + 22)]
        d.polygon(P(rock), fill=pal["island1"])
        for f in isl["facets"]:
            d.polygon(P(f["pts"]), fill=pal[f["c"]])
        # backlight: warm rim on the rock's silhouette
        d.line(P(rock[1:-1]), fill=A("cloud_lit1", 0.9), width=int(2.4 * K), joint="curve")
        # deck rim band + deck top
        d.ellipse(box(icx - rx, dy + rim_h - ry, icx + rx, dy + rim_h + ry), fill=pal["sky1"])
        d.rectangle(box(icx - rx, dy, icx + rx, dy + rim_h), fill=pal["sky1"])
        d.arc(box(icx - rx, dy + rim_h - ry, icx + rx, dy + rim_h + ry), 0, 180, fill=pal["cloud_shadow0"], width=int(2 * K))
        # rim lights along the band
        for i in range(23):
            t = -0.92 + i * (1.84 / 22)
            x = icx + rx * t
            y = dy + rim_h * 0.55 + ry * math.sqrt(max(0, 1 - t * t))
            d.ellipse(box(x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=A("window", 0.85))
        d.ellipse(box(icx - rx, dy - ry, icx + rx, dy + ry), fill=pal["plate"])
        d.arc(box(icx - rx, dy - ry, icx + rx, dy + ry), 180, 360, fill=pal["sky2"], width=int(2 * K))

        # city: two rows of blocks inside the dome
        drx, dry = isl["dome_rx"], isl["dome_ry"]

        def hmax(x, base):
            u = (x - icx) / drx
            return 0 if abs(u) >= 1 else dry * math.sqrt(1 - u * u) * 0.86 - (dy - base)

        r2 = np.random.default_rng(int(p.get("seed", 1)) + 7)

        def block(x, w, base, h, face, side, lit=0.55, spire=False, sign=0):
            d.polygon(P([(x + w, base), (x + w + w * 0.28, base - 8), (x + w + w * 0.28, base - h - 8), (x + w, base - h)]), fill=pal[side])
            d.rectangle(box(x, base - h, x + w, base), fill=pal[face])
            d.polygon(P([(x, base - h), (x + w, base - h), (x + w + w * 0.28, base - h - 8), (x + w * 0.28, base - h - 8)]), fill=pal["cloud_shadow0"])
            cols = max(1, int((w - 6) // 9))
            for row in range(int((h - 12) // 13)):
                for c in range(cols):
                    wx = x + 5 + c * 9
                    wy = base - h + 9 + row * 13
                    if r2.random() < lit and wy > base - h + sign:
                        d.rectangle(box(wx, wy, wx + 4, wy + 6.5), fill=pal["window"])
            if spire:
                d.line(P([(x + w / 2, base - h), (x + w / 2, base - h - spire)]), fill=pal["rim"], width=int(2.2 * K))
                sx, sy_ = x + w / 2, base - h - spire
                d.ellipse(box(sx - 4, sy_ - 4, sx + 4, sy_ + 4), fill=pal["window"])

        for row in isl["city"]:
            base = row["base"]
            for blk in row["blocks"]:
                bx_, bw, frac, face, side = blk[:5]
                h = max(18, hmax(bx_ + bw / 2, base) * frac)
                block(bx_, bw, base, h, face, side, lit=blk[5] if len(blk) > 5 else row.get("lit", 0.55),
                      spire=row.get("spire", {}).get(str(bx_), False), sign=blk[6] if len(blk) > 6 else 0)
                anchors.setdefault("blocks", []).append([bx_, round(base - h, 1), bw, round(base, 1)])
        # gardens + trees (mint, tiny)
        for gx, gy, gw, gh in isl.get("gardens", []):
            d.ellipse(box(gx - gw, gy - gh, gx + gw, gy + gh), fill=pal["green"])
        for tx, ty, tr in isl.get("trees", []):
            d.line(P([(tx, ty), (tx, ty - tr * 1.2)]), fill=pal["island1"], width=int(2 * K))
            d.ellipse(box(tx - tr, ty - tr * 2.6, tx + tr, ty - tr * 0.6), fill=pal["green"])

        # glass dome
        dome = box(icx - drx, dy - dry, icx + drx, dy + dry)
        m = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(m)
        md.pieslice(dome, 180, 360, fill=int(0.10 * 255))
        inner = box(icx - drx + 16, dy - dry + 16, icx + drx - 16, dy + dry - 16)
        md.pieslice(dome, 180, 360, fill=int(0.22 * 255))
        md.pieslice(inner, 180, 360, fill=int(0.08 * 255))
        img.paste(pal["glass"], (0, 0), m)
        del m
        d = ImageDraw.Draw(img, "RGBA")
        d.arc(dome, 180, 360, fill=pal["rim"], width=int(3 * K))
        d.arc(box(icx - drx + 22, dy - dry + 22, icx + drx - 22, dy + dry - 22), 205, 248, fill=A("glass", 0.55), width=int(9 * K))
        d.arc(box(icx - drx + 44, dy - dry + 44, icx + drx - 44, dy + dry - 44), 210, 228, fill=A("glass", 0.35), width=int(4 * K))
        d.arc(box(icx - drx, dy - ry * 0.9, icx + drx, dy + ry * 0.9), 0, 180, fill=A("rim", 0.9), width=int(2.5 * K))
        if isl.get("mast"):                                # the island's flag: a mast through the dome apex, pennant at its tip
            ms = isl["mast"]
            ax, ay = icx, dy - dry
            y_base = min((b[1] for b in anchors.get("blocks", [])), default=ay + 30)    # the mast stands on the tallest tower
            d.line(P([(ax, y_base), (ax, ms["top"] + 4)]), fill=pal["glass"], width=int(3.4 * K))
            d.ellipse(box(ax - 9, ay - 4, ax + 9, ay + 4), fill=pal["rim"])
            d.ellipse(box(ax - 4, ms["top"], ax + 4, ms["top"] + 8), fill=pal["glass"])
            fw, fh = ms.get("flag_w", 56), ms.get("flag_h", 30)
            d.polygon(P([(ax + 1.7, ms["top"] + 6), (ax + 1.7 + fw, ms["top"] + 6 + fh / 2), (ax + 1.7, ms["top"] + 6 + fh)]), fill=pal["window"])
            anchors["mast"] = [ax, ms["top"]]

        # ---------------------------------------------------------------- ballast
        def rot(pts, c, deg):
            a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
            return [(c[0] + (u - c[0]) * ca - (v - c[1]) * sa, c[1] + (u - c[0]) * sa + (v - c[1]) * ca) for u, v in pts]

        def ingot(x, top, y, s, c_top, c_face, c_end):
            d.polygon(P([(x - 30 * s, top + 6 * s), (x + 30 * s, top + 6 * s), (x + 40 * s, top + 24 * s), (x - 40 * s, top + 24 * s)]), fill=pal[c_top])
            d.polygon(P([(x - 40 * s, top + 24 * s), (x + 40 * s, top + 24 * s), (x + 48 * s, top + 24 * s + (y + 26 - top - 24) * s),
                         (x - 48 * s, top + 24 * s + (y + 26 - top - 24) * s)]), fill=pal[c_face])
            d.polygon(P([(x + 40 * s, top + 24 * s), (x + 30 * s, top + 6 * s), (x + 36 * s, top + 6 * s), (x + 54 * s, top + 24 * s + (y + 20 - top - 24) * s),
                         (x + 48 * s, top + 24 * s + (y + 26 - top - 24) * s)]), fill=pal[c_end])

        for b in p["ballast"]:
            x, y = b["at"]
            top = y - b.get("h", 40) / 2
            T[:] = [x, y, float(b.get("s", 1.0))]
            if b.get("anchor"):
                ax, ay = b["anchor"]
                tx, ty = tf(*b.get("tie", (x, top)))
                d.line([(ax * K, ay * K), (tx, ty)], fill=A("rope", 0.95), width=int(2.8 * K))
            k = b["kind"]
            if k == "stamp":                                   # rubber stamp: knob, neck, block
                d.ellipse(box(x - 14, top - 2, x + 14, top + 26), fill=pal["island1"])
                d.arc(box(x - 14, top - 2, x + 14, top + 26), 200, 290, fill=pal["cloud_shadow0"], width=int(2 * K))
                d.rectangle(box(x - 7, top + 22, x + 7, top + 36), fill=pal["island0"])
                d.rounded_rectangle(box(x - 48, top + 34, x + 48, y + 40), radius=6 * K, fill=pal["island1"])
                d.rectangle(box(x - 48, y + 33, x + 48, y + 40), fill=pal["island0"])
                d.line(P([(x - 42, top + 36), (x + 42, top + 36)]), fill=pal["cloud_shadow0"], width=int(2 * K))
            elif k == "drop":                                  # oil drop with a flare flame on its tip
                r = b.get("r", 32)
                cyd = y + 10
                tipy = cyd - r * 2.05
                fl = b.get("flare", 30)
                if fl:
                    d.polygon(P([(x, tipy - fl), (x + 11, tipy - fl * 0.35), (x + 7, tipy + 2), (x - 7, tipy + 2), (x - 12, tipy - fl * 0.45)]), fill=pal["counter"])
                    d.polygon(P([(x + 1, tipy - fl * 0.62), (x + 6, tipy - fl * 0.2), (x, tipy + 2), (x - 6, tipy - fl * 0.25)]), fill=pal["window"])
                d.polygon(P([(x, tipy), (x + r * 0.86, cyd - r * 0.5), (x - r * 0.86, cyd - r * 0.5)]), fill=pal["oil"])
                d.ellipse(box(x - r, cyd - r, x + r, cyd + r), fill=pal["oil"])
                d.arc(box(x - r + 5, cyd - r + 5, x + r - 5, cyd + r - 5), 150, 215, fill=A("glass", 0.5), width=int(4 * K))
                d.arc(box(x - r, cyd - r, x + r, cyd + r), 300, 30, fill=pal["cloud_shadow0"], width=int(2 * K))
                d.line(P([(x, tipy), (x - r * 0.86, cyd - r * 0.5)]), fill=A("rope", 0.6), width=int(1.6 * K))
                d.line(P([(x, tipy), (x + r * 0.86, cyd - r * 0.5)]), fill=A("rope", 0.6), width=int(1.6 * K))
                d.arc(box(x - r, cyd - r, x + r, cyd + r), -30, 210, fill=A("rope", 0.6), width=int(1.6 * K))
                if b.get("arrow"):                         # price climbing: an up-chevron on the drop
                    d.line(P([(x, cyd + 14), (x, cyd - 14)]), fill=pal["counter"], width=int(4 * K))
                    d.line(P([(x - 11, cyd - 3), (x, cyd - 15), (x + 11, cyd - 3)]), fill=pal["counter"], width=int(4 * K), joint="curve")
            elif k == "ingots":                                # gold bar + a smaller silver bar hung under it
                ingot(x, top, y, 1.0, "gold_top", "gold", "gold_end")
                sx, sy0 = b.get("silver", [x + 14, y + 40])
                d.line(P([(x, y + 26), (sx, sy0 - 4)]), fill=A("rope", 0.85), width=int(2 * K))
                ingot(sx, sy0 - 4, sy0 + 10, 0.62, "silver_top", "silver", "silver_end")
                d.line(P([(x - 24, top + 6), (x, top - 2), (x + 24, top + 6)]), fill=A("rope", 0.85), width=int(2 * K))
            if b.get("bounce"):                            # bounce: motion arcs beside the bars
                for side in (-1, 1):
                    cxm = x + side * 64
                    d.arc(box(cxm - 12, y - 6, cxm + 12, y + 18), 300 if side > 0 else 120, 60 if side > 0 else 240, fill=A("rope", 0.8), width=int(2.2 * K))
                    d.arc(box(cxm - 6 + side * 10, y - 14, cxm + 18 + side * 10, y + 26), 300 if side > 0 else 120, 60 if side > 0 else 240, fill=A("rope", 0.55), width=int(2 * K))
            elif k == "tag":                                   # price tag with a hole, drifting (rotated), loose string
                tw, th = b.get("w", 64), b.get("h", 92)
                c = (x, top + 18)
                pts = rot([(x, top), (x + tw / 2, top + 22), (x + tw / 2, top + th), (x - tw / 2, top + th), (x - tw / 2, top + 22)], c, b.get("rot", 0))
                d.polygon(P(pts), fill=pal["island1"])
                d.line(P([pts[1], pts[2]]), fill=pal["cloud_shadow0"], width=int(2 * K))
                hc = rot([(x, top + 19)], c, b.get("rot", 0))[0]
                d.ellipse(box(hc[0] - 5, hc[1] - 5, hc[0] + 5, hc[1] + 5), fill=pal["rope"])
                if b.get("string"):
                    d.line(P([hc] + [tuple(q) for q in b["string"]]), fill=A("rope", 0.7), width=int(1.8 * K), joint="curve")


    if not p.get("hide_hero"):
        hero()

    T[:] = [0.0, 0.0, 1.0]
    if p.get("ceiling"):                                 # a glass ceiling across the frame (the level the hero can't pass)
        c = p["ceiling"]
        d.rectangle(box(-4, c["y0"], ctx.W / ctx.scale + 4, c["y1"]), fill=A("glass", c.get("alpha", 0.16)))
        d.line(P([(-4, c["y0"]), (ctx.W / ctx.scale + 4, c["y0"])]), fill=A("rim", 0.75), width=int(2 * K))
        d.line(P([(-4, c["y1"]), (ctx.W / ctx.scale + 4, c["y1"])]), fill=A("rim", 0.95), width=int(2.6 * K))
        for gx in c.get("glints", []):
            d.line(P([(gx, c["y1"] - 2), (gx + 10, c["y0"] + 2)]), fill=A("glass", 0.45), width=int(2 * K))
            d.line(P([(gx + 8, c["y1"] - 2), (gx + 14, c["y0"] + 5)]), fill=A("glass", 0.3), width=int(1.4 * K))
        if c.get("gap_x") and anchors.get("mast"):        # gap bracket between the flag tip and the ceiling
            gx, top = anchors["mast"][0] + c["gap_x"], anchors["mast"][1]
            d.line(P([(gx, c["y1"] + 2), (gx, top + 4)]), fill=pal["rim"], width=int(2 * K))
            d.line(P([(gx - 6, c["y1"] + 2), (gx + 6, c["y1"] + 2)]), fill=pal["rim"], width=int(2 * K))
            d.line(P([(gx - 6, top + 4), (gx + 6, top + 4)]), fill=pal["rim"], width=int(2 * K))
        anchors["ceiling"] = [c["y0"], c["y1"]]
    T[:] = [0.0, 0.0, 1.0]

    # ---------------------------------------------------------------- front bank (dark, lit rim)
    for cl in pc.get("front", []):
        bank(cl["x0"], cl["x1"], cl["top"], 1500, cl["rmin"], cl["rmax"], cl["seed"], top_c=pal["cloud_shadow1"],
             bot_c=pal["cloud_shadow2"], rim_c=pal["cloud_lit2"], rim_w=3)

    # ---------------------------------------------------------------- down to device size + neutral grain
    out = img.resize((ctx.W, ctx.H), Image.LANCZOS)
    arr = np.asarray(out).astype(np.float32)
    amp = float(p.get("grain", 3))
    if amp:
        n = np.random.default_rng(int(p.get("seed", 1)) + 99).normal(0, amp, (ctx.H, ctx.W, 1)).astype(np.float32)
        arr = arr + n
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
    if not p.get("hide_hero") and p.get("ballast"):
        import json
        ctx.out("anchors.json").write_text(json.dumps(anchors))
