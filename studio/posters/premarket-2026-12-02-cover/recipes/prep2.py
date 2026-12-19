"""premarket-2026-12-02 · option c reframed (editor 2026-12-02): the pre-market news board. A wall of LED panels — one lit dot per cell;
Buffett's real photograph is ONE panel among the day's headlines. Pixels only: photo luminance + typeset labels sampled to dots.
    python3 studio/posters/premarket-2026-12-02-cover/recipes/prep2.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

A = Path(__file__).resolve().parent.parent / "assets"
FONT = Path(__file__).resolve().parents[4] / "engine/runtime/fonts/lib/big-shoulders/BigShouldersDisplay[wght].ttf"


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)

# color.json tokens
FOG, INK, VIOLET = hexrgb("#E7E5F1"), hexrgb("#1A1638"), hexrgb("#5B3DF5")
INDIGO, INDIGO2, PALE, LAV, JADE = hexrgb("#1B1840"), hexrgb("#262253"), hexrgb("#F1EFFA"), hexrgb("#A99BFF"), hexrgb("#3DDBAA")


def font(px, wght=800):
    f = ImageFont.truetype(str(FONT), px)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


def photo_lum(src, box, cols, rows, contrast=1.4, eq=False):
    im = ImageOps.autocontrast(Image.open(A / src).convert("L").crop(box), cutoff=1)
    im = ImageOps.fit(im, (cols, rows), Image.LANCZOS)
    v = np.asarray(im, dtype=np.float32) / 255.0
    return np.clip((v - .5) * contrast + .5, 0, 1) ** 1.1


def text_lum(lines, cols, rows, px, align="left", wght=800, gap=1.0, anchor_y=0.5, hi=1.0):
    """typeset lines → luminance at dot resolution (supersampled ×6 then box-filtered so thin strokes stay lit)"""
    S = 6
    im = Image.new("L", (cols * S, rows * S), 0)
    d = ImageDraw.Draw(im)
    f = font(px * S, wght)
    hs = [d.textbbox((0, 0), t, font=f)[3] for t in lines]
    tot = sum(hs) + int(px * S * 0.25 * gap) * (len(lines) - 1)
    y = int((rows * S - tot) * anchor_y)
    for t, h in zip(lines, hs):
        w = d.textlength(t, font=f)
        x = 0 if align == "left" else int((cols * S - w) / 2) if align == "center" else int(cols * S - w)
        d.text((x, y), t, font=f, fill=255)
        y += h + int(px * S * 0.25 * gap)
    return np.asarray(im.resize((cols, rows), Image.BOX), dtype=np.float32) / 255.0 * hi


def dots(lum, out, w, h, pitch, light=False, tint=None, ground=None, glow=True):
    """luminance grid → LED wall. dark: lit dots on indigo; light: ink dots on fog (halftone). tint: (rows,cols,3) optional per-cell colour"""
    rows, cols = lum.shape
    base = (FOG if light else INDIGO) if ground is None else ground
    img = np.zeros((h, w, 3), np.float32) + base
    gl = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:pitch, 0:pitch].astype(np.float32)
    rr = np.sqrt((xx - pitch / 2 + .5) ** 2 + (yy - pitch / 2 + .5) ** 2)
    ox, oy = (w - cols * pitch) // 2, 0
    for j in range(rows):
        for i in range(cols):
            y0, x0 = oy + j * pitch, ox + i * pitch
            if y0 + pitch > h or x0 < 0 or x0 + pitch > w: continue
            v = float(lum[j, i])
            dot = np.clip((pitch * (0.16 + 0.30 * v) - rr) / 1.1, 0, 1)
            if light:
                col = (VIOLET if v <= 0.04 else INK) if tint is None else tint[j, i]
            elif tint is not None:
                col = (INDIGO2 * (1 - min(v * 2, 1)) + tint[j, i] * min(v * 2, 1)) if v < .5 else (tint[j, i] * (1 - (v - .5) * 2) + PALE * (v - .5) * 2)
            else:
                col = (INDIGO2 * (1 - min(v * 2, 1)) + VIOLET * min(v * 2, 1)) if v < .5 else (LAV * (1 - (v - .5) * 2) + PALE * (v - .5) * 2)
            if light: dot = dot if v > 0.04 else dot * 0.18
            img[y0:y0 + pitch, x0:x0 + pitch] = img[y0:y0 + pitch, x0:x0 + pitch] * (1 - dot[..., None]) + col * dot[..., None]
            gl[y0:y0 + pitch, x0:x0 + pitch] += dot * v
    if glow and not light:
        g = np.asarray(Image.fromarray((gl * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(pitch * 0.9)), dtype=np.float32) / 255.0
        img = img + g[..., None] * LAV * 0.35
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(A / out)


def place(canvas, patch, r, c):
    h, w = patch.shape
    canvas[r:r + h, c:c + w] = np.maximum(canvas[r:r + h, c:c + w], patch)


def frame(canvas, r, c, h, w, v=0.55):
    canvas[r, c:c + w] = v; canvas[r + h - 1, c:c + w] = v; canvas[r:r + h, c] = v; canvas[r:r + h, c + w - 1] = v


def cover():
    P = 8; cols, rows = 135, 99          # 1080 x 792
    L = np.zeros((rows, cols), np.float32)
    ph = photo_lum("buffett-2015.jpg", (120, 40, 760, 900), 52, 70, contrast=1.35)
    place(L, ph, 0, 0)                   # Buffett's panel: one headline among the board's panels
    topics = ["RBI · FRIDAY", "THE RUPEE", "NIFTY · OPEN", "FOREIGN FLOWS", "STOCKS"]
    for k, t in enumerate(topics):
        r0 = k * 19
        lum = text_lum([t], 76, 14, 12, wght=800, hi=0.95)
        place(L, lum, r0 + 2, 58)
        frame(L, r0, 56, 18, 79, 0.30)
    dots(L, "led-board.png", 1080, 792, P)


def slide2():
    cols, rows = 180, 44
    lum = text_lum(["THE NUMBERS · BEFORE 9:15"], cols, rows, 20, wght=700, align="center")
    dots(lum, "led-band.png", 1080, 264, 6)


def slide3():
    P = 12
    ph = photo_lum("buffett-2010.jpg", (90, 40, 640, 800), 30, 36, contrast=1.4)
    dots(ph, "led-ku2.png", 360, 432, P)


def numerals(text, name, cols, rows, px, light=False, wght=800, w=1080, h=None, P=12, lines=None):
    lum = text_lum(lines or [text], cols, rows, px, align="center", wght=wght)
    dots(lum, name, w, rows * P, P, light=light)


def slide4():
    # 0.25 | 0.50 giant dot numerals (fog ground, ink dots)
    numerals("0.25", "led-025.png", 90, 40, 36, light=True)
    numerals("0.50", "led-050.png", 90, 40, 36, light=True)


def slide5():
    numerals("92.50", "led-rupee.png", 90, 60, 36)


def slide6():
    for n, t in (("tata", "TATA STEEL"), ("lens", "LENSKART"), ("nvda", "NVIDIA")):
        numerals(t, f"led-{n}.png", 80, 16, 14, light=True, w=800, wght=800, P=10)


def slide7():
    numerals("FRI", "led-fri.png", 90, 40, 36)


def slide8():
    lum = text_lum(["THE RUPEE", "MAGAZINE"], 90, 40, 17, align="left", wght=800, anchor_y=0.5)
    dots(lum, "led-brand.png", 1080, 480, 12, ground=VIOLET, glow=False)


if __name__ == "__main__":
    cover(); slide2(); slide3(); slide4(); slide5(); slide6(); slide7(); slide8()
    print("✓ led assets")


def extra():
    # slide 3: the cover's portrait returns as a full-width LED strip (the eyes and brow), not a small portrait beside a quote
    ph = photo_lum("buffett-2010.jpg", (80, 290, 780, 531), 90, 31, contrast=1.5)
    dots(ph, "led-ku-strip.png", 1080, 372, 12)
    # slide 7: two dated LED tiles
    for name, lines in (("led-wed.png", ["WED", "9:15"]), ("led-fri2.png", ["FRI", "4 DEC"])):
        lum = text_lum(lines, 76, 52, 21, align="left", wght=800, gap=0.8)
        dots(lum, name, 456, 312, 6)


if __name__ == "__main__":
    extra()
