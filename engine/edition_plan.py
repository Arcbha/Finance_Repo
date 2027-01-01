"""engine/edition_plan.py — what a midday, evening or post-market plan carries beyond the shared one (2026-12-23).

engine/editorial_coordinator.py plans every edition in one call and engine/creative_director.py makes every cover in one call. Both
ask this file for the lines, checks and fields of the editions engine/edition_flow.py runs; for any other post every function
returns nothing, so their prompts and checks stay as they were.

A deep dive (midday, evening) tells ONE subject in a story shape (studio/SHAPES.md). Its audit has two tiers (studio/gates.json):
  blocking   the companies by their full names, no resting headline, no outline label, the ticker on a stock post's cover.
             Checked here, before the cover and the pictures are paid for.
  taste      the shape, slide kinds, open lines, insight, rupee maths. Asked for in the plan and sent back only together with a
             repair that is needed anyway: taste alone never buys another planner call.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MISSED = "house style: "           # the mark of a taste line

DEEP_RULES = """
THIS IS A DEEP DIVE ON ONE SUBJECT: {subject}
The angle: {angle}
{context}
These rules replace the roundup and pre-market rules above:
- Every slide is about this one subject and adds a layer: 2 the number that makes it matter, 3 what happened, 4 how it works,
  5 what most coverage missed, 6 the evidence (history, peers, trend), 7 what it means and what to watch, with dates.
- "picks" are the 3-6 facts the post stands on. A fact carries a second slide only when
  every other fact has a slide of its own, and then each prints different figures and makes a different point: name the deal once.
- Pick a story shape and follow its spine: {shapes}. Resting, do not use: {resting}.
- Every company by a name of two words or more, everywhere, the caption too ("Kalyan Jewellers", never "Kalyan").
  Initials every reader knows ("NSE") may stand for the long name once a slide has printed it in full.
- Every headline, slide 1's too, names a company or prints a figure: "How much stock could early investors unlock?" is refused,
  "Early owners of 142 companies can soon sell" passes. A dek adds to its headline and never says its words again.
- A reader who sees only this post must never guess. The first time a company is printed, its slide says what it does and why it is
  here. A rise or fall says from what and when in the same line ("up 552% on its IPO price"). "who" is a group with a name
  ("early owners of National Stock Exchange of India shares"), never bare "stockholders" or "early investors". One slide prints it, with what
  changes for them, as "its shareholders" only of the company named just before. The other slides do without: never the same "<company>
  shareholders" on slide after slide, never "For <group>," as an opening. A total that adds two
  companies comes after both were introduced. Each point is made on one slide only, and each figure
  is printed on one of slides 2-7 only, also when it means something else there (gold down 10%, loans up 10%). An openLine is a whole plain sentence.
- Count the words before you answer: a dek of 22 words at most in one or two sentences, a heading of 10 at most. The subject's own trade
  word ("lock-in") stands in a heading or dek only where that same slide says what it does; elsewhere use plain words ("selling opens").
- One currency for totals the reader compares: a part in ₹ after a whole in $ is lost, so say the whole in both when a FACT holds both,
  or print no part "of the total". When one company has two dates, the second headline says it is the second or the larger one.
  Start with the point itself, never with "here is the key point" or "the key thing is".
- No headline that counts ("Three reasons", "Watch two dates"). No outline words as a headline or label ("The twist", "What to watch").
Add to the JSON object:
 "deep": {{"lens": "<{lenses}>", "shape": "<shape>", "shapeWhy": "<why this story fits it, one line>",
   "companies": ["<the company the post is about and each listed company it names, by full name; only companies a fact names, never a group of people>"],
   "effect": {{"slide": n, "text": "<the words on that slide that say what it does to profit, margins, earnings or funding costs>"}},
   "insight": {{"line": "<the non-obvious point>", "slide": <2 or 3>}},
   "dinnerNumber": {{"text": "<the one figure a reader repeats tonight, as printed on its slide>", "slide": n}},
   "rupeeMaths": {{"text": "<a line with ₹ in plain words, as printed on its slide: 'At ₹532 a share, that is about ₹75,957 crore', never 'Worked example' or × and ≈>", "slide": n}},
   "screenshot": {{"slide": n, "why": "<why this slide stands alone when forwarded>"}}}}
and to every slide from 2 to 7:
   "kind": "<{kinds}>" (what the slide is; neighbours differ, at least 4 kinds in the post),
   "openLine": "<slides 2-5: the last sentence printed on this slide, about this slide's own subject and clear to a reader who never swipes on; it may leave a question open, but never names a company, product, plan or group this slide has not told; on a rows slide it ends the dek, never a table cell>",
   "pays": "<how this slide answers the one before it, one clause; never printed>".
"""

CLOSE_RULES = """
SLIDE 2 IS THE CLOSE: cite {key}. The engine prints its three rows (Nifty 50, Sensex, Bank Nifty, each "vs open") from exchange
data. Write "block": "rows" and no rows; its heading and dek say what the session did and to whom, with one of {key}'s figures and
{room} words at most between them. No other slide prints an index level. A price in the facts from before 15:30 is an intraday price, never a close.
"""


def flow():
    import edition_flow
    return edition_flow


def asks(slug):
    """this post's plan carries the deep-dive part"""
    f = flow()
    return f.deep(slug) and f.on(slug)


def closing(slug):
    f = flow()
    return f.parse(slug)[0] == "postmarket" and f.on(slug) and bool(f.moves(slug))


def room():
    """the words left for slide 2's heading and dek beside its three rows ("Nifty 50 25,728.55 +0.41% vs open")"""
    import carousel
    return carousel.LIMITS["explain_words"] - 3 * 6


def subject(slug):
    f = flow()
    return f.read(f.folder(slug) / "subject.json")


def shapes():
    return flow().read(ROOT / "studio/shapes.json")


def earlier(slug, n, deep_only=False):
    """the n posts before this one, newest first, as the audit's shape gates read them"""
    from carousel import same_post
    from grammar import post_date
    f, rows = flow(), []
    for p in (ROOT / "studio/carousels").glob("*/carousel.json"):
        name = p.parent.name
        if same_post(name, slug) or (deep_only and not f.deep(name)):
            continue
        spec = f.read(p)
        day = post_date(name, spec)
        if day <= post_date(slug, {}) and spec.get("slides") and (spec.get("shape") or not deep_only):
            rows.append((day, name, spec))
    return [spec for _, _, spec in sorted(rows, key=lambda r: r[:2], reverse=True)[:n]]


def resting(slug):
    return {s["shape"] for s in earlier(slug, shapes().get("rest", 3), deep_only=True)} & set(shapes()["shapes"])


def scaffold(text):
    """an outline label ("The twist", "What to watch")"""
    t = str(text or "").replace("*", "").strip()
    return bool(t) and any(re.search(p, t, re.I) for p in shapes().get("bannedKickers") or [])


# ---------------------------------------------------------------- the plan call

def format_note(slug):
    return " Slide 2 holds the engine's own index rows." if closing(slug) else ""


def rules(slug):
    if closing(slug):
        return CLOSE_RULES.format(key=flow().KEY, room=room())
    if not asks(slug):
        return ""
    sub, sh = subject(slug), shapes()
    rest = resting(slug)
    s = sub.get("session") or {}
    context = []
    if s.get("market_open"):
        context.append("The market is still open: today's prices are intraday, never a close.")
    if s.get("closed_day"):
        context.append(f"Today is a closed day. Prices are from {s.get('session')}, never \"today's move\".")
    if sub.get("note"):
        context.append(f"The editor's note, follow it: {sub['note']}")
    return DEEP_RULES.format(
        subject=sub.get("subject", ""), angle=sub.get("angle") or "explain what happened, how it works and what it changes",
        context="\n".join(context), resting=", ".join(sorted(rest)) or "none", lenses=sub.get("lens") or ("stock|sector|macro" if sub.get("ticker") else "sector|macro"),
        shapes="; ".join(f"{k} ({v['spine']})" for k, v in sh["shapes"].items() if v["for"] == "deep dive" and k not in rest),
        kinds="|".join(sh["kinds"]))


def lines(slide):
    """every printed line of a planned slide"""
    import grammar
    return [str(x).replace("*", "") for x in grammar.words_of([slide.get(k) for k in ("heading", "dek", "rows", "items", "bullets", "copy")])]


def on_slide(plan, part):
    """a planned line really stands on the slide it names"""
    n, text = part.get("slide"), str(part.get("text") or "").replace("*", "").strip()
    slides = plan["slides"]
    return bool(text) and isinstance(n, int) and 1 <= n <= len(slides) and text in " ".join(lines(slides[n - 1]))


def effect_stands(plan, new=()):
    """the line the plan named as the story's effect went with a slide that was written again: the slide that names whom the story hits
    says it instead (new: slides whose lines are still to be written). Jakson Powergen's second plan was refused for the lost pointer alone (midday-2026-12-26-v6, E-550)"""
    deep = plan.get("deep") if isinstance(plan.get("deep"), dict) else {}
    part = deep.get("effect") if isinstance(deep.get("effect"), dict) else {}
    if not str(part.get("text") or "").strip() or on_slide(plan, part) and part.get("slide") not in new:
        return
    s = next((s for s in plan["slides"][1:-1] if s.get("n") not in new and str(s.get("who") or "").strip() and not s.get("whoTold") and str(s.get("dek") or "").strip()), None)
    if s and isinstance(s.get("n"), int):
        deep["effect"] = {"slide": s["n"], "text": str(s["dek"]).replace("*", "").strip()}


def check(slug, plan, found):
    """`found` (the shared checks) plus this edition's own"""
    if closing(slug) and len(plan.get("slides") or []) > 1:
        s, out = plan["slides"][1], []
        if s.get("cite") != flow().KEY:
            out.append(f"slide 2: cite {flow().KEY}, the session's closes")
        said = f"{s.get('heading', '')} {s.get('dek', '')}"
        if len(said.split()) > room():
            out.append(f"slide 2: heading and dek are {len(said.split())} words, {room()} at most beside the three index rows")
        return found + out
    if not asks(slug):
        return found
    if not isinstance(plan.get("deep"), dict):
        return found + ["deep: the deep-dive part is missing"]
    must = found + blocking(slug, plan)
    if must and all(left_to_words(plan, x) for x in must):
        for x in must:
            print(f"· plan note (the slide words settle it): {x}")
        return []
    return must + ([MISSED + x for x in taste(slug, plan)] if must else [])


UP = re.compile(r"(?i)\b(?:is|are|was|were)\s+(?:up|down)\s+(?:by\s+)?(?:about\s+)?\d[\d,.]*%")   # "fell 6%" is an event: its slide names the day
BASE = re.compile(r"(?i)\b(?:from|over|above|below|against|since|on|in|than|after|before|versus|vs|year|month|week|quarter|today|yesterday|ago|listing|debut)\b")
UNDER = re.compile(r"(?i)\b(?:above|below|under|over) (?:their|its|the) (?:ipo|issue|offer) price\b")


def unsized(line):
    """"is up 552%" with nothing it is measured from, "were below their IPO price" with no size or date: the first two confusions of every
    review of midday-2026-12-21-v2 (E-204). Both stand in the locked heading or dek, where only the planner can put them right"""
    for sent in re.split(r"(?<=[.!?])\s+", str(line)):
        m = UP.search(sent)
        if m and not BASE.search(sent[m.end():]) and not BASE.search(sent[:m.start()]):
            return "starting point"
        if UNDER.search(sent) and not re.search(r"\d", sent):
            return "size or date"
    return ""


BODY_ROOM = 8                     # words the slide words call needs under a heading and dek


def left_to_words(plan, problem):
    """the slide words call writes every body anew under the plan's heading and dek and is held to the same two rules: a trade word is
    explained on the slide, and the slide keeps its word limit. They bought a second planner call on every plan of midday-2026-12-21-v2
    (18,000-20,000 tokens each, E-206). They still go back with a repair the plan needs anyway"""
    m = re.match(r"slide ([2-7]): (?:'[^']+' unexplained|(\d+) words on the slide \(≤ (\d+)\))", problem)
    if not m or not m[2]:
        return bool(m)
    s = next((x for x in plan["slides"] if x.get("n") == int(m[1])), {})
    top = sum(len(str(s.get(k) or "").split()) for k in ("heading", "dek"))
    return top + BODY_ROOM <= int(m[3])


def waiting(slug, plan):
    """one fact on two slides while a confirmed fact has none: the reader hears the deal twice and the post stops at its last review
    (evening-2026-12-21-v3: F01 on slides 2 and 4, three reviews, E-236)"""
    import editorial_coordinator as ec
    try:
        facts = set(ec.fact_index((flow().ROOT / "studio/carousels" / slug / "notes.md").read_text()))
    except OSError:
        return []
    told = {}
    for s in plan["slides"][1:-1]:
        told.setdefault(s.get("cite"), []).append(s["n"])
    free = sorted(x for x in facts - set(told) if re.fullmatch(r"F(?!9\d)\d+", x))
    twice = [(k, ns) for k, ns in told.items() if k in facts and len(ns) > 1]
    return [f"slide {ns[-1]}: {k} is already slide {ns[0]}'s fact, and {', '.join(free[:3])} {'has' if len(free) == 1 else 'have'} no slide: tell one of those"
            for k, ns in twice[:len(free)]]


PEOPLE = re.compile(r"\b(?:share|stock)?(?:holders|investors|owners|traders|buyers|sellers|savers|customers|users|lenders|borrowers|depositors|"
                    r"exporters|importers|workers|employees|households|families|banks|funds)\b")


def ours_only(deep):
    """a group of people is no company: "IPO investors and retail investors tracking PhonePe", filed under companies because the rule asked
    for "the group it hits", was taken for a company name, and each "IPO" in the post for that name cut short. Two Sol calls could not
    answer it (evening-2026-12-24-v2, E-418)"""
    names = [c for c in deep.get("companies") or [] if isinstance(c, str) and c.strip()]
    people = [c for c in names if PEOPLE.search(c)]          # written small: "Bharat Traders Ltd" stays a company
    if people:
        deep["companies"] = [c for c in names if c not in people]
        deep["group"] = deep.get("group") or people[0]


def too_few(slug, deep):
    """does a sector or macro post name fewer companies than its facts give it? A post about one company, listed or not, names that one"""
    names = deep.get("companies") or []
    if len(names) >= 2:
        return False
    from carousel import LEGAL
    sub = subject(slug)
    if names and LEGAL.sub("", str(names[0])).split()[0].lower() in f"{sub.get('subject', '')} {sub.get('title', '')}".lower():
        return False
    import editorial_coordinator as ec
    notes = flow().ROOT / "studio/carousels" / slug / "notes.md"
    told = " ".join(map(str, ec.fact_index(notes.read_text()).values())) if notes.is_file() else ""
    given = set(re.findall(r"([A-Z][\w&.-]*(?: [A-Z][\w&.-]*)*) (?:Ltd|Limited)\b", told))
    return len(names) < min(2, len(given)) or not (names or deep.get("group"))


def blocking(slug, plan):
    from carousel import short_names
    deep, slides, out = plan["deep"], plan["slides"], []
    lens = subject(slug).get("lens")
    if lens:                      # the subject was filed with its lens; the planner's own word for it is no reason to ask again (E-269)
        deep["lens"] = lens
    elif deep.get("lens") == "stock" and not subject(slug).get("ticker"):
        deep["lens"] = "sector"   # an unlisted company has no share to follow: code knows it, no planner is asked (E-363)
    if deep.get("lens") not in ("stock", "sector", "macro"):
        out.append("deep: lens must be stock, sector or macro")
    if deep.get("lens") == "stock" and not subject(slug).get("ticker"):
        out.append("deep: no NSE symbol is known for this subject, so lens is sector or macro")
    ours_only(deep)
    names = [c for c in deep.get("companies") or [] if isinstance(c, str) and c.strip()]
    if deep.get("lens") == "stock" and not names:
        out.append("deep: companies must hold the company's full listed name")
    said = [(s["n"], x) for s in slides for x in lines(s)]
    out += waiting(slug, plan)
    out += [x.replace("slide caption", "caption", 1) for x in short_names(names, said, str(plan.get("caption") or ""))]
    out += [f"slide {n}: \"{x}\" is an outline label, say what happened" for n, x in said if scaffold(x)]
    heads = {s["n"]: str(s.get("heading") or "").replace("*", "").strip() for s in slides}
    out += [f"slide {n}: \"{x}\" says no {what}: a move or a level needs both what it is measured from and its size or date"
            for n, x in said for what in [unsized(x)] if what]
    # the slide words cannot change a planned heading or dek: found there, the post stopped for good (gold-loan rehearsal, E-220)
    import editorial
    out += editorial.post_repeat_issues([(s["n"], [str(s.get(k) or "") for k in ("heading", "dek")]) for s in slides if s["n"] in range(2, 8)])
    for rule in shapes().get("headlineRest") or []:
        pat = re.compile(rule["pattern"], re.I)
        used = any(pat.search(str(s.get("heading") or s.get("title") or "").strip()) for o in earlier(slug, rule["rest"]) for s in o["slides"])
        mine = [n for n, h in heads.items() if pat.search(h)]
        out += [f"slide {n}: the counting headline \"{heads[n]}\" is resting, name the fact instead" for n in (mine if used else mine[1:])]
    return out


def taste(slug, plan):
    deep, slides, sh, out = plan["deep"], plan["slides"], shapes(), []
    body = slides[1:-1]
    allowed = [k for k, v in sh["shapes"].items() if v["for"] == "deep dive"]
    if deep.get("shape") not in allowed or deep["shape"] in resting(slug) or not deep.get("shapeWhy"):
        out.append("deep: a shape that is not resting, and shapeWhy")
    kinds = [s.get("kind") for s in body]
    if any(k not in sh["kinds"] for k in kinds) or any(a == b for a, b in zip(kinds, kinds[1:])) or len(set(kinds)) < 4:
        out.append("deep: every slide from 2 has a kind from the list, neighbours differ, at least 4 kinds")
    for s, after in zip(body[:-2], body[1:]):
        if not s.get("openLine") or str(s["openLine"]).replace("*", "") not in " ".join(lines(s)) or not after.get("pays"):
            out.append(f"slide {s['n']}: openLine is the last sentence printed on it, and slide {after['n']} says how it `pays`")
    ins = deep.get("insight") or {}
    if not ins.get("line") or ins.get("slide") not in (2, 3):
        out.append("deep: insight needs its line, on slide 2 or 3")
    for k in ("dinnerNumber", "rupeeMaths"):
        if not on_slide(plan, deep.get(k) or {}) or (k == "rupeeMaths" and "₹" not in deep[k]["text"]):
            out.append(f"deep: {k} text must be printed word for word on the slide it names" + (", with ₹" if k == "rupeeMaths" else ""))
    if deep.get("lens") in ("sector", "macro") and (too_few(slug, deep) or not on_slide(plan, deep.get("effect") or {})):
        out.append("deep: a sector or macro post names the listed companies its facts name (up to 4, none from general knowledge; with none, `deep.group`: whom it hits) and prints the effect a fact states")
    return out


# ---------------------------------------------------------------- the plan onto carousel.json

def plain_who(slides, companies):
    """"Belrise Industries shareholders" stood in the dek of seven slides of test 34, under headings that name Belrise Industries. Once is
    enough: where the heading names the company, later deks say "shareholders" (E-227)"""
    for c in companies:
        brand = " ".join(re.sub(r"(?i)\s+(?:ltd\.?|limited)$", "", str(c)).split()[:2])
        met = False
        for s in slides[1:]:
            dek, locked = str(s.get("dek") or ""), s.get("lockedCopy") or {}
            hit = re.search(rf"\b{re.escape(brand)} (shareholders|investors|holders)\b", dek) if brand else None
            if not hit:
                continue
            if met and brand.lower() in str(s.get("heading") or "").lower():
                word = hit[1].capitalize() if not dek[:hit.start()].strip() or dek[:hit.start()].rstrip()[-1] in ".!?" else hit[1]
                s["dek"] = dek[:hit.start()] + word + dek[hit.end():]
                if locked.get("dek") == dek:
                    locked["dek"] = s["dek"]
            met = True


STEM = re.compile(r"[a-z]{4,}")
PLAIN = {x[:5] for x in "this that these those with from what which when where will would could have they their there than then also only some more most next same slide india indian investor investors company companies shares stock market".split()}


TEASES = re.compile(r"(?i)\b(?:shows?|explains?|tells? you|(?:does|do)(?:n['’]t| not) (?:show|tell)|hides?|another|a (?:different|separate)|other reasons?|separate charges|not the (?:only|whole)|n['’]t the (?:only|whole)|matters? (?:more|beyond))\b")


def ahead(slide, after, fact=""):
    """the line that ends this slide is about the next one: "The builder's split shows who gets paid" under Royal Chain's own headline, "For wine,
    the bottle price decides the rate" on the cars. The reader has not met it yet and asks what it means (three posts of 1 January, E-728).
    True when it shares fewer words with its own slide and fact than with the slide after it: "The company gets none of the money", with no word of either, stays. A line that only says another slide "shows" or "explains" something goes as well; one with a figure never does"""
    line = str(slide.get("openLine") or "").replace("*", "").strip()
    dek = str(slide.get("dek") or "").replace("*", "").strip()
    if not line or dek == line or not dek.endswith(line) or re.search(r"\d", line):
        return False
    if TEASES.search(line):
        return True
    stems = lambda *t: {w[:5] for w in STEM.findall(" ".join(map(str, t)).lower())} - PLAIN  # noqa: E731
    said = stems(line)
    return len(said & stems(slide.get("heading"), dek[:-len(line)], fact)) < len(said & stems(after.get("heading"), after.get("dek")))


def apply(slug, plan, spec):
    f = flow()
    slides = spec["slides"]
    if closing(slug):
        f.close_rows(slug, slides)
        return
    if not asks(slug):
        return
    deep, sub = plan["deep"], subject(slug)
    spec["postDate"] = f.parse(slug)[1].isoformat()
    spec["edition"] = "stock" if deep["lens"] == "stock" else "explained"
    spec["lens"] = deep["lens"]
    for k in ("shape", "shapeWhy", "insight", "screenshot"):
        if deep.get(k):
            spec[k] = deep[k]
    for k in ("dinnerNumber", "rupeeMaths"):
        if on_slide(plan, deep.get(k) or {}):
            spec[k] = {**deep[k], "cite": plan["slides"][deep[k]["slide"] - 1].get("cite")}
    plain_who(slides, deep.get("companies") or [])
    spec["practical"] = {"companies": deep.get("companies") or [],
                         **({"effectSlide": deep["effect"]["slide"]} if on_slide(plan, deep.get("effect") or {}) else {})}
    for s_at, (s, p) in enumerate(zip(slides[1:-1], plan["slides"][1:-1]), 1):
        for k in ("kind", "openLine", "pays"):
            if p.get(k):
                s[k] = p[k]
        if ahead(s, slides[s_at + 1], str(s.get("fact") or "")):
            line = str(s.pop("openLine")).replace("*", "").strip()
            for box in (s, s.get("lockedCopy") or {}):
                if str(box.get("dek") or "").replace("*", "").strip().endswith(line):
                    box["dek"] = str(box["dek"]).replace("*", "").strip()[:-len(line)].strip()
            print(f"slide {s_at + 1}: “{line}” is about the next slide, and goes")
        pic = p.get("picture") or {}
        s["artFact"] = f"{pic.get('subject', '')}: {pic.get('why', '')}".strip(": ")
    import leaders
    passing = [g["name"] for g in leaders.hits(json.dumps(spec, ensure_ascii=False) + leaders.read(f.folder(slug) / "notes.md"))]
    if passing and not leaders.hits(sub.get("subject", "") + " " + " ".join(deep.get("companies") or [])):
        spec["leaderFace"] = {"none": f"The post explains {sub.get('subject')}; {', '.join(passing)} is only mentioned in passing, not its subject."}


# ---------------------------------------------------------------- the cover call

def ticker(slug):
    sub = subject(slug) if asks(slug) else {}
    spec = flow().read(flow().folder(slug) / "carousel.json") if sub else {}
    return sub.get("ticker", "") if spec.get("lens") == "stock" else ""


def companies(slug):
    spec = flow().read(flow().folder(slug) / "carousel.json") if asks(slug) else {}
    return (spec.get("practical") or {}).get("companies") or []


def cover_brief(slug):
    t, cos = ticker(slug), companies(slug)
    return ([f'STOCK POST: each option\'s label text is exactly "NSE: {t}" (small, quiet, never the headline).'] if t else []) \
        + ([f"COMPANY NAMES in a claim or dek are written in full ({', '.join(cos)}; Limited/Ltd may go), never the first word alone."] if cos else [])


def cover_names(slug, reply):
    """gate "Full company names" on the cover's own words, before a picture is bought → [problems]"""
    import carousel
    cos = [c for c in companies(slug) if len(c.split()) > 1]
    said = [(1, " ".join(map(str, (o.get(k) or {}).get("lines") or [])).replace("*", ""))
            for o in ((reply or {}).get("cover_spec") or {}).get("options") or [] for k in ("claim", "dek")]
    return sorted(set(carousel.short_names(cos, said, ""))) if cos else []


def cover_label(slug, reply):
    """a stock post's cover label is its ticker, set by code so no repair call is spent on it → [what changed]"""
    t, done = ticker(slug), []
    for o in ((reply or {}).get("cover_spec") or {}).get("options") or [] if t else []:
        want = f"NSE: {t}"
        label = o.get("label") if isinstance(o.get("label"), dict) else {}
        if label.get("text") != want:
            o["label"] = {"x": 60, "y": 150, "size": 28, **label, "text": want}
            done.append(f"{o.get('id')}: label = {want}")
    return done
