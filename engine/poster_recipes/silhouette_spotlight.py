"""silhouette-spotlight — the subject goes to a black silhouette and only the centre of the face is lit, falling off into
black (hair, neck, clothes vanish). Learned: NVIDIA "Real Doomsday" poster (2026-11-24, replicate of an orange-halftone hero).

params
  photo        assets/<file>.jpg — a licensed photo; a frontal gaze when the design wants eye contact
  anchor_src   [x, y] source px (e.g. the hair top above the nose)   anchor_css [x, y] where it lands   zoom  CSS px per source px
  light        {center:[sx,sy], radius:[rx,ry], k:1.9, cut:1.25, feather:0.62, gain:1.18}   (source px)
  eyes         [y, sigma, depth]  shade band over the eyes (0.4 ≈ the fringe's shadow)        chin_fade [y0, y1] light → 0 below the chin
  grade        {warm:[1.12,0.965,0.80], gain:1.14, sat:0.86}    black "#060503"    mask_blur 16 (source px)
Pin the landmarks with `python3 engine/poster.py grid <photo>`."""
import numpy as np
from PIL import Image
from ._common import photo, mask, clean_alpha, place, hex_rgb, smooth


def build(p, ctx):
    src = photo(ctx, p["photo"])
    SW, SH = src.size
    a_mask = clean_alpha(mask(ctx, p["photo"]), p.get("mask_blur", 16))
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    lt = p["light"]
    (cx, cy), (rx, ry) = lt["center"], lt["radius"]
    d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    L = np.exp(-d2 * lt.get("k", 1.9)) * smooth((lt.get("cut", 1.25) - np.sqrt(d2)) / lt.get("feather", 0.62))
    if p.get("eyes"):
        ey, es, ed = p["eyes"]; L *= 1 - ed * np.exp(-((yy - ey) / es) ** 2)
    if p.get("chin_fade"):
        c0, c1 = p["chin_fade"]; L *= smooth((c1 - yy) / (c1 - c0))
    L = np.clip(L * lt.get("gain", 1.0), 0, 1)
    g = p.get("grade", {})
    warm = np.array(g.get("warm", [1.1, 0.97, 0.82]), np.float32)
    a = np.asarray(src).astype(np.float32) / 255
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = g.get("sat", 0.86)
    col = np.power(a, 0.92) * warm * sat + lum[..., None] * (1 - sat) * warm
    col = np.clip(col * g.get("gain", 1.1), 0, 1)
    black = hex_rgb(p.get("black", "#060503")) / 255
    rgb = black + (col - black) * L[..., None]
    fig = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a_mask]) * 255 + 0.5).astype(np.uint8), "RGBA")
    place(ctx, fig, p["anchor_src"], p["anchor_css"], p["zoom"]).save(ctx.out(p["out"]))
