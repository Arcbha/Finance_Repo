"""Build a blind headline/dek review from benchmark JSON. Never sends a model request."""
import argparse
import html
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def voice_hints():
    """Use the voice guide and aggregate patterns only. No previous editorial lines in the prompt."""
    import audit_learn
    guide = (ROOT / "studio/VOICE.md").read_text()
    section = guide.partition("## Slide copy")[2].split("##", 1)[0]
    rules = [re.sub(r"\s*\(\d+ pages?\)\s*$", "", x) for x in section.splitlines() if x.startswith("- ")]
    headings = []
    for slug in sorted(audit_learn.editor_liked())[-8:]:
        path = ROOT / "studio/carousels" / slug / "carousel.json"
        if path.is_file():
            headings.extend(s["heading"] for s in json.loads(path.read_text())["slides"] if s.get("heading"))
    if headings:
        sizes = sorted(len(h.split()) for h in headings)
        rules.append(f"Typical headline length in liked editions: {sizes[len(sizes)//2]} words. Use fresh phrasing.")
    # The blind vote split evenly. Carry forward the winning structures without replaying old headlines.
    rules.insert(0, "For results and prices, lead with the specific number and its context. "
                    "For policy, name the condition that still has to be met. For explainers, "
                    "lead with who is affected or what changed. Avoid unexplained acronyms.")
    return "\n".join(rules)[:750]


def blind(results, rng=None):
    rng = rng or random.SystemRandom()
    groups = []
    for result in results:
        pool = []
        for n, new in result["deepseek"].items():
            old = result["shipped"][n]
            pair = [(v.get("heading"), v.get("dek")) for v in (old, new)]
            if all(h and d for h, d in pair) and pair[0] != pair[1]:
                pool.append((result["slug"], n, pair))
        rng.shuffle(pool)
        groups.append(pool)
    chosen = []
    while len(chosen) < 10:
        available = [g for g in groups if g]
        if not available:
            raise ValueError("need ten distinct pairs with complete headlines and deks")
        rng.shuffle(available)
        chosen.extend(g.pop() for g in available[:10-len(chosen)])
    rng.shuffle(chosen)
    labels = list("AAAAABBBBB")
    rng.shuffle(labels)
    lines = ["# Which version would you publish?", "",
             "Pick A, B or neither for each pair. Consider clarity, voice and what a retail investor would learn.", ""]
    key = {}
    for i, ((slug, n, pair), label) in enumerate(zip(chosen, labels), 1):
        if label == "A":
            pair.reverse()
        key[i] = dict(slug=slug, slide=n, deepseek=label)
        lines.extend([f"## {i}", ""])
        for letter, (head, dek) in zip("AB", pair):
            h, d = (html.escape(" ".join(x.replace("*", "").split())) for x in (head, dek))
            lines.extend([f"**{letter} · {h}**", "", d, ""])
    return "\n".join(lines), key


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    page, key = blind(json.loads(args.benchmark.read_text())["results"])
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "blind-review.md").write_text(page)
    (args.out / "answer-key.json").write_text(json.dumps(key, indent=2) + "\n")
