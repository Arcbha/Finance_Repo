#!/usr/bin/env python3
"""engine/follow.py — the follow calls (slide 3's footer + the solo last slide): a fresh line per post, never a repeat.

    python3 engine/follow.py suggest <slug> [--top 3]   → library lines as INSPIRATION for the story + the recent lines to avoid
    python3 engine/follow.py check <slug>               → the novelty gate on this post's own follow lines (head, sub, slide 3)
    python3 engine/follow.py record <slug> [line id]    → studio/follow/used.json (the ledger: id + the words actually used)
    python3 engine/follow.py list                       → id · theme · fits · head

Editor 2026-11-25: "implement a rule nowonwards that follow ruppe mehcnaics as the last solo slide … come up with new creatives
on why to follow us, for latest capital market updates, latest foresights, for anything big happening". Editor 2026-11-30:
"Follow XX for such foresights in advance. This is being repeated, we need to change it to more dynamic." → from 2026-11-30
every post writes its OWN follow lines from its own story (lines.json is inspiration, never copied) and the novelty gate
fails a head/sub/slide-3 line that echoes any of the last WINDOW posts or a library line. Brand from 2026-11-30: The Rupee
Magazine (engine/brand.json); posts made before keep "Rupee Mechanics" (brand.json `formerly.posts`), never re-rendered.
Rules: studio/follow/README.md; gates "Follow slide" / "Follow on slide 3" in engine/carousel.py.
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import story  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "studio/follow"
CAROUSELS = ROOT / "studio/carousels"
BRAND = json.loads((ROOT / "engine/brand.json").read_text())

WINDOW, JACCARD, NGRAM = 15, 0.6, 4          # novelty: last 15 posts · token-set similarity ≥ 0.6 · a shared ≥ 4-word phrase
OWN = "own"                                  # `follow: "own"` = the post wrote its own line (the default from 2026-11-30)
STOP = set("a an the of to on in at by with from and or its it is up into onto over for that this which as we you your our be "
           "are was so do does what how why when who before after every each one".split())
BRAND_WORDS = {"follow", "the", "rupee", "magazine", "mechanics"}
GENERIC = {"market", "markets", "stock", "stocks", "story", "stories", "news", "next", "time", "money", "move", "moves", "day",
           "today", "big", "first", "new", "explained", "plain", "english", "india", "indian"}   # never the "tie to the story" on their own


# ---------------------------------------------------------------- brand by post
def legacy(slug):
    """a post made under the old name (brand.json formerly.posts): it keeps "Rupee Mechanics" and the library-id follow rules"""
    return str(slug) in set(BRAND.get("formerly", {}).get("posts", []))


def brand_name(slug=None):
    return BRAND["formerly"]["name"] if slug and legacy(slug) else BRAND["name"]


def brand_wordmark(slug=None):
    return BRAND["formerly"]["wordmark"] if slug and legacy(slug) else BRAND["wordmark"]


def follow_phrase(slug=None):
    return f"Follow {brand_name(slug)}"


def phrase_rx(slug=None):
    """OCR-tolerant regex for "Follow <brand>" ("The" may drop out of an OCR read)"""
    ws = brand_name(slug).lower().split()
    if ws[0] == "the":
        return r"follow\W*(?:the\W*)?" + r"\W*".join(ws[1:])
    return r"follow\W*" + r"\W*".join(ws)


# ---------------------------------------------------------------- library (inspiration)
def lib():
    return json.loads((LIB / "lines.json").read_text())


def used():
    p = LIB / "used.json"
    return json.loads(p.read_text()) if p.exists() else {}


def resting(slug=None):
    """library line ids used by the last `rest` posts (other than `slug`)"""
    L, u = lib(), used()
    recent = sorted(((v.get("at", ""), k, v.get("line")) for k, v in u.items()
                     if k != slug and v.get("line") not in (None, OWN) and not v.get("backfill")),
                    reverse=True)[: int(L.get("rest", 8))]
    return {line for _, _, line in recent}


FALLBACK = "stay-ahead"   # editor 2026-11-29: "in case not, then mention: for such stock market news follow Rupee Mechanics to stay ahead"

# story tags from the post's own words (carousel.json, notes.md, news/inbox meta) → line `fits`
TAGS = {
    "deal": r"\b(deal|acqui|merger|takeover|open offer|stake|buyout|promoter)",
    "results": r"\b(results?|quarter|q[1-4]|profit|revenue|ebitda|earnings|margin)",
    "ipo": r"\b(ipo|grey market|gmp|anchor investor|price band|allotment|subscri)",   # not "listing": a holding company that MAY list is not an IPO to apply for (E-073)
    "macro": r"\b(rbi|fed|repo|inflation|budget|gdp|rate cut|rate hike|fomc)",
    "policy": r"\b(sebi|policy|ban|tariff|duty|regulat|government)",
    "global": r"\b(us |nasdaq|wall street|s&p|dow|china|global|dollar)",
    "price-move": r"\b(crash|fell|fall|plunge|surge|rall|jump|lower circuit|upper circuit|52-week|record high)",
    "commodity": r"\b(gold|silver|crude|oil|metal|copper|steel price)",
    "sector": r"\b(sector|industry|pharma|banks?|auto|it stocks|metals)",
}


def spec_of(slug):
    cj = CAROUSELS / slug / "carousel.json"
    try:
        return json.loads(cj.read_text()) if cj.exists() else {}
    except Exception:  # noqa: BLE001
        return {}


def story_text(slug):
    out, story = [], slug
    spec = spec_of(slug)
    if spec:
        story = spec.get("story") or slug
        out.append(" ".join(str(x) for s_ in spec.get("slides", [])[:-1] for x in (s_.get("copy") or [s_.get("title", ""), s_.get("heading", ""), s_.get("dek", "")])))
    for p in (CAROUSELS / slug / "script.md", CAROUSELS / slug / "notes.md", ROOT / "studio/reels" / slug / "script.md",
              ROOT / "news/inbox" / story / "meta.json", ROOT / "news/inbox" / story / "article.md"):
        if p.exists():
            out.append(p.read_text(errors="ignore")[:20000])
    return " ".join(out).lower()


def story_tags(slug):
    txt = story_text(slug)
    counts = {t: len(re.findall(rx, txt)) for t, rx in TAGS.items()}
    top_n = max(counts.values() or [0])
    return {t for t, n in counts.items() if n >= 3 and n >= top_n * 0.25}   # the story's main themes, not every passing word


def fits_story(slug, line_id):
    """editor 2026-11-29 ("Ipo has what relevance to the tata story. Always mention a text which has a relevance to story"): a follow
    line must share a theme with THIS story; "any" alone is not enough. None fits → the general FALLBACK line, which always fits."""
    if line_id == FALLBACK:
        return True, story_tags(slug)
    l = {x["id"]: x for x in lib()["lines"]}.get(line_id)
    tags = story_tags(slug)
    return bool(l and tags & set(l["fits"])), tags


# ---------------------------------------------------------------- the post's own lines + novelty (2026-11-30)
def _toks(t):
    return [w for w in re.findall(r"[a-z0-9']+", str(t).lower().replace("’", "'"))]


def _core(t):
    """words of a follow line without the brand call ("Follow The Rupee Magazine" never counts as a repeat)"""
    return _toks(re.sub(r"(?:follow\W+)?(?:the\W+)?rupee\W+(?:magazine|mechanics)", " ", str(t).lower()))


def _content(ws):
    return {w for w in ws if w not in STOP and w not in BRAND_WORDS and len(w) > 2}


# who the line speaks to: every last slide must name its readers, so naming them again is no repeated line. Three of twelve saved
# plans bought a second Sol call on "Indian retail investors can" (2026-12-24, E-263)
READERS = {"indian", "india", "retail", "investor", "investors"}


def similar(a, b):
    """near-identical: token-set similarity ≥ JACCARD, or a shared phrase of ≥ NGRAM words (with ≥ 2 content words in it)"""
    wa, wb = _core(a), _core(b)
    ca, cb = _content(wa), _content(wb)
    if ca and cb and len(ca & cb) / len(ca | cb) >= JACCARD:
        return f"{len(ca & cb) / len(ca | cb):.2f} word overlap"
    grams = lambda ws: {tuple(ws[k:k + NGRAM]) for k in range(len(ws) - NGRAM + 1)}
    for g in grams(wa) & grams(wb):
        if len(_content(g) - READERS - {"can", "see"}) >= 2:      # "can see what the" is how every such line is built, nobody's own words (E-464)
            return f"the phrase \"{' '.join(g)}\""
    return None


def taken(slug, n=WINDOW):
    """the last posts' closing lines, for the writer to steer clear of before it writes"""
    return [str(t.get(w)) for _, _, t in history(slug, n) for w in ("head", "sub") if t.get(w)]


def post_id(slug):
    return story.story(slug, CAROUSELS.parent.parent)


def follow_texts(spec):
    """the words a post used for its follow calls: head + sub (last slide) and slide 3's follow sentence"""
    sl = spec.get("slides") or []
    out = {}
    if sl and sl[-1].get("type") == "end":
        last = sl[-1]
        copy = [str(x) for x in (last.get("copy") or [])]
        out["head"] = str(last.get("line") or (copy[0] if copy else ""))
        out["sub"] = str(last.get("cta") or (copy[1] if len(copy) > 1 else ""))
    if len(sl) > 2:
        s3 = next((str(x) for x in (sl[2].get("copy") or []) if re.match(r"\s*follow\b", str(x), re.I)), "")
        if s3:
            out["s3"] = s3
    return {k: v for k, v in out.items() if v.strip()}


def job_of(k):
    try:
        return json.loads((ROOT / f"studio/jobs/{k}.json").read_text())
    except (OSError, ValueError):
        return {}


def planned(slug):
    """when the post's plan, which writes its follow lines, was last made ("" when no step row says)"""
    try:
        rows = [json.loads(x) for x in (CAROUSELS / slug / "steps.jsonl").read_text().splitlines() if '"controller:plan"' in x]
    except (OSError, ValueError):
        return ""
    return max((str(r.get("at") or "") for r in rows if r.get("status") == "done"), default="")


def wrote_later(slug, mine):
    """the posts whose lines were written after this post's own: the later writer yields. A finished post was stopped at its tenth build because
    a post planned nine hours later had said the same (evening-2026-12-24-v2, E-554). Only for the lines the post already holds: a new line
    is held against everybody"""
    own = planned(slug)
    if not own or follow_texts(spec_of(slug)) != mine:
        return set()
    return {p.name for p in CAROUSELS.iterdir() if p.is_dir() and planned(p.name) > own}


def history(slug, n=WINDOW, skip=()):
    """the follow lines of the last n OTHER posts (newest first): carousel.json files + the used.json ledger. A post without a postDate took its
    file's time, and a fresh checkout stamps every file with today: November's posts filled the fifteen places, a plan was refused for echoing one
    (premarket-2026-12-24-v2) and midday-2026-12-26-v5 repeated the day before's line unseen"""
    rows, ledger = {}, used()
    for cj in CAROUSELS.glob("*/carousel.json"):
        k = cj.parent.name
        if post_id(k) == post_id(slug) or k in skip:
            continue
        try:
            sp = json.loads(cj.read_text())
        except Exception:  # noqa: BLE001
            continue
        job = job_of(k)
        if job.get("status") == "dead" and k not in ledger:            # it stopped before any reader saw it
            continue
        t = follow_texts(sp)
        if t:                                        # newest first: the post's own day, never the file's (below)
            mt = datetime.fromtimestamp(cj.stat().st_mtime, timezone.utc)
            named = re.search(r"(20\d\d)-?([01]\d)-?([0-3]\d)(?!\d)", k)
            day = sp.get("postDate") or named and "-".join(named.groups()) or str((ledger.get(k) or {}).get("at") or job.get("started") or mt.date())[:10]
            rows[k] = (str(day) + mt.strftime("T%H:%M:%S"), t)
    for k, v in ledger.items():
        if post_id(k) == post_id(slug) or k in skip:
            continue
        t = {x: v[x] for x in ("head", "sub", "s3") if v.get(x)}
        if t:
            rows[k] = (rows[k][0] if k in rows else v.get("at", ""), {**rows.get(k, ("", {}))[1], **t})
    return [(k, at, t) for k, (at, t) in sorted(rows.items(), key=lambda kv: kv[1][0], reverse=True)[:n]]


def novelty(slug, spec=None):
    """the 2026-11-30 gate: this post's head, sub and slide-3 follow line are its own (not legacy posts)"""
    spec = spec if spec is not None else spec_of(slug)
    mine = follow_texts(spec)
    probs = []
    if not mine.get("head") or not mine.get("sub"):
        probs.append("the follow slide needs its own `line` (head) and `cta` (sub)")
    if (mine.get("head") or mine.get("sub")) and follow_phrase(slug).lower() not in (mine.get("head", "") + " " + mine.get("sub", "")).lower():
        probs.append(f"no \"{follow_phrase(slug)}\" in the follow slide")
    # each line must differ from the last WINDOW posts, from the library (inspiration, never copied) and from each other
    others = [(f"{k} {w}", t) for k, _, ts in history(slug, skip=wrote_later(slug, mine)) for w, t in ts.items()]
    others += [(f"library `{l['id']}` {w}", l[w]) for l in lib()["lines"] for w in ("head", "sub")]
    for w, text in mine.items():
        if w == "s3" and not _content(_core(text)):
            continue                                  # a bare "Follow The Rupee Magazine" on slide 3 is the brand, not a line
        for who, t in others:
            why = similar(text, t)
            if why:
                probs.append(f"{w} \"{text[:60]}\" echoes {who} (\"{str(t)[:50]}\": {why}) — write a fresh line from this story")
                break
    if mine.get("s3") and _content(_core(mine["s3"])):
        for w in ("head", "sub"):
            if mine.get(w) and similar(mine["s3"], mine[w]):
                probs.append(f"slide 3's follow line repeats the last slide's {w} — two different calls")
    # tied to THIS post: the head + sub share a real word with the post's own slides
    body = " ".join(str(x) for s_ in (spec.get("slides") or [])[:-1] for x in [*(s_.get("copy") or []), s_.get("title", ""), s_.get("heading", ""), s_.get("dek", "")]
                    if not re.match(r"\s*follow\b", str(x), re.I))
    own = _content(_core(mine.get("head", "") + " " + mine.get("sub", ""))) - GENERIC
    if own and not own & _content(_toks(body)):
        probs.append(f"the follow head/sub share no word with this post's slides ({', '.join(sorted(own))[:80]}) — tie it to THIS subject")
    return probs


# ---------------------------------------------------------------- commands
def suggest(slug, top=3):
    tags = story_tags(slug)
    rest = resting(slug)
    scored = []
    for l in lib()["lines"]:
        hit = len(tags & set(l["fits"]))
        if hit and l["id"] != FALLBACK and not l.get("retired"):
            scored.append((hit, l))
    scored.sort(key=lambda x: -x[0])
    print(f"Follow lines · {slug} · story tags: {', '.join(sorted(tags)) or '—'} · brand \"{brand_name(slug)}\"")
    if not legacy(slug):
        print("WRITE YOUR OWN head + sub from this story (what the reader gets next time on THIS theme). The library below is\n"
              "inspiration only — copying a line, or echoing any of the last 15 posts, fails gate \"Follow slide\" (follow.py check).")
    fb = next(l for l in lib()["lines"] if l["id"] == FALLBACK)
    scored.append((0, fb))
    n = 0
    for sc, l in scored:
        if l["id"] in rest and l["id"] != FALLBACK:
            continue
        n += 1
        print(f"{n}. [{l['id']}] {l['head']}\n   {l['sub']}   (theme {l['theme']} · score {sc})")
        if n >= top:
            break
    if rest:
        print("resting:", ", ".join(sorted(rest)))
    if not legacy(slug):
        print("recent lines — don't echo:")
        for k, _, t in history(slug)[:8]:
            print(f"  {k}: " + " | ".join(t.values())[:150])


def check(slug):
    if legacy(slug):
        print(f"{slug}: made under the old name — library-id rules (gate \"Follow slide\"), no novelty gate"); return 0
    p = novelty(slug)
    print("\n".join(f"✗ {x}" for x in p) or f"✓ {slug}: follow lines are its own")
    return 1 if p else 0


def record(slug, line=None):
    spec = spec_of(slug)
    sl = spec.get("slides") or []
    line = line or (sl[-1].get("follow") if sl else None) or OWN
    ids = {l["id"] for l in lib()["lines"]}
    if line not in ids and line != OWN:
        sys.exit(f"no line '{line}' in studio/follow/lines.json (or '{OWN}')")
    u = used(); u[slug] = {"line": line, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **follow_texts(spec), "brand": brand_name(slug)}
    (LIB / "used.json").write_text(json.dumps(u, indent=1, ensure_ascii=False) + "\n")
    print(f"recorded {slug} → {line}: " + " | ".join(follow_texts(spec).values()))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("suggest"); s.add_argument("slug"); s.add_argument("--top", type=int, default=3)
    c = sp.add_parser("check"); c.add_argument("slug")
    r = sp.add_parser("record"); r.add_argument("slug"); r.add_argument("line", nargs="?")
    sp.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "suggest":
        suggest(a.slug, a.top)
    elif a.cmd == "check":
        sys.exit(check(a.slug))
    elif a.cmd == "record":
        record(a.slug, a.line)
    else:
        for l in lib()["lines"]:
            print(f"{l['id']:<22} {l['theme']:<13} {','.join(l['fits']):<28} {l['head']}" + ("  (retired)" if l.get("retired") else ""))


if __name__ == "__main__":
    main()
