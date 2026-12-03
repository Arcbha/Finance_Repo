#!/usr/bin/env python3
"""The slide series' material: a two-ink screenprint vocabulary built from the cover's own inks — a real halftone dot screen
(seamless, dot size driven by a broad tone field) plus hatched strokes, all in color.json tokens. This is printmaking, not
illustration: no figure, prop or scene is drawn. The one picture on the slides is the raised forearm + disc on slide 3, cut
out of the editor's own art pixels (arm.png).

Output (build/assets/):
  dot_band.png   2160×820   the print's halftone screen, bright dots on deep ink — slide 2's band
  dot_ground.png 2160×2700  the same screen at full height (colour bars on slide 4 reuse it)
  hatch.png      2160×2700  deep hatch red with a broad light field + the dot screen — slides 3 & 8
  hatch_hot.png  2160×2700  hot red screen — slide 5
  stock.png      2160×2700  unprinted stock #F1F0E9 + a whisper of the screen + press grain — slides 2 & 6
  wash_rose.png  2160×2700  the screen inked pale (#F7DFE3 ↔ #C0201B) — slide 4
  steel.png      2160×2700  the screen inked in the steel counter (#37505B ↔ #F1F0E9) — slide 7
  arm.png        410×700    the raised forearm + disc cut from the art's near-black pixels (transparent)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "engine"))
from poster_recipes._common import hex_rgb, save_rgb  # noqa: E402

D = Path(__file__).resolve().parents[2]
OUT = D / "build" / "assets"
ART = ROOT / "studio/posters/postmarket-2026-12-03-cover/assets/cover-art-lanczos-x4.png"
W, H = 2160, 2700


def tone_field(w, h, seed=1.0, grad=0.35, amp=0.5):
    """a broad, seamless tone field (no figures): crossed waves + a vertical drift, all smoothed — the light across the print"""
    y, x = np.mgrid[0:h, 0:w]
    u, v = x / w, y / h
    t = (0.55
         + amp * 0.46 * np.sin(2 * np.pi * (1.15 * u + 0.62 * v) + seed)
         + amp * 0.28 * np.sin(2 * np.pi * (2.30 * u - 1.10 * v) + seed * 1.7)
         + amp * 0.18 * np.sin(2 * np.pi * (3.10 * u + 2.40 * v) + seed * 2.3)
         - grad * (v - 0.5))
    return np.clip(t, 0.02, 0.98)


def screen(w, h, base, dot, tone, pitch=26.0, angle=15.0, rmin=0.10, rmax=0.96, wash=0.0, dark=0.0, darkcol='#17100D'):
    """a seamless halftone dot screen: a rotated lattice, dot radius driven by the tone field, antialiased edges. `wash`
    blends the paper/ink ground itself toward the dot ink across the broad tone field, so the print carries big areas of light
    and shade (not only equal-sized dots) — the art's own light across a screen."""
    ca, sa = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x * ca + y * sa
    v = -x * sa + y * ca
    du = (u % pitch) / pitch - 0.5
    dv = (v % pitch) / pitch - 0.5
    d = np.sqrt(du * du + dv * dv) * pitch
    r = (rmin + (rmax - rmin) * tone) * pitch * 0.5
    ink = np.clip((r - d) / 1.4 + 0.5, 0, 1)
    aa = np.array(hex_rgb(base), np.float32)
    bb = np.array(hex_rgb(dot), np.float32)
    ground_ = aa * (1 - wash * tone[..., None]) + bb * (wash * tone[..., None])
    if dark:
        dd = np.array(hex_rgb(darkcol), np.float32)
        ground_ = ground_ * (1 - dark * (1 - tone[..., None])) + dd * (dark * (1 - tone[..., None]))
    return ground_ * (1 - ink[..., None]) + bb * ink[..., None]


def hatch_overlay(w, h, tone, colour, freq=220.0, angle=28.0):
    """hatched brush strokes: parallel diagonal lines that follow the tone, a touch lighter where the light falls"""
    ca, sa = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x * ca + y * sa
    lines = (0.5 + 0.5 * np.sin(2 * np.pi * u / freq)) ** 3 * 0.55
    k = (lines * np.clip(tone, 0, 1))[..., None]
    return k, np.array(hex_rgb(colour), np.float32)


def grain(w, h, seed, amp=3.0):
    rng = np.random.default_rng(seed)
    return rng.standard_normal((h, w, 1)).astype(np.float32) * amp


def save(a, name):
    save_rgb(np.clip(a, 0, 255), OUT / name)


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    # 1 · bright dots on deep ink — slide 2's band (a band-sized field) and the reusable ground
    save(screen(W, 820, "#8C1E11", "#D23023", tone_field(W, 820, 2.0, grad=0.5), pitch=24) + grain(W, 820, 3, 2.4),
         "dot_band.png")
    save(screen(W, H, "#9E2214", "#D23023", tone_field(W, H, 5.0, grad=0.3), pitch=28) + grain(W, H, 3, 2.2),
         "dot_ground.png")

    # 2 · deep hatch (slides 3, 8): broad light field, dot screen, hatched strokes darker where the tone is high
    t = tone_field(W, H, 7.0, grad=0.45, amp=0.55)
    base = screen(W, H, "#8C1E11", "#D23023", t, pitch=26)
    k, col = hatch_overlay(W, H, 1 - t, "#9E2214", freq=300, angle=24)
    base = base * (1 - 0.22 * k) + col * (0.22 * k)
    save(base + grain(W, H, 4, 3.0), "hatch.png")

    # 3 · hot red screen (slide 5)
    t = tone_field(W, H, 11.0, grad=0.4, amp=0.6)
    base = screen(W, H, "#A3180D", "#D23023", t, pitch=27)
    save(base + grain(W, H, 5, 2.8), "hatch_hot.png")

    # 4 · the raised forearm + disc, PRINTED into the plate (same character, printed like the cover): the art's own
    # near-black pixels, upscaled ×3, with the plate's dot screen running through the body (the hatch shows between the
    # dots) and a misregistered red edge — no flat pasted silhouette. A second crop gives the disc for slide 8.
    art_im = Image.open(ART).convert("RGB")
    src = art_im.crop((520, 0, 930, 700)).resize((1230, 2100), Image.LANCZOS)
    a = np.asarray(src).astype(np.float32)
    dark = (a.max(2) < 96)
    m = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0))).astype(np.float32) / 255
    yy, xx = np.mgrid[0:2100, 0:1230].astype(np.float32)
    ca_, sa_ = np.cos(np.radians(15.0)), np.sin(np.radians(15.0))
    uu, vv = xx * ca_ + yy * sa_, -xx * sa_ + yy * ca_
    d = np.sqrt(((uu % 22.0) / 22.0 - 0.5) ** 2 + ((vv % 22.0) / 22.0 - 0.5) ** 2) * 22.0
    dots = (d < 9.0).astype(np.float32)
    alpha = m * (0.30 + 0.70 * dots)
    rgba = np.zeros((2100, 1230, 4), np.float32)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = hex_rgb("#17100D")
    rgba[..., 3] = 255 * alpha
    # second ink pass: a misregistered red edge just outside the print
    sh = np.roll(np.roll(m, -14, axis=0), 10, axis=1)
    halo = np.clip(sh - m, 0, 1)
    rgba[..., 0] = rgba[..., 0] * (1 - halo) + hex_rgb("#C0201B")[0] * halo
    rgba[..., 1] = rgba[..., 1] * (1 - halo) + hex_rgb("#C0201B")[1] * halo
    rgba[..., 2] = rgba[..., 2] * (1 - halo) + hex_rgb("#C0201B")[2] * halo
    rgba[..., 3] = np.maximum(rgba[..., 3], 255 * halo * 0.55)
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(OUT / "arm.png")
    # the cover's disc as a small printed plate (slide 8's signpost head)
    disc = art_im.crop((544, 8, 924, 388)).resize((1260, 1260), Image.LANCZOS).convert("RGBA")
    darr = np.asarray(disc).copy()
    yy3, xx3 = np.mgrid[0:1260, 0:1260].astype(np.float32)
    rr = np.sqrt((xx3 - 630) ** 2 + (yy3 - 630) ** 2)
    a3 = np.clip((640 - rr) / 8.0, 0, 1)
    darr[..., 3] = (a3 * 255).astype(np.uint8)
    Image.fromarray(darr, "RGBA").save(OUT / "disc.png")

    # 5 · unprinted stock: warm paper + a whisper of the screen + press grain (slides 2 & 6)
    stock = screen(W, H, "#F1F0E9", "#DCD5C8", tone_field(W, H, 3.0, grad=0.15, amp=0.7), pitch=22, rmin=0.04, rmax=0.34)
    save(stock + grain(W, H, 6, 2.4), "stock.png")

    # 6 · pale rose and steel screens (slides 4, 7)
    save(screen(W, H, "#F7DFE3", "#C0201B", tone_field(W, H, 13.0, grad=0.2, amp=0.7), pitch=24, rmin=0.02, rmax=0.22, wash=0.32)
         + grain(W, H, 7, 1.8), "wash_rose.png")
    yv, xv = np.mgrid[0:H, 0:W].astype(np.float32)
    uv, vv_ = xv / W, yv / H
    st = np.clip(0.5 + 0.38 * np.sin(2 * np.pi * (1.6 * uv + 1.2 * vv_) + 1.0)
                 + 0.22 * np.sin(2 * np.pi * (3.1 * uv - 2.3 * vv_) + 2.0), 0.02, 0.98)
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255.0
    save(screen(W, H, "#37505B", "#F1F0E9", st, pitch=30, rmin=0.02, rmax=0.16, wash=0.0, dark=0.8)
         + grain(W, H, 8, 2.2), "steel.png")

    print("✓ assets →", OUT.relative_to(ROOT))
    for f in sorted(OUT.glob("*.png")):
        print("  ", f.name, Image.open(f).size)


if __name__ == "__main__":
    main()
