"""make_b — option b = option a's pages with the colorist's second palette (color.json options.b) and the b-recoloured pixels."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1]
C = json.loads((P / "color.json").read_text())
B = C["options"]["b"]
light = {"#E3EFE6": B["ground"][0], "#0A2540": B["type"], "#4A6577": B["type_soft"], "#FF6B5C": B["accent"],
         "#C62F25": B["accent"], "rgba(10,37,64,0.18)": B["type_soft"]}
dark = {"#0B2A3A": B["explainer"]["ground"][0], "#F2F8F3": B["explainer"]["type"], "#FF6B5C": B["explainer"]["accent"]}
files = {"a.html": ("b.html", light), "a-2.html": ("b-2.html", light), "a-3.html": ("b-3.html", dark)}
assets = {"burst-a.png": "burst-b.png", "front-a.png": "front-b.png", "cut-2015.png": "cut-2015-b.png", "col-a.png": "col-b.png",
          "dab-a.png": "dab-b.png", "mound-a.png": "mound-b.png", "cut-pitch.png": "cut-pitch-b.png"}
for src, (dst, pal) in files.items():
    h = (P / "concepts" / src).read_text()
    for k, v in {**pal, **assets}.items():
        h = h.replace(k, v)
    h = h.replace("option a ·", "option b · new palette (color.json options.b, same pixels gradient-mapped) — from option a ·", 1)
    (P / "concepts" / dst).write_text(h)
    print("✓", dst)
