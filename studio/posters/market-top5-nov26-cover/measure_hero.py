#!/usr/bin/env python3
"""Hero share of market-top5-nov26-cover, measured by difference (no estimate):
build the world twice from poster.json, once as rendered and once with `hide_hero` (no island, city, dome, rock, ropes or
ballast); every device pixel whose colour changes by more than 6 levels belongs to the hero group. Share = hero pixels / frame.
Also prints the island alone (ballast + ropes excluded) for honesty, and the title contrast + gold share of poster.png.

    python3 studio/posters/market-top5-nov26-cover/measure_hero.py
"""
import copy, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
ROOT = D.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
import poster  # noqa: E402

d, spec = poster.load(D.name)
ctx = poster.Ctx(d, spec)
mod, _ = poster.recipe(d, spec["layers"][0]["recipe"])


def build(**over):
    p = copy.deepcopy(spec["layers"][0]); p.update(over)
    name = p["out"]
    mod.build(p, ctx)
    return np.asarray(Image.open(ctx.out(name)).convert("RGB")).astype(np.int16)


full = build(out="_m_full.png")
none = build(out="_m_none.png", hide_hero=True)
island = build(out="_m_island.png", ballast=[])
hero = np.abs(full - none).max(2) > 6
isl = np.abs(island - none).max(2) > 6
print(f"hero group (island + dome + mast + rock + ropes + objects): {hero.mean() * 100:.1f} % of the frame")
print(f"island alone (dome + city + deck + rock):              {isl.mean() * 100:.1f} %")
Image.fromarray((hero * 255).astype(np.uint8)).save(ctx.out("hero-mask.png"))
for n in ("_m_full.png", "_m_none.png", "_m_island.png"):
    ctx.out(n).unlink()

# title contrast on the world layer, gold share on the poster
w = np.asarray(Image.open(ctx.out("world.png")).convert("RGB")).astype(np.float32) / 255
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
L = (lin(w) * [0.2126, 0.7152, 0.0722]).sum(2)
Lc = (lin(np.array([0xFF, 0xF3, 0xE4]) / 255) * [0.2126, 0.7152, 0.0722]).sum()
for t in json.loads((d / "measure.json").read_text())["texts"]:
    if t["role"] in ("headline", "copy"):
        b = L[int(t["t"] * 2):int(t["b"] * 2), int(t["l"] * 2):int(t["r"] * 2)]
        print(f"{t['text'][:28]:28s} {t['px']:.1f}px  contrast worst {(Lc + .05) / (np.percentile(b, 99) + .05):.2f}  median {(Lc + .05) / (np.median(b) + .05):.2f}")
a = np.asarray(Image.open(d / "poster.png").convert("RGB")).astype(int)
near = lambda h: np.abs(a - np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)])).max(2) < 26
print(f"gold family (#FFC46B + #FFD48A): {(near('#FFC46B') | near('#FFD48A')).mean() * 100:.1f} %")
