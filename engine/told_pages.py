#!/usr/bin/env python3
"""engine/told_pages.py: what does a slide have to make plain, and what shows it most simply? Asked before any picture is ordered (switch 41_told_pages, E-716).

OFF BY DEFAULT: needs switches 31 and 37, asked by engine/art_direction.py. No model is called and nothing is bought here.
In the UPI trial of 1 January 2027 slide 6 bought a roof on two pillars for "the cap was first proposed in 2020" and slide 7 pegs and string for "a staged plan". Each order came
with a good reason ("teaches"); a reader, who never sees the reason, learns nothing from either. So the order is read here WITHOUT its reason.

  job()       from the slide's own words and its cited facts: shares on one scale, two shares added up, dates on a line, one date, what is settled beside what is open.
  explains()  a picture is ordered only when a thing that is seen in it is a thing the slide or its fact speaks of. A word association (cap, roof; stages, steps) is none, nor is
              a company's name or mark put on something else. Where the picture says nothing of the slide, no order is sent and the words are set as a page of their own
  make()      the page. It prints the slide's own words and figures, and the few labels listed beside it; every length is exact

  python3 engine/told_pages.py <slug> [...]        what each slide would get, and why; nothing is changed
"""
import html
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import compose  # noqa: E402
import open_pages  # noqa: E402

SWITCH = "41_told_pages"
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
DATE = re.compile(rf"\b(?:(\d{{1,2}}) )?({MONTH}),? ((?:19|20)\d\d)\b|\b(?:in|since|until|by|from|of) ((?:19|20)\d\d)\b")
AHEAD = re.compile(r"(?i)\b(?:until|by|before|no later than)\s+$")
OPEN = re.compile(r"(?i)\b(?:will|would|later|in due course|yet to|pending|await\w*|to be (?:decided|announced|told|set)|plans? to|not (?:yet )?(?:said|decided|known))\b")
# who has still to speak: a plan, a ruling, a date nobody has given. "Will invest" is a plan already told, and no page of its own (Yes Bank had three)
UNTOLD = re.compile(r"(?i)\b(?:in due course|yet to|pending|await\w*|to be (?:decided|announced|told|set)|(?:will|would) (?:\w+ ){0,6}?(?:communicat\w+|announce|decide|review\w*|rule|share (?:a|its|the) \w+ ?\w* ?plan)|not (?:yet )?(?:said|decided|known))\b")
PCT = re.compile(r"^\D{0,8}(\d+(?:\.\d+)?)\s?%$")
# words that say where, how many, how big or of what colour: they stand in every picture order and in every slide
LOOSE = set("""one two three four five six several few many more most less least half part whole whol first last next each every other same still only also never along above below under upper lower left right top foot edge side end start front back near far across
behind beside between inside outside open clos line level high tall small large huge long short thin wide equal slightly big heavy light dark pale deep red blue green yellow white black violet aqua coral lemon teal navy
crimson marigold orange colour color plain blank empty bare fresh new old year month week day time person people man woman hand hands stand lie rest run come go put hold held keep take give make mark show see look set thing way place number amount per cent
group company app apps logo icon badge sign name that this with from into over than then they their there where when what which while about around against it its not and the for are was has have been were will would
frame share shar market india indian rupee business work trad list clos early office build facility entrance exterior picture photo scene ground row three second third begin beginning middle centre center point form shape piece single both apart together stretch move""".split())


# nobody can be seen to be one of these: "a shareholder" in an order is a person at a window to whoever looks
ROLES = re.compile(r"(?i)\b(?:share|stake|policy|stock)?holders?\b|\b(?:investors?|customers?|depositors?|borrowers?|lenders?|traders?|regulators?|officials?|users?|buyers?|sellers?|owners?|directors?|employees?|consumers?|taxpayers?)\b")
MOST = 3                     # slides without a picture or a drawing in one post: the editor's own limit (28 December 2026), typography is not to become the default

ASK = """WHAT DOES THE SLIDE HAVE TO MAKE PLAIN? Decide this before how it looks, for every slide 2 to 7.
- Shares of one whole, two figures that add up, several dates, one date, decided beside still open: code draws these from the facts. Order no picture there.
- Every other order must show a thing the slide's own words or its fact speak of ("one tea and one refrigerator, one payment each"), so that a reader who never sees "teaches" still gets the point.
  A picture for a word (a roof for a cap, steps for stages, a climb for wanting) is not sent. Nor is a company's door, staff or carton for news about its papers.
- Where two prices or amounts of one unit are the point, write a SCALE line for that slide, not a picture of two posts.
"""


def ask(slug):
    return ASK if on(slug) else ""


def on(slug):
    import art_direction as a
    return bool(slug) and a.on(SWITCH, slug) and a.is_open(slug)


def words(s, drawn=False):
    out = [s.get("heading"), s.get("dek")]
    for k in ("copy", "bullets", "items", "rows"):
        for x in s.get(k) or []:
            out += [x] if isinstance(x, str) else [x.get(k) for k in ("name", "value", "change", "text")]
    return " ".join(str(x).replace("*", "") for x in out if x)


def cited(s, facts):
    ids = re.findall(r"F\d+", json.dumps(s.get("cite") or ""))
    return [f for f in facts if f.get("id") in ids and f.get("status", "OK") == "OK"]


# ---------------------------------------------------------------- does the picture explain the slide?
def stems(text, names=()):
    for n in names:
        text = re.sub(re.escape(n), " ", text, flags=re.I)
    got = set()
    for w in re.findall(r"[a-z]{3,}", str(text).lower()):
        if w in LOOSE:
            continue
        w = re.sub(r"(?:ies)$", "y", w)
        w = re.sub(r"(?:ing|ed|s)$", "", w) if len(w) > 4 else w
        if w not in LOOSE and len(w) > 2:
            got.add(re.sub(r"e$", "", w))
    return got


# a slide that sets two things side by side is explained by a picture of both, in the relation it tells: a refrigerator alone shares a word with "a tea and a refrigerator each
# add one payment" and shows nothing of it (E-725)
EVEN = re.compile(r"(?i)\b(?:each|both|same|equal(?:ly|s)?|alike|identical|matching|as much as|as many as|no more than|counts? (?:as|for) (?:one|the same)|count once|one apiece)\b")
ODDS = re.compile(r"(?i)\b(?:more|less|fewer|higher|lower|larger|smaller|bigger|taller|shorter|heavier|lighter|longer|twice|thrice|half|double|times|cheaper|costlier|exceed\w*|outweigh\w*)\b")
SIDE = r"(?:(?:a|an|one|the|every|any) )?((?:[a-z-]+ ){0,2}?[a-z-]+)"
JOIN = r" (?:and|or|versus|against|than|as much as|counts? as much as|weighs? as much as|(?:is|are|counts?|weighs?|costs?|adds?) (?:for )?(?:more|less|as much|the same) (?:than|as)|(?:counts?|weighs?|costs?|adds?) (?:the same|as much) as) "
ALSO = {"fridg": "refrigerator", "smartphon": "phone", "handset": "phone", "aircraft": "plane", "airplan": "plane", "aeroplan": "plane", "vehicl": "car", "banknot": "cash", "jewelry": "jewellery"}
things_of = lambda text, names=(): {next(iter(stems(ALSO[w]))) if w in ALSO else w for w in stems(text, names)}  # noqa: E731


NUMBER = r"(?:no|zero|one|two|three|four|five|six|seven|eight|nine|ten|\d{1,3})"


def amount(w):
    import deal_words
    return 0 if w.lower() in ("no", "zero") else int(deal_words.val(w))


SMALLER = re.compile(r"(?i)^(?:less|fewer|lower|smaller|shorter|lighter|cheaper|half)$")
TIMES = re.compile(rf"(?i)\b(?:(twice|double)|(thrice|triple)|({NUMBER}) times|(half))\b")


def ratio(x):
    """how far the first thing stands from the second, as the words say it: "twice as much" → ("times", 2), "less than" → ("way", -1), nothing of it → None"""
    if m := TIMES.search(x):
        v = 2 if m[1] else 3 if m[2] else .5 if m[4] else amount(m[3])
        return ("times", 1 / v if v and re.search(r"(?i)\btimes (?:less|fewer|smaller|cheaper|lower)\b", x) else v) if v else None
    m = ODDS.search(x)
    return ("way", -1 if SMALLER.match(m[0]) else 1) if m else None


def compared(s, seen):
    """[(one thing, the other, "even"|"odds", how far apart)] that a sentence of the slide sets side by side. The last is for the two in this order: ("times", 2), ("way", 1) or None"""
    out = []
    for x in re.split(r"(?<=[.!?;])\s+|\n", "\n".join(str(y) for k in ("heading", "dek") for y in [s.get(k)] if y) + "\n" + "\n".join(str(y) for k in ("copy", "bullets", "items") for y in s.get(k) or [] if isinstance(y, str))):
        x = re.sub(r"[*,]", "", x).strip()
        x = x[:1].lower() + x[1:]
        even, odds = EVEN.search(x), ODDS.search(x)
        if not even and not odds:
            continue
        for m in re.finditer(rf"\b{SIDE}{JOIN}(?:(?:a|an|one|the|every|any) )?((?:[a-z-]+ ?){{1,3}})", x):
            a, b = things_of(m[1]), things_of(m[2].split(" each")[0])
            if a and b and not a & b and (a & seen or b & seen):          # a pair of ideas ("market conditions and growth") is nobody's picture: one of them has to be in this one
                out.append((a, b, "odds", ratio(x)) if odds and not (even and not TIMES.search(x)) else (a, b, "even", None))
    told = []                                              # "Tea counts once. A fridge counts once too.": told one after the other, and the same comparison
    for m in re.finditer(rf"(?i)\b{SIDE} (?:also |still |only |just )?(?:counts?|adds?|makes?|equals?)(?: (?:as|for|up to))?(?: only| just)? ({NUMBER}|once|twice)\b", re.sub(r"[*,]", "", words(s)).lower()):
        told.append((things_of(m[1]), {"once": 1, "twice": 2}.get(m[2]) or amount(m[2])))
    for (a, x), (b, y) in zip(told, told[1:]):
        if a and b and not a & b and (a & seen or b & seen) and not any({*a, *b} & {*p, *q} for p, q, *_ in out):
            out.append((a, b, "even", None) if x == y else (a, b, "odds", ("times", x / y) if y else ("way", 1)))
    return out


LOOKS = re.compile(r"(?i)\b(?:colou?rs?|hues?|shades?|tints?|paint\w*|sizes?|heights?|tall|wide|shapes?|materials?|styles?|light\w*|shelf|tables?|counters?|rooms?|floors?|grounds?|backgrounds?|surfaces?|walls?|distances?|sides?|frames?|focus|sharp|angles?|clean|new|old)\b")
COUNTED = re.compile(rf"(?i)\b(?:a single|exactly|only|just)? ?({NUMBER}|single)\b")


def counted(cues, thing):
    """the numbers a picture sets beside this thing: "two tokens by the fridge and one by the tea" → {2} for the fridge. A number of the thing itself ("one fridge") counts nothing"""
    got = set()
    for x in re.split(r"[.,;:]\s*|\b(?:and|while|but|whereas)\b", cues):
        if not things_of(x) & thing:
            continue
        for m in COUNTED.finditer(x):
            after = " ".join(x[m.end():].split()[:3])
            nouns = re.split(r"(?i)\b(?:by|beside|before|near|under|below|on|in|at|for|with|next|behind|above|stands?|lies?|sits?)\b", after)[0]
            if not things_of(nouns) & thing:
                got.add(1 if m[1].lower() == "single" else amount(m[1]))
    return got


def seen_apart(clause, one, other):
    """which way a clause of the picture sets the two apart, for the two in the slide's order: it has to name both, one on each side of the word that compares them → ("times"|"way", n) or None"""
    far = ratio(clause)
    word = (TIMES if far and far[0] == "times" else ODDS).search(clause)
    if not far:
        return None
    sides = [{k for k, x in (("one", one), ("other", other)) if things_of(part) & x} for part in (clause[:word.start()], clause[word.end():])]
    if sides == [{"one"}, {"other"}]:
        return far
    if sides == [{"other"}, {"one"}]:
        return (far[0], 1 / far[1]) if far[0] == "times" else ("way", -far[1])
    return None


def related(order, one, other, how, far=None):
    """does the picture itself show the two equal or apart, the right way round and by as much as the slide says? Numbers bound to each decide, and two that disagree within one thing refuse it;
    else a clause that says so of both, never of a colour or a place. What can't be told for certain is no picture: the slide keeps its words"""
    parts = [str(x) for x in [order.get("shows"), *(order.get("visible") or []), *(order.get("relations") or [])] if x]
    cues = ". ".join(parts)
    a, b = counted(cues, one), counted(cues, other)
    if len(a) > 1 or len(b) > 1:
        return False
    if a and b:
        x, y = a.pop(), b.pop()
        if how == "even":
            return x == y
        return x != y and (not far or (x == far[1] * y if far[0] == "times" else (x > y) is (far[1] > 0)))
    if (a or b) and max(a | b) > 1 and not re.search(r"(?i)\beach\b", cues):          # two beside one thing and nothing told of the other
        return False
    said = [x for p in parts for x in re.split(r"[.,;]\s*|\b(?:while|but|whereas)\b", p)]
    if how == "even":
        return any(EVEN.search(x) and not LOOKS.search(x) for x in said)
    shown = [v for x in said if (v := seen_apart(x, one, other))]
    up = lambda v: v[1] > 1 if v[0] == "times" else v[1] > 0  # noqa: E731
    if not shown or len({up(v) for v in shown}) > 1:
        return False
    return not far or up(shown[0]) is up(far) and (far[0] != "times" or any(v == far for v in shown))


SHARE_OF = re.compile(r"(?i)\b(one|two|three|four|five|six|seven|eight|nine|ten|\d{1,2}) (?:in|of|out of) (?:every |the |its |all )?(two|three|four|five|six|seven|eight|nine|ten|twelve|\d{1,3})\b")


def same_part(order, s, facts):
    """a picture that shares no word with its slide still explains it when what can be counted in it is the slide's own share: "one of four seats is gold" for a quarter. → the relation, or "" """
    import deal_words
    told = [float(m[1]) for m in re.finditer(r"(\d+(?:\.\d+)?)\s?(?:%|per cent)", words(s))] + [100 * deal_words.val(m[1]) / deal_words.val(m[2]) for m in SHARE_OF.finditer(words(s)) if deal_words.val(m[2])]
    for r in order.get("relations") or []:
        for m in SHARE_OF.finditer(str(r)):
            k, n = deal_words.val(m[1]), deal_words.val(m[2])
            if k and n and k < n and any(abs(100 * k / n - p) <= 3 for p in told):
                return str(r)
    return ""


SAYING = re.compile(r"(?i)\bstep[- ]by[- ]step\b|\b(?:road|path) ahead\b|\b(?:on|off|back on) track\b|\bin the pipeline\b|\bgreen light\b|\b(?:next|first|another) steps?\b|\bopen(?:s|ed)? the door\b|\bon the table\b|\bwindow (?:for|to)\b")          # a saying is no thing a picture could show: "a step-by-step plan" brought back a road with steps


def explains(order, s, facts, names=()):
    """(True, the things both speak of) or (False, why). The order's own reason is never read"""
    seen = " ".join(map(str, [order.get("shows"), *(order.get("visible") or [])]))
    said = SAYING.sub(" ", words(s) + " " + " ".join(f["text"] for f in cited(s, facts)))
    # a company's whole name on a door or a carton says whose slide it is, which the headline has said: "the entrance to Scripbox Wealth Managers" is no reason for a picture
    names = [*names, *re.findall(r"\b[A-Z][\w&-]*(?: (?:of )?[A-Z][\w&-]*)+", said)]
    here = things_of(ROLES.sub(" ", seen), names)
    both = here & things_of(said, names)
    for one, other, how, far in compared(s, here):
        if missing := [x for x in (one, other) if not x & here]:
            return False, f"the slide sets {' and '.join(' '.join(sorted(x)) for x in (one, other))} side by side, and a reader sees no {' '.join(sorted(missing[0]))}"
        if not related(order, one, other, how, far):
            return False, f"a reader sees both things, and nothing that shows them {'equal' if how == 'even' else 'as far apart as it says, and that way round'}"
    if both:
        return True, sorted(both)
    if part := same_part(order, s, facts):
        return True, [part]
    things = ", ".join(map(str, (order.get("visible") or [])[:3]))
    return False, f"a reader sees {things or 'its scene'}, and nothing of that is in the slide's words or its fact"


# ---------------------------------------------------------------- what has to be made plain
def when(m):
    return f"{m[1]} {m[2]} {m[3]}" if m[1] else f"{m[2]} {m[3]}" if m[2] else m[4]


ORDER = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def moment(m):
    return (int(m[3] or m[4]), ORDER.index(m[2]) + 1 if m[2] else 0, int(m[1] or 0))


def events(fact):
    """the dated events one fact tells → [(moment, date, what in the fact's own words, still ahead)]"""
    text, out = str(fact.get("text") or ""), []
    for m in DATE.finditer(text):
        before = text[:m.start()] if m[2] else text[:m.start() + len(m[0]) - 4]
        ahead = bool(AHEAD.search(before))
        part = re.split(r"[,;:]|\band\b(?= by\b)", re.sub(r"(?i)\b(?:in|on|since|until|by|from|of)\s+$", "", before).rstrip(" ,"))[-1].strip()
        if by := re.match(r"(?i)(?:and )?(by (?:another |a further )?[\w-]+ (?:year|month|week|day)s?)$", part):
            verb = re.findall(r"(?i)\b(extended|delayed|postponed|moved|raised|cut|shortened)\b", before)
            part = f"{verb[-1]} {by[1]}" if verb else ""
        part = re.sub(r"(?i)^(?:and|but|then|when) ", "", part)
        if ahead and re.search(r"(?i)\bdeadline\b", before):
            part = "The deadline now"
        if part:
            out.append((moment(m), when(m), part[:1].upper() + part[1:], ahead))
    return out


PRICE = re.compile(r"₹\s?(\d+(?:,\d{2,3})*(?:\.\d+)?)(?! ?(?:crore|lakh|cr\b|billion|million|trillion|thousand))")
STAKE = re.compile(r"(?i)\b(?:stake|holding|ownership|shareholding)\b[^.;%]{0,40}? from (?:about |around )?(\d+(?:\.\d+)?)% to (?:about |around |up to )?(\d+(?:\.\d+)?)%")


def prices(s, held):
    """two prices of one share that one fact sets against each other, both printed on the slide → {"low", "high": (what it is, the figure, its number), "gap"} or None"""
    for f in held:
        text = str(f.get("text") or "")
        got = {m[1]: float(m[1].replace(",", "")) for m in PRICE.finditer(text)}
        if len(got) != 2 or not re.search(r"(?i)\b(?:lower than|below|under|higher than|above|premium|discount)\b", text) or not re.search(r"(?i)\b(?:stock|shares?)\b", text):
            continue
        said = words({**s, "heading": s.get("heading") or s.get("title"), "dek": s.get("dek") or s.get("sub")})
        if not all(re.search(rf"₹\s?{re.escape(x)}(?![\d.,]*\d)", said) for x in got):
            continue
        rows = []
        for x, v in sorted(got.items(), key=lambda p: p[1]):
            before = text[:re.search(rf"₹\s?{re.escape(x)}(?![\d.,]*\d)", text).start()]
            if m := re.search(r"(?i)\b((?:transaction|deal|offer|issue|buyback|target|purchase|listing|floor|record|previous)) (?:price|close|high) (?:of |at |was |is )?$", before):
                what = f"{m[1].lower()} price" if re.search(rf"(?i){m[1]} price", before) else m[0].strip()
                if m[1].lower() == "transaction" and re.search(r"(?i)\bdeal price\b", said + " " + str((s.get("heading") or ""))):
                    what = "deal price"
            elif re.search(r"(?i)\b(?:clos\w+|ended|settled)\b[^₹]{0,24}$", before):
                what = "close"
            else:
                break
            rows.append((what, "₹" + x, v))
        if len(rows) == 2 and rows[0][0] != rows[1][0]:
            gap = Decimal(rows[1][1][1:].replace(",", "")) - Decimal(rows[0][1][1:].replace(",", ""))
            return {"low": rows[0], "high": rows[1], "gap": f"₹{gap.normalize():f}"}
    return None


def again(what, head):
    """"NPCI first proposed the 30% UPI market share cap" under the heading "NPCI first proposed the 30% cap in 2020" → "First proposed": the heading has said the rest"""
    near = stems(what)
    if not near or len(near & stems(str(head or ""))) / len(near) < .6:
        return what
    m = re.search(r"(?i)\b(?:first |again )?(?:\w+ed|set|cut|began|brought in)\b", what)
    return m[0][:1].upper() + m[0][1:] if m else what


DONE = re.compile(r"(?i)\b(?:(?:has|have|had|is|are|was|were) (?:been )?(?:\w+ly )?(?:extended|approved|cleared|agreed|allowed|granted|raised|cut|lowered|fixed|set|moved|rejected|refused|barred|banned|fined|imposed|scrapped|signed|sold|bought|picked|chosen|named|appointed|postponed|delayed|halted|kept)"
                  r"|gets?|got|gives?|gave|extends?|extended|approves?|approved|clears?|cleared|agrees?|agreed|allows?|allowed|grants?|granted|raises?|raised|cuts?|rejects?|rejected|refuses?|refused|bars?|barred|bans?|banned|fines?|fined|scraps?|scrapped|signs?|signed|postpones?|postponed)\b")
LEANS = re.compile(r"^(?:Each|Both|It|Its|They|Their|That|This|These|Those|He|She|Only|But|And)\b")


def decision(slides, n, held):
    """what is settled, as the post itself says it: one short line that stands by itself, tells of an act and is about the settled fact. A headline that only states a figure is no decision. → line or ''"""
    had = (slides[n - 1].get("toldBy") or {}).get("settled")          # the page's words were read with this line: a cover headline chosen later doesn't change it
    if had:
        return had
    root = lambda x: {w[:6] for w in re.findall(r"[a-z]{4,}", x.lower())}  # noqa: E731
    facts = [root(f["text"]) for f in held]
    for s in [slides[0], *slides[1:n - 1], slides[-1]]:
        for text in [s.get("heading") or s.get("title"), *re.split(r"(?<=[.!?])\s+", str(s.get("dek") or "")), *(x for x in s.get("copy") or [] if isinstance(x, str))]:
            line = str(text or "").replace("*", "").strip()
            if 3 <= len(line.split()) <= 12 and DONE.search(line) and not (OPEN.search(line) or LEANS.match(line)) and any(len(root(line) & f) >= 2 for f in facts):
                return line
    return ""


GIVE = re.compile(r"([A-Z][\w&.’']*(?: [A-Z][\w&.’']*)*)(?:, (?:[^,.]{3,60}),)? (?P<if>would|will|could|may|plans to|is to|wants to|has agreed to|agreed to)? ?(?:put in|puts in|invests?|invested|injects?|injected|pays?|paid|hands? over|brings? in) "
                  r"(?P<what>(?:fresh |new )?(?:money|cash|capital|funds)|(?:up to |about |nearly |over )?(?:₹|\$)\s?[\d,.]+(?: (?:lakh )?(?:crore|lakh|billion|million|trillion))?)(?: [^.;]{0,40}?)? (?:in return for|in exchange for|for|against) (?P<back>(?:new |fresh |its |their |the )?(?:shares|equity|bonds|debentures|warrants|preference shares))\b")


def swap(s, mine):
    """who gives what to whom and gets what back, from one sentence of the slide that a fact bears out → {...} or None"""
    import marks
    text = ". ".join(str(x).replace("*", "").rstrip(".") for k in ("heading", "dek") for x in [s.get(k)] if x) + ". " + " ".join(x for x in s.get("copy") or [] if isinstance(x, str))
    for m in GIVE.finditer(text):
        giver = m[1]
        known = [x for x in marks.named(str(s.get("heading") or "") + " " + m[0]) if x not in giver and giver not in x]
        if len(known) != 1 or not any(giver.split()[0] in f["text"] and known[0] in f["text"] for f in mine):          # two parties, both in the fact: a third makes it another story
            continue
        return {"giver": giver, "other": known[0], "gives": m["what"], "back": re.sub(r"^(?:its|their|the) ", "", m["back"]), "open": bool(m["if"])}
    return None


def job(n, slides, facts, sources=()):
    """→ {"job", "why", ...what the page needs} or None: nothing exact to draw"""
    import share_words
    s, mine = slides[n - 1], cited(slides[n - 1], facts)
    rows = [r for r in s.get("rows") or [] if isinstance(r, dict)]
    vals = [PCT.match(str(r.get("value") or "").strip()) for r in rows]
    if s.get("block") == "rows" and 2 <= len(rows) <= 5 and all(vals) and max(float(v[1]) for v in vals) <= 100:
        got = [(str(r["name"]), float(v[1]), str(r["value"]).strip()) for r, v in zip(rows, vals)]
        unit = {str(r.get("change") or "").strip() for r in rows}
        if len(unit) == 1 and sum(v for _, v, _ in got) <= 100.5:          # parts of one whole, each told with the same "of what"
            cap = share_words.limit(list(sources))
            return {"job": "SHARES", "rows": got, "unit": unit.pop(), "limit": float(cap["figure"]) if cap and not cap["people"] else None, "why": "several shares of one whole: on one scale"}
    two = share_words.pair(list(sources))
    if two and two["off"] and share_words.show(two["sum"]) in words(s):
        parts = [(a, float(v), share_words.show(v)) for a, v in zip(two["names"], two["parts"])]
        return {"job": "SUM", "rows": parts, "total": share_words.show(two["sum"]), "why": "one figure made of two: the two stand in it",
                **({"peak": float(two["peak"])} if two.get("peak") and share_words.show(two["peak"]) in words(s) else {})}          # where they once stood, when the slide tells it
    for f in mine:
        m = STAKE.search(f["text"])
        if m and 0 < float(m[1]) < float(m[2]) <= 100 and f"{m[2]}%" in words(s):
            who = re.search(r"([A-Z][\w&.]*(?: [A-Z][\w&.]*)*)(?: \(([A-Z]{2,6})\))?(?:['’]s)? (?:to|will|would|plans to|may|can|could|has|have|agreed to|seeks to)? ?(?:raise|rais|lift|increas|tak|hik|boost)\w* (?:its|their|his|her|the) (?:stake|holding|ownership|shareholding)", f["text"])
            return {"job": "STAKE", "who": next((x for x in ((who[2] or "", who[1].split()[0]) if who else ()) if x and x in words(s)), ""),          # as the slide itself calls it
                     "fact": f["id"], "now": m[1], "then": m[2], "open": bool(re.search(r"(?i)\b(?:propos\w+|plan\w*|would|will|approv\w+|agreed?|offer\w*)\b", f["text"])), "why": "one holding before and after: both inside the whole company"}
    if (two := prices(s, mine)) and not any(prices(t, cited(t, facts)) for t in slides[1:n - 1]):
        return {"job": "PRICE", **two, "why": "two prices of one share: the lower stands under the line of the higher"}
    if s.get("block") in ("para", None):
        on = set(re.findall(r"[\d.]+(?=%)", words(s)))
        aside = {v for f in mine for v in re.findall(r"[\d.]+(?=%)", str(f.get("rests") or "")) if v not in f["text"].replace(str(f.get("rests")), "")}          # what the figure rests on is told beside it, and is no second share
        # Match the rule before a same-number offer, independent of citation order.
        from reader_art import vote_amounts, vote_caps
        caps = vote_caps(mine)
        vote_values = set(vote_amounts(str(s.get("heading") or "")))
        if len(caps) == 1 and vote_values == caps:
            value = next(iter(caps))
            if 0 < value < 100:
                return {"job": "PART", "part": f"{value:g}", "bound": "up to", "of": "of the votes", "why": "one owner's voting ceiling"}
        for f in mine:
            whole = r"(?:share capital|capital|equity|shares|company|total|voting rights|sales|exports|imports|production|loans|deposits|payments|investors)"
            m = re.search(rf"(?i)\b(?:(up to|over|more than|at least|about|nearly|around) )?(\d+(?:\.\d+)?)% of (?!gdp\b)(?:[\w’'-]+ ){{0,4}}{whole}\b", f["text"])
            if len(on - aside or on) == 1 and m and 0 < float(m[2]) < 100 and re.search(rf"(?i){re.escape((m[1] or '') + ' ' if m[1] else '')}{re.escape(m[2])}% of\b", words(s)):
                return {"job": "PART", "part": m[2], "bound": (m[1] or "").lower(), "why": "one share of one whole: the piece lies in it"}
            m = re.search(r"(?i)\b(?:stake|holding)\b[^.;]{0,40}\b(?:could|may|might|would) (?:rise|increase|go up|climb) to (\d+(?:\.\d+)?)%", str(f.get("rests") or ""))
            if m and on == {m[1]} and float(m[1]) < 100:
                return {"job": "PART", "part": m[1], "bound": "up to", "of": "of the company", "why": "the most the owner could hold, of the whole company"}
    said = [e for f in mine for e in events(f)]
    if len(said) >= 3:
        lead = [e for f in cited(slides[0], facts) for e in events(f) if e[3]]                       # where the line leads to now: the cover fact's own date
        line = [(a, b, again(what, s.get("heading")), c) for a, b, what, c in sorted({e[1]: e for e in said + lead}.values())]
        if len(line) <= 5:
            return {"job": "DATES", "events": line, "why": "several dated steps: on one line, in their order"}
    head = str(s.get("heading") or "")
    far = [m for m in DATE.finditer(head) if AHEAD.search(head[:m.start()]) and m[2]]
    if len(far) == 1:
        return {"job": "DAY", "date": when(far[0]), "why": "the slide's news is a date: it is the page"}
    if got := swap(s, mine):
        return {"job": "SWAP", **got, "why": "one side gives and gets something back: both stand there with what passes between them"}
    pending = [f for f in mine if OPEN.search(f["text"]) and UNTOLD.search(f["text"])]
    if pending and len(pending) == len(mine) and OPEN.search(words(s)):
        for k in range(n - 1, 1, -1):                                          # what is settled: the nearest earlier slide whose own fact is done and is about the same actors
            t, held = slides[k - 1], cited(slides[k - 1], facts)
            if held and not any(OPEN.search(f["text"]) for f in held) and {f["id"] for f in held} & {f["id"] for f in cited(slides[0], facts)}:
                line = decision(slides, n, held)
                return {"job": "STATUS", "settled": line, "why": "what is decided stands beside what is still open"} if line else None
    return None


# ---------------------------------------------------------------- the pages
def ink_of(name, color, T, least=3.0):
    import marks
    return marks.colours(color, name, T["ground"], least)


def label(name, px, T, color, folder):
    import marks
    m = marks.find(name)
    pic = marks.icon(name, px, folder) if m else ""
    return f'<span style="display:flex;align-items:center;gap:18px">{pic}<b style="font-size:38px;line-height:1.1;font-weight:700;color:{T["ink"]}">{html.escape(name)}</b></span>'


def limit_ink(color, T):
    held = (color.get("brand") or {}).get("limit") or {}
    dark = compose.contrast("#FFFFFF", T["ground"]) > 7
    pool = [held.get(k) for k in (("on_dark", "hex") if dark else ("hex", "text"))] + [T["accent"]]
    return next(c for c in pool if c and (compose.contrast(c, T["ground"]) >= 3 or c == T["accent"]))


def small_on(c, T):
    """the same colour for small words: the approved step of it that reads, else the slide's ink"""
    return c if compose.contrast(c, T["ground"]) >= 4.5 else T["ink"]


def page(n, s, N, T, inner, labels, keep=("heading", "dek", "copy", "bullets", "items", "rows", "block"), top=True):
    told = {k: v for k, v in s.items() if k not in ("heading", "dek", "copy", "bullets", "items", "rows", "block") or k in keep}
    text = f'<div class="cz-text"><div style="padding:36px 0 34px">{compose.text_zone(told, T)}</div></div>'
    return open_pages.frame(n, N, T, "told", (text + inner) if top else (inner + text), s), labels


def shares(n, s, N, T, color, j, d):
    """every bar on one scale from 0; the limit is a line through all of them, where the article has one"""
    top = max([v for _, v, _ in j["rows"]] + [j["limit"] or 0])
    wide, out = 936, ""
    scale = (wide - 224) / top
    rows = len(j["rows"])
    high = min(190, (560 if n != 3 else 440) // rows)
    for i, (name, v, f) in enumerate(j["rows"]):
        fill = ink_of(name, color, T) or open_pages.step(T)
        out += (f'<div style="height:{high}px;display:flex;flex-direction:column;justify-content:flex-end;gap:12px">{label(name, 50, T, color, d)}'
                f'<div style="display:flex;align-items:center;gap:20px;height:{high - 92}px"><i data-of="{html.escape(name, quote=True)}" data-bar="{v:g}" style="display:block;flex:none;height:100%;width:{v * scale:.1f}px;background:{fill}"></i>'
                f'<b style="position:relative;z-index:3;font-size:60px;line-height:1;font-weight:800;color:{T["ink"]};background:{T["ground"]};white-space:nowrap">{html.escape(f)}</b></div></div>')
    labels, mark = [], ""
    if j["limit"]:
        c, x = limit_ink(color, T), j["limit"] * scale
        say = f"{j['limit']:g}% limit for each"
        labels = [say]
        mark = (f'<div style="position:absolute;z-index:2;left:{x - 9:.1f}px;top:46px;bottom:-6px;width:10px;background:{c};border:solid {T["ground"]};border-width:0 4px"></div>'
                f'<span style="position:absolute;left:{max(0, x - 120):.0f}px;top:0;font-size:30px;line-height:1.2;font-weight:700;color:{small_on(c, T)};white-space:nowrap">{say}</span>')
    words_ = {k: v for k, v in s.items() if k not in ("rows", "block")}
    unit = f'<p style="margin:22px 0 0;font-size:28px;line-height:1.3;color:{T["soft"]}">Each bar: share {html.escape(j["unit"])}</p>' if j["unit"] else ""
    labels += ["Each bar: share"]
    inner = f'<div data-inner="shares" style="margin:auto 72px 0;padding:{50 if mark else 0}px 0 26px;position:relative"><div style="position:relative">{mark and mark.replace("top:46px", "top:-4px").replace("top:0;", "top:-50px;")}{out}</div>{unit}</div>'
    return page(n, words_, N, T, inner, labels)


def hundred(parts):
    """shares of one whole as whole squares out of 100 that add up: the largest remainders get the squares left over → [n, ..., rest]"""
    exact = [*parts, max(0.0, 100 - sum(parts))]
    got = [int(x) for x in exact]
    for k in sorted(range(len(exact)), key=lambda k: got[k] - exact[k])[:100 - sum(got)]:
        got[k] += 1
    return got


def total(n, s, N, T, color, j, d):
    """the two inside their sum, and the sum inside the whole: a hundred squares in four blocks of 25, so "three in four" can be counted. The slide before compares lengths; this one counts.
    Their own figures have their home there, so only the names stand here"""
    rest = "All other apps" if re.search(r"(?i)\bapps?\b", words(s)) else "All others"
    pale, cell, gap, key = open_pages.mix(T["ground"], T["ink"], .2), 38, 5, "Each square is 1 in every 100"
    if of := re.search(r"(?i)\b(?:one|two|three|four|nine|\d+) (?:in|of|out of) (?:every )?(?:three|four|five|ten|\d+) ((?:[A-Z]{2,} )?[a-z]+s)\b", words(s)):          # what is counted, where the slide itself says so
        key += f" {of[1]}"
    key += ", rounded"
    who = [(name, ink_of(name, color, T) or open_pages.step(T)) for name, _, _ in j["rows"]] + [(rest, pale)]
    got = hundred([v for _, v, _ in j["rows"]])
    run, high = [w for w, k in zip(who, got) for _ in range(k)], min(100, round(j.get("peak") or 0))
    was = range(sum(got[:-1]), high)                       # what the two held at their peak and no longer hold: theirs in outline
    edge = f"background:transparent;box-shadow:inset 0 0 0 4px {T['ink']}"
    blocks = "".join('<div style="display:grid;grid-auto-flow:column;grid-template-rows:repeat(5,%dpx);grid-auto-columns:%dpx;gap:%dpx">%s</div>' % (cell, cell, gap, "".join(
        f'<i data-of="{html.escape(a, quote=True)}" {"data-was=1 " if i in was else ""}style="{edge if i in was else "background:" + c}"></i>' for i, (a, c) in enumerate(run[b:b + 25], b))) for b in range(0, 100, 25))
    tags = "".join(label(a, 50, T, color, d).replace("font-size:38px", "font-size:34px") for a, _ in who[:-1])
    tags += f'<span style="display:flex;align-items:center;gap:14px;font-size:30px;color:{T["soft"]}"><i style="width:34px;height:34px;background:{pale}"></i>{rest}</span>'
    if len(was):
        tags += f'<span style="display:flex;align-items:center;gap:14px;font-size:30px;color:{T["soft"]}"><i style="width:34px;height:34px;{edge}"></i>Lost since the peak</span>'
    inner = (f'<div data-inner="sum" style="margin:auto 72px"><div style="display:flex;flex-wrap:wrap;gap:36px 44px;align-items:center;margin-bottom:38px">{tags}</div>'
             f'<div style="display:flex;justify-content:space-between">{blocks}</div><p class="g-source" style="margin:30px 0 0;font-size:28px;line-height:1.25;color:{T["soft"]}">{key}</p></div>')
    return page(n, s, N, T, inner, [rest, key, *(["Lost since the peak"] if len(was) else []), *[a for a, _, _ in j["rows"]]])


def dates(n, s, N, T, color, j, d):
    """top to bottom in order; what has come is filled, what lies ahead is an open ring"""
    c, out, k = limit_ink(color, T), "", len(j["events"])
    high = min(190, (700 if n != 3 else 560) // k)
    for i, (_, date, what, ahead) in enumerate(j["events"]):
        ring = f"background:{T['ground']};border:8px solid {c}" if ahead else f"background:{T['ink']};border:8px solid {T['ink']}"
        line = f'<i style="position:absolute;left:18px;top:40px;height:{high - 30}px;width:6px;background:{T["rule"]}"></i>' if i < k - 1 else ""
        out += (f'<div style="position:relative;height:{high if i < k - 1 else high - 30}px;padding-left:84px">{line}<i style="position:absolute;left:0;top:4px;width:42px;height:42px;box-sizing:border-box;border-radius:50%;{ring}"></i>'
                f'<b style="display:block;font-size:46px;line-height:1.08;font-weight:800;color:{small_on(c, T) if ahead else T["ink"]}">{date}</b>'
                f'<span style="display:block;margin-top:16px;font-size:34px;line-height:1.25;color:{T["ink"]}">{html.escape(what)}</span></div>')
    told = [x for e in j["events"] for x in (e[1], e[2])]
    return page(n, {k: v for k, v in s.items() if k not in j.get("moved", ())}, N, T, f'<div data-inner="dates" style="margin:auto 72px 20px">{out}</div>', told)


def day(n, s, N, T, color, j, d):
    """the heading in its own order, its date as large as the page allows"""
    head, c = str(s["heading"]).replace("*", ""), limit_ink(color, T)
    a = head.index(j["date"])
    before, after = head[:a].strip(), head[a + len(j["date"]):].strip()
    first, rest = re.match(r"(?:(\d+) )?(.+)", j["date"]).groups()
    size = next((p for p in range(168, 90, -4) if open_pages.wide(rest, p, 800) <= 936), 92)
    c = small_on(c, T) if compose.contrast(c, T["ground"]) < 3 else c
    small = lambda t: f'<span style="display:block;font-size:58px;line-height:1.1;font-weight:700;max-width:900px">{html.escape(t)}</span>' if t else ""  # noqa: E731
    title = (f'<h1 class="g-title" style="font-size:58px;text-wrap:wrap">{small(before)}' + (f'<span style="display:block;margin:26px 0 0;font-size:380px;line-height:.86;font-weight:800;letter-spacing:-.05em;color:{c}">{first}</span>' if first else "")
             + f'<span style="display:block;margin:22px 0 30px;font-size:{size}px;line-height:.98;font-weight:800;letter-spacing:-.03em;white-space:nowrap;color:{c}">{rest}</span>{small(after)}</h1>')
    under = compose.text_zone({**s, "heading": "", "line": ""}, T)
    inner = f'<div class="cz-text" style="flex:1 1 auto;display:flex;flex-direction:column"><div style="padding:36px 0 0">{title}</div><div data-inner="day" style="margin-top:auto;padding:20px 0 0;{"margin-bottom:-14px" if n == 3 else "padding-bottom:30px"}">{under}</div></div>'
    return open_pages.frame(n, N, T, "told", inner, s), []


def sign(s, px, folder):
    """the real mark of the company the slide's headline is about, small, over the drawing"""
    import marks
    who = [n for n in marks.named(str(s.get("heading") or "")) if marks.usable(n)][:1]
    return f'<div style="margin:0 0 26px">{marks.icon(who[0], px, folder)}</div>' if who else ""


def stake(n, s, N, T, color, j, d):
    """the whole company is the strip: what is held, what would be added, what stays with everybody else; half is marked, so a majority is seen"""
    import marks
    a, b, wide = float(j["now"]), float(j["then"]), 936
    lead = next(iter(marks.named(str(s.get("heading") or ""))), "")
    other = next((k for k in (color.get("brand") or {}) if k not in ("limit", lead)), "")
    c, x = (marks.colours(color, other, T["ground"]) if other else None) or open_pages.step(T), limit_ink(color, T)
    rest = open_pages.mix(T["ground"], T["ink"], .16)          # nobody's colour: in the bank's own blue it was read as the bank (a cold reader, 1 January)
    px = lambda v: f"{v / 100 * wide:.1f}px"  # noqa: E731
    now, then = ("held now", "as proposed" if j["open"] else "after") if not j.get("who") else (f"{j['who']} now", f"{j['who']} " + ("as proposed" if j["open"] else "after"))
    span = lambda t, px_, w_: open_pages.wide(t, px_, w_)  # noqa: E731
    if max(span(f"{j['now']}%", 76, 800) + span(f"{j['then']}%", 76, 800) + 30, span(now, 30, 500) + span(then, 30, 500) + 24) > b / 100 * wide:
        raise ValueError("the two shares stand too close for their own figures")
    fig = lambda v, t, at, col: f'<div style="position:absolute;left:{at};top:0;white-space:nowrap"><b style="display:block;font-size:76px;line-height:1;font-weight:800;color:{col}">{v}%</b><span style="display:block;margin-top:12px;font-size:30px;line-height:1.2;color:{T["ink"]}">{t}</span></div>'  # noqa: E731
    inner = (f'<div data-inner="stake" style="margin:auto 72px 20px"><div style="position:relative;height:150px">{fig(j["now"], now, "0", T["ink"])}{fig(j["then"], then, px(b), T["ink"]).replace("left:" + px(b), f"right:{wide - b / 100 * wide:.1f}px;text-align:right")}</div>'
             f'<div style="position:relative;height:230px;background:{rest}"><i data-of="stake" data-bar="{b:g}" style="position:absolute;left:0;top:0;bottom:0;width:{px(b)};background:{c};opacity:1"></i>'
             f'<i style="position:absolute;left:{px(a)};top:0;bottom:0;width:{px(b - a)};background:repeating-linear-gradient(135deg,transparent 0 16px,{T["ground"]} 16px 22px)"></i>'
             f'<i style="position:absolute;left:{px(a)};top:0;bottom:0;width:6px;background:{T["ground"]}"></i><i style="position:absolute;left:{px(b)};top:0;bottom:0;width:6px;background:{T["ground"]}"></i>'
             f'<i style="position:absolute;left:{wide / 2 - 5}px;top:-14px;bottom:-14px;width:10px;background:{x};box-shadow:0 0 0 4px {T["ground"]}"></i></div>'
             f'<div style="position:relative;height:46px;margin-top:24px;font-size:30px;line-height:1.2;color:{T["ink"]}"><b style="position:absolute;left:{wide / 2 - 30}px;color:{small_on(x, T)}">Half</b><span style="position:absolute;right:0">Everybody else</span></div></div>')
    return page(n, s, N, T, inner, [f"{j['now']}%", f"{j['then']}%", now, then, "Half", "Everybody else"])


def part(n, s, N, T, color, j, d):
    """one share of one whole: the strip is the whole, the filled piece the share, with its own "up to" or "over" """
    c, wide = T["accent"] if compose.contrast(T["accent"], T["ground"]) >= 3 else T["ink"], 936
    w, say = float(j["part"]) / 100 * wide, f"{j['bound'].capitalize()} {j['part']}%".strip()
    size = min(150, int(wide / max(1, len(say)) / .575))                        # "Up to 71.42%" ran over the edge at the full size
    if "votes" in str(j.get("of")):                        # votes are counted, a holding is cut: two measures of one owner never share a drawing
        # The sweep is continuous. Never round a fractional ceiling to whole squares.
        pale = open_pages.mix(T["ground"], T["ink"], .18)
        key = "Maximum voting power of one owner"
        value = float(j["part"])
        inner = (f'<div data-inner="votes" style="margin:auto 72px;display:flex;align-items:center;gap:40px">'
                 f'<div aria-hidden="true" data-ceiling="{value:g}" style="flex:none;width:394px;height:394px;border-radius:50%;'
                 f'background:conic-gradient({c} {value:g}%, {pale} 0);display:grid;place-items:center">'
                 f'<div style="width:208px;height:208px;border-radius:50%;background:{T["ground"]}"></div></div>'
                 f'<div><b style="display:block;font-size:{min(87,int(496/len(say)/.61))}px;line-height:1.16;font-weight:800;letter-spacing:-.04em;white-space:nowrap;color:{small_on(c, T)}">{say}</b>'
                 f'<p class="g-source" style="margin:22px 0 0;font-size:38px;line-height:1.16;color:{T["ink"]}">{key}</p></div></div>')
        return page(n, s, N, T, inner, [say, key])
    inner = (f'<div data-inner="part" style="margin:auto 72px 40px"><b style="display:block;font-size:{size}px;line-height:.95;font-weight:800;letter-spacing:-.04em;white-space:nowrap;color:{small_on(c, T)}">{say}</b>'
             f'<div style="position:relative;height:190px;margin-top:40px;background:{open_pages.mix(T["ground"], T["ink"], .16)}"><i data-of="part" data-bar="{float(j["part"]):g}" style="position:absolute;left:0;top:0;bottom:0;width:{w:.1f}px;background:{c}"></i></div>'
             + (f'<span style="display:block;margin-top:22px;font-size:36px;line-height:1.25;font-weight:600;color:{T["ink"]}">{j["of"]}</span>' if j.get("of") else "") + '</div>')
    return page(n, s, N, T, inner, [say, *([j["of"]] if j.get("of") else [])])


def without(x, fig):
    """"Deal price set at ₹22.1 per share." → "Deal price": the line names the figure that stands beside it, large"""
    return re.sub(rf"(?i)\s*(?:(?:is|was) )?(?:set )?(?:at|of|to)?\s*{re.escape(fig)}(?: (?:each|apiece|per share))?", "", str(x), count=1).strip().rstrip(".").strip()


def price(n, s, N, T, color, j, d):
    """the higher price is a line across the page, the lower one stands under it, and what lies between is said: no bars, whose true lengths would look the same"""
    c, lines = limit_ink(color, T), {}
    for row in (j["low"], j["high"]):
        lines[row[1]] = next((without(x, row[1]) for x in s.get("bullets") or [] if isinstance(x, str) and row[1] in x and not (j["low"][1] in x and j["high"][1] in x)), "") or row[0][:1].upper() + row[0][1:]
    left = [x for x in s.get("bullets") or [] if not (isinstance(x, str) and any(r[1] in x for r in (j["low"], j["high"])))]
    told = {k: v for k, v in s.items() if k not in ("bullets", "block", "copy", "rows", "line")}
    big = lambda fig, px, col: f'<b style="display:block;font-size:{px}px;line-height:.9;font-weight:800;letter-spacing:-.04em;white-space:nowrap;color:{col}">{fig}</b>'  # noqa: E731
    say = lambda t: f'<span style="display:block;font-size:36px;line-height:1.25;font-weight:600;color:{T["ink"]}">{html.escape(t)}</span>'  # noqa: E731
    gap = f"{j['gap']} lower"
    inner = (f'<div data-inner="price" style="margin:auto 72px 0">{sign(s, 64, d)}<div style="display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:20px">{say(lines[j["high"][1]])}{big(j["high"][1], 104, small_on(c, T))}</div>'
             f'<i style="display:block;margin:0 -72px;height:12px;background:{c}"></i><div style="padding-top:36px;display:flex;justify-content:space-between;align-items:flex-start">{big(j["low"][1], 210, T["ink"])}'
             f'<b style="font-size:40px;line-height:1.1;font-weight:800;color:{small_on(c, T)};white-space:nowrap">{gap}</b></div><div style="padding-top:32px">{say(lines[j["low"][1]])}</div></div>')
    inner += "".join(f'<p class="g-line" style="margin:34px 72px 30px;max-width:none;font-size:34px;line-height:1.35;color:{T["soft"]}">{html.escape(str(x))}</p>' for x in left)
    return page(n, told, N, T, inner, [gap, j["low"][1], j["high"][1], *lines.values()])


def whole(x):
    """a day is not parted from its month at the end of a line"""
    return re.sub(rf"(\d{{1,2}}) ({MONTH}) (\d{{4}})", "\\1\u00a0\\2\u00a0\\3", html.escape(x))


def status(n, s, N, T, color, j, d):
    """decided on a filled sheet, open in an outline: told by form and by label, never by green and red"""
    still = [str(x) for x in [s.get("dek"), *(s.get("copy") or []), *(x for x in s.get("bullets") or [] if isinstance(x, str))] if x]
    paper = T["ink"]
    light = compose.ink_for(paper, [T["ground"], "#FFFFFF"], compose.approved(color), 7)
    lines = lambda xs, c: "".join(f'<p class="{"g-dek" if x == s.get("dek") else "g-line"}" style="margin:{26 if i == 0 else 18}px 0 0;max-width:none;font-size:38px;line-height:1.3;font-weight:500;color:{c}">{whole(x)}</p>' for i, x in enumerate(xs))  # noqa: E731
    tag = lambda t, c: f'<b style="display:block;font-size:30px;line-height:1.2;font-weight:800;color:{c}">{t}</b>'  # noqa: E731
    inner = (f'<div data-inner="status" style="margin:auto 72px 20px;display:flex;flex-direction:column;gap:26px"><div style="background:{paper};padding:38px 42px 44px">{tag("Decided", light)}{lines([j["settled"]], light)}</div>'
             f'<div style="border:5px dashed {T["ink"]};padding:36px 40px 42px">{tag("Still open", T["ink"])}{lines(still, T["ink"])}</div></div>')
    return page(n, {k: v for k, v in s.items() if k not in ("dek", "copy", "bullets", "block")}, N, T, inner, ["Decided", "Still open", j["settled"]])


def traded(n, s, N, T, color, j, d):
    """two parties, one above the other, and an arrow each way with what it carries; an open deal in dashes. Their own words, nothing added"""
    import marks
    c, dash = T["accent"] if compose.contrast(T["accent"], T["ground"]) >= 3 else T["ink"], ' stroke-dasharray="16 12"' if j["open"] else ""
    cap = lambda x: html.escape(x[:1].upper() + x[1:])  # noqa: E731
    row = lambda name: f'<div style="display:flex;align-items:center;min-height:112px;padding:0 36px;border:4px solid {T["ink"]}">{marks.icon(name, 72, d) if (marks.find(name) or {}).get("box") else label(name, 64, T, color, d)}</div>'  # noqa: E731
    arrow = lambda down: (f'<svg width="44" height="130" viewBox="0 0 44 130" style="flex:none{"" if down else ";transform:rotate(180deg)"}"><path d="M22 2V112" stroke="{c}" stroke-width="7" fill="none"{dash}/><path d="M4 102L22 128L40 102Z" fill="{c}"/></svg>')  # noqa: E731
    way = lambda text, down: f'<div style="display:flex;align-items:center;gap:20px;flex:1 1 0">{arrow(down)}<b style="font-size:38px;line-height:1.15;font-weight:800;color:{T["ink"]}">{cap(text)}</b></div>'  # noqa: E731
    inner = (f'<div data-inner="swap" style="margin:auto 72px 40px">{row(j["giver"])}<div style="display:flex;gap:30px;margin:16px 0;padding:0 36px">{way(j["gives"], True)}{way(j["back"], False)}</div>{row(j["other"])}</div>')
    return page(n, s, N, T, inner, [j["giver"], j["other"], cap(j["gives"]), cap(j["back"])])


MAKE = {"SWAP": traded, "SHARES": shares, "SUM": total, "DATES": dates, "DAY": day, "STATUS": status, "STAKE": stake, "PRICE": price, "PART": part}


def make(j, n, slides, color, d):
    """→ {"job", "html", "labels"} or {"job", "why"}"""
    import word_parity
    s = slides[n - 1]
    try:
        folder = Path(d) / "build"
        html_, labels = MAKE[j["job"]](n, s, len(slides), compose.tokens(color, s, n), color, j, folder)
        told = {k: v for k, v in s.items() if k not in j.get("moved", ())}
        if j["job"] == "SHARES":                           # "of UPI transactions" behind every figure is said once, under the bars it holds for
            told["rows"] = [{**r, **({"change": ""} if k else {})} for k, r in enumerate(told["rows"])]
        if j["job"] == "PRICE":                            # a line that names a price stands beside it without the figure
            told["bullets"] = [x for x in told.get("bullets") or [] if not any(r[1] in str(x) for r in (j["low"], j["high"]))]
        if wrong := word_parity.page(told, html_, labels):
            raise ValueError("; ".join(wrong))
        return {"job": j["job"], "html": html_, "labels": labels, "buys": False, **({"line": labels[:1]} if j.get("limit") else {})}
    except (ValueError, StopIteration, KeyError) as e:
        return {"job": j["job"], "why": f"{type(e).__name__}: {e}", "buys": True}


def twice(j, s):
    """lines of the slide the drawn dates say already: every date in them stands on the line → the keys that are not printed again"""
    if j["job"] != "DATES" or s.get("block") != "para" or not s.get("copy"):
        return ()
    have = {e[1] for e in j["events"]}
    said = [when(m) for x in s["copy"] for m in DATE.finditer(str(x))]
    return ("copy", "block") if len(said) >= 2 and set(said) <= have else ()


def decide(slug, spec, facts, orders=(), nums=None, sources=None):
    """what every inner slide gets → {n: {"job"|"KEEP"|"WORDS", "why", ...}}. Called before orders are sent, on retries and on a resumed post alike"""
    import deal_words
    import marks
    sources = deal_words.articles(slug) if sources is None else sources
    slides, out, by = spec["slides"], {}, {o.get("slide"): o for o in orders if isinstance(o, dict)}
    names = [x for m in marks.book() for x in [m["name"], *m.get("aliases", [])]] + [w for s in slides for r in s.get("rows") or [] if isinstance(r, dict) for w in [str(r.get("name"))]]
    for n in range(2, len(slides)):
        s = slides[n - 1]
        if s.get("type") == "end" or nums and n not in nums or s.get("seedreamAssets"):
            continue
        o, j = by.get(n) or s.get("pictureOrder"), job(n, slides, facts, sources)
        if not o and (s.get("artFact") or s.get("art")) and not s.get("toldBy"):                     # the plan's own picture would be bought where nothing was ordered: its subject is read, never the reason behind the colon
            o = {"shows": str(s.get("artFact") or s["art"]).split(":")[0]}
        good, why = explains(o, s, facts, names) if o else (False, "")
        from reader_art import scene_conflict
        if good and scene_conflict(slides, n, o, by):
            good, why = False, "same scene, framing and light as an earlier slide"
        if j and not (j["job"] == "STATUS" and (good or any(x["job"] == "STATUS" for x in out.values()))):          # an exact page comes before a picture, this one only where no picture tells it
            j["moved"] = twice(j, s)
            out[n] = j
        elif o:
            out[n] = {"job": "KEEP", "why": "seen in the picture and said on the slide: " + ", ".join(why[:5])} if good else {"job": "WORDS", "why": why}
        # its purchase was stopped: the page stands until the slide or its order changes; a slide that had only the plan's own picture has nothing else left to be read by
        if (t := s.get("toldBy")) and (t.get("held") and out.get(n, {}).get("job", "KEEP") == "KEEP" or n not in out):
            out[n] = {"job": "WORDS", "why": s["toldBy"]["why"]}
    bare = [n for n, x in out.items() if x["job"] == "WORDS"]
    for n in bare[MOST:]:                                  # no picture is bought to make up for it: the review is told
        out[n]["weak"] = True
        out[n]["why"] += f". LOOK AT THIS: slides {', '.join(map(str, bare))} are words alone, more than {MOST}"
    return out


def stands_on(s, facts, order=None):
    """a short mark of everything a picture's purpose was judged by: the slide's words, its facts and the order. Another mark is another question"""
    import hashlib
    keep = {k: (order or {}).get(k) for k in ("shows", "visible", "relations", "never")}
    return hashlib.sha256(json.dumps([words(s), [f["text"] for f in cited(s, facts)], keep], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def reopen(slides, facts, orders, nums=None):
    """before anything settled is used again: a page or an order judged by other words, facts or another order is judged anew. A bought picture is not touched → [n]"""
    got, by = [], {o.get("slide"): o for o in orders if isinstance(o, dict)}
    for n in range(2, len(slides)):
        s = slides[n - 1]
        if s.get("seedreamAssets") or nums and n not in nums:
            continue
        if (t := s.get("toldBy")) is not None:
            held = t.get("held")
            if held and t.get("on") == stands_on({**s, **(t.get("said") or {})}, facts, by.get(n)):
                continue
            s.pop("toldBy")
            for k, v in (t.get("said") or {}).items():
                if v is not None and not s.get(k):
                    s[k] = v
            if t.get("art"):
                s["art"] = t["art"]
            if held:
                got.append(n)
        elif s.get("pictureOrder") and s.get("artFor") and s["artFor"] != stands_on(s, facts, by.get(n) or s["pictureOrder"]):
            s.pop("pictureOrder")
            s.pop("artFor")
            got.append(n)
    return got


def settle(s, g, facts, order=None, held=False):
    """the slide told by its page: what would have been bought is cleared, and kept beside it in case the slide changes"""
    was = re.sub(r"\s*#[0-9A-Fa-f]{6}\b", "", s["art"]) if s.get("art") else ""      # kept for its idea; a colour code of a picture nobody buys is no colour of this build
    s["toldBy"] = {"job": g["job"], "why": g["reason"], **({"instead": g["instead"]} if g.get("instead") else {}), **({"line": g["line"]} if g.get("line") else {}),
                   **({"settled": g["settled"]} if g.get("settled") else {}), **({"art": was} if was else {}), **({"held": True} if held else {})}
    if held:
        s["toldBy"]["on"] = stands_on(s, facts, order)
    for k in g["moved"]:                                  # the page says these lines itself
        s["toldBy"].setdefault("said", {})[k] = s.pop(k, None)
    for k in ("pictureOrder", "artRefs", "artSize", "artFor"):
        s.pop(k, None)
    s["art"] = "No picture: the slide's own words and figures are the page"


def may_buy(slug, spec, n, facts, orders=()):
    """the one question before any slide picture is paid for, whoever asks (an order, the plan's own picture, a resumed or corrected slide) → "" or why not"""
    import marks
    s = spec["slides"][n - 1]
    if s.get("toldBy"):
        return s["toldBy"]["why"]
    o = s.get("pictureOrder")
    if not o:
        o = {"shows": str(s.get("artFact") or s.get("art") or "").split(":")[0]}
    names = [x for m in marks.book() for x in [m["name"], *m.get("aliases", [])]]
    from reader_art import scene_conflict
    if scene_conflict(spec["slides"], n, o, {x.get("slide"): x for x in orders if isinstance(x, dict)}):
        return "same scene, framing and light as an earlier slide"
    good, why = explains(o, s, facts, names)
    if not good:
        return why
    if marks.on(slug) and (who := marks.ordered(o)):
        return f"the order asks the image model for the mark of {who}: real marks are set by code"
    return ""


def settings(slug, spec, color, facts, orders=(), nums=None):
    """the drawn pages for these decisions, and the fallback for each that can't be drawn → {n: {"job", "html"|"why", "labels"}}"""
    d, slides, out = ROOT / "studio/carousels" / slug, spec["slides"], {}
    for n, j in decide(slug, spec, facts, orders, nums).items():
        if j["job"] == "KEEP":
            continue
        got = make(j, n, slides, color, d) if j["job"] in MAKE else {"job": "WORDS", "why": j["why"]}
        if not got.get("html"):                            # its own words on a page of their own; only when no such page takes them is the plain page left to compose.py
            for kind in ("document", "numeral"):
                page_, _ = open_pages.make(kind, n, slides, color, d)
                if page_:
                    got = {"job": kind.upper(), "html": page_, "labels": [], "buys": False, "instead": got["why"]}
                    break
            else:
                got = {"job": "TYPE ONLY", "buys": False, "instead": got["why"], **plain(n, slides, color, d)}
        out[n] = {**got, "reason": j["why"], "moved": j.get("moved") or ()}
    return out


def plain(n, slides, color, d):
    import inner_slides
    try:
        return {"html": inner_slides.setting(n, "TYPE ONLY", "", slides, color, [], None, Path(d)), "labels": []}
    except ValueError as e:
        return {"why": str(e)}


def main(slugs):
    for slug in slugs:
        d = ROOT / "studio/carousels" / slug
        rj = lambda f: json.loads((d / f).read_text()) if (d / f).is_file() else {}  # noqa: E731
        spec = rj("carousel.json")
        for s in spec["slides"]:
            s.pop("seedreamAssets", None)
        for n, j in sorted(decide(slug, spec, rj("facts.json").get("facts") or [], rj("picture-orders.json").get("orders") or []).items()):
            print(f"{slug} {n}: {j['job']}: {j['why']}")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
