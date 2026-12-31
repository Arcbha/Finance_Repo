#!/usr/bin/env python3
"""engine/picture_orders.py — a picture order as data, and the words that go to the image model.

Behind switch 30_creative_approaches (off), through engine/art_direction.py. No model is called and nothing is bought here.
What fifteen bought pictures taught (28 and 29 December 2026; studio/benchmarks/creative-trial/*pictures*.json):
  · "very steep", "thin", "wide" came back wrong; "four times as long as the stair is wide", "only four cushions, only one of them wine" came
    back right. A relation counts only when it can be counted or measured
  · "no liquid under a door" alone still showed money leaking under closed doors. What rules a wrong reading out has to stand in the picture
    ("between every door and its basin runs a wide band of dry floor"), so each `never` names both: what must not be implied, and what
    in the picture rules it out. Only the second half goes to the model; the first is for the reviewer
  · the finished cover as reference keeps the material world and copies its camera: all three orders for a view from above or far away came
    back in the cover's own view; all three at eye level or close did not. So a view from above or far away sends no reference

An order: {"approach", "medium", "view", "shows", "relations": [..], "visible": [..], "never": [{"implies", "so"}]}; an inner slide's also has
"slide", "at" and "teaches". Everything the code can put right it puts right and says so: an order never causes a second creative call."""
import colorsys
import re

APPROACHES = ("reference", "direction", "hybrid")
PLACES = {"upper": "2048x1152", "lower": "2048x1152", "full page": "1280x1600"}
LONGEST = 5000                # characters; the provider takes 6,000 and a refused picture's reason is added later
NUMBERS = r"\d+|one|two|three|four|five|six|seven|eight|nine|ten|twice|half|halves|third|thirds|quarter|quarters|fifth|fifths|sixth|eighth|tenth|double|both|single"
MEASURED = re.compile(rf"(?i)\b(?:{NUMBERS})\b|%|\bequal(?:ly)?\b|\bsame (?:size|height|width|length|number|distance)\b|\bas (?:tall|long|wide|high|big|large) as\b"
                      r"|\bnone\b|\bno \w+|\bwithout\b|\b(?:top|bottom|upper|lower|left|right|outer|middle|centre|center|first|last) (?:row|half|third|quarter|fifths?|tenth|part|side|corner|edge|of)\b|\bnot touching\b|\bcompletely (?:dry|empty|closed)\b|\bonly\b"
                      # what an eye can settle without counting: "the right post does not touch the rule" was left out as no measure, and with it the point (E-657)
                      r"|\btouch(?:es|ing)?\b|\b(?:do|does|is|are) not\b|\bgap\b|\b(?:shorter|taller|longer|wider|narrower|higher|lower|thicker|thinner|nearer) than\b"
                      r"|\b(?:is|are|stands?|lies?|stays?) (?:still |half[- ]?)?(?:open|shut|closed|empty|bare|level|upright|untied|whole|above|below|under|inside|outside|behind|on)\b")
FAR = re.compile(r"(?i)\b(?:from (?:high |directly |far |straight )?above|overhead|aerial|bird'?s[- ]eye|top[- ]down|map[- ]like|drone|from (?:a )?(?:far|distance|great distance)|far away|distant)\b")
PEOPLE = re.compile(r"(?i)\b(?:people|person|man|men|woman|women|hands?|face|faces|portrait|figure|worker|customer|crowd|child|farmer|jeweller|passengers?|drivers?|marshallers?|(?:\w+-)?keepers?|crew|pilots?|guards?|officers?|clerks?|traders?|shopkeepers?|weavers?|sellers?|buyers?|"
                    r"borrowers?|bankers?|engineers?|boys?|girls?|workers|farmers|customers|jewellers|children|famil(?:y|ies)|someone|fingers?|arms?)\b")
LIST = ("relations", "visible")
say = lambda x: " ".join(str(x or "").split()).strip(" .;,")  # noqa: E731


def names(value):
    return [y for x in (value if isinstance(value, list) else [value]) if (y := say(x))]


def tidy(order, inner=True):
    """→ (the order with what code can put right put right, notes, what is still missing). Nothing here is a reason to ask a model again"""
    o, notes = {k: v for k, v in (order if isinstance(order, dict) else {}).items()}, []
    for k in ("medium", "view", "shows", "teaches"):
        o[k] = say(o.get(k))
    for k in LIST:
        o[k] = names(o.get(k))
    vague = [r for r in o["relations"] if not MEASURED.search(r)]
    if vague:
        o["relations"] = [r for r in o["relations"] if r not in vague]
        notes.append(f"not a measure, left out: {'; '.join(vague)[:160]}")
    never = []
    for x in o.get("never") if isinstance(o.get("never"), list) else []:
        x = x if isinstance(x, dict) else {"implies": x}
        row = {"implies": say(x.get("implies")), "so": say(x.get("so"))}
        if row["implies"] and not row["so"]:
            notes.append(f"nothing in the picture rules out “{row['implies'][:80]}”: a reviewer has to look")
        if row["implies"] or row["so"]:
            never.append(row)
    o["never"] = never
    if o.get("approach") not in APPROACHES:
        notes.append(f"approach {o.get('approach')!r} → direction")
        o["approach"] = "direction"
    if inner:
        at = say(o.get("at")).lower()
        o["at"] = {"full": "full page", "page": "full page", "top": "upper", "bottom": "lower"}.get(at, at)
        if o["at"] not in PLACES:
            notes.append(f"place {at!r} → upper: the page builder has no such place for a sentence")
            o["at"] = "upper"
        if o["approach"] != "direction" and FAR.search(o["view"]):
            notes.append("a view from above or far away: no reference is sent, because it would bring the cover's camera with it")
            o["approach"] = "direction"
    lacks = [k for k in ("medium", "view", "shows") if not o[k]] + ([] if o["relations"] else ["a measured relation"])
    return o, notes, lacks


def hue(hexed):
    """a plain name beside the hex: the image model follows "deep wine #8C1546" better than the code alone"""
    r, g, b = (int(hexed[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if s < .12 or l > .97 or l < .04:
        return "white" if l > .9 else "black" if l < .12 else "grey"
    name = next(n for top, n in ((12, "red"), (24, "vermilion"), (40, "orange"), (52, "marigold yellow"), (62, "yellow"), (95, "lime"), (150, "green"),
                                 (172, "sea green"), (198, "teal"), (222, "blue"), (255, "deep blue"), (285, "violet"), (334, "magenta"), (346, "crimson"), (361, "red")) if h * 360 < top)
    if 285 <= h * 360 < 346 and l > .6:                 # orchid #F1C6DD went out as "very pale crimson", lime #D6E24A as "yellow" (evening-2026-12-29-v3)
        name = "pink"
    return ("very pale " if l > .86 else "pale " if l > .74 else "dark " if l < .3 else "") + name


def own_ground(color, oid):
    """the field the artist gave this one cover ("mauve": "cover c field …"), or None: both covers were ordered on option a's ground"""
    for name, r in (color.get("roles") or {}).items():
        if isinstance(r, dict) and re.search(rf"(?i)\bcover {re.escape(str(oid))}\b[^.;]*\b(?:field|ground|sky|background)", str(r.get("role") or "")) and \
                re.fullmatch(r"#[0-9A-Fa-f]{6}", str(r.get("hex") or "")):
            return r["hex"]
    return None


def coloured(color, ground=None):
    """the palette's three working colours by name and hex, and the ground"""
    seen, out = set(), []
    for k in ("accent", "accent_text", "counter"):
        v = color.get(k)
        if isinstance(v, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", v) and v.upper() not in seen:
            seen.add(v.upper())
            out.append(f"{hue(v)} {v}")
    return "Colours only: " + ", ".join(out) + (f", on a plain, even {hue(ground)} ground {ground}" if ground else "") + "."


def words_space(empty):
    """empty: ("top"|"bottom", % of the frame) or ("both", top %, foot %) → the sentence that keeps the words' ground calm"""
    if not empty:
        return ""
    if empty[0] == "both":
        _, top, foot = empty
        return (f"The upper {top} percent of the tall 4:5 frame is smooth, empty and even, with nothing in it, and so is the lowest {foot} percent. "
                f"The whole scene, its tallest part included, stands in the {100 - top - foot} percent between them.")
    side, share = empty
    a, b = ("upper", "lower") if side == "top" else ("lower", "upper")
    return f"The {a} {share} percent of the tall 4:5 frame is smooth, empty and even, with nothing in it. The whole scene stands in the {b} {100 - share} percent, with a small margin at every edge."


MANY = re.compile(r"(?i)\b(?:exactly |only |all )?(seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|twenty|thirty|[7-9]|[1-9]\d+)\b(?! ?(?:%|percent|times|degree|o'clock|crore|lakh))")


def uncountable(o):
    """the counts of this order an image model gets wrong: eleven bowls came back for "exactly twelve" (evening-2026-12-29-v2). Up to six came right"""
    return [x for x in [*names(o.get("relations")), *names(o.get("visible"))] if MANY.search(x)]


WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
COUNT = re.compile(r"(?i)\b(?:exactly |precisely )?(" + "|".join([*list(WORDS)[5:], r"\d{1,2}"]) + r") (?=(?:[a-z]+(?:-[a-z]+)? ){0,3}[a-z]{3,}s\b)(?!percent|per cent|years?\b|metres?\b|months?\b|times\b)")


def loosen(o, fact):
    """a count of five or more that no fact gives is not ordered: eight pencil marks came back for "exactly six", and the reader was to take them for years (insurance trial,
    slide 5). "several" can't come back wrong (E-679) → [what was changed]"""
    known, done = {int(x) for x in re.findall(r"\b\d{1,3}\b", fact)} | {v for w, v in WORDS.items() if re.search(rf"(?i)\b{w}\b", fact)}, []

    def one(m):
        n = WORDS.get(m[1].lower(), None) if not m[1].isdigit() else int(m[1])
        if n < 5 or n in known:
            return m[0]
        done.append(m[0].strip())
        return ("Several " if m[0][0].isupper() else "several ")
    for k in ("shows", "crop", "setting"):
        if isinstance(o.get(k), str):
            o[k] = COUNT.sub(one, o[k])
    for k in ("relations", "visible"):
        o[k] = [COUNT.sub(one, x) if isinstance(x, str) else x for x in o.get(k) or []]
    return list(dict.fromkeys(done))


# beside three list lines the picture is a strip of 1080 x 270: the tops and feet of a folder, a phone and a card were cut (evening-2026-12-29-v4 slide 5, E-628)
STRIP = ("Wide landscape picture, 16:9, that will be cut to a low strip: the whole subject is small, lies in one row and stands completely inside the middle 45 percent "
         "of the height; everything above and below it is plain, even, empty ground.")


def text(o, color, ground=None, empty=None, wide=False):
    """the order in words. `o` comes from tidy(). wide: True for a band, "strip" beside a list"""
    cap = lambda x: x[:1].upper() + x[1:]  # noqa: E731
    parts = [f"{cap(o['medium'])}, {o['view'][:1].lower() + o['view'][1:]}.", f"{cap(o['shows'])}."]
    if o["approach"] == "hybrid":
        parts.insert(0, "Borrow only the materials, colours and light of the reference picture, not its subject, camera or layout.")
    elif o["approach"] == "reference":
        parts.insert(0, "Take the arrangement, the crop and the way of making from the reference picture, never its subject, words or people.")
    if o["relations"]:
        parts.append("Exact relations: " + "; ".join(o["relations"]) + ".")
    if o["visible"]:
        parts.append("Whole, recognisable and inside the frame: " + "; ".join(o["visible"]) + ".")
    parts += [cap(x["so"]) + "." for x in o["never"] if x["so"]]
    parts.append(words_space(empty) if empty else STRIP if wide == "strip" else "Wide landscape picture, 16:9: the whole subject stands well inside the frame, with at least a tenth of the height empty above it and below it, because the band may be cut there." if wide else "")
    parts.append(coloured(color, ground))
    said = " ".join(o[k] if isinstance(o[k], str) else " ".join(o[k]) for k in ("shows", "relations", "visible"))
    parts.append(("Skin and hair keep their natural Indian tones. " if PEOPLE.search(said) else "No people. ") + "No text, no letters, no numbers, no logos.")
    whole = " ".join(p for p in parts if p)
    return whole if len(whole) <= LONGEST else whole[:LONGEST].rsplit(". ", 1)[0] + ". No text, no letters, no numbers, no logos."


def reviewer(o):
    """what a person or the review holds the bought picture to → [line]"""
    return [f"count or measure: {r}" for r in o["relations"]] + [f"visible and whole: {v}" for v in o["visible"]] + [f"must not suggest: {x['implies']}" for x in o["never"] if x["implies"]]
