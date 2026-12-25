#!/usr/bin/env python3
"""engine/reserve_stories.py — too few usable stories: the next ranked articles, one more extraction, or a shorter post (2026-12-23).

Test 11 run 3 of premarket-2026-12-22 stopped because its fact pack held 2 usable facts, with seven ranked candidates never opened.
Counting facts also hid the real question: a roundup needs different STORIES, and two facts from one article are one story.

After the first extraction (engine/trial_facts.py, switch economics.budget.phases "12_reserve_stories"):
  1. count the different stories among the usable facts (facts sharing an article or a candidate cluster are one story);
  2. fewer than TARGET → read the next ranked candidates nobody has sent to the model, and make ONE extra DeepSeek call on those
     articles alone. New facts get new keys, so slides already built on the old keys stay valid;
  3. still short → a pre-market post runs with fewer slides (7, or 6), never with a story told twice or a thin one kept to fill a
     slide. Post-market keeps its 8 slides (slides 6 and 7 are permanent, editor 2026-12-14) and stops below what it needs.

The slide count is code's decision, saved in <post>/edition-size.json; the plan, the merge and the "Format slides" gate read it.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
FULL = 8
TARGET = 5            # five story slides (2–6) in an 8-slide roundup
EXTRA_ARTICLES = 6    # one supplementary call, never a search
SHORTEST = 6          # cover · two or three stories · closing · follow


def clusters(slug):
    """[[links of one candidate story], …] in rank order"""
    m = re.search(r"(\d{4}-\d{2}-\d{2})", slug)
    name = "post-candidates.json" if slug.startswith("postmarket-") else "candidates.json"
    f = ROOT / "news/morning" / (m.group(1) if m else "") / name
    try:
        cands = json.loads(f.read_text()).get("candidates") or []
    except (OSError, ValueError):
        return []
    import edition_clock
    # E-333: a story whose one article came out after the post's cutoff is no reserve; it would be read and refused
    return [c.get("links") or [] for c in cands if len(c.get("links") or []) > 1 or not edition_clock.too_new(slug, c.get("newest"))]


def stories(rows, reg, ranked):
    """[{fact ids}] — the different stories the usable facts tell"""
    url = {r["id"]: r.get("url", "") for r in reg}
    group = {u: i for i, links in enumerate(ranked) for u in links}
    out = []                                              # [(marks, fact ids)]
    for r in rows:
        if r.get("status") != "OK":
            continue
        marks = {("s", s) for s in (r.get("verified_in") or r.get("cited") or [])}
        marks |= {("c", group[url[s]]) for _, s in list(marks) if url.get(s) in group}
        marks = marks or {("f", r["id"])}
        ids = {r["id"]}
        for old in [o for o in out if o[0] & marks]:
            out.remove(old)
            marks, ids = marks | old[0], ids | old[1]
        out.append((marks, ids))
    return [ids for _, ids in out]


def next_links(reg, ranked, sent):
    """the ranked candidates the model has not seen, best first: one article each, then their second outlet"""
    seen = {r["url"] for r in reg if r["id"] in sent}
    refused = {r["url"] for r in reg if not r.get("ok")}
    fresh = [[u for u in links if u not in refused] for links in ranked if not seen & set(links)]
    return [links[k] for k in (0, 1) for links in fresh if len(links) > k][:EXTRA_ARTICLES]


def size(slug, count):
    """→ slides for this many article stories, or 0 when the post can't stand. Pre-market's slide 2 is GIFT Nifty from market data."""
    if not slug.startswith("premarket-"):
        return FULL if count >= TARGET else 0
    slides = min(FULL, count + 1 + 3)                     # the market-data slide + cover, closing and follow
    return slides if slides >= SHORTEST else 0


def save_size(slug, slides, count):
    f = ROOT / "studio/carousels" / slug / "edition-size.json"
    f.write_text(json.dumps({"slides": slides, "stories": count, "by": "engine/reserve_stories.py",
                             **({"why": f"{count} different stories qualified after the reserve articles"} if slides < FULL else {})},
                            indent=1) + "\n")


def slides_of(slug, folder=None):
    """the engine's slide count for this post, or None (every post before this, and every other kind)"""
    try:
        got = json.loads(((folder or ROOT / "studio/carousels" / slug) / "edition-size.json").read_text())
    except (OSError, ValueError):
        return None
    n = got.get("slides")
    ok = got.get("by") == "engine/reserve_stories.py" and isinstance(n, int)
    return n if ok and (n == FULL or (slug.startswith("premarket-") and SHORTEST <= n < FULL)) else None


def fill(slug, rows, single_source):
    """→ (rows, stories, slides). Makes at most one extra call."""
    import fact_pack
    d = ROOT / "studio/carousels" / slug
    read = lambda: json.loads((d / "sources.json").read_text())  # noqa: E731
    ranked = clusters(slug)
    reg = read()
    count = len(stories(rows, reg, ranked))
    if count < TARGET:
        sent = set(fact_pack.sent_ids(slug))
        links = next_links(reg, ranked, sent)
        if links:
            print(f"{count} different stories (want {TARGET}): reading {len(links)} reserve article(s), one extra call")
            rows = fact_pack.supplement(slug, links, rows, single_source)
            count = len(stories(rows, read(), ranked))
    slides = size(slug, count)
    if slides:
        save_size(slug, slides, count)
        if slides < FULL:
            print(f"shorter edition: {count} different stories → {slides} slides")
    return rows, count, slides
