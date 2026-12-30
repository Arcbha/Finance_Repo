#!/usr/bin/env python3
"""engine/artwork_shortlist.py — six of the editor's saved pictures for one story, instead of all of them on one tall sheet.

OFF BY DEFAULT: nothing in the engine calls this file. A later caller asks on() first, which needs RM_ARTWORK_SHORTLIST=1.

    python3 engine/artwork_shortlist.py sync                 catalogue pictures saved since the last run (only the new ones are opened)
    python3 engine/artwork_shortlist.py pick <slug> [--out DIR]
        → DIR/artwork-shortlist.json + artwork-shortlist.jpg, from the post's facts.json. Default DIR is the post's folder
    python3 engine/artwork_shortlist.py learn <id> --medium print --composition close --suits split,money
        fills in what the creative call said about a picture it was shown (its existing answer: no call is made here)

The artwork decides HOW a story is shown; the news decides WHAT is shown (editor 2026-12-28).
The six places are preferences, never a gate: 2 that show the story's own subject · 2 closest in idea and composition · 1 from the medium
shown least lately · 1 unexpected. A place that finds nothing passes to the ideas.
  subject   the picture shows the very thing the news is about: gold for gold, a train for a railway. An association is never a subject:
            no dragon for China, no bus for an airline (Codex, 2026-12-28)
  idea      the picture's arrangement suits what happened (a split, a fall, a pause)
Relevance comes before novelty: a picture shown lately gives way only to one that fits nearly as well. When it comes back, `again` says why.
Only facts marked OK are read. Held, dropped and unchecked facts, headlines and the facts' own background lines never steer the choice.
No model is called and nothing is bought.
"""
import argparse, hashlib, json, math, os, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "studio/artwork/catalogue.json"
BOOKMARKS = ROOT / "bookmarks"
RESTS = 8                       # among pictures that fit alike, one shown in the last 8 shortlists waits
LONG, TIRED, SPEAKS = 24, 1.0, 1.3      # with a known feeling: each time a picture was offered in the last 24 shortlists it weighs a little less
PER_MEDIUM = 2                  # at most two of one medium in the six; a subject place may pass it
SAME = 0.6                      # a rested picture takes a recent one's place unless it fits less than this share as well: the tags are coarse, so
                                # a small lead is chance and a large one is a reason to bring the picture back
PURPOSES = (("subject", 2), ("idea", 2), ("medium", 1), ("unexpected", 1))
COMPOSITIONS = {               # a cover's layout → how a saved picture with that lesson is catalogued
    "full-bleed photograph": "close", "oversized type": "type-led", "asymmetric layout": "diagonal", "surreal scene": "centred",
    "cinematic place": "full scene", "empty space": "empty space", "drawn cartoon": "", "mixed-media collage": "pattern"}

# what kind of story it is, read from the confirmed facts
STORY = {
    "split": r"split|demerg\w*|spin-?off|bonus share\w*|carve\w*|37 (?:different )?(?:tds )?rates",
    "hold": r"on hold|paus\w+|halt\w*|suspen\w+|defer\w*|postpone\w*|freez\w+|cancel\w+|block\w*|curb\w*",
    "fall": r"down|s[au]nk|f[ae]ll\w*|slip\w*|drop\w*|declin\w+|lost|lower|weaker?|slump\w*|tumbl\w+|sell-?off",
    "rise": r"r[io]se\w*|risen|gain\w*|jump\w*|record high|surg\w+|climb\w*|rebound\w*|grew|added|accelerat\w+|doubled|up \d\S*",
    "money": r"ipo|dividends?|payouts?|buyback|refunds?|loans?|reserves|raise\w* (?:up to )?(?:rs|₹|\$)|budget|allocation|deficit",
    "risk": r"probe\w*|fraud|resign\w*|default\w*|war|penalt\w+|breach\w*|broke \w+ rules|scrutiny|volatil\w+|shock\w*",
    "deal": r"truce|merger|acqui\w+|agree\w*|pact|tariffs?|treaty|stake sale|joint venture",
    "policy": r"rbi|sebi|fed|federal reserve|government|parliament|ministry|tax\w*|rules?|repo|regulator|legislation|bill",
    "people": r"chairman|managing director|ceo|founder|family|daughter|son|secretary|director",
    "compare": r"versus|more than|compared|surpass\w*|instead of|while|against",
    "product": r"launch\w*|brand|products?|store|vehicles?|chips?|medicine|airline|app",
}
# what a picture plainly shows → how a story names the same thing. Only the thing itself or another word for it. Words with a money or
# computer sense as well (cloud, key, chart, card, field) are left out
SUBJECT = {
    "gold": r"gold|bullion", "car": r"cars?|suvs?|passenger vehicles?", "bus": r"bus(?:es)?", "train": r"trains?|railways?|rail", "motorcycle": r"motorcycles?|two-wheelers?",
    "robot": r"robots?|robotics", "medicine": r"medicines?|pharma\w*|drugmakers?", "food": r"foods?|restaurants?|snacks?|rice|basmati|wheat|flour|sugar|tea|coffee|spices?|edible oils?|grains?", "farmer": r"farmers?|crops?|harvests?|paddy|farms?",
    "flower": r"flowers?|florists?", "cricket": r"cricket\w*|ipl", "sport": r"sports?|sportswear", "parliament": r"parliament|congress|senate", "election": r"elections?|polls|voters?",
    "family": r"family|daughter|brothers?|heirs?", "stamp": r"stamps?|postal|india post", "game": r"gaming|video games?", "toy": r"toys?", "musician": r"concerts?|music", "theatre": r"cinemas?|multiplex\w*|theatres?",
    "circus": r"circus", "war": r"war|army|defence orders?", "bridge": r"bridges?", "crowd": r"crowds?", "drink": r"beverages?|soft drinks?|beer|liquor", "takeaway": r"food delivery|takeaways?",
    "document": r"tax forms?|filings?|paperwork", "book": r"books|publishers?", "poster": r"posters?", "tree": r"timber|forests?", "paper": r"paper mills?|packaging paper", "sofa": r"furniture", "tiger": r"tigers?",
}


def rj(p):
    return json.loads(Path(p).read_text()) if Path(p).exists() else {}


def catalogue(path=None):
    return rj(path or CATALOGUE).get("pictures", [])


def save(rows, path=None):
    path = Path(path or CATALOGUE)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"version": 1, "pictures": rows}, indent=1, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- the story
def confirmed(facts):
    """the texts of the facts marked OK. A fact with no mark is not confirmed"""
    return [f.get("text", "") for f in facts if f.get("status") == "OK" and f.get("text")]


def story_types(texts):
    """story types, strongest first, with how strong: the first fact counts double, for it says what happened. Ties keep the order of STORY"""
    text = "\n".join([*texts[:1], *texts]).lower()
    n = {k: len(re.findall(rf"\b(?:{p})\b", text)) for k, p in STORY.items()}
    return [k for k, v in sorted(n.items(), key=lambda kv: -kv[1]) if v][:4]


def planned(spec):
    """what the planner said a picture of this story would show: its own nouns (switch 36_story_surprise), then the subject it gave each slide"""
    return [*(spec.get("visuals") or []), *(str((s.get("picture") or {}).get("subject") or "") for s in spec.get("slides") or [] if isinstance(s.get("picture"), dict))]


GENERIC = {"line", "table", "hand", "circle", "number", "people", "form", "plant", "sign", "room", "box", "chart", "product", "letter", "night", "face"}      # a factory is a plant


def shown_in(seen, tags):
    """the library's own tags that the planner's pictures name: no dictionary stands between them. Named twice, or among the plain nouns, it counts"""
    n = Counter(t for x in seen for t in tags if t not in GENERIC and re.search(rf"\b(?:{SUBJECT.get(t, re.escape(t))}|{re.escape(t)}(?:s|es)?)\b", x.lower()))
    return [t for t, k in n.most_common() if k > 1 or any(t == x.strip() for x in seen)]


def subjects(texts, seen=(), tags=()):
    """things the story is about: named in the first fact or in two facts, or in the pictures the planner asked for. One passing mention is
    not a subject"""
    out = []
    for thing, p in SUBJECT.items():
        hits = [i for i, t in enumerate(texts) if re.search(rf"\b(?:{p})\b", t.lower())]
        if hits and (hits[0] == 0 or len(hits) > 1):
            out.append((len(hits) + (hits[0] == 0), thing))
    out = [t for _, t in sorted(out, key=lambda x: -x[0])]
    return out + [t for t in shown_in(seen, tags) if t not in out]


# ---------------------------------------------------------------- the six
def pick(rows, slug, facts, history=(), resting=(), mood=None, cards=None, seen=(), span=False):
    """rows = the catalogue · facts = facts.json's list · history = earlier shortlists, oldest first, each a list of ids ·
    resting = compositions of the last covers · mood + cards = engine/artwork_tone.py: a picture whose personality is wrong for the story is
    not offered at all, and one whose personality carries it comes first. Without them nothing here changes ·
    span = the six are chosen as a set (switch 37_open_direction, `spread` below)"""
    texts = confirmed(facts)
    if not texts:
        return {"slug": slug, "types": [], "subjects": [], "pictures": [], "compositions": compositions(resting), "note": "no confirmed fact: nothing to match"}
    types, things = story_types(texts), subjects(texts, seen, sorted({t for r in rows for t in r.get("shows", [])}))
    shown = Counter(i for ids in history for i in ids)
    ago = {i: n for n, ids in reversed(list(enumerate(reversed(list(history)[-RESTS:]), 1))) for i in ids}      # shortlists since it was last shown
    medium_of = {r["id"]: r.get("medium", "") for r in rows}
    size = Counter(medium_of.values())
    seen_medium = Counter(medium_of.get(i, "") for ids in list(history)[-RESTS:] for i in ids)
    usable = [r for r in rows if r.get("usable", True)]
    feel = {r["id"]: 1.0 for r in usable}
    if mood is not None and cards:
        import artwork_tone
        text = " ".join(texts)
        feel = {r["id"]: artwork_tone.fit(cards.get(r["id"]), mood, text) if r["id"] in cards else 1.0 for r in usable}     # not described yet: neither helped nor hurt
        usable = [r for r in usable if feel[r["id"]] > 0]
    known = bool(mood and mood.get("mood") and cards)             # the feeling is known: what follows keeps a serious story from always looking the same
    often = Counter(i for ids in list(history)[-LONG:] for i in ids)
    moved = lambda score: lambda r: score(r) * feel[r["id"]] / (1 + TIRED * often[r["id"]] if known else 1)
    rare = {t: math.log(1 + len(usable) / (1 + sum(t in r.get("suits", []) for r in usable))) for t in STORY}   # a type half the library suits says little
    tired = {COMPOSITIONS.get(c) for c in resting}
    chance = lambda r: hashlib.sha1(f"{slug}:{r['id']}".encode()).hexdigest()          # steady for a post, different between posts

    def idea(r):
        s = sum((4 - types.index(t)) * rare[t] for t in r.get("suits", []) if t in types)
        return s / max(1, len(r.get("suits", []))) ** .5 * (1.1 if r.get("composition") not in tired else 1)     # a picture tagged for everything suits nothing well

    def subject(r):
        return sum(2 ** -things.index(t) for t in r.get("shows", []) if t in things)

    out, used = [], Counter()

    def order(pool, score):
        """best first; a recent picture steps behind every rested one that fits nearly as well"""
        best = sorted(pool, key=lambda r: (-round(score(r), 3), r["id"] in ago, shown[r["id"]], chance(r)))
        rested = [r for r in best if r["id"] not in ago]
        done, seen = [], set()
        for r in best:
            for x in [x for x in rested if r["id"] in ago and score(x) >= SAME * score(r)] + [r]:
                if x["id"] not in seen:
                    seen.add(x["id"]); done.append(x)
        return done

    def take(purpose, pool, score, n):
        for r in order(pool, score):
            if n == 0:
                break
            if any(r["id"] == x["id"] for x in out) or purpose != "subject" and used[r.get("medium")] >= PER_MEDIUM:
                continue
            used[r.get("medium")] += 1
            same = [t for t in things if t in r.get("shows", [])]
            suits = [t for t in types if t in r.get("suits", [])]
            row = {"id": r["id"], "why": purpose, "match": ("shows " + ", ".join(same)) if purpose == "subject" else ("suits " + ", ".join(suits)) if suits else "no link looked for",
                   "medium": r.get("medium"), "composition": r.get("composition"), "how": r.get("how", "")}
            if r["id"] in ago:
                row["again"] = f"shown {ago[r['id']]} shortlist{'s' if ago[r['id']] > 1 else ''} ago; no rested picture fits nearly as well"
            out.append(row); n -= 1
        return n
    if span:
        out = spread(usable, subject, idea, feel, history, chance, things, types, cards or {})
        got = {"slug": slug, "types": types, "subjects": things, "pictures": out, "compositions": compositions(resting)}
        return {**got, "mood": mood} if mood is not None else got
    left = take("subject", [r for r in usable if subject(r)], moved(subject), 2)
    take("idea", [r for r in usable if idea(r)], moved(idea), 2 + left)
    suited = [r for r in usable if feel[r["id"]] >= SPEAKS] if known else usable               # a rare medium is no excuse for a picture that says nothing here
    for m in sorted((m for m in size if m and m != "new"), key=lambda m: (seen_medium[m] / size[m], m)):
        if used[m] == 0 and take("medium", [r for r in suited if r.get("medium") == m], moved(lambda r: idea(r) + bool(mood and mood.get("mood")) * .5), 1) == 0:
            break
    fresh = [r for r in usable if r.get("medium") == "new"]                             # a picture saved today is seen soon
    if not fresh or take("unexpected", fresh, lambda r: 0, 1):
        shapes = {x["composition"] for x in out}
        new = [r for r in suited if r.get("composition") not in shapes and not subject(r)] if known else []       # an arrangement none of the others has
        take("unexpected", new or [r for r in usable if not idea(r) and not subject(r)], moved(lambda r: bool(mood and mood.get("mood"))), 1)
    take("spare", usable, moved(idea), 6 - len(out))
    got = {"slug": slug, "types": types, "subjects": things, "pictures": out, "compositions": compositions(resting)}
    if mood is not None:
        got["mood"] = mood
    return got


NEAR = {"medium": 1.0, "composition": .8, "tone": .8, "colour": .4}


def apart(a, b, cards=None):
    """how differently two saved pictures are made, 0 to 1: medium, arrangement, light, strength of colour, and how abstract, lively and playful they are"""
    look = lambda r, k: r.get(k) if k in ("medium", "composition") else (r.get("look") or {}).get(k)  # noqa: E731
    far = sum(w for k, w in NEAR.items() if look(a, k) != look(b, k))
    ca, cb = (cards or {}).get(a["id"], {}), (cards or {}).get(b["id"], {})
    far += sum(abs(ca.get(k, 3) - cb.get(k, 3)) / 4 for k in ("abstract", "energy", "playful")) / 3
    return far / (sum(NEAR.values()) + 1)


def spread(usable, subject, idea, feel, history, chance, things, types, cards):
    """six pictures that teach six ways of showing, for a story whose feeling none of them contradicts.

    `suits` holds one topic word for most pictures ("policy", "money"), and nearly every Indian market story is about policy and money: four of the
    airports' six were there for the word policy, and one engraved statue was offered to three stories in one night. The artwork decides HOW a story is
    shown, so a topic word is no more than a small push here. What counts: does its personality carry the feeling, is it made in another way
    than those already in the six, and how lately was it, or a picture of the same thing (a second statue), offered. The one place that asks for the story's own
    subject stays, when the shelf really shows it"""
    late = Counter()
    for age, ids in enumerate(reversed(list(history)[-LONG:])):
        for i in ids:
            late[i] += .97 ** age
    tags = {r["id"]: set(r.get("shows", [])) - GENERIC for r in usable}
    kin = Counter(t for i, w in late.items() for t in tags.get(i, ()) for _ in range(round(w)))
    top = max((idea(r) for r in usable), default=0) or 1
    out, six = [], []

    def worth(r):
        rest = 1 / (1 + 2 * late[r["id"]] + .5 * max((kin[t] for t in tags[r["id"]]), default=0))
        near = min((apart(r, x, cards) for x in six), default=1)
        twin = .3 if any(tags[r["id"]] & tags[x["id"]] for x in six) else 1
        return feel[r["id"]] ** .5 * (1 + .25 * idea(r) / top) * rest * (.15 + near) * twin

    def add(r, why, match):
        six.append(r)
        out.append({"id": r["id"], "why": why, "match": match, "medium": r.get("medium"), "composition": r.get("composition"), "how": r.get("how", ""),
                    "light": (r.get("look") or {}).get("tone", ""), **({"again": "offered in an earlier post of late; nothing rested does this as well"} if late[r["id"]] else {})})
    own = [r for r in usable if subject(r) and not late[r["id"]]]
    if own:
        r = max(own, key=lambda r: (round(subject(r) * feel[r["id"]], 3), chance(r)))
        add(r, "subject", "shows " + ", ".join(t for t in things if t in r.get("shows", [])))
    while len(out) < min(6, len(usable)):
        r = max((r for r in usable if r not in six), key=lambda r: (round(worth(r), 4), chance(r)))
        add(r, "way of showing", (cards.get(r["id"]) or {}).get("lesson") or "another way of making a picture")
    return out


def compositions(resting):
    """three layouts to consider, the longest unused first; never oversized type, which is the exception. resting = the last covers' layouts, oldest first"""
    last = {c: i for i, c in enumerate(resting)}
    return sorted((c for c in COMPOSITIONS if c != "oversized type"), key=lambda c: (last.get(c, -1), list(COMPOSITIONS).index(c)))[:3]


# ---------------------------------------------------------------- pictures saved later
def measure(img):
    """what code can tell about a picture nobody has described: light, colour and shape"""
    from PIL import Image, ImageStat
    with Image.open(img) as im:
        w, h = im.size
        s = im.convert("RGB").resize((64, 64))
    light = ImageStat.Stat(s.convert("L")).mean[0]
    colour = ImageStat.Stat(s.convert("HSV")).mean[1]
    return {"tone": "dark" if light < 85 else "light" if light > 170 else "middle", "colour": "strong" if colour > 110 else "quiet" if colour < 45 else "medium",
            "shape": "tall" if h > w * 1.15 else "wide" if w > h * 1.15 else "square"}


def sync(path=None, shelf=None):
    """add bookmarks the catalogue doesn't hold. A known picture is never opened again; a removed one leaves the catalogue"""
    shelf = Path(shelf or BOOKMARKS)
    rows, have = catalogue(path), {}
    for d in sorted(p for p in shelf.glob("*") if p.is_dir()):
        images = [i for i in rj(d / "bookmark.json").get("images", []) if (d / i).exists()]
        if images:
            have[d.name] = d / images[0], rj(d / "bookmark.json").get("note", "")
    known = {r["id"] for r in rows}
    new = []
    for i in sorted(set(have) - known):
        img, note = have[i]
        try:
            look = measure(img)
        except Exception as e:
            print(f"– {i}: can't be opened ({e}); left out"); continue
        words = set(re.findall(r"[a-z]+", note.lower()))
        new.append({"id": i, "medium": "new", "composition": "", "suits": [], "look": look,
                    "how": "",
                    "shows": sorted(t for t, p in SUBJECT.items() if any(re.fullmatch(p, w) for w in words))})
    kept = [r for r in rows if r["id"] in have]
    if new or len(kept) != len(rows):
        save(kept + new, path)
    return [r["id"] for r in new], len(rows) - len(kept)


def learn(pid, medium=None, composition=None, suits=(), path=None):
    """the creative call's own words about a new picture, from the answer it gives anyway"""
    rows = catalogue(path)
    r = next((r for r in rows if r["id"] == pid), None)
    if r is None:
        raise SystemExit(f"{pid} is not in the catalogue: run sync first")
    r.update({k: v for k, v in (("medium", medium), ("composition", composition)) if v})
    if suits:
        r["suits"] = [s for s in suits if s in STORY]
    save(rows, path)
    return r


# ---------------------------------------------------------------- one post
def history(slug, base=None):
    """earlier posts' shortlists, oldest first, and their covers' layouts"""
    base = Path(base or ROOT / "studio/carousels")
    files = sorted((p for p in base.glob("*/artwork-shortlist.json") if p.parent.name != slug), key=lambda p: rj(p).get("at", ""))
    d = [rj(p) for p in files]
    return [[x["id"] for x in s["pictures"]] for s in d], [s["cover_composition"] for s in d if s.get("cover_composition")][-4:]


def art_of(pid, shelf=None, rows=None):
    """the saved artwork itself: 36 of the 126 are screenshots of a phone, and the whole screen, with the app's buttons and another post under it, went to
    the creative call and to the image model as "the reference". `crop` in the catalogue is where the artwork stands (left, top, right, bottom, as shares)"""
    from PIL import Image
    d = Path(shelf or BOOKMARKS) / pid
    im = Image.open(d / rj(d / "bookmark.json")["images"][0]).convert("RGB")
    box = next((r.get("crop") for r in (catalogue() if rows is None else rows) if r["id"] == pid), None)
    return im.crop([round(v * s) for v, s in zip(box, (im.width, im.height) * 2)]) if box else im


def sheet(result, out, shelf=None, whole=True):
    """the six on one sheet of at most 1.15 million pixels: creative_director.LEAN_PIXELS, so it is never made smaller on the way"""
    from PIL import Image, ImageDraw, ImageOps
    shelf = Path(shelf or BOOKMARKS)
    tw, th, g = 400, 400, 12
    im = Image.new("RGB", (3 * (tw + g) + g, 2 * (th + 30 + g) + g), (246, 246, 246))
    dr = ImageDraw.Draw(im)
    for k, p in enumerate(result["pictures"]):
        x, y = g + k % 3 * (tw + g), g + k // 3 * (th + 30 + g)
        if whole:
            d = shelf / p["id"]
            with Image.open(d / rj(d / "bookmark.json")["images"][0]) as src:
                a = ImageOps.contain(src.convert("RGB"), (tw, th))                     # whole picture: composition is half of what it teaches
        else:
            a = ImageOps.contain(art_of(p["id"], shelf), (tw, th))
        im.paste(a, (x + (tw - a.width) // 2, y + (th - a.height) // 2))
        dr.text((x + 4, y + th + 5), f"{k + 1} · {p['id']} · {p['why']}", fill=(30, 30, 30), font_size=16)
    im.save(out, quality=84)


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sync")
    p = sub.add_parser("pick"); p.add_argument("slug"); p.add_argument("--out")
    l = sub.add_parser("learn"); l.add_argument("id"); l.add_argument("--medium"); l.add_argument("--composition"); l.add_argument("--suits", default="")
    a = ap.parse_args(argv)
    if a.cmd == "sync":
        new, gone = sync()
        print(f"✓ {len(catalogue())} pictures · {len(new)} new · {gone} removed"); return 0
    if a.cmd == "learn":
        print(learn(a.id, a.medium, a.composition, [s for s in a.suits.split(",") if s])); return 0
    post = ROOT / "studio/carousels" / a.slug
    past, resting = history(a.slug)
    got = pick(catalogue(), a.slug, rj(post / "facts.json").get("facts", []), past, resting)
    if not got["pictures"]:
        print(f"– {a.slug}: {got.get('note', 'the catalogue is empty')}; no shortlist written"); return 1
    out = Path(a.out) if a.out else post
    out.mkdir(parents=True, exist_ok=True)
    from datetime import datetime, timezone
    (out / "artwork-shortlist.json").write_text(json.dumps({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **got}, indent=1) + "\n")
    sheet(got, out / "artwork-shortlist.jpg")
    print(f"✓ {a.slug}: {', '.join(got['types']) or 'no story type'} · " + " · ".join(f"{x['id'][-9:]} ({x['why']})" for x in got["pictures"]))
    return 0


def on():
    return os.environ.get("RM_ARTWORK_SHORTLIST") == "1"


if __name__ == "__main__":
    sys.exit(main())
