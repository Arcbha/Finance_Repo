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
    python3 engine/sameness.py ledger            → canonical elements (ids, names, aliases) + every post's elements
    python3 engine/sameness.py echo <slug>       → composition similarity of the body slides vs the last 5 posts (no words)
    python3 engine/sameness.py flag "<element>" [--note "…"]  → the editor called it repetitive: rests for the next 10 posts

v2 (editor 2026-11-30: "The reviewer judges its own run … naming the same thing the same way … fix this", E-078): the ENGINE
decides which names are the same element (synonyms, stems, weighted concepts, each element's defining shape), the reviewer judges
blind (pictures only), the composition is also measured with no words, a measured echo the review missed fails the review, and
the editor's own "this again" flags rest an element for 10 posts.

The freshness agent (.claude/agents/freshness.md) looks at this post's contact sheet next to recent.jpg, names every visual element
in plain words (shapes, props, compositions, textures, layouts, light effects — not colours: the colorist's gates own colour),
reuses the ledger's wording when it is the same element (so counts add up), and fails any element that is resting. The vocabulary
grows by itself: whatever starts repeating next — not only circles — is caught after two posts.
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import story  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CAR = ROOT / "studio/carousels"
LEDGER = CAR / "sameness.json"
PALETTE_REG = CAR / "palettes.json"
WINDOW, REST_AT, SKEL_N, SKEL_MAX = 5, 2, 6, 0.40


def base(x):
    """one post id: a rebuild of the same story, or a renamed redo whose carousel.json says "replaces": "<old>" (editor 2026-11-30)"""
    return story.story(x, ROOT)


def recent(slug, n):
    """the last n OTHER posts, oldest → newest (palettes.json is written when a post passes): a live post's are those of the feed, a
    test's are all (carousel.before, E-415)"""
    import carousel
    reg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    keep = {}
    for k in carousel.before(slug, reg):           # a -v2 rebuild replaces its draft: one post, the newest version
        if base(k) != base(slug):
            keep.pop(base(k), None); keep[base(k)] = k
    return list(keep.values())[-n:]


# ---------------------------------------------------------------- the element ledger (v2: canonical ids, editor 2026-11-30)
# "The reviewer judges its own run. Its weak point is naming the same thing the same way every time … fix this" — so the
# ENGINE decides sameness of names, not the agent's memory: every phrase is reduced to canonical concepts (synonyms + stems)
# and merged with an existing element when the concepts overlap; the agent can see and correct the mapping. E-078.
STOP = set("a an the of on in at with and or to from by over under along across into its their this that every each one two "
           "three big small large little thin thick soft hard full half top bottom left right upper lower behind front back "
           "slide slides post drawn code shape shapes style look visual element his her next beside near as like is are".split())
SYN = {   # word → concept (the first word of each group)
    "sun": "sun sunrise sunset solar sunburst sunbeam sunline".split(),
    "disc": "disc disk circle circles circular round orb sphere ball dot dots ring rings halo".split(),
    "coin": "coin coins medallion token tokens".split(),
    "dial": "dial dials gauge gauges meter speedometer clock clocks compass".split(),
    "horizon": "horizon horizontal-line skyline-edge waterline".split(),
    "skyline": "skyline skylines city cityscape buildings towers tower".split(),
    "bars": "bar bars column columns histogram".split(),
    "glow": "glow glows bloom blob blobs flare radial haze aura gradient-blob light-blob".split(),
    "streak": "streak streaks ribbon ribbons band bands stripe stripes swoosh trail trails".split(),
    "arc": "arc arcs trajectory curve curves parabola jump-arc".split(),
    "dashed": "dashed dotted broken".split(),
    "figure": "figure figures man woman person people character trader mascot investor".split(),
    "portrait": "portrait headshot photo-portrait face".split(),
    "quote": "quote quotation".split(),
    "document": "document documents paper papers file files exhibit certificate receipt ticket form".split(),
    "chart": "chart charts graph plot".split(),
    "corner": "corner corners".split(),
    "foot": "foot footer base bottom-edge floor".split(),
    "time": "time-of-day night nightfall morning evening twilight daylight dawn dusk daybreak first-light".split(),
    "frame": "frame framed border window".split(),
    "grid": "grid grids lattice matrix tiles".split(),
    "map": "map maps contour contours terrain topographic".split(),
    "photo": "photo photos photograph picture image duotone".split(),
}
GENERIC = {"chart", "document", "figure", "bars", "frame", "grid", "corner", "foot", "dashed", "photo"}
SOFT = {"disc", "horizon", "dashed"}                                          # shape words that describe, not define
WEIGHT = lambda c: 0.3 if c in GENERIC else 0.8 if c in SOFT else 1.5 if c in SYN else 0.4   # a shared specific shape decides


# the hour a place is seen at, or what lies behind it, is not what the picture is of: "empty fuel station forecourt at dusk" had taken in
# "office tower at dusk" and "a desk before a night skyline", and a post its reviewer had passed was stopped (midday-2026-12-26-v7, E-553).
# "a dusk harbour" and "dawn sky" are still named by their hour
HOUR = re.compile(r"\b(?:at|by|before|against|under|in) (?:an? |the )?(?:early |late )?(?:time-of-day|night|nightfall|morning|evening|twilight|daylight|dawn|dusk|daybreak|first-light|sunset|sunrise|sundown)"
                  r"(?: (?:sky|skyline|light|horizon))?\b")


def anchor(phrase):
    """an element's defining concept: the first specific shape word in its name (sun, coin, dial, glow, skyline, portrait…)"""
    for w in re.findall(r"[a-z][a-z\-]*", HOUR.sub(" ", ZONE.sub(r"\1zone", phrase.lower()))):      # "a brass bell, top band" is no ribbon (E-719)
        c = W2C.get(w) or W2C.get(stem(w))
        if c and c not in GENERIC and c not in SOFT:
            return c
    return None
W2C = {w: c for c, ws in SYN.items() for w in ws}
MERGE_AT = 0.6


def stem(w):
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


# a band that names WHERE a picture sits ("a top picture band", "photo band above the headline") is a zone of the slide grammar, not a
# streak or ribbon in the picture: placed() and the composition echo measure zones (E-336)
ZONE = re.compile(r"\b((?:(?:top|upper|middle|lower|bottom|foot|full-width|wide)[- ](?:(?:picture|photo|image)[- ])?)|(?:picture|photo|image)[- ])(?:bands?|strips?)\b")


def concepts(phrase):
    ws = re.findall(r"[a-z][a-z\-]*", ZONE.sub(r"\1zone", phrase.lower()))
    out = set()
    for w in ws:
        if w in STOP:
            continue
        out.add(W2C.get(w) or W2C.get(stem(w)) or stem(w))
    return out


# "photo in an upper band" is the top too (midday-2026-12-20-v2, E-319)
PART = r"[- ](?:(?:picture|photo|image)[- ])?(?:half|third|part|band|strip|area|portion|section)"
PLACES = {"top": rf"top|upper{PART}", "foot": rf"foot|bottom|lower{PART}"}


def placed(phrase):
    """where a phrase puts its picture: {"top"}, {"foot"} or nothing. The engine's concepts leave "top" out, so "in a top picture band
    (slide 5)" and "framed painted illustration card at the top of slides 2, 3, 6" shared no name, although both reviewers had said
    what the measurement saw (premarket-2026-12-24, E-203)"""
    if "photo" not in concepts(phrase) and not re.search(r"\b(illustration|painting|strip)\b", phrase, re.I):
        return set()
    return {k for k, words in PLACES.items() if re.search(rf"\b({words})\b", phrase, re.I)}


def names_shared(L, mine, theirs):
    """the review named something both posts have: an element, or a picture in the same place"""
    a, b = (L["posts"].get(x, {}) for x in (mine, theirs))
    put = [{k for ph in p.get("phrases") or [] for k in placed(ph)} for p in (a, b)]
    return bool(set(a.get("elements", [])) & set(b.get("elements", [])) or put[0] & put[1])


def ledger():
    L = json.loads(LEDGER.read_text()) if LEDGER.exists() else {"posts": {}}
    if "elements" not in L:                                   # v1 → v2: names become canonical elements
        L = {"version": 2, "elements": {}, "posts": {k: {"phrases": v.get("elements", [])} for k, v in L.get("posts", {}).items()}}
        for slug, v in L["posts"].items():
            v["elements"] = [match(L, ph, create=True)[0] for ph in v["phrases"]]
    unzone(L)                                                 # E-336: idempotent, about 3 s the first time, then nothing to move
    return L


BESIDE = re.compile(r"(?i)\b(?:with|beside|behind|before|near|against|through|outside|at the end of)\b")
DRAWN = re.compile(r"(?i)\b(?:bars?|columns?|chart|graph)\b")


def is_of(name, phrase):
    """does the phrase name the element's defining shape? A skyline only when the phrase is about one, and a drawn skyline of bars is no
    photo of a street: "skyline of bars along the foot" had taken in "empty boardroom with city window photo", "glass office towers at dusk"
    and "tree-lined road beside glass office towers", and a finished post was stopped for it (midday-2026-12-24-v3, E-485)"""
    shape = anchor(name)
    if not shape or shape not in concepts(phrase):
        return not shape
    if shape == "time":
        return anchor(phrase) == "time"                   # both are about the hour, not merely seen at it (E-553)
    if shape == "sun":                                    # stone steps "under sunset sky" are no sun disc: a finished post was stopped for it (E-724)
        return "sun" in concepts(HOUR.sub(" ", phrase.lower()))
    if shape != "skyline":
        return True
    return shape in concepts(BESIDE.split(phrase)[0]) and bool(DRAWN.search(name)) == bool(DRAWN.search(phrase))


def told(phrase):
    """the concepts two phrases are compared by: not the hour a place is seen at, nor the band the picture sits in. "Oil pumpjack against a
    sunset horizon, top band" and a trolley "in the top band" had become "stacked cartons in a warehouse" through an alias "at sunset, top
    band" and the word "sacks" (evening-2027-01-01-v7, E-726)"""
    c = concepts(HOUR.sub(" ", phrase.lower()))
    return c - {"zone", "against"} if len(c - {"zone", "against"}) >= 3 else c or concepts(phrase)


def near(a, b):
    """how much of the shorter of two phrases' concepts they share, by weight (0 … 1)"""
    shared = sum(WEIGHT(x) for x in a & b)
    tot = min(sum(WEIGHT(x) for x in a) or 1, sum(WEIGHT(x) for x in b) or 1)
    return shared / tot if shared >= 0.9 else 0.0               # containment of weighted concepts: a short rewording still matches


def match(L, phrase, create=False, force_new=False):
    """→ (element id, how) — the existing element whose concepts overlap most (Jaccard ≥ MERGE_AT), else a new one"""
    c, mine = concepts(phrase), told(phrase)
    best, score = None, 0.0
    if not force_new:
        for eid, e in L["elements"].items():
            if anchor(phrase) == "skyline" and anchor(e["name"]) != "skyline" and not shows(e["name"]):
                continue                                    # a tower photo is no headline layout, whatever an old alias of it says
            if not is_of(e["name"], phrase):                # an element is its defining shape: a phrase that never names it is not it (E-336)
                continue
            for alias in [e["name"]] + e.get("aliases", []):
                j = near(mine, told(alias))
                if j > score:
                    best, score = eid, j
    if best and score >= MERGE_AT:
        e = L["elements"][best]
        if phrase not in [e["name"]] + e.get("aliases", []):
            e.setdefault("aliases", []).append(phrase)
        return best, f"same as {best} “{e['name']}” ({score:.2f})"
    if not create:
        return None, "new"
    eid = f"E{max([int(k[1:]) for k in L['elements'] if k[1:].isdigit()] + [0]) + 1:03d}"   # max+1: ids have gaps, len+1 overwrote E048
    L["elements"][eid] = {"name": phrase, "aliases": [], "concepts": sorted(c)}
    return eid, "new element"


def unzone(L):
    """E-336, once: phrases merged into an element whose defining shape they never name (a picture band read as a streak, then a tanker
    and a fuel nozzle merged into "speed streaks" through those aliases) are taken out and matched anew, all taken out first so they
    can't merge back through each other; every post that recorded them follows. → the moves"""
    out = []
    for eid, e in L["elements"].items():
        shape = anchor(e["name"])
        if shape:
            gone = [a for a in e.get("aliases", []) if not is_of(e["name"], a)]
            e["aliases"] = [a for a in e.get("aliases", []) if a not in gone]
            out += [(a, eid) for a in gone]
        kept = [e["name"]]                                     # E-726: an alias that only shared an hour or a band with the ones before it
        for al in list(e.get("aliases", [])):
            if (HOUR.search(al) or ZONE.search(al.lower())) and max(near(told(al), told(k)) for k in kept) < MERGE_AT:
                e["aliases"].remove(al)
                out.append((al, eid))
            else:
                kept.append(al)
    moves = []
    for al, eid in out:
        new, _ = match(L, al, create=True)
        moves.append((al, eid, new))
        e = L["elements"][eid]
        for v in L["posts"].values():
            if al in (v.get("phrases") or []) and eid in v.get("elements", []):
                still = any(ph != al and ph in [e["name"], *e.get("aliases", [])] for ph in v["phrases"])
                v["elements"] = list(dict.fromkeys([x for x in v["elements"] if x != eid or still] + [new]))
    return moves


def save(L):
    LEDGER.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")


def key(e):
    return re.sub(r"\s+", " ", e.strip().lower().rstrip("."))


def own(L, p):
    """the elements a post's own phrases were matched to (the name or an alias holds the phrase); a post with no phrases keeps its list"""
    v = L["posts"].get(p, {})
    said = set(v.get("phrases") or [])
    if not said:
        return list(v.get("elements", []))
    return [e for e in v.get("elements", []) if said & {L["elements"].get(e, {}).get("name"), *L["elements"].get(e, {}).get("aliases", [])}]


def window_ids(L, posts):
    """the elements the given posts really used: their own, plus a shared-shape link only to an element another of them used itself.
    E-336: the link used to reach every element in the ledger with the same defining shape, so ten phrases became about seventy
    elements and one word ("band") made a post rest on shapes nobody had shown for weeks."""
    mine = {p: own(L, p) for p in posts}
    used = {e for ids in mine.values() for e in ids}

    def named(p, e):                          # a saved link counts only where one of the post's own phrases names that shape
        shape = anchor(L["elements"].get(e, {}).get("name", ""))
        return bool(shape) and any(shape in concepts(ph) for ph in L["posts"].get(p, {}).get("phrases") or [])
    return {p: list(dict.fromkeys(mine[p] + [e for e in L["posts"].get(p, {}).get("elements", []) if e in used and named(p, e)]))
            for p in posts}


# the slide grammar (E-101, FIRM since 14 Dec) puts every slide's words and picture in fixed zones and every cover moves: an element that
# names only those (headline, dek, body, text card, picture band, video cover) is the house structure, not a look. Layout repeats are
# judged by the gates "Layout rotation" and "Composition echo"; the element ledger rests what is IN the pictures (E-336)
LAYOUT = set("headline headlines dek body text copy card cards zone rows row wordmark title kicker caption captions cover video loop looping "
             "above below beneath over under across centred centered stacked block blocks paragraph list numbered bullets bullet line lines "
             "serif sans type plain pale dark light ground grounds slide-number number numbers art stack content top-left top-right "
             "bottom-left bottom-right "
             # the cover's date line and the plate its words may need are the house's too (gate "Date label", E-610)
             "s dateline datelines date dates label labels plate plates".split())


def shows(phrase):
    plain = LAYOUT | GENERIC | SOFT | STOP
    return any(c not in plain and not all(w in plain or stem(w) in plain or w.isdigit() for w in c.split("-")) for c in concepts(phrase))


def pictured(L, eid):
    return shows(L["elements"].get(eid, {}).get("name", ""))


HOUSE_END = re.compile(r"(?i)\b(?:logo|lock-?up|sign-?off|follow|closing (?:slide|card)|end (?:slide|card)|text[- ]only)\b")


def house_end(fresh, spec):
    """the review's freshness half without what it holds against the closing slide's house design: every post ends on the follow line and the
    logo, in type alone. "text-only closing slide with logo lockup" failed a finished post (midday-2026-12-20-v3, E-405). A picture or
    any other element on that slide still counts, and so does every hit on the slides before it"""
    slides = (spec or {}).get("slides") or []
    hits = fresh.get("resting_hits") or []
    if not hits or not slides or slides[-1].get("type") != "end":
        return fresh
    left = [h for h in hits if not (isinstance(h, dict) and str(h.get("slide")) == str(len(slides)) and HOUSE_END.search(str(h.get("element") or "")))]
    if len(left) == len(hits):
        return fresh
    return {**fresh, "resting_hits": left, **({} if left else {"verdict": "PASS", "why": "only the closing slide's house design was named"})}


def resting(slug):
    """element id → [posts] for elements in ≥ REST_AT of the last WINDOW posts, plus the editor's flags (rest FLAG_REST posts)"""
    L = ledger()
    seen = {}
    rec = recent(slug, max(WINDOW, FLAG_REST))
    for p, ids in window_ids(L, rec[-WINDOW:]).items():
        for e in ids:
            seen.setdefault(e, []).append(p)
    out = {e: ps for e, ps in seen.items() if len(set(ps)) >= REST_AT and pictured(L, e)}
    for eid, e in L["elements"].items():
        fl = e.get("flagged")
        if fl and (fl["after"] not in rec or len(rec) - rec.index(fl["after"]) <= FLAG_REST):
            out.setdefault(eid, []).append(f"editor flag {fl['at']}")
    return out


def name(L, eid):
    return L["elements"].get(eid, {}).get("name", eid)


FLAG_REST = 10


def flag(phrase, note=""):
    """the editor called something repetitive (/rate notes, chat): it rests for the next FLAG_REST posts whatever the counts say"""
    L = ledger()
    eid, how = match(L, phrase, create=True)
    last = recent("", 1)
    L["elements"][eid]["flagged"] = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "note": note, "after": last[-1] if last else ""}
    save(L)
    print(f"✓ {eid} “{name(L, eid)}” ({how}) rests for the next {FLAG_REST} posts")


# ---------------------------------------------------------------- copied builds
def _shingles(text):
    t = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'|`[^`]*`', "S", text)
    t = re.sub(r"#[0-9a-fA-F]{3,8}\b|\d+(\.\d+)?", "N", t)
    w = re.findall(r"[A-Za-z_]+|[{}()\[\]<>=:;.,+\-*/]", t)
    return {" ".join(w[i:i + 6]) for i in range(len(w) - 5)}


def _pages(slug):
    """the post's own slide pages; pages written by engine/compose.py are the engine's shared builder, not a copied build (only
    their custom-<n>.html sections are the post's own code), so they are left out (2026-12-17)"""
    d = CAR / slug / "build"
    return sorted(p for p in d.glob("*.html") if COMPOSED not in p.read_text(errors="ignore")[:600]) if d.is_dir() else []


COMPOSED = '<meta name="composer" content="engine/compose.py">'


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
        print(f"  · {name(ledger(), e)}  ({', '.join(ps)})")
    if not rest:
        print("  (none)")
    return d / "recent.jpg"


# ---------------------------------------------------------------- the freshness review
def record(slug, elements):
    """phrases → canonical elements; prints the mapping so the reviewer can correct a wrong merge with a trailing "!" (force new)"""
    L = ledger()
    ids, phrases = [], []
    near = {e for v in window_ids(L, recent(slug, WINDOW)).values() for e in v}   # a shared shape links only to what recent posts used (E-336)
    for ph in [x.strip() for x in re.split(r"[;\n]", elements) if x.strip()]:
        force = ph.endswith("!")
        ph = key(ph.rstrip("!"))
        eid, how = match(L, ph, create=True, force_new=force)
        also = [] if force else [k for k, e in L["elements"].items() if k != eid and k in near and anchor(e["name"]) and is_of(e["name"], ph)]
        print(f"  · {ph}  →  {eid} ({how})" + (f"  + also {', '.join(f'{k} “{name(L, k)}”' for k in also)} (shares its defining shape)" if also else ""))
        for k in [eid] + also:
            if k not in ids:
                ids.append(k)
        phrases.append(ph)
    L["posts"][slug] = {"elements": ids, "phrases": phrases}
    save(L)
    print(f"✓ {len(ids)} elements recorded for {slug} (a wrong merge: re-record that phrase with a trailing ! to keep it separate)")


# ---------------------------------------------------------------- composition echo (measured, no words)
def _desc(path):
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(path).convert("L").resize((216, 270)).filter(ImageFilter.GaussianBlur(1.5))
    a = np.asarray(im, dtype=np.float32) / 255
    gy, gx = np.gradient(a)
    mag, ang = np.hypot(gx, gy), np.arctan2(gy, gx) % np.pi
    H, W = a.shape
    hs = []
    for i in range(9):
        for j in range(6):
            sl = (slice(i * H // 9, (i + 1) * H // 9), slice(j * W // 6, (j + 1) * W // 6))
            hs.append(np.histogram(ang[sl], bins=6, range=(0, np.pi), weights=mag[sl])[0])
    g = np.concatenate(hs); g = g / (np.linalg.norm(g) + 1e-6)
    lum = np.asarray(im.resize((6, 9)), dtype=np.float32).ravel(); lum = (lum - lum.mean()) / (lum.std() + 1e-6)
    v = np.concatenate([g, 0.5 * lum / (np.linalg.norm(lum) + 1e-6)])
    return v / np.linalg.norm(v)


ECHO_POST, ECHO_PAIR = 0.75, 0.86      # calibrated 2026-11-30: copied-template posts 0.75–0.77, independent posts 0.60–0.74
ECHO_ASK = ECHO_POST - 0.03            # from here the review must name what the two posts share ("Sameness review")


def echo(slug):
    """[(other post, top-3 mean similarity of body slides, best pair (mine, theirs, sim))] against the last WINDOW posts"""
    def body(p):
        fs = [f for f in sorted((CAR / p / "out").glob("*.png")) if f.stem != "01"]      # a moving cover has no 01.png: slide 2 was dropped in its place (E-638)
        return [(f, _desc(f)) for f in fs[:-1]] if len(fs) > 1 else []
    mine = body(slug)
    out = []
    if not mine:
        return out
    for o in recent(slug, WINDOW):
        theirs = body(o)
        if not theirs:
            continue
        sims = sorted(((float(a @ b), fa.stem, fb.stem) for fa, a in mine for fb, b in theirs), reverse=True)
        out.append((o, round(sum(x[0] for x in sims[:3]) / 3, 3), sims[0]))
    return out


def asked(slug):
    """[(other post, top-3 mean, my slide, its slide, pair similarity)] the review must answer: every post this one measures close to.
    The reviewer is told these pairs and shown them (E-332): asked blind, it named nothing they share and the review failed after
    it was paid for, in 21 audits of 7 real posts (Account 2, 25 Dec)"""
    return [(o, m, b[1], b[2], round(b[0], 2)) for o, m, b in sorted(echo(slug), key=lambda x: -x[1]) if m >= ECHO_ASK]      # the closest first


def pair_sheet(slug, pairs, out):
    """this post's slide beside the other post's measured slide, one row a pair, this post on the left → out, or None"""
    from PIL import Image, ImageDraw
    rows = []
    for o, _, mine, theirs, _ in pairs:
        a, b = CAR / slug / "out" / f"{mine}.png", CAR / o / "out" / f"{theirs}.png"
        if a.is_file() and b.is_file():
            rows.append([Image.open(f).convert("RGB") for f in (a, b)])
    if not rows:
        return None
    w = 480
    rows = [[im.resize((w, round(im.height * w / im.width))) for im in r] for r in rows]
    h = [max(im.height for im in r) + 40 for r in rows]
    sheet = Image.new("RGB", (2 * w + 30, sum(h)), "white")
    draw, y = ImageDraw.Draw(sheet), 0
    for (o, _, mine, theirs, sim), r, hh in zip(pairs, rows, h):
        draw.text((10, y + 12), f"THIS POST slide {int(mine)}", fill="black")
        draw.text((w + 30, y + 12), f"{o} slide {int(theirs)} (measured {sim})", fill="black")
        for k, im in enumerate(r):
            sheet.paste(im, (k * (w + 20) + 10, y + 36))
        y += hh
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)
    return out


def problems(slug):
    """[(gate, ok, seen, want)] for engine/carousel.py"""
    rows = []
    sk = skeleton(slug)
    hi = [f"{o} {v}" for o, v in sk if v > SKEL_MAX]
    rows.append(("Fresh build", not hi, ("overlaps " + ", ".join(hi)) if hi else (f"max overlap {max((v for _, v in sk), default=0)}" if sk else "no slide pages"),
                 f"page structure overlap ≤ {SKEL_MAX} with each of the last {SKEL_N} posts: write this post's slide pages from scratch, never from another post's build (E-077)"))
    ec = echo(slug)
    loud = [(o, m, b) for o, m, b in ec if m >= ECHO_POST or b[0] >= ECHO_PAIR]
    rows.append(("Composition echo", not loud,
                 "; ".join(f"looks like {o} (top-3 {m}, slide {b[1]} ≈ its {b[2]} {b[0]:.2f})" for o, m, b in loud) or
                 (f"closest {max(ec, key=lambda x: x[1])[0]} {max(x[1] for x in ec)}" if ec else "no renders to compare"),
                 f"measured, no words: body slides' composition vs the last {WINDOW} posts — top-3 mean < {ECHO_POST}, no pair ≥ {ECHO_PAIR} (rotate layout and medium)"))
    L = ledger()
    rv = CAR / slug / "sameness.md"
    rest = resting(slug)
    els = window_ids(L, [slug] + [p for p in recent(slug, WINDOW)])[slug] if slug in L["posts"] else []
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
        probs.append("resting elements used: " + "; ".join(f"{name(L, e)} ({', '.join(rest[e])})" for e in hit))
    # the measurement keeps the reviewer honest: a post that measures close to another must share a named element with it
    for o, m, b in ec:
        if m >= ECHO_ASK and els and not names_shared(L, slug, o):
            probs.append(f"measured close to {o} (top-3 {m}) but the review names nothing they share — look again at slide {b[1]} vs {o} {b[2]}")
    rows.append(("Sameness review", not probs, "; ".join(probs) or f"PASS · {len(els)} elements, none resting ({len(rest)} resting)",
                 "the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back"))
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
        L = ledger()
        for e, ps in resting(a[1] if len(a) > 1 else "").items():
            print(f"{e} {name(L, e)}  ({', '.join(ps)})")
    elif cmd == "flag":
        flag(a[1], a[a.index("--note") + 1] if "--note" in a else "")
    elif cmd == "echo":
        for o, m, b in echo(a[1]):
            print(f"{'✗' if m >= ECHO_POST or b[0] >= ECHO_PAIR else '✓'} {o}: top-3 {m} · best slide {b[1]} ≈ {b[2]} {b[0]:.3f}")
    elif cmd == "record":
        if "--elements" not in a:
            sys.exit("record <slug> --elements \"a; b; c\"")
        record(a[1], a[a.index("--elements") + 1])
    elif cmd == "check":
        rows = problems(a[1])
        for gate, ok, seen, want in rows:
            print(f"{'✓' if ok else '✗'} {gate} · {seen} · want {want}")
        sys.exit(0 if all(r[1] for r in rows) else 1)
    elif cmd == "ledger":
        L = ledger()
        print("Elements (use these names; the engine also merges synonyms):")
        for eid, e in L["elements"].items():
            print(f"  {eid} {e['name']}" + (f"  [aka {'; '.join(e['aliases'][:4])}]" if e.get("aliases") else "") + ("  [editor flag]" if e.get("flagged") else ""))
        for p, v in L["posts"].items():
            print(f"{p}: {', '.join(v.get('elements', []))}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
