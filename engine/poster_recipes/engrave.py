"""engrave — a photo turned into a banknote / share-certificate line engraving: parallel wavy lines that swell in the shadows,
a cross-hatch in the deepest tones. Money's own print language, and nothing a hand-written SVG makes (editor 2026-11-30, E-077).

params  photo · colors [ink, paper] (color.json tokens) · spacing 7 (CSS px between lines) · wave 0.6 · angle 0 (degrees)
        · cross 0.78 (darkness where the cross-hatch starts; 1 = none) · contrast 1.15 · focus [x, y] · out"""
import math
import numpy as np
from PIL import Image, ImageOps, ImageFilter
from ._common import photo, hex_rgb


def build(p, ctx):
    src = ImageOps.fit(photo(ctx, p["photo"]), (ctx.W, ctx.H), Image.LANCZOS, centering=tuple(p.get("focus", [0.5, 0.5])))
    lum = np.asarray(ImageOps.grayscale(src).filter(ImageFilter.GaussianBlur(1.2 * ctx.scale))).astype(np.float32) / 255
    dark = np.clip((0.5 - lum) * p.get("contrast", 1.15) + 0.5, 0, 1)
    sp = p.get("spacing", 7) * ctx.scale
    y, x = np.mgrid[0:ctx.H, 0:ctx.W].astype(np.float32)
    a = math.radians(p.get("angle", 0))
    u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    wave = p.get("wave", 0.6) * sp * np.sin(u / (sp * 9)) + dark * sp * 0.35          # lines bend with the tone, like a burin
    d1 = np.abs(((v + wave) / sp) % 1 - 0.5) * 2                                       # 0 on the line centre, 1 between lines
    ink = d1 < dark * 0.95
    cross = p.get("cross", 0.78)
    if cross < 1:
        d2 = np.abs(((u + v * 0.3) / (sp * 0.9)) % 1 - 0.5) * 2
        ink |= (d2 < (dark - cross) / (1 - cross) * 0.8) & (dark > cross)
    inkc, paper = (hex_rgb(c) for c in p["colors"])
    edge = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5 * ctx.scale))
    m = (np.asarray(edge).astype(np.float32) / 255)[..., None]
    Image.fromarray(np.clip(paper * (1 - m) + inkc * m, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
