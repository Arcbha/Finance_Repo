"""map-screen — a map outline (an alpha mask rasterised from the official SVG, outline untouched) printed as a two-pass
screen in the secondary ink: mid pass at 15°, deep pass at 75° on the shaded side. Output RGBA.
params  mask "assets/india-map-mask.png"  box {x, y, w} (CSS; height follows the mask's aspect)
        mid {color, angle, pitch}  deep {color, angle, pitch, offset}  tone {base, slope}  grain 0.04  seed 3  out "map.png"
"""
import numpy as np
from PIL import Image
from poster_recipes._common import hex_rgb, smooth, fbm
import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("isf_map", Path(__file__).with_name("ink_screen_figure.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
screen = _m.screen


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    rng = np.random.default_rng(p.get("seed", 3))
    m = Image.open(ctx.path(p["mask"])).split()[3]
    b = p["box"]; w = round(b["w"] * s); h = round(m.height * w / m.width)
    big = m.resize((w, h), Image.LANCZOS)
    a = Image.new("L", (W, H), 0); a.paste(big, (round(b["x"] * s), round(b["y"] * s)))
    A = np.asarray(a).astype(np.float32) / 255
    Yd, Xd = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip((Yd / s - b["y"]) / (h / s), 0, 1); u = np.clip((Xd / s - b["x"]) / b["w"], 0, 1)
    tn = p["tone"]
    T = tn["base"] + tn["slope"] * (0.6 * v + 0.4 * u) + (fbm(rng, W, H, 40) - 0.5) * 0.25 + rng.standard_normal((H, W)).astype(np.float32) * p.get("grain", 0.04)
    T = np.clip(T, 0, 1)
    md, dp = p["mid"], p["deep"]
    im_ = screen(Xd, Yd, md["pitch"] * s, md["angle"], smooth(T / 0.55)) * A
    ox, oy = dp.get("offset", [0.6, 0.4])
    id_ = screen(Xd - ox * s, Yd - oy * s, dp["pitch"] * s, dp["angle"], smooth((T - 0.45) / 0.45)) * A
    mc, dc = hex_rgb(md["color"]), hex_rgb(dp["color"])
    col = mc[None, None] * im_[..., None]; al = im_
    col = dc[None, None] * id_[..., None] + col * (1 - id_[..., None]); al = id_ + al * (1 - id_)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(col / np.maximum(al, 1e-6)[..., None], 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(al * 255, 0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
