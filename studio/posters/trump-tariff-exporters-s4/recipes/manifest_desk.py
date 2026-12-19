"""manifest-desk — a white watch-list sheet lying on lit paper (soft cast shadow, its own gentle light), with small sector
stamps (shrimp, flask, solar panel, gear) drawn as shapes and printed as a red-ink halftone, lit from the top-left.
params  paper sheet ink  rect [x0,y0,x1,y1] (CSS)  shadow [dx,dy,blur,alpha]  icons [{kind,x,y,size}] (CSS)  pitch  seed  out"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import _inkkit as K


def icon(kind, n):
    """density map n×n (0..1) of one sector stamp"""
    m = Image.new("L", (n, n), 0); d = ImageDraw.Draw(m)
    u = n / 100.0
    if kind == "shrimp":
        # a curled, tapering crescent body (head thick → tail thin), notched shell plates, a fanned tail, a rostrum and feelers
        c, R = (52 * u, 52 * u), 30 * u
        ang = [math.radians(195 + i * 2.2) for i in range(101)]          # 195° → 415°
        wid = [(16 - 12 * (i / 100) ** 1.2) * u for i in range(101)]
        outer = [(c[0] + (R + w) * math.cos(t), c[1] + (R + w) * math.sin(t)) for t, w in zip(ang, wid)]
        inner = [(c[0] + (R - w * 0.8) * math.cos(t), c[1] + (R - w * 0.8) * math.sin(t)) for t, w in zip(ang, wid)]
        d.polygon(outer + inner[::-1], fill=255)
        for i in range(14, 92, 13):                                      # shell plates: thin cuts across the body
            t, w = ang[i], wid[i]
            d.line([c[0] + (R - w * 0.5) * math.cos(t), c[1] + (R - w * 0.5) * math.sin(t),
                    c[0] + (R + w + 2 * u) * math.cos(t - 0.06), c[1] + (R + w + 2 * u) * math.sin(t - 0.06)], fill=0, width=max(2, int(1.6 * u)))
        tx, ty = outer[-1][0] * 0.5 + inner[-1][0] * 0.5, outer[-1][1] * 0.5 + inner[-1][1] * 0.5
        d.polygon([(tx, ty), (tx - 18 * u, ty + 12 * u), (tx - 6 * u, ty + 4 * u)], fill=255)
        d.polygon([(tx, ty), (tx - 12 * u, ty + 20 * u), (tx - 2 * u, ty + 8 * u)], fill=255)
        hx, hy = c[0] + R * math.cos(ang[0]), c[1] + R * math.sin(ang[0])
        d.polygon([(hx - 12 * u, hy - 4 * u), (hx - 26 * u, hy + 10 * u), (hx - 8 * u, hy + 8 * u)], fill=255)   # rostrum
        d.line([hx - 10 * u, hy - 2 * u, hx - 30 * u, hy - 42 * u], fill=255, width=max(2, int(1.8 * u)))       # feelers
        d.line([hx - 4 * u, hy - 8 * u, hx + 10 * u, hy - 48 * u], fill=255, width=max(2, int(1.8 * u)))
        for i in range(10, 70, 12):                                       # legs under the curl
            t = ang[i]
            d.line([c[0] + (R - wid[i] * 0.7) * math.cos(t), c[1] + (R - wid[i] * 0.7) * math.sin(t),
                    c[0] + (R - wid[i] - 8 * u) * math.cos(t + 0.12), c[1] + (R - wid[i] - 8 * u) * math.sin(t + 0.12)], fill=255, width=max(2, int(2 * u)))
    elif kind == "flask":
        d.rectangle([40 * u, 4 * u, 60 * u, 36 * u], fill=255)
        d.rectangle([34 * u, 2 * u, 66 * u, 9 * u], fill=255)
        d.polygon([(40 * u, 34 * u), (60 * u, 34 * u), (92 * u, 94 * u), (8 * u, 94 * u)], fill=255)
        for cx, cy, r in ((44, 72, 5), (58, 62, 3.5), (52, 82, 4)):
            d.ellipse([(cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u], fill=0)
        d.line([24 * u, 56 * u, 76 * u, 56 * u], fill=0, width=max(2, int(2.5 * u)))
    elif kind == "solar":
        d.ellipse([70 * u, 2 * u, 94 * u, 26 * u], fill=255)
        d.polygon([(18 * u, 34 * u), (86 * u, 34 * u), (98 * u, 84 * u), (2 * u, 84 * u)], fill=255)
        for i in range(1, 4):
            t = i / 4
            d.line([(18 + 68 * t) * u, 34 * u, (2 + 96 * t) * u, 84 * u], fill=0, width=max(2, int(2.4 * u)))
        for t in (1 / 3, 2 / 3):
            y = 34 + 50 * t; xl = 18 - 16 * t; xr = 86 + 12 * t
            d.line([xl * u, y * u, xr * u, y * u], fill=0, width=max(2, int(2.4 * u)))
        d.rectangle([46 * u, 84 * u, 54 * u, 98 * u], fill=255)
    elif kind == "gear":
        c = 50 * u
        for k in range(8):
            t = k * math.pi / 4; ct, st = math.cos(t), math.sin(t)
            pts = [(-7, 30), (7, 30), (7, 47), (-7, 47)]
            d.polygon([(c + (px * ct - py * st) * u, c + (px * st + py * ct) * u) for px, py in pts], fill=255)
        d.ellipse([c - 36 * u, c - 36 * u, c + 36 * u, c + 36 * u], fill=255)
        d.ellipse([c - 13 * u, c - 13 * u, c + 13 * u, c + 13 * u], fill=0)
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    return a * (1.0 - 0.32 * np.clip((x + y) / 2, 0, 1))          # lit from the top-left: lighter dots toward the light


def build(p, ctx):
    s, W, H = ctx.scale, ctx.W, ctx.H
    img = K.lit_paper(ctx, p["paper"], light=(0.05, 0.02), fall=p.get("fall", 0.2), seed=p.get("seed", 21))
    x0, y0, x1, y1 = (int(v * s) for v in p["rect"])
    dx, dy, bl, al = p.get("shadow", [10, 18, 22, 0.2])
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rectangle([x0 + dx * s, y0 + dy * s, x1 + dx * s, y1 + dy * s], fill=255)
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(bl * s))).astype(np.float32) / 255
    img = img * (1 - al * sh)[..., None]
    sheet = K.lit_paper(ctx, p["sheet"], light=(0.1, 0.3), fall=0.06, cloud=0.01, fibre=0.008, grain=2.0, seed=22)
    inside = np.zeros((H, W), np.float32); inside[y0:y1, x0:x1] = 1
    img = img * (1 - inside[..., None]) + sheet * inside[..., None]
    D = np.zeros((H, W), np.float32)
    for ic in p["icons"]:
        n = int(ic["size"] * s); ix, iy = int(ic["x"] * s), int(ic["y"] * s)
        D[iy:iy + n, ix:ix + n] = np.maximum(D[iy:iy + n, ix:ix + n], icon(ic["kind"], n))
    img = K.ink(img, K.screen(D, p.get("pitch", 2.6) * s, 15, rmax=p.get("rmax", 0.62)), p["ink"])
    K.save(img, ctx.out(p["out"]))
