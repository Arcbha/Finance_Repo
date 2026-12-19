"""options — the per-option layers for midday-2026-12-02-2-cover (deterministic, numpy/PIL, colours from color.json only).
a · same art: the bookmark's brush burst with its cream paper re-laid as the colorist's celadon; strokes keep their own paint.
b · new palette: the SAME pixels gradient-mapped into color.json options.b (plum → cobalt → lime → blush); photos as plum duotone.
c · wild: Buffett photos duotoned for the type-as-picture pages (ink → counter blue), plus a coral riso plate.
Run after prep.py: python3 studio/posters/midday-2026-12-02-2-cover/recipes/options.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

P = Path(__file__).resolve().parents[1]
A = P / "assets"
C = json.loads((P / "color.json").read_text())
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
CELADON, INK, TEAL = hx(C["base"]), hx(C["type"]), hx(C["explainer"]["ground"][0])
B = C["options"]["b"]
PLUM, COBALT, LIME, BLUSH = hx(B["type"]), hx(B["accent"]), hx(B["counter"]), hx(B["ground"][0])
PLUM_D = hx(B["explainer"]["ground"][0])


def load(n, mode="RGBA"):
    return np.asarray(Image.open(A / n).convert(mode)).astype(np.float32)


def save(arr, n):
    Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA" if arr.shape[-1] == 4 else "RGB").save(A / n)


def paper_key(rgb):
    """1 where the pixel is the art's cream paper (≈ 253,240,215), soft edge"""
    d = np.sqrt(((rgb - np.array([253, 240, 215], np.float32)) ** 2).sum(-1))
    return np.clip(1 - (d - 18) / 30, 0, 1)


def re_paper(rgb, paper):
    k = paper_key(rgb)[..., None]
    return rgb * (1 - k) + paper * k


def gmap(rgb, stops):
    """gradient map by luminance through colour stops [(pos, rgb)]"""
    l = (rgb @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    pos = np.array([s[0] for s in stops], np.float32)
    out = np.zeros_like(rgb)
    for c in range(3):
        out[..., c] = np.interp(l, pos, np.array([s[1][c] for s in stops], np.float32))
    return out


def duo(gray_rgba, lo, hi):
    g = gray_rgba[..., :1] / 255
    return np.concatenate([lo * (1 - g) + hi * g, gray_rgba[..., 3:]], -1)


STOPS_B = [(0.0, PLUM_D), (0.30, PLUM), (0.52, COBALT), (0.74, LIME), (0.93, BLUSH), (1.0, BLUSH)]

# ---- a · same art (cream paper → celadon) ----
burst = load("art-burst.png", "RGB")
save(re_paper(burst, CELADON), "burst-a.png")
front = load("art-front.png")
save(front, "front-a.png")
# paint column (slide 2): a tall window cut from the burst's left rays, and a single dab for the S&P
col = burst[200:1640, 60:420]
save(re_paper(col, CELADON), "col-a.png")
dab = burst[1500:1560, 760:1100]
save(dab, "dab-a.png")
# slide 3 mound: the burst's lower 45 % with the paper made transparent (strokes only), on ink-teal
low = burst[900:1640]
al = (1 - paper_key(low)) * 255
save(np.dstack([low, al]), "mound-a.png")

# ---- b · new palette (same pixels, gradient map) ----
save(re_paper(gmap(burst, STOPS_B), BLUSH), "burst-b.png")
fb = gmap(front[..., :3], STOPS_B)
save(np.dstack([fb, front[..., 3]]), "front-b.png")
save(re_paper(gmap(col, STOPS_B), BLUSH), "col-b.png")
save(gmap(dab, STOPS_B), "dab-b.png")
save(np.dstack([gmap(low, STOPS_B), al]), "mound-b.png")
for n in ("cut-2015", "cut-pitch"):
    save(duo(load(f"{n}.png"), PLUM_D, BLUSH), f"{n}-b.png")

# ---- c · wild (photo inside the type) ----
COUNTER = hx(C["counter"])
for n, src in (("c-2015", "buffett-2015-x2.png"), ("c-ku", "buffett-ku-2007-x2.png"), ("c-pitch", "buffett-pitch-x2.png")):
    p = A / src
    if not p.exists():
        p = A / src.replace("-x2.png", ".jpg")
    g = np.asarray(Image.open(p).convert("L")).astype(np.float32)
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    g = np.clip((g - lo) / (hi - lo), 0, 1) ** 1.1
    rng = np.random.default_rng(55)
    g = np.clip(g + rng.normal(0, 0.03, g.shape), 0, 1)[..., None]
    rgb = INK * (1 - g) + COUNTER * g
    Image.fromarray(rgb.astype(np.uint8)).save(A / f"{n}.jpg", quality=93)
    light = hx(C["explainer"]["ground"][1]) * (1 - g) + hx(C["explainer"]["type"]) * g     # for the ink-teal slides
    Image.fromarray(light.astype(np.uint8)).save(A / f"{n}-light.jpg", quality=93)
    # option b twin of the wild photos is not needed (b reuses a's pages)
print("options layers ✓")
