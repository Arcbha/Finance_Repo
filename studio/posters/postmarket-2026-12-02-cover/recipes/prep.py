"""prep for postmarket-2026-12-02-cover — deterministic pixel work (no drawing).
a/b: the editor's blue torch creature (bookmark 20261128-191440-shots-04) upscaled x4 → rotated echo for slide 3, a fur swatch
for slide 2's numerals, and option b = the same pixels gradient-mapped into color.json options.b (plum → crimson → apricot).
c: three real photos (oil drum, RBI tower, US $100 note) → brand mark removed, cut out, printed as an ink/paper duotone with grain.
Run: python3 studio/posters/postmarket-2026-12-02-cover/recipes/prep.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

D = Path(__file__).resolve().parents[1]
A = D / "assets"
COL = json.loads((D.parents[1] / "carousels/postmarket-2026-12-02/color.json").read_text())
rng = np.random.default_rng(1202)


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def gmap(im, stops):
    """gradient map on luminance: stops = [(pos, hex), …]"""
    a = np.asarray(im.convert("RGBA"), float)
    L = (a[..., :3] @ [0.299, 0.587, 0.114]) / 255
    out = np.zeros(L.shape + (3,))
    pos = [s[0] for s in stops]
    cols = [hx(s[1]) for s in stops]
    for ch in range(3):
        out[..., ch] = np.interp(L, pos, [c[ch] for c in cols])
    return Image.fromarray(np.dstack([out, a[..., 3:]]).clip(0, 255).astype("uint8"), "RGBA")


def grain(im, amt=10):
    a = np.asarray(im.convert("RGBA"), float)
    n = rng.normal(0, amt, a.shape[:2])[..., None]
    a[..., :3] += n
    return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")


# ---------------------------------------------------------------- a: the creature
art = Image.open(A / "art-x4.png").convert("RGB")             # 2056×1584, Real-ESRGAN x4plus
art.save(A / "art-x4.png")
# slide 3 echo: the same creature turned 90° — it now peeks in sideways from the right edge, the torch shining left
rot = art.rotate(-90, expand=True)                             # 1584×2056, crown to the right, beam to the left
rot.save(A / "art-rot.png")
# slide 2: a swatch of its own fur (the lit cheek under the right eye), darkened so numerals cut from it read on mist
fur = art.crop((1100, 1050, 1600, 1400)).resize((1400, 1000), Image.LANCZOS)
fa = np.asarray(fur, float) * 0.48
Image.fromarray(fa.clip(0, 255).astype("uint8")).save(A / "fur-dark.png")

# ---------------------------------------------------------------- b: same pixels, the colorist's second palette
b = COL["options"]["b"]
stops = [(0.0, b["type"]), (0.18, b["explainer"]["ground"][1]), (0.5, b["accent"]), (0.82, b["explainer"]["accent"]), (1.0, b["ground"][0])]
gmap(art, stops).convert("RGB").save(A / "art-x4-b.png")
gmap(rot, stops).convert("RGB").save(A / "art-rot-b.png")
fb = gmap(Image.open(A / "fur-dark.png"), [(0.0, b["type"]), (0.35, b["explainer"]["ground"][1]), (1.0, b["accent"])])
fb.convert("RGB").save(A / "fur-b.png")

# ---------------------------------------------------------------- c: the three suspects (real photos)
from rembg import remove  # noqa: E402

ink, paper = COL["explainer"]["type"], COL["explainer"]["ground"][0]

# oil drum: paint out the maker's red lettering (a brand mark) with the drum's own white, then cut out
dr = Image.open(A / "drum.jpg").convert("RGB")
d = np.asarray(dr, float)
red = (d[..., 0] - d[..., 1] > 40) & (d[..., 0] - d[..., 2] > 40)
import cv2  # noqa: E402
m = cv2.dilate((red * 255).astype("uint8"), np.ones((15, 15), np.uint8))
clean = Image.fromarray(cv2.inpaint(np.asarray(dr), m, 21, cv2.INPAINT_TELEA))
c2 = np.asarray(clean, float)
L2 = c2 @ [0.299, 0.587, 0.114]
c2[:] = L2[..., None] * [1.0, 1.0, 1.0]                         # a plain grey drum: no maker colour left
clean = Image.fromarray(c2.clip(0, 255).astype("uint8"))
clean.save(A / "drum-clean.png")
cut = remove(clean)
cut.save(A / "drum-cut.png")

rb = Image.open(A / "rbi.jpg").convert("RGB").crop((360, 0, 1600, 2000))   # the RBI tower, shown as a print (rectangle)
rb.convert("RGBA").save(A / "rbi-cut.png")

usd = Image.open(A / "usd100.jpg").convert("RGBA")
usd.save(A / "usd-cut.png")

for name in ("drum", "rbi", "usd"):
    im = Image.open(A / f"{name}-cut.png").convert("RGBA")
    bb = im.getbbox()
    im = im.crop(bb)
    # mugshot print: ink → paper duotone, a touch of contrast, grain
    g = gmap(im, [(0.0, ink), (0.08, ink), (0.95, paper), (1.0, "#FFFFFF")])
    grain(g, 9).save(A / f"{name}-ink.png")
    gl = gmap(im, [(0.0, ink), (0.1, ink), (1.0, COL["type"])])
    grain(gl, 9).save(A / f"{name}-ink-dark.png")
print("✓ prep done")
