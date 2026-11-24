"""duotone — a photo mapped onto two inks (shadow → highlight), filling the frame (or placed). For print/poster grounds.

params  photo · colors [shadow, highlight] · contrast 1.1 · fit "cover" (or anchor_src/anchor_css/zoom) · focus [x, y] 0–1 for the cover crop"""
import numpy as np
from PIL import Image, ImageOps
from ._common import photo, hex_rgb, place, save_rgb


def build(p, ctx):
    src = photo(ctx, p["photo"])
    lum = np.asarray(ImageOps.grayscale(src)).astype(np.float32) / 255
    lum = np.clip((lum - 0.5) * p.get("contrast", 1.1) + 0.5, 0, 1)[..., None]
    a, b = (hex_rgb(c) for c in p["colors"])
    img = Image.fromarray(np.clip(a * (1 - lum) + b * lum, 0, 255).astype(np.uint8), "RGB")
    if p.get("fit", "cover") == "cover" and "zoom" not in p:
        fx, fy = p.get("focus", [0.5, 0.5])
        img = ImageOps.fit(img, (ctx.W, ctx.H), Image.LANCZOS, centering=(fx, fy))
        img.save(ctx.out(p["out"]))
    else:
        place(ctx, img.convert("RGBA"), p["anchor_src"], p["anchor_css"], p["zoom"]).save(ctx.out(p["out"]))
