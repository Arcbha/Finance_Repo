"""Option c (wild): the RBI tower photo (Commons, upscaled x4) printed as a two-ink risograph on the deposit-slip paper, with the
berry ink flooding up the facade to the 50 bps floor (the rate climbing the RBI's own building). Pixels only: the photo's own
halftone, no drawn shapes. Writes tower-riso.png (cover), tower-grid.png (slide 2 crop), tower-top.png (slide 3 crop),
and grain.png (neutral paper grain for every option). Deterministic (seeded).
Run: python3 studio/posters/midday-2026-12-02-cover/recipes/make_tower.py"""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from engine.poster_recipes.riso import screen  # noqa: E402

D = Path(__file__).resolve().parent.parent
A = D / "assets"
col = json.loads((D / "color.json").read_text())
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
PAPER, INK, ACC, CTR = hx(col["ground"][0]), hx(col["type"]), hx(col["accent"]), hx(col["counter"])

src = Image.open(A / "rbi-tower-x4.png").convert("RGB")          # 2024 x 2732; tower ~ x 568-1200, roof y ~ 660


def riso(img, W, H, cell=16, flood=None, seed=3):
    """img already W x H. flood = bool mask where the mid ink turns berry (the rate's floors)"""
    lum = np.asarray(ImageOps.grayscale(img)).astype(np.float32) / 255
    lum = np.clip((lum - 0.52) * 1.25 + 0.5, 0, 1)
    s1 = screen(np.clip((0.58 - lum) * 1.9, 0, 1), cell, 15, H, W)                 # shadows: plum ink
    s2 = screen(np.clip(1 - np.abs(lum - 0.5) * 2.0, 0, 1) * np.clip((0.86 - lum) / 0.16, 0, 1), cell, 75, H, W, 5, 3)  # mids: teal ink, misregistered
    rng = np.random.default_rng(seed)
    grain = (rng.random((H, W)) * 0.18 + 0.82)[..., None].astype(np.float32)
    out = PAPER * np.ones((H, W, 1), np.float32)
    ink2 = np.where(flood[..., None], ACC, CTR) if flood is not None else CTR
    if flood is not None:                                   # inside the flood the paper itself takes a berry screen (the fill)
        s3 = screen(np.full((H, W), 0.42, np.float32), cell, 45, H, W, 2, 6) & flood
        m = s3[..., None] * 0.9 * grain
        out = out * (1 - m) + (out * ACC / 255) * m
    for s, ink, k in ((s2, ink2, 0.85), (s1, INK, 0.92)):
        m = s[..., None] * k * grain
        out = out * (1 - m) + (out * ink / 255) * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.5))


# cover: fit 2160 x 2700 (4:5 at 2x), tower centred a little left, sky on top for the headline
W, H = 2160, 2700
k = W / src.width                                          # 1.067
big = src.resize((W, round(src.height * k)), Image.LANCZOS)
SHIFT = 420                                                 # sky extended upward (the photo's own top rows) so the claim sits in sky
ext = Image.new("RGB", (W, big.height + SHIFT))
ext.paste(big.crop((0, 0, W, 1)).resize((W, SHIFT)), (0, 0))
ext.paste(big, (0, SHIFT))
top = -SHIFT
cov = ext.crop((0, 0, W, H))
# the tower facade in cover px: x 606-1280 (src 568-1200 * k), roof src y 660 -> cover y 660k - top
tx0, tx1 = int(560 * k), int(1205 * k)
roof = int(660 * k) - top
lum = np.asarray(ImageOps.grayscale(cov)).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W]
LEVEL50 = roof + int((1800 * k - top - roof) * 0.30)        # the flood stops 30 % down from the roof = "50 bps"
facade = (xx >= tx0) & (xx <= tx1) & (yy >= LEVEL50) & (lum > 0.5)
# the facade only (not trees/sky): bright, low-saturation pixels inside the tower columns
c = np.asarray(cov).astype(np.float32)
sat = (c.max(2) - c.min(2)) / (c.max(2) + 1)
facade &= sat < 0.22
facade = np.asarray(Image.fromarray((facade * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))) > 127
riso(cov, W, H, flood=facade).save(A / "tower-riso.png")
json.dump({"level50_px": int(LEVEL50 / 2), "level25_px": int((LEVEL50 + (int(1800 * k - top) - LEVEL50) * 0.5) / 2),
           "roof_px": int(roof / 2), "tower_x": [int(tx0 / 2), int(tx1 / 2)]}, open(A / "tower-levels.json", "w"))

# slide 2: the window grid close up (facade), same print
g = src.crop((560, 760, 1240, 1610)).resize((2160, 2700), Image.LANCZOS)
gy, gx = np.mgrid[0:g.height, 0:g.width]
gl = np.asarray(ImageOps.grayscale(g)).astype(np.float32) / 255
band = (gy > g.height * 0.60) & (gy < g.height * 0.76) & (gl > 0.42) & (gx > g.width * 0.03) & (gx < g.width * 0.815)   # the second 25 bps: one band of floors
riso(g, g.width, g.height, cell=22, flood=band, seed=5).save(A / "tower-grid.png")
# slide 3: the tower top against the sky, tilted view of the same print (the tower returns in a new pose)
t = src.crop((420, 520, 1420, 1770)).resize((1200, 1500), Image.LANCZOS)
riso(t, t.width, t.height, cell=16, seed=7).save(A / "tower-top.png")

# neutral paper grain (greys only, alpha) for all options
rng = np.random.default_rng(11)
n = (rng.normal(0.5, 0.18, (1350, 1080)) * 255).clip(0, 255).astype(np.uint8)
gr = Image.merge("LA", (Image.fromarray(n), Image.new("L", (1080, 1350), 26)))
gr.save(A / "grain.png")
print("ok", LEVEL50, roof)
