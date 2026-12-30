"""every inner slide of each of the four stories against every inner slide of the other three (216 pairs), before and after. pairs.py BEFORE_DIR AFTER_DIR: one folder a story, NN.jpg|png, and its carousel.json"""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "engine"))
import likeness as L
for name, root in zip(("before", "after"), sys.argv[1:3]):
    seen = {}
    for d in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        slides = json.loads((d / "carousel.json").read_text())["slides"]
        seen[d.name] = [(n, L.seen(next(d.glob(f"{n:02d}.*")), L.way(slides[n - 1]))) for n in range(2, 8)]
    got = [(f"{a} {i} / {b} {j}", L.pair(x, y)) for a, b in itertools.combinations(seen, 2) for i, x in seen[a] for j, y in seen[b]]
    verdicts = {k: [n for n, p in got if L.verdict(p) == k] for k in ("same page", "same recipe", None)}
    print(json.dumps({"set": name, "pairs": len(got), "mean_shape": round(sum(p["shape"] for _, p in got) / len(got), 3), "mean_place": round(sum(p["place"] for _, p in got) / len(got), 3),
                      "same_page": verdicts["same page"], "same_recipe": verdicts["same recipe"], "not_known": len(verdicts[None])}, indent=1))
