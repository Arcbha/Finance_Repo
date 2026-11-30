#!/usr/bin/env python3
"""engine/sameness.py — the holistic answer to "posts keep looking the same" (editor 2026-11-30: "How many detectors we will make
… today its round sometime later its going to be something else. Can you find more holistic way or find the reason why it lands
back to such designs repetitive"). E-077.

Why posts landed back on the same designs (premarket-2026-11-30 investigation):
  1. COPIED BUILDS — a run started from an earlier post's build/slides.html and tools/render_slides.py; the skeleton carried its
     look (corner glow, depth vignette, grain, a horizon prop at the foot). Page-structure overlap: copies 0.41–0.57, independent
     builds ≤ 0.35.
  2. NO VISUAL MEMORY — rotation ledgers stored NAMES; no agent looked at the last posts' pictures before concepting, so a renamed
     sun ("two-ledges-sun-gap", "dusk-sun-skyline") passed as new.
  3. ONE MEDIUM — every slide hand-drawn in SVG by the same agent: its cheapest primitives are circles, arcs, rect stacks and
     radial gradients → suns, coins, dials, skylines, glow blobs.
  4. THE CLOCK AS THE IDEA — pre/post-market worlds were time-of-day ("first light", "nightfall", "Monday dawn") → a sun on a horizon.
  5. THREAD RULES read as "repeat the cover's prop on every slide".
A detector per shape can't keep up; these work on the causes and learn new repeats by looking:

    python3 engine/sameness.py brief <slug>      → <post>/recent.jpg (the last 5 posts' contact sheets, newest first) + the
                                                   resting list. The director / poster-artist VIEW it before concepting.
    python3 engine/sameness.py skeleton <slug>   → page-structure overlap of build/*.html with the last 6 posts (gate "Fresh build")
    python3 engine/sameness.py resting [<slug>]  → elements seen in ≥ 2 of the last 5 posts: they rest for this post
    python3 engine/sameness.py record <slug> --elements "sun disc on a horizon; skyline of bars along the foot; …"
                                                 → the freshness agent's open-vocabulary list of this post's visual elements
    python3 engine/sameness.py check <slug>      → gate "Sameness review": review written, PASS, elements recorded, none resting
    python3 engine/sameness.py ledger            → every post's elements

The freshness agent (.claude/agents/freshness.md) looks at this post's contact sheet next to recent.jpg, names every visual element
in plain words (shapes, props, compositions, textures, layouts, light effects — not colours: the colorist's gates own colour),
reuses the ledger's wording when it is the same element (so counts add up), and fails any element that is resting. The vocabulary
grows by itself: whatever starts repeating next — not only circles — is caught after two posts.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAR = ROOT / "studio/carousels"
LEDGER = CAR / "sameness.json"
PALETTE_REG = CAR / "palettes.json"
WINDOW, REST_AT, SKEL_N, SKEL_MAX = 5, 2, 6, 0.40


def base(x):
    return re.sub(r"-v\d+$", "", str(x))


def recent(slug, n):
    """the last n OTHER published posts, oldest → newest (palettes.json is written when a post passes)"""
    reg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    keep = {}
    for k in reg:                                  # a -v2 rebuild replaces its draft: one post, the newest version
        if base(k) != base(slug):
            keep.pop(base(k), None); keep[base(k)] = k
    return list(keep.values())[-n:]


def ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {"posts": {}}


def key(e):
    return re.sub(r"\s+", " ", e.strip().lower().rstrip("."))


def resting(slug):
    """element → [posts] for elements in ≥ REST_AT of the last WINDOW posts"""
    L = ledger()["posts"]
    seen = {}
    for p in recent(slug, WINDOW):
        for e in L.get(p, {}).get("elements", []):
            seen.setdefault(key(e), []).append(p)
    return {e: ps for e, ps in seen.items() if len(set(ps)) >= REST_AT}


# ---------------------------------------------------------------- copied builds
def _shingles(text):
    t = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'|`[^`]*`', "S", text)
    t = re.sub(r"#[0-9a-fA-F]{3,8}\b|\d+(\.\d+)?", "N", t)
    w = re.findall(r"[A-Za-z_]+|[{}()\[\]<>=:;.,+\-*/]", t)
    return {" ".join(w[i:i + 6]) for i in range(len(w) - 5)}


def _pages(slug):
    d = CAR / slug / "build"
    return sorted(d.glob("*.html")) if d.is_dir() else []


def skeleton(slug):
    """[(other post, overlap)] for this post's slide pages against the last SKEL_N posts'"""
    mine = set().union(*[_shingles(p.read_text(errors="ignore")) for p in _pages(slug)]) if _pages(slug) else set()
    out = []
    if not mine:
        return out
    for o in recent(slug, SKEL_N):
        theirs = set().union(*[_shingles(p.read_text(errors="ignore")) for p in _pages(o)]) if _pages(o) else set()
        if theirs:
            out.append((o, round(len(mine & theirs) / min(len(mine), len(theirs)), 2)))
    return out


# ---------------------------------------------------------------- visual memory
def brief(slug):
    from PIL import Image, ImageDraw
    posts = list(reversed(recent(slug, WINDOW)))
    sheets = [(p, CAR / p / "contact.jpg") for p in posts if (CAR / p / "contact.jpg").exists()]
    d = CAR / slug
    d.mkdir(parents=True, exist_ok=True)
    if not sheets:
        print("no earlier contact sheets"); return None
    W = 2400
    rows = []
    for p, f in sheets:
        im = Image.open(f).convert("RGB")
        im = im.resize((W, int(im.height * W / im.width)))
        lab = Image.new("RGB", (W, 44), (245, 245, 245))
        ImageDraw.Draw(lab).text((12, 10), p, fill=(20, 20, 20), font_size=26)
        rows += [lab, im]
    out = Image.new("RGB", (W, sum(r.height for r in rows)), (255, 255, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height
    out.save(d / "recent.jpg", quality=80)
    rest = resting(slug)
    print(f"✓ {(d / 'recent.jpg').relative_to(ROOT)} · last {len(sheets)} posts: " + ", ".join(p for p, _ in sheets))
    print("Resting for this post (seen in ≥ 2 of the last 5 — don't use, not even renamed):")
    for e, ps in sorted(rest.items(), key=lambda kv: -len(kv[1])):
        print(f"  · {e}  ({', '.join(ps)})")
    if not rest:
        print("  (none)")
    return d / "recent.jpg"


# ---------------------------------------------------------------- the freshness review
def record(slug, elements):
    L = ledger()
    els = [key(e) for e in re.split(r"[;\n]", elements) if e.strip()]
    L["posts"][slug] = {"elements": els}
    LEDGER.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {len(els)} elements recorded for {slug}")


def problems(slug):
    """[(gate, ok, seen, want)] for engine/carousel.py"""
    rows = []
    sk = skeleton(slug)
    hi = [f"{o} {v}" for o, v in sk if v > SKEL_MAX]
    rows.append(("Fresh build", not hi, ("overlaps " + ", ".join(hi)) if hi else (f"max overlap {max((v for _, v in sk), default=0)}" if sk else "no slide pages"),
                 f"page structure overlap ≤ {SKEL_MAX} with each of the last {SKEL_N} posts: write this post's slide pages from scratch, never from another post's build (E-077)"))
    rv = CAR / slug / "sameness.md"
    els = ledger()["posts"].get(slug, {}).get("elements", [])
    rest = resting(slug)
    hit = [e for e in els if e in rest]
    verdict = re.search(r"^Verdict:\s*(PASS|FAIL)", rv.read_text(), re.M) if rv.exists() else None
    stale = rv.exists() and (CAR / slug / "contact.jpg").exists() and rv.stat().st_mtime < (CAR / slug / "contact.jpg").stat().st_mtime - 60
    probs = []
    if not rv.exists():
        probs.append("no sameness.md (freshness agent: review <slug>)")
    elif not verdict or verdict.group(1) != "PASS":
        probs.append("review verdict is not PASS")
    elif stale:
        probs.append("review is older than the latest render — review again")
    if not els:
        probs.append("no elements recorded (sameness.py record)")
    if hit:
        probs.append("resting elements used: " + "; ".join(f"{e} ({', '.join(rest[e])})" for e in hit))
    rows.append(("Sameness review", not probs, "; ".join(probs) or f"PASS · {len(els)} elements, none resting ({len(rest)} resting)",
                 "the freshness agent compares the render with the last 5 posts; nothing seen in ≥ 2 of them comes back"))
    return rows


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "brief":
        brief(a[1])
    elif cmd == "skeleton":
        for o, v in skeleton(a[1]):
            print(f"{'✗' if v > SKEL_MAX else '✓'} {o}: {v}")
    elif cmd == "resting":
        for e, ps in resting(a[1] if len(a) > 1 else "").items():
            print(f"{e}  ({', '.join(ps)})")
    elif cmd == "record":
        if "--elements" not in a:
            sys.exit("record <slug> --elements \"a; b; c\"")
        record(a[1], a[a.index("--elements") + 1])
    elif cmd == "check":
        rows = problems(a[1])
        for name, ok, seen, want in rows:
            print(f"{'✓' if ok else '✗'} {name} · {seen} · want {want}")
        sys.exit(0 if all(r[1] for r in rows) else 1)
    elif cmd == "ledger":
        for p, v in ledger()["posts"].items():
            print(f"{p}: {'; '.join(v.get('elements', []))}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
