#!/usr/bin/env python3
"""engine/follow.py — the solo "Follow Rupee Mechanics" last slide: pick a line, keep lines rotating.

    python3 engine/follow.py suggest <slug> [--top 3]   → lines ranked for the story (deal, results, IPO, macro, price move …),
                                                          resting lines listed apart
    python3 engine/follow.py record <slug> <line id>    → studio/follow/used.json (a line rests `rest` posts, default 8)
    python3 engine/follow.py list                       → id · theme · fits · head

Editor 2026-11-25: "implement a rule nowonwards that follow ruppe mehcnaics as the last solo slide … come up with new creatives
on why to follow us, for latest capital market updates, latest foresights, for anything big happening". The rule:
studio/follow/README.md; the audit gate "Follow slide" in engine/carousel.py.
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "studio/follow"

# story tags from the post's own words (carousel.json, notes.md, news/inbox meta) → line `fits`
TAGS = {
    "deal": r"\b(deal|acqui|merger|takeover|open offer|stake|buyout|promoter)",
    "results": r"\b(results?|quarter|q[1-4]|profit|revenue|ebitda|earnings|margin)",
    "ipo": r"\b(ipo|listing|lists? on|grey market|gmp|anchor)",
    "macro": r"\b(rbi|fed|repo|inflation|budget|gdp|rate cut|rate hike|fomc)",
    "policy": r"\b(sebi|policy|ban|tariff|duty|regulat|government)",
    "global": r"\b(us |nasdaq|wall street|s&p|dow|china|global|dollar)",
    "price-move": r"\b(crash|fell|fall|plunge|surge|rall|jump|lower circuit|upper circuit|52-week|record high)",
    "commodity": r"\b(gold|silver|crude|oil|metal|copper|steel price)",
    "sector": r"\b(sector|industry|pharma|banks?|auto|it stocks|metals)",
}


def lib():
    return json.loads((LIB / "lines.json").read_text())


def used():
    p = LIB / "used.json"
    return json.loads(p.read_text()) if p.exists() else {}


def resting(slug=None):
    """line ids used by the last `rest` posts (other than `slug`)"""
    L, u = lib(), used()
    recent = sorted(((v.get("at", ""), k, v["line"]) for k, v in u.items() if k != slug), reverse=True)[: int(L.get("rest", 8))]
    return {line for _, _, line in recent}


def story_text(slug):
    out = []
    for p in (ROOT / "studio/carousels" / slug / "script.md", ROOT / "studio/reels" / slug / "script.md",
              ROOT / "news/inbox" / slug / "meta.json", ROOT / "news/inbox" / slug / "article.md"):
        if p.exists():
            out.append(p.read_text(errors="ignore")[:20000])
    return " ".join(out).lower()


def suggest(slug, top=3):
    txt = story_text(slug)
    counts = {t: len(re.findall(rx, txt)) for t, rx in TAGS.items()}
    top_n = max(counts.values() or [0])
    tags = {t for t, n in counts.items() if n >= 3 and n >= top_n * 0.25}   # the story's main themes, not every passing word
    rest = resting(slug)
    scored = []
    for l in lib()["lines"]:
        hit = len(tags & set(l["fits"]))
        scored.append((hit * 2 + (1 if "any" in l["fits"] else 0), l))
    scored.sort(key=lambda x: -x[0])
    print(f"Follow slide · {slug} · story tags: {', '.join(sorted(tags)) or '—'}")
    n = 0
    for sc, l in scored:
        if l["id"] in rest:
            continue
        n += 1
        print(f"{n}. [{l['id']}] {l['head']}\n   {l['sub']}   (theme {l['theme']} · score {sc})")
        if n >= top:
            break
    if rest:
        print("resting:", ", ".join(sorted(rest)))


def record(slug, line):
    ids = {l["id"] for l in lib()["lines"]}
    if line not in ids:
        sys.exit(f"no line '{line}' in studio/follow/lines.json")
    u = used(); u[slug] = {"line": line, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (LIB / "used.json").write_text(json.dumps(u, indent=1) + "\n")
    print(f"recorded {slug} → {line}")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("suggest"); s.add_argument("slug"); s.add_argument("--top", type=int, default=3)
    r = sp.add_parser("record"); r.add_argument("slug"); r.add_argument("line")
    sp.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "suggest":
        suggest(a.slug, a.top)
    elif a.cmd == "record":
        record(a.slug, a.line)
    else:
        for l in lib()["lines"]:
            print(f"{l['id']:<22} {l['theme']:<13} {','.join(l['fits']):<28} {l['head']}")


if __name__ == "__main__":
    main()
