"""premarket-2026-12-02 cover options — pixel prep (deterministic, seeded). No drawing: every picture is the editor's
engraving (bookmark 20261128-191440-shots-30, upscaled x4) or a real photo of Warren Buffett, recoloured with color.json tokens.

    python3 studio/posters/premarket-2026-12-02-cover/recipes/prep.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

A = Path(__file__).resolve().parent.parent / "assets"
rng = np.random.default_rng(1202)


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


# color.json tokens (colorist)
FOG, FOG2, INK, VIOLET = hexrgb("#E7E5F1"), hexrgb("#DAD7EA"), hexrgb("#1A1638"), hexrgb("#5B3DF5")
INDIGO, INDIGO2, PALE, LAV = hexrgb("#1B1840"), hexrgb("#262253"), hexrgb("#F1EFFA"), hexrgb("#A99BFF")
CITRINE = hexrgb("#E8C21A")


def ink_alpha(im):
    """the engraving's ink as alpha: white paper → 0, the densest blue line → 1"""
    g = np.asarray(im.convert("L"), dtype=np.float32) / 255.0
    return np.clip((0.95 - g) / 0.62, 0, 1)


def inked(alpha, faint, dense, gamma=1.3):
    t = (alpha ** gamma)[..., None]
    rgb = faint * (1 - t) + dense * t
    out = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def ground(w, h, centre, edge, name, grain=5.0):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w * 0.55) / w) ** 2 + ((y - h * 0.62) / h) ** 2)
    t = np.clip(r / 0.55, 0, 1)[..., None] ** 1.2
    rgb = centre * (1 - t) + edge * t
    fibre = rng.normal(0, grain, (h, w)).astype(np.float32)
    fibre = np.asarray(Image.fromarray(((fibre + 40) * 3).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),
                       dtype=np.float32) / 3 - 40
    rgb = rgb + fibre[..., None]
    Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).save(A / name)


def engraving():
    x4 = Image.open(A / "art-original-x4.png").convert("RGB")
    det = x4.crop((0, 40, 1384, 1480))           # the detailed tortoise + trophy (caption below y 1500 and the small copy cut away)
    if (A / "art-det-x4-x2.png").exists():       # second Real-ESRGAN pass on that crop (studio/UPSCALE.md), 2768×2880
        det = Image.open(A / "art-det-x4-x2.png").convert("RGB")
    small = x4.crop((1404, 470, 2028, 1168))      # the simplified tortoise (its "SM" mark and caption cut away)
    a_det, a_small = ink_alpha(det), ink_alpha(small)
    # clean: the stray caption ink that the crop may graze along the foot
    n = det.height // 72
    a_det[-n:, :] *= np.linspace(1, 0, n)[:, None]
    inked(a_det, VIOLET, INK).save(A / "tort-a.png")                 # option a: violet strokes, indigo-ink density, on fog paper
    inked(a_det, CITRINE * 0.85 + INDIGO * 0.15, CITRINE, 1.0).save(A / "tort-b.png")   # option b: citrine engraving on indigo
    inked(a_det, LAV * 0.55 + INDIGO * 0.45, LAV, 0.8).save(A / "tort-neg.png")            # slide 3 (indigo): the print in negative, lavender to pale
    inked(a_small, VIOLET, INK).save(A / "tort-small-a.png")
    inked(a_small, CITRINE * 0.85 + INDIGO * 0.15, CITRINE, 1.0).save(A / "tort-small-b.png")


def led(src, box, cols, out, w, h, pitch, lift=1.0, fade_top=0.0, contrast=1.25, fade_bottom=0.0, top=None, eq=True):
    """a real photo as an LED wall: one lit dot per cell, brightness = the photo's luminance (numpy pixels, no drawing)"""
    from PIL import ImageOps
    im = ImageOps.autocontrast(Image.open(A / src).convert("L").crop(box), cutoff=1)
    im = ImageOps.equalize(im) if eq else im
    rows = int(round(cols * im.height / im.width))
    small = np.asarray(im.resize((cols, rows), Image.LANCZOS), dtype=np.float32) / 255.0
    small = np.clip((small - 0.5) * contrast + 0.5, 0, 1) ** 1.1 * lift
    if fade_top:
        k = int(rows * fade_top)
        small[:k] *= np.linspace(0, 1, k)[:, None] ** 1.5
    if fade_bottom:
        k = int(rows * fade_bottom)
        small[-k:] *= np.linspace(1, 0.12, k)[:, None] ** 1.2
    img = np.zeros((h, w, 3), np.float32) + INDIGO
    glow = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:pitch, 0:pitch].astype(np.float32)
    rr = np.sqrt((xx - pitch / 2 + .5) ** 2 + (yy - pitch / 2 + .5) ** 2)
    ox, oy = (w - cols * pitch) // 2, (h - rows * pitch if top is None else top)
    for j in range(rows):
        for i in range(cols):
            y0, x0 = oy + j * pitch, ox + i * pitch
            if y0 < 0 or x0 < 0 or y0 + pitch > h or x0 + pitch > w:
                continue
            v = float(small[j, i])
            dot = np.clip((pitch * (0.20 + 0.24 * v) - rr) / 1.1, 0, 1)
            col = (INDIGO2 * (1 - min(v * 2, 1)) + VIOLET * min(v * 2, 1)) if v < .5 else (LAV * (1 - (v - .5) * 2) + PALE * (v - .5) * 2)
            img[y0:y0 + pitch, x0:x0 + pitch] = img[y0:y0 + pitch, x0:x0 + pitch] * (1 - dot[..., None]) + col * dot[..., None]
            glow[y0:y0 + pitch, x0:x0 + pitch] += dot * v
    g = np.asarray(Image.fromarray((glow * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(pitch * 0.9)),
                   dtype=np.float32) / 255.0
    img = img + g[..., None] * LAV * 0.35
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(A / out)


if __name__ == "__main__":
    engraving()
    ground(2160, 2700, FOG, FOG2, "ground-fog.png")
    ground(2160, 2700, INDIGO2, INDIGO, "ground-indigo.png", grain=3.0)
    led("buffett-2015.jpg", (40, 10, 818, 1000), 77, "led-cover.png", 1080, 1350, 14, top=0, fade_bottom=0.42, contrast=1.45, eq=False)
    led("buffett-2015.jpg", (150, 270, 700, 470), 77, "led-glasses.png", 1080, 420, 14, top=0, contrast=1.1)
    led("buffett-2010.jpg", (90, 40, 640, 800), 54, "led-ku.png", 760, 900, 14, top=0, fade_bottom=0.3, contrast=1.4, eq=False)
    print("✓ assets")
