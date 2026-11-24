"""Helpers shared by the poster recipes. All maths is numpy + PIL; coordinates in recipe params are CSS px of the poster
(1080 × 1350 for a 4:5 post) unless a name says `src` (pixels of the source photo). ctx.scale converts CSS → device px."""
import numpy as np
from PIL import Image, ImageFilter


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def photo(ctx, rel):
    return Image.open(ctx.path(rel)).convert("RGB")


def mask(ctx, rel, model="isnet-general-use"):
    """rembg person/object mask of a photo at its full size, cached in build/ (the model runs once per photo)."""
    src = ctx.path(rel)
    out = ctx.build / f"mask-{src.stem}-{model}.png"
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        from rembg import new_session, remove
        remove(Image.open(src).convert("RGB"), session=new_session(model), only_mask=True).save(out)
    return Image.open(out).convert("L")


def clean_alpha(m, blur_src_px=7, lo=0.42, hi=0.58):
    """blur then a soft threshold: a clean silhouette edge (no fringe, no lumps)"""
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(blur_src_px)) if blur_src_px else m).astype(np.float32) / 255
    return smooth((a - lo) / (hi - lo))


def place(ctx, rgba_img, anchor_src, anchor_css, zoom):
    """put a source-resolution RGBA image on the device canvas: source point `anchor_src` lands on CSS point `anchor_css`;
    `zoom` = CSS px per source px."""
    k = zoom * ctx.scale
    im = rgba_img.resize((max(1, round(rgba_img.width * k)), max(1, round(rgba_img.height * k))), Image.LANCZOS)
    x0 = round(anchor_css[0] * ctx.scale - anchor_src[0] * k)
    y0 = round(anchor_css[1] * ctx.scale - anchor_src[1] * k)
    canvas = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0))
    canvas.paste(im, (x0, y0), im)
    return canvas


def fbm(rng, W, H, scale, octaves=4):
    out = np.zeros((H, W), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(W / scale * 2 ** o))
        n = rng.random((int(H / W * s) + 2, s + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        out += n * amp; tot += amp; amp *= 0.5
    return out / tot


def save_rgb(arr, path):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(path)
