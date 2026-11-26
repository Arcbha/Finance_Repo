"""setting-sun — the cover's sun seal, cooled and setting: an evening-lit paper sky (lighter above, a faint warm band at the
horizon), a big halftone sun sunk to its middle in the horizon (dots thin out toward its top, as if cooling), its two seal
rings cut by the horizon, and a few halftone reflection streaks under the line.
params  paper ink  sun [cx,cy,r]  horizon y  warmA  pitch  seed  out   (CSS px)"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw
import _inkkit as K


def build(p, ctx):
    s, W, H = ctx.scale, ctx.W, ctx.H
    img = K.lit_paper(ctx, p["paper"], light=(0.2, 0.0), fall=p.get("fall", 0.2), seed=p.get("seed", 51))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    hy = p["horizon"] * s
    band = np.exp(-((y - hy) / (190 * s)) ** 2)
    img = K.tint(img, p["ink"], band * p.get("warmA", 0.07))
    cx, cy, r = (v * s for v in p["sun"])
    rr = np.hypot(x - cx, y - cy) / r
    up = np.clip((hy - y) / r, 0, 1)                          # 0 at the horizon → 1 at the sun's top
    D = (rr < 1) * (y < hy) * (0.92 - 0.8 * up ** 0.8)
    # reflection streaks under the horizon
    k = ((y - hy) / s)
    streak = (y > hy + 8 * s) * (y < hy + 40 * s) * (np.abs(x - cx) < r * (1 - k / 60)) * ((k.astype(int) // 8) % 2 == 0) * 0.45
    D = np.maximum(D, streak)
    pitch = p.get("pitch", 4.4) * s
    img = K.ink(img, K.screen(D, pitch, 15), p["ink"])
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for f in (1.12, 1.2):
        d.ellipse([cx - f * r, cy - f * r, cx + f * r, cy + f * r], outline=255, width=int(2 * s))
    for i in range(9):                                        # rays only above the horizon
        t = math.pi + (i + 0.5) * math.pi / 9; r1, r2 = 1.3 * r, (1.42 if i % 2 else 1.5) * r
        d.line([cx + r1 * math.cos(t), cy + r1 * math.sin(t), cx + r2 * math.cos(t), cy + r2 * math.sin(t)], fill=255, width=int(2.6 * s))
    L = np.asarray(m).astype(np.float32) / 255 * (y < hy)
    img = K.ink(img, L, p["ink"])
    K.save(img, ctx.out(p["out"]))
