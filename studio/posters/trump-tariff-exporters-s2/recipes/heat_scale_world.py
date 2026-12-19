"""heat-scale-world — lit white paper + a horizontal heat scale printed as a red-ink halftone bar whose dot density climbs
with the rate (cool end sparse, hot end solid, a second shadow-ink pass at the very hot end), heat shimmer rising off the
hot end, and a faint warm glow behind it.
params  paper ink shadow  bar [x0,y0,x1,y1] (CSS)  vmin vmax  glow [x,y,r] (CSS)  glowA  pitch (CSS)  seed  out"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import _inkkit as K


def build(p, ctx):
    s, W, H = ctx.scale, ctx.W, ctx.H
    img = K.lit_paper(ctx, p["paper"], light=(0.1, 0.05), fall=p.get("fall", 0.15), seed=p.get("seed", 11))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    gx, gy, gr = (v * s for v in p["glow"])
    g = np.exp(-((x - gx) ** 2 + (y - gy) ** 2) / (2 * gr ** 2))
    img = K.tint(img, p["ink"], g * p.get("glowA", 0.08))
    x0, y0, x1, y1 = (v * s for v in p["bar"])
    t = np.clip((x - x0) / (x1 - x0), 0, 1)
    inbar = ((x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)).astype(np.float32)
    D = inbar * (0.05 + 0.95 * t ** 1.7)
    # heat shimmer rising from the hot end (fades upward, wavers)
    up = np.clip((y0 - y) / (p.get("shimmer", 150) * s), 0, 1)
    waver = 0.5 + 0.5 * np.sin(x / (23 * s) + y / (9 * s)) * np.sin(y / (31 * s))
    sh = (y < y0) * (x >= x0) * (x <= x1) * np.clip((t - 0.45) / 0.55, 0, 1) ** 2 * (1 - up) ** 2.2 * (0.35 + 0.65 * waver) * 0.55
    D = np.maximum(D, sh)
    # a thin cool echo under the bar
    dn = np.clip((y - y1) / (26 * s), 0, 1)
    D = np.maximum(D, (y > y1) * (x >= x0) * (x <= x1) * (1 - dn) ** 2 * t * 0.25)
    pitch = p.get("pitch", 4.2) * s
    img = K.ink(img, K.screen(D, pitch, 15), p["ink"])
    D2 = inbar * np.clip((t - 0.72) / 0.28, 0, 1) * 0.55
    img = K.ink(img, K.screen(D2, pitch * 1.1, 75), p["shadow"], 0.9)
    K.save(img, ctx.out(p["out"]))
