"""punched-ticket — a warm paper ticket lying on lit white paper: soft cast shadow, two half-moon notches punched at the
tear line, a row of perforation holes (ground shows through), and a heat seal printed in red-ink halftone (a radial disc,
rings and rays) in its stub corner.
params  paper ticket ink shadow  rect [x0,y0,x1,y1]  tear y  notch r  seal [cx,cy,r]  pitch  seed  out   (CSS px)"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import _inkkit as K


def build(p, ctx):
    s, W, H = ctx.scale, ctx.W, ctx.H
    ground = K.lit_paper(ctx, p["paper"], light=(0.9, 0.04), fall=p.get("fall", 0.22), seed=p.get("seed", 41))
    x0, y0, x1, y1 = (v * s for v in p["rect"]); ty = p["tear"] * s; nr = p.get("notch", 22) * s
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([x0, y0, x1, y1], radius=10 * s, fill=255)
    for cx in (x0, x1):
        d.ellipse([cx - nr, ty - nr, cx + nr, ty + nr], fill=0)
    hx = x0 + nr * 2.2
    while hx < x1 - nr * 2:
        d.ellipse([hx - 3.2 * s, ty - 3.2 * s, hx + 3.2 * s, ty + 3.2 * s], fill=0); hx += 15 * s
    sh = np.asarray(m.filter(ImageFilter.GaussianBlur(20 * s)).transform((W, H), Image.AFFINE, (1, 0, -8 * s, 0, 1, -16 * s))).astype(np.float32) / 255
    ground = ground * (1 - 0.24 * sh)[..., None]
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
    tk = K.lit_paper(ctx, p["ticket"], light=(0.2, 0.3), fall=0.1, cloud=0.025, seed=42)
    img = ground * (1 - a[..., None]) + tk * a[..., None]
    # heat seal: halftone disc (dense core) + rings + rays, drawn as one density map
    cx, cy, r = (v * s for v in p["seal"])
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.hypot(x - cx, y - cy) / r
    D = np.clip(1 - rr / 0.42, 0, 1) ** 0.6
    sm = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sm)
    for k, rad in ((1.0, 1.0), (0.88, 0.88)):
        sd.ellipse([cx - rad * r, cy - rad * r, cx + rad * r, cy + rad * r], outline=255, width=int(2.2 * s))
    for i in range(16):
        t = i * math.pi / 8; r1 = 0.5 * r; r2 = (0.7 if i % 2 else 0.78) * r
        sd.line([cx + r1 * math.cos(t), cy + r1 * math.sin(t), cx + r2 * math.cos(t), cy + r2 * math.sin(t)], fill=255, width=int(3 * s))
    lines = np.asarray(sm).astype(np.float32) / 255
    img = K.ink(img, K.screen(D * a, p.get("pitch", 2.6) * s, 15), p["ink"])
    img = K.ink(img, lines * a, p["ink"])
    img = K.ink(img, K.screen(np.clip(D - 0.55, 0, 1) * a, p.get("pitch", 2.6) * s * 1.1, 75), p["shadow"], 0.85)
    K.save(img, ctx.out(p["out"]))
