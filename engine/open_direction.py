#!/usr/bin/env python3
"""engine/open_direction.py — what a picture order may say when nothing about its look is decided by code.

OFF BY DEFAULT: engine/art_direction.py asks for it behind switch 37_open_direction (which needs 30 and 31). No model is called here.

What went wrong, measured on all 28 pictures bought for the four trial posts of 29 and 30 December 2026 (E-639):
  · 28 of 28 orders ended in code's own words "Colours only: …, on a plain, even <pale colour> ground" and "Whole … inside the frame", and 26 of 28
    asked for an empty frame all round. Whatever the artist had ordered, that is one isolated object on a pastel sheet
  · the example palettes in the brief are near-white with two pale tints, and the answers had the same structure: 196 of 208 slide grounds of the last
    26 posts are paler than L 85, while 7 of the editor's 126 saved pictures are
  · every order had to state countable relations, which pushes a story towards a model on a table
  · one of the six saved pictures could only reach cover option a, and three of four winners were option c

So here the artist decides ten things one by one (idea, medium, view, crop, setting, light, surface, colour, where the calm is, page), code adds only
what the page needs, and a borrowed technique is named with where it will be seen, so that the review can say if it is there. No medium,
ground or page is preferred, counted or rotated."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import picture_orders as orders  # noqa: E402

SAYS = ("setting", "crop", "light", "surface", "colour", "calm")            # what an order says besides picture_orders' own keys
PLAIN = re.compile(r"(?i)^(?:none|plain|empty|no setting|studio ground|the ground)\b")
TOKENS = ("accent_text", "accent_hi", "counter_text", "counter_hi", "accent", "counter", "ground", "base", "type_soft", "type", "gain", "loss")

CHOICE = '''- A picture is ordered as data. Decide each of these for THIS picture, on its own; no answer to one settles another:
  "medium" how it is made · "view" where the eye stands and how far away · "crop" what the frame shows whole and what it cuts ("the ladder runs out of the
  top, only hands and one rung"); a whole small thing in the middle is one choice of many · "setting" the real or invented place that fills the frame to
  every edge, or "plain" when the thing should stand alone · "light" its source, direction and hour · "surface" what one would feel: grain, brush, dust, rust ·
  "colour" true to life, or which of your color tokens colour which things; deep, saturated, dark and pale are equally open · "calm" which part of this same
  scene is quiet enough for words (an unlit ceiling, wet tarmac, a wall in shade), never an added empty panel.
- "shows": the things and where each stands. "relations": only what has to be right for the fact, as something a person can count or measure ("three of the
  four gates are shut"), up to 4, or none. "visible": what a reader must recognise. "never": what the picture must not imply, with "so": what in the
  picture rules it out. An order about something only asked for, proposed or awaited has at least one. Never more than six of one thing, nor a
  percentage shown by a number of things: exact proportions belong to a drawn page. "Most" is not three of five: when the fact gives no numbers, let the row run out of the
  frame so that nobody can count a share. Code adds "no text".
- Words on a cover may be "white" or "black" as well as a token: on a deep picture they are white. Each of
  color.slides["n"] may carry its own "type" and "type_soft" beside its palette, so a deep slide has light words.
- "borrow", on any picture of the post that one of the six truly helps, cover or inside: {"from": "<its path>", "technique": "<what it does: how it cuts, lights,
  layers, prints, scales or arranges>", "seen": "<where a reader will see that in OUR picture>"}. Never its subject, people, words or palette. A technique
  that would not be seen is not borrowed: leave the key out.
'''
SHAPE = '''"approach": "reference|direction|hybrid", "art": {"order": {"medium": "…", "view": "…", "crop": "…", "setting": "…", "light": "…", "surface": "…", "colour": "…", "calm": "…",
        "shows": "<≤ 60 words>", "relations": ["…"], "visible": ["…"], "never": [{"implies": "…", "so": "…"}], "borrow": {"from": "…", "technique": "…", "seen": "…"}},
        "ref": ["<the borrowed path, or empty>"], "size": "1280x1600", "position": "50% 50%"},'''
SLIDES = ''' "orders": [{"slide": n, "page": "bleed|rail|between|above|below", "approach": "reference|hybrid|direction", <the same keys as a cover order>, "teaches": "<what the reader
   learns that the words do not say>"}], one for each slide 2 to 7 that needs a new picture. "page" is chosen by what the slide has to do: "bleed" the picture is the page and
   the words stand in its calm part (a place, a moment) · "rail" a tall tight picture beside a narrow column (a person, a tower, one detail; short words only) ·
   "between" claim, picture, then its reason · "above" or "below" a wide band. Approach "reference" sends the finished cover for the same world, "hybrid" for its
   materials only, "direction" sends nothing but what "borrow" names. The post stays one series through its subject, its colours or its hand; it needs no
   more than one of them. No warehouse, market, port or office as a stand-in: show the one thing the fact changes.
'''
NO_PICTURE = '''   `SLIDE n: DOCUMENT` (its lines as clauses on a sheet: a rule, terms, what a filing says) · `SLIDE n: NUMERAL` (the one figure in its heading fills the page) ·
'''
SCALE = '''(2 to 4 in one unit, the earliest first: the figures become the page, exactly to scale; every exact proportion or change of size belongs here, not in a picture)'''


def brief(text, slug):
    """art_direction's new brief → the open one. Each replaced sentence must stand there once: a changed brief is an error, never a guess"""
    import artwork_brief as ab
    text = ab.swap(text, "- A picture is ordered as data.", "- Never more than six of one thing", CHOICE)
    a = text.index("- Never more than six of one thing (image models")
    text = text[:a] + text[text.index("\n", text.index("nor a percentage shown by a number of things", a)) + 1:]
    text = ab.swap(text, '"approach": "reference|direction|hybrid", "art": {"order"', '\n     "label"', SHAPE)
    text = ab.swap(text, ' "orders": [{"slide": n, "approach"', "EXAMPLE color.json", SLIDES + "\n")
    text = ab.swap(text, "(2 to 4 in one unit: bars cut from the cover's picture)", " ·", SCALE)
    a = text.index("   `SLIDE n: TYPE ONLY`")
    text = text[:a] + NO_PICTURE + text[a:]
    text = text.replace("- The six are for learning", "- The six were chosen to show six different ways of making a picture, not for their subjects.\n- The six are for learning", 1)
    text = text.replace("Its own composition, never the cover's; \"at\" varies.", "")
    if line := scenes_line(slug):
        text = text.replace("- Freshness: nothing", line + "- Freshness: nothing", 1)
    if line := pages_line(slug):
        text = text.replace("- Freshness: nothing", line + "- Freshness: nothing", 1)
    if line := pale_line(slug):
        text = text.replace("- Freshness: nothing", line + "- Freshness: nothing", 1)
    a = text.index("{", text.index("EXAMPLE color.json"))
    return text[:a] + no_colours(text[a:])


def no_colours(text):
    """the example's keys without its hexes: two near-white grounds and two tints came back in every post, whatever the line above it said"""
    return re.sub(r"#[0-9A-Fa-f]{6}", "#RRGGBB", text)


def lightness(hexed):
    """L of CIE L*a*b*, 0 to 100"""
    v = [int(hexed[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    y = sum(k * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), v))
    return 116 * y ** (1 / 3) - 16 if y > .008856 else 903.3 * y


def pale_line(slug, last=8):
    """what the last posts' inner grounds measured, told as a fact. "" when they were not mostly pale: then there is nothing to say"""
    import sameness
    reg = json.loads(Path(sameness.PALETTE_REG).read_text()) if Path(sameness.PALETTE_REG).is_file() else {}
    got = [r["ground"] for p in sameness.recent(slug, last) for r in reg.get(p, []) if r.get("slide", 1) > 1 and re.fullmatch(r"#[0-9A-Fa-f]{6}", str(r.get("ground")))]
    pale = sum(lightness(g) >= 85 for g in got)
    if len(got) < 12 or pale < .7 * len(got):
        return ""
    return (f"- Measured: {pale} of the last {len(got)} inner slides stood on a near-white or pastel ground. That was never a rule. A slide's ground, type and accent follow what the slide says: "
            "a full strong colour, a deep one with light type, a middle tone, white or black, each with inks that read on it (4.5:1). No brown or muddy near-black.\n")


def pages_line(slug, last=5):
    """how the last posts' slides were built, slide by slide, so a page is chosen knowing what the reader saw last. Told, never counted against a choice"""
    import likeness
    import sameness
    rows = []
    for p in reversed(sameness.recent(slug, last)):
        w = likeness.ways(ROOT, p)
        told = [f"{n} {(w[n].get('form') or '').lower()}" + (f" ({' '.join(str(w[n]['medium']).split()[:4]).rstrip(',')})" if w[n].get("medium") else "") for n in sorted(w) if n > 1 and w[n].get("form")]
        if told:
            rows.append("  · " + " · ".join(told) + "\n")
    return ("- HOW THE LAST POSTS' SLIDES WERE BUILT, slide by slide. Know it, then choose what this story needs; a slide that has to be built as one of these is, shows its thing another way:\n" + "".join(rows)) if rows else ""


PAGE = re.compile(r"(?i)\b(?:headline|text|rows?|list|bars?|follow|dateline|cover|loop\w*|brand|dividing|numerals?|figures? (?:at|over)|band across)\b")


def scenes_line(slug, last=5, most=4):
    """what the last posts' inner pictures showed, in the freshness review's own words. Only covers were held against earlier ones: the insurance trial's hands over tied papers had
    stood on slide 4 of the bank-fraud trial (E-681). Told before the ideas, so nothing is bought twice; no picture is refused for it. What stood in three or more of
    those posts is named, and a post without a record is named too: silence would read as "nothing like it was shown" (E-687)"""
    import sameness
    kept, rows = (json.loads(sameness.LEDGER.read_text()) if sameness.LEDGER.is_file() else {}).get("posts", {}), []
    seen, blank = {}, []
    for p in reversed(sameness.recent(slug, last)):
        every = [x for x in kept.get(p, {}).get("phrases", []) if not PAGE.search(x)]
        for w in {re.sub(r"s$", "", w) for x in every for w in re.findall(r"[a-z]{4,}", x.lower())} - PLACE:
            seen[w] = seen.get(w, 0) + 1
        if every:
            rows.append("  · " + " · ".join(" ".join(x.split()[:11]) for x in every[:most]) + "\n")
        else:
            blank.append(p)
    often = [f"{w} ({k} of {len(rows)})" for w, k in sorted(seen.items(), key=lambda x: (-x[1], x[0])) if k >= 3][:4]
    return ("- WHAT THE LAST POSTS' INNER PICTURES SHOWED. The same gesture on another object reads as the same picture: where one of yours comes close, find what only this story has:\n" + "".join(rows)
            + (f"  Seen again and again: {', '.join(often)}.\n" if often else "") + (f"  No record of what {', '.join(blank)} showed: nothing is known to be free because of that.\n" if blank else "")) if rows else ""


PLACE = set("with from over under beside above below across behind into onto upper lower foot half band strip slide photo picture photograph drawing painted illustration small large long open against their three four five "
            "each other between crop ground view right left that this same down along".split())


# ---------------------------------------------------------------- an order
def weak_transfer(b):
    """Reject empty transfers without penalising a concise named technique."""
    def key(t):
        return " ".join(re.findall(r"[a-z0-9]+",t.lower()))
    technique, seen = key(b["technique"]), key(b["seen"])
    vague = {"nice","same","same style","style","vibe","like the reference","as above",
             "everything","everywhere","same colours","same colors","looks good","in the picture"}
    return not technique or not seen or technique == seen or technique in vague or seen in vague


def tidy(order, inner=True):
    o, notes, lacks = orders.tidy({**order, "at": order.get("at") or {"above": "upper", "below": "lower", "bleed": "full page"}.get(str(order.get("page")), "lower")}, inner)
    for k in SAYS:
        o[k] = orders.say(o.get(k))
    b = o.get("borrow") if isinstance(o.get("borrow"), dict) else {}
    b = {k: orders.say(b.get(k)) for k in ("from", "technique", "seen")}
    if b["from"] and not (b["technique"] and b["seen"]):
        notes.append("it borrows from a picture without saying what, or where it will be seen: nothing is borrowed")
        b = {}
    o.pop("borrow", None)
    if b.get("from"):
        if weak_transfer(b):
            notes.append("reference gives no visible change to the scene, so use independent direction")
        else:
            o["borrow"] = b
    if not o["setting"]:
        notes.append("it does not say where it happens: the medium's own scene is asked for")
    return o, notes, [x for x in lacks if x != "a measured relation"]


def painted(words, color, ground):
    """token names in the colour sentence become the approved hex with a plain name: "petrol wall (counter)" → "petrol wall (teal #1F5C7A)" """
    held = {**{k: color.get(k) for k in TOKENS}, "ground": ground or color.get("base")}

    def put(m):
        v = held.get(m[0])
        return f"{orders.hue(v)} {v}" if isinstance(v, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", v) else m[0]
    return re.sub(r"(?<![\w-])(?:" + "|".join(TOKENS) + r")(?![\w-])", put, words)


def quiet(empty, calm, dark=None):
    """the words' place as a part of the scene, not a blank strip above it"""
    if not empty:
        return ""
    top, foot = {"top": (empty[1], 0), "bottom": (0, empty[1])}.get(empty[0]) or empty[1:]
    where = " and ".join(x for x in (f"the upper {top} percent" if top else "", f"the lowest {foot} percent" if foot else "") if x)
    tone = "" if dark is None else ", dark enough for white words" if dark else ", light enough for dark words"
    return (f"Words will be printed over {where} of the frame: that part is {calm or 'the quietest part of the same scene'}, soft and low in detail{tone}, continuous with the rest and never a separate panel. "
            "The faces, hands and main action stand outside it.")


def text(o, color, ground=None, empty=None, page=None, dark=None):
    """an open order in words. Nothing about its look is added here that the order did not say"""
    cap = lambda x: x[:1].upper() + x[1:]  # noqa: E731
    plain = bool(PLAIN.search(o["setting"]))
    b = o.get("borrow")
    parts = [f"{cap(o['medium'])}, {o['view'][:1].lower() + o['view'][1:]}."]
    if b:
        parts.insert(0, f"Reference picture: use only its technique: {b['technique']}. It has to be plainly seen here: {b['seen']}. Nothing of its subject, people, words or colours.")
    elif o["approach"] == "hybrid":
        parts.insert(0, "Borrow only the materials and light of the reference picture, not its subject, camera or layout.")
    elif o["approach"] == "reference":
        parts.insert(0, "The same world and the same hand as the reference picture, in a new moment: another arrangement, never its composition again.")
    parts.append(f"{cap(o['shows'])}.")
    if o["crop"]:
        parts.append(f"Framing: {o['crop']}.")
    if o["setting"] and not plain:
        parts.append(f"The scene fills the frame to every edge: {o['setting']}.")
    if o["light"]:
        parts.append(f"Light: {o['light']}.")
    if o["surface"]:
        parts.append(f"Surface: {o['surface']}.")
    if o["relations"]:
        parts.append("Exactly: " + "; ".join(o["relations"]) + ".")
    if o["visible"]:
        parts.append("Must be recognised at once: " + "; ".join(o["visible"]) + ".")
    parts += [cap(x["so"]) + "." for x in o["never"] if x["so"]]
    parts.append(quiet(empty, o["calm"], dark))
    parts.append({"rail": "Tall narrow picture, 9:16: it will stand as a strip beside words, so what matters lies in its middle half.",
                  "strip": "Wide picture that will be cut to a low strip: what matters lies in the middle 45 percent of the height.",
                  "band": "Wide landscape picture, 16:9; a tenth may be cut above and below."}.get(page, ""))
    parts.append(f"Colour: {painted(o['colour'], color, ground)}." if o["colour"] else orders.coloured(color, ground if plain else None))
    if plain and o["colour"] and ground:
        parts.append(f"It stands alone on an even {orders.hue(ground)} {ground} ground.")
    said = " ".join(o[k] if isinstance(o[k], str) else " ".join(o[k]) for k in ("shows", "crop", "setting", "relations", "visible"))
    parts.append(("Skin and hair keep their natural Indian tones. " if orders.PEOPLE.search(said) else "No people. ") + "No text, no letters, no numbers, no logos.")
    whole = " ".join(p for p in parts if p)
    return whole if len(whole) <= orders.LONGEST else whole[:orders.LONGEST].rsplit(". ", 1)[0] + ". No text, no letters, no numbers, no logos."


def reviewer(o):
    return orders.reviewer(o) + ([f"borrowed technique, clear, faint or absent: {o['borrow']['seen']}"] if o.get("borrow") else [])


# ---------------------------------------------------------------- the borrowed picture
SHELF = re.compile(r"studio/artwork/bm-([\w-]+?)/([^/]+)$")


def lend(slug, path, offered=None):
    """one of the six, cut to its artwork, where the image step may read it → its path, or None when it was not one of the six"""
    import artwork_shortlist as shelf
    m = SHELF.search(str(path or ""))
    # A missing shortlist cannot establish provenance on resume. Only a
    # shortlisted ID can select a reference, never an arbitrary existing file.
    if not m or not offered or m[1] not in offered:
        return None
    out = ROOT / "studio/editor-assets" / slug / f"taste-{m[1]}-art.jpg"
    if not out.is_file():
        try:
            im = shelf.art_of(m[1])
        except (OSError, KeyError, IndexError, ValueError):
            return None
        im.thumbnail((1280, 1600))
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out, "JPEG", quality=92)
    return out.relative_to(ROOT).as_posix()


def six(slug):
    at = ROOT / "studio/carousels" / slug / "artwork-shortlist.json"
    return [p["id"] for p in (json.loads(at.read_text()).get("pictures") or [])] if at.is_file() else None


ALONE = re.compile(r"^[-*\s]*SLIDE (\d+):\s*(DOCUMENT|NUMERAL)\b", re.M)


def asked(slug):
    """{slide: "document" | "numeral"} from the strategy; the first line for a slide counts, whatever it asks"""
    at = ROOT / "studio/carousels" / slug / "cover-strategy.md"
    if not at.is_file():
        return {}
    said, first = at.read_text(), {}
    for m in re.finditer(r"^[-*\s]*SLIDE (\d+):\s*(.+)", said, re.M):
        first.setdefault(int(m[1]), m[2])
    return {int(n): kind.lower() for n, kind in ALONE.findall(said) if first[int(n)].startswith(kind)}


def influence(slug):
    """what was lent, to which picture, and what the review saw of it → [{slide, from, technique, seen, verdict}] for the post's record"""
    d = ROOT / "studio/carousels" / slug
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    import art_direction
    spec, desk = rj(d / "carousel.json"), rj(d / "cold-read.json").get("desk") or {}
    saw = {r.get("slide"): str(r.get("borrowed") or "").lower() for r in desk.get("pictures") or [] if isinstance(r, dict)}
    cover = ((art_direction.chosen(slug)[0] or {}).get("art") or {}).get("order") or {}
    rows = [(1, cover)] + [(n, s.get("pictureOrder") or {}) for n, s in enumerate(spec.get("slides") or [], 1) if n > 1]
    return [{"slide": n, "from": (SHELF.search(o["borrow"]["from"]) or [0, o["borrow"]["from"]])[1], "technique": o["borrow"]["technique"], "seen": o["borrow"]["seen"],
             "verdict": saw.get(n) if saw.get(n) in ("clear", "faint", "absent") else "not judged"} for n, o in rows if o.get("borrow")]
