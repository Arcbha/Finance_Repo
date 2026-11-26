"""haze-screen — a faint stage-light haze printed as dots in one ink: coverage peaks at a centre and eases out to a radius
(an ellipse), so the paper reads lit and the puppet hangs in a pool of ink-light. Output RGBA (transparent = paper).
params  color "#…"  center [x, y]  radius [rx, ry]  peak 0.25  floor 0.0  angle 15  pitch 4.6  grain 0.03  seed 4  out "haze.png"
"""
import numpy as np
from PIL import Image
from poster_recipes._common import hex_rgb, smooth, fbm
import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("isf_haze", Path(__file__).with_name("ink_screen_figure.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
screen = _m.screen


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 4))
    Yd, Xd = np.mgrid[0:H, 0:W].astype(np.float32)
    (cx, cy), (rx, ry) = p["center"], p["radius"]
    r = np.sqrt(((Xd / s - cx) / rx) ** 2 + ((Yd / s - cy) / ry) ** 2)
    cov = p.get("floor", 0.0) + (p["peak"] - p.get("floor", 0.0)) * smooth(1 - r) ** 0.8
    cov = np.clip(cov * (1 + (fbm(rng, W, H, 200) - 0.5) * 0.5) + rng.standard_normal((H, W)).astype(np.float32) * p.get("grain", 0.03), 0, 1)
    ink = screen(Xd, Yd, p.get("pitch", 4.6) * s, p.get("angle", 15), cov)
    out = np.zeros((H, W, 4), np.uint8); out[..., :3] = hex_rgb(p["color"]).astype(np.uint8); out[..., 3] = (ink * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
