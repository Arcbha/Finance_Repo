"""the reviewer's named examples, a reordered and recoloured control, and all 216 inner pairs, read by engine/likeness.py. scores.py BEFORE R1 R2 COVERS TMP
  python3 scores.py pages/before pages/r1 pages/r2 pages/stand.json /tmp/empty
BEFORE, R1, R2: one folder a story, NN.jpg|png and forms.json ({slide: page form}); COVERS: {set: {story: where the words stand}}; TMP: an empty folder"""
import itertools, json, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "engine"))
import likeness as L
roots, stand, tmp = [Path(x) for x in sys.argv[1:4]], json.loads(Path(sys.argv[4]).read_text()), Path(sys.argv[5])
S = ("airports", "banking", "tax", "basmati")
def load(root, key):
    out = {}
    for s in S:
        forms = json.loads((root / s / "forms.json").read_text())
        out[s] = {n: L.seen(next((root / s).glob(f"{n:02d}.*")), {"form": "cover", "words": stand[key][s]} if n == 1 else {"form": forms.get(str(n))}) for n in range(1, 8)}
    return out
sets = {k: load(r, k) for k, r in zip(("before", "revision 1", "revision 2"), roots)}
line = lambda p: f"shape {p['shape']:.3f}  place {p['place']:.3f}  {p['same'] or 'not the same'}" + (f"  RETURNS: {'; '.join(p['recurs'])}" if p["recurs"] else "")
NAMED = [("banking", 1, "basmati", 1), ("airports", 2, "tax", 2), ("tax", 1, "tax", 5), ("airports", 1, "tax", 1), ("airports", 1, "banking", 1), ("banking", 1, "tax", 1), ("banking", 2, "tax", 5), ("banking", 4, "tax", 7)]
print("NAMED EXAMPLES")
for a, i, b, j in NAMED:
    print(f"  {a} {i} / {b} {j}")
    for k, v in sets.items():
        print(f"     {k:<11} {line(L.pair(v[a][i], v[b][j]))}")
print("\nCONTROL: banking of revision 2, its six inner pages in another order and with red, green and blue exchanged and the light turned round, against itself")
order, ctl = {2: 5, 3: 7, 4: 2, 5: 6, 6: 3, 7: 4}, {}
for n, m in order.items():
    r, g, b = Image.open(next((roots[2] / "banking").glob(f"{n:02d}.*"))).convert("RGB").split()
    f = tmp / f"{m}.png"; Image.merge("RGB", (g, b, r)).save(f); ctl[m] = [L.seen(f)]
got = L.posts({1: [sets["revision 2"]["banking"][1]], **{n: [sets["revision 2"]["banking"][n]] for n in order}}, {1: [sets["revision 2"]["banking"][1]], **ctl})
for p in sorted(got["same"], key=lambda p: p["mine"]):
    print(f"  slide {p['mine']} found again as slide {p['theirs']}: shape {p['shape']:.3f}  place {p['place']:.3f}  {p['same']}" + ("" if order[p["mine"]] == p["theirs"] else "  (not the copy)"))
print("\nALL 216 INNER PAIRS OF DIFFERENT STORIES")
for k, v in sets.items():
    got = [(f"{a} {i} / {b} {j}", L.pair(v[a][i], v[b][j])) for a, b in itertools.combinations(S, 2) for i in range(2, 8) for j in range(2, 8)]
    f = lambda t: [n for n, p in got if p["same"] == t]
    near = sorted(((p["place"], n) for n, p in got if p["place"] >= L.HABIT), reverse=True)
    print(f"  {k}: mean shape {sum(p['shape'] for _, p in got) / len(got):.3f}, mean place {sum(p['place'] for _, p in got) / len(got):.3f}; same page {f('same page')}; same recipe {f('same recipe')}; {len(near)} pairs with busy and calm parts alike (0.80 up)")
    for q, n in near:
        print(f"       {q:.2f}  {n}")
