"""prep — one-off asset prep for midday-2026-12-02-2-cover (deterministic).
1. bookmark art ×4: cut the original sitter out (rembg mask, dilated) and fill the hole from the art's own brush strokes
   (mirrored patches of the same picture, feathered), so a real Buffett photo can take the seat.
2. Buffett photos: rembg cut-outs, greyscale like the art's photograph (B&W, lifted blacks, film grain).
Run: python3 studio/posters/midday-2026-12-02-2-cover/recipes/prep.py
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps
import cv2

A = Path(__file__).resolve().parents[1] / "assets"
rng = np.random.default_rng(1202)


def rembg_mask(img):
    from rembg import new_session, remove
    s = new_session("isnet-general-use")
    m = remove(img.convert("RGB"), session=s, only_mask=True)
    return m


def art_hole():
    art = Image.open(A / "art-x4.png").convert("RGB")
    W, H = art.size
    # the sitter is the only unsaturated, non-paper area: a saturation key on the original, cleaned and upscaled
    hsv = np.asarray(Image.open(A / "art-original.jpg").convert("HSV")).astype(np.float32) / 255
    k = ((hsv[..., 1] < 0.16) & (hsv[..., 2] < 0.9)).astype(np.uint8) * 255
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(k)
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    k = ((lab == big) * 255).astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    k = cv2.resize(k, (W, H), interpolation=cv2.INTER_LINEAR)
    sitter = (k > 110).astype(np.uint8) * 255
    Image.fromarray(sitter).save(A / "art-sitter-mask.png")
    hole = cv2.dilate(sitter, np.ones((25, 25), np.uint8))
    a = np.asarray(art).astype(np.float32)
    # fill along the grain: the burst rays run up and out, so copy the strokes from further up the same column
    fill = a.copy()
    todo = hole > 0
    dy = int(H * 0.27)
    for step in range(1, 5):
        ys, xs = np.nonzero(todo)
        sy = ys - dy * step
        ok = sy >= 0
        ys, xs, sy = ys[ok], xs[ok], sy[ok]
        good = hole[sy, xs] == 0
        fill[ys[good], xs[good]] = a[sy[good], xs[good]]
        todo[ys[good], xs[good]] = False
    ys, xs = np.nonzero(todo)                                  # anything left: the mirrored column
    fill[ys, xs] = a[ys, W - 1 - xs]
    fm = cv2.GaussianBlur(hole, (0, 0), 10).astype(np.float32)[..., None] / 255
    out = a * (1 - fm) + fill * fm
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(A / "art-burst.png")
    # front strokes: the art's own paint that overlaps the sitter's body (lower 40 %) goes in front of our photo
    yy = np.arange(H)[:, None]
    hs4 = cv2.resize(hsv[..., 1], (W, H), interpolation=cv2.INTER_LINEAR)
    vv4 = cv2.resize(hsv[..., 2], (W, H), interpolation=cv2.INTER_LINEAR)
    paint = (hs4 > 0.22) | (vv4 < 0.25)
    ramp = np.clip((yy - H * 0.60) / (H * 0.06), 0, 1)
    front = ((sitter == 0) & paint).astype(np.float32) * ramp
    front = cv2.morphologyEx((front * 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    front = cv2.GaussianBlur(front, (0, 0), 1.5)
    Image.fromarray(np.dstack([np.asarray(art), front]), "RGBA").save(A / "art-front.png")


def bw_cut(name, out, crop=None, gamma=1.0):
    src = A / f"{name}-x2.png"                             # the Real-ESRGAN ×2 copy (studio/UPSCALE.md) when it exists
    im = Image.open(src if src.exists() else A / f"{name}.jpg").convert("RGB")
    if crop:
        im = im.crop(crop)
    m = rembg_mask(im)
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    ga = np.asarray(g).astype(np.float32) / 255
    ga = ga ** gamma
    ga = 0.06 + 0.9 * ga                                   # lifted blacks like a printed photo
    ga = ga + rng.normal(0, 0.035, ga.shape)               # film grain
    rgb = (np.dstack([ga] * 3).clip(0, 1) * 255).astype(np.uint8)
    al = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)))
    Image.fromarray(np.dstack([rgb, al]), "RGBA").save(A / out)


if __name__ == "__main__":
    what = sys.argv[1:] or ["art", "cuts"]
    if "art" in what:
        art_hole()
    if "cuts" in what:
        bw_cut("buffett-2015", "cut-2015.png", gamma=1.05)
        bw_cut("buffett-pitch", "cut-pitch.png", gamma=0.95)
        bw_cut("buffett-ku-2007", "cut-ku.png", gamma=1.0)
