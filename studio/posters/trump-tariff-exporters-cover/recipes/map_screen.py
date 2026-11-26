"""map-screen — an SVG map (m/l/z paths, e.g. @svg-maps) printed as a second-colour two-pass screen: the whole outline is
filled (never cropped or altered), a soft light-to-shadow tone runs across it, mid ink screen + deep ink screen at two angles,
a thin deep-ink edge. Optional `bars`: rounded rectangles (CSS px) screened the same way (a marionette crossbar).
Writes `anchors_out` (JSON, CSS px) = the centroid of each listed region id, for strings/knots drawn in the page.

params
  svg "assets/india-map.svg"   box [x, y, w, h] CSS (fit, aspect kept, centred)   anchors ["jk", "gj", …]  anchors_out "map-anchors.json"
  tone {top: 0.30, bottom: 0.62, light: [0.3, 0.2], noise: 0.10}    edge 1.4 (CSS px deep-ink rim)
  mid {color, angle, pitch, from, to}   deep {color, angle, pitch, from, to, offset}   bars [{x,y,w,h,r,tone}]   seed 13  out "map.png"
"""
import json, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from poster_recipes._common import hex_rgb, smooth, fbm

NUM = re.compile(r"[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?")


def subpaths(d):
    toks = NUM.findall(d); i, cmd = 0, None
    cur = start = (0.0, 0.0); polys, pts = [], []
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "zZ":
                if pts: polys.append(pts)
                pts, cur, cmd = [], start, None
            continue
        x, y = float(toks[i]), float(toks[i + 1]); i += 2
        if cmd in ("m", "M"):
            cur = (cur[0] + x, cur[1] + y) if cmd == "m" else (x, y)
            if pts: polys.append(pts)
            pts, start = [cur], cur
            cmd = "l" if cmd == "m" else "L"
        elif cmd == "l":
            cur = (cur[0] + x, cur[1] + y); pts.append(cur)
        elif cmd == "L":
            cur = (x, y); pts.append(cur)
    if pts: polys.append(pts)
    return polys


def screen(X, Y, pitch, angle, cov):
    th = np.deg2rad(angle)
    u = X * np.cos(th) + Y * np.sin(th); v = -X * np.sin(th) + Y * np.cos(th)
    f = (np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 2
    ink = np.clip((f - (1 - 2 * np.clip(cov, 0, 1))) / (np.pi / pitch * 1.1) + 0.5, 0, 1)
    ink[cov <= 0.004] = 0
    return ink


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 13))
    txt = ctx.path(p["svg"]).read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', txt).group(1).split()]
    paths = re.findall(r'<path[^>]*?id="(\w+)"[^>]*?\bd="([^"]*)"', txt, re.S)
    bx, by, bw, bh = p["box"]
    k = min(bw / vb[2], bh / vb[3])
    ox, oy = bx + (bw - vb[2] * k) / 2 - vb[0] * k, by + (bh - vb[3] * k) / 2 - vb[1] * k
    m = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(m)
    anchors = {}
    for pid, d in paths:
        allp = []
        for poly in subpaths(d):
            q = [((ox + x * k) * s, (oy + y * k) * s) for x, y in poly]
            if len(q) > 2:
                dr.polygon(q, fill=255, outline=255); allp += q
        if pid in p.get("anchors", []) and allp:
            a = np.array(allp); anchors[pid] = [round(float(a[:, 0].mean()) / s, 1), round(float(a[:, 1].mean()) / s, 1)]
    for b in p.get("bars", []):
        dr.rounded_rectangle([b["x"] * s, b["y"] * s, (b["x"] + b["w"]) * s, (b["y"] + b["h"]) * s], radius=b.get("r", 4) * s, fill=255)
    A = np.asarray(m.filter(ImageFilter.GaussianBlur(0.6 * s))).astype(np.float32) / 255
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    tn = p.get("tone", {})
    gy = np.clip((Y / s - by) / bh, 0, 1)
    gx = np.clip((X / s - bx) / bw, 0, 1)
    tone = tn.get("top", 0.30) + (tn.get("bottom", 0.62) - tn.get("top", 0.30)) * gy + 0.12 * gx
    tone += (fbm(rng, W, H, 120) - 0.5) * 2 * tn.get("noise", 0.10)
    for b in p.get("bars", []):
        inside = (X / s >= b["x"]) & (X / s <= b["x"] + b["w"]) & (Y / s >= b["y"]) & (Y / s <= b["y"] + b["h"])
        tone = np.where(inside, b.get("tone", 0.55) + 0.25 * (Y / s - b["y"]) / max(b["h"], 1), tone)
    # rim: a thin deep edge inside the outline
    er = np.asarray(m.filter(ImageFilter.MinFilter(2 * int(p.get("edge", 1.4) * s) + 1))).astype(np.float32) / 255
    rim = np.clip(A - er, 0, 1)
    md, dp = p["mid"], p["deep"]
    cm = smooth((tone - md["from"]) / (md["to"] - md["from"]))
    cd = smooth((tone - dp["from"]) / (dp["to"] - dp["from"]))
    im_ = screen(X, Y, md["pitch"] * s, md["angle"], cm) * A
    ox2, oy2 = dp.get("offset", [0.6, 0.4])
    id_ = np.maximum(screen(X - ox2 * s, Y - oy2 * s, dp["pitch"] * s, dp["angle"], cd) * A, rim)
    mc, dc = hex_rgb(md["color"]), hex_rgb(dp["color"])
    col = dc[None, None] * id_[..., None] + mc[None, None] * im_[..., None] * (1 - id_[..., None])
    Aall = id_ + im_ * (1 - id_)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(col / np.maximum(Aall, 1e-6)[..., None], 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(Aall * 255, 0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
    if p.get("anchors_out"):
        ctx.out(p["anchors_out"]).write_text(json.dumps({"anchors": anchors, "box": [ox + vb[0] * k, oy + vb[1] * k, vb[2] * k, vb[3] * k]}) + "\n")
