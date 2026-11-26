"""bruised-split — a split page: lit white on the left (the calm read), a warm paper slab on the right (the worried read)
lying a touch above it (soft shadow on its left edge), with a halftone bruise printed into the slab: an irregular red-ink
blotch with a darker shadow-ink core.
params  paper slab ink shadow  rect [x0,y0,x1,y1] (CSS, may bleed)  bruise [cx,cy,rx,ry] (CSS)  pitch  seed  out"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import _inkkit as K
from poster_recipes._common import fbm


def build(p, ctx):
    s, W, H = ctx.scale, ctx.W, ctx.H
    rng = np.random.default_rng(p.get("seed", 31))
    img = K.lit_paper(ctx, p["paper"], light=(0.05, 0.05), fall=p.get("fall", 0.2), seed=p.get("seed", 31))
    x0, y0, x1, y1 = (int(v * s) for v in p["rect"])
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rectangle([x0 - 8 * s, y0 + 10 * s, x1, y1 + 14 * s], fill=255)
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(18 * s))).astype(np.float32) / 255
    img = img * (1 - 0.2 * sh)[..., None]
    slab = K.lit_paper(ctx, p["slab"], light=(0.55, 0.3), fall=0.12, cloud=0.03, seed=32)
    m = np.zeros((H, W), np.float32); m[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = 1
    img = img * (1 - m[..., None]) + slab * m[..., None]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy, rx, ry = (v * s for v in p["bruise"])
    r = np.hypot((x - cx) / rx, (y - cy) / ry)
    n = fbm(rng, W, H, 140)
    r = r * (0.86 + 0.28 * n)                                   # ragged edge
    D = np.clip(1 - r ** 1.4, 0, 1) * m
    pitch = p.get("pitch", 3.2) * s
    img = K.ink(img, K.screen(D * 0.95, pitch, 15), p["ink"])
    img = K.ink(img, K.screen(np.clip((D - 0.45) / 0.55, 0, 1) * 0.6, pitch * 1.1, 75), p["shadow"], 0.9)
    K.save(img, ctx.out(p["out"]))
