#!/usr/bin/env python3
"""engine/story_line.py: what a figure is about, when it was, and in which order a post tells it (switch 38_deal_words, asked by deal_words.py; E-683 to E-686).

OFF BY DEFAULT with its switch. No model is called here. Codex's review of the insurance trial (evening-2026-12-30-v3), 31 December 2026:

  scope     the article says "third-party claims" once and means it with every reserve after that; 110.3 % is all motor insurance. A slide keeps the narrow word, and never
            gives it to the wider figure
  dates     a month is printed bare when it is the last one of that name before the article, in the article's own year; any other month carries its year; "the last full
            count" needs an article that calls it the last
  fell      "resolved in November" is not "fewer are pending"
  named     slide 2 names the report every figure comes from
  order     the facts that split the cover's sum come before the facts about something else
  ending    the plan's own "watch …" line is still there when the slide words are written

  python3 engine/story_line.py <slug> [...]     what the rules say about a saved post, and the order they would tell it in; nothing is changed
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402
from deal_words import FIG, SENT, articles, by_source, flat, on, put, texts  # noqa: E402

MONTHS = "January February March April May June July August September October November December".split()


def sentences(sources):
    return [" ".join(x.split()) for t in sources for x in SENT.split(t)]


def told(s):
    return " ".join(t for *_, t in texts(s))


def body(spec):
    """(number, slide) of the slides that tell something: not the cover, not the follow slide"""
    return [(n, s) for n, s in enumerate(spec.get("slides") or [], 1) if n > 1 and s.get("type") != "end"]


def fact_ids(s, pack):
    """the facts a slide stands on: the one it cites and those its record names beside it"""
    import slide_build
    return [c for c in dict.fromkeys([*slide_build.cites(s), *re.findall(r"\bF\d+\b", str(s.get("fact") or ""))]) if c in (pack or {})]


# ------------------------------------------------------------------ scope (E-684)
NAMED = re.compile(r"\b(?:known as|called|termed) ([a-z]+(?:-[a-z]+)?) (claims|loans|deposits|bonds|shares|accounts|policies)\b")
POOL = re.compile(r"(?i)\b(?:pending|set aside|reserves?(?! Bank)|outstanding|unsettled|overdue|unpaid)\b")
WIDER = re.compile(r"(?i)\b(?:all|whole|overall|entire|every kind|not only|not just|wider|as well as)\b")
SUM = re.compile(r"[₹$€£]|%|crore|lakh|illion")


def scope(sources):
    """→ (the narrow word, what it narrows, figures inside, figures outside) or None. Inside: figures of sentences about the same pool of money; outside: figures of
    sentences about the same things ("motor claims") that never speak of the pool"""
    said = sentences(sources)
    m = next((m for x in said if POOL.search(x) for m in [NAMED.search(x)] if m), None)
    if not m:
        return None
    inside, outside = set(), set()
    for x in said:
        figs = {flat(f[0]) for f in re.finditer(FIG, x) if SUM.search(f[0])}
        if POOL.search(x) and not re.search(r"(?i)\bgrievances?\b", x):
            inside |= figs
        elif re.search(rf"(?i)\b{m[2]}\b", x) and re.search(r"(?i)\bpremiums?\b|\bratio\b", x):
            outside |= figs
    return m[1], m[2], inside - outside, outside - inside


PLAIN = {"the", "all", "pending", "their", "its", "of", "such", "these", "those", "meaning", "that", "over", "about", "to", "for", "and", "on", "in", "whose", "when", "more"}


def kind_of(sources, got):
    """what sort of claims a wider figure is about ("motor"), as its own sentence says it; never "meaning claims" """
    return next((m[1].lower() for x in sentences(sources) if {flat(f[0]) for f in re.finditer(FIG, x)} & got[3]
                 for m in re.finditer(rf"(?i)\b([a-z]+) {got[1]}\b", x) if m[1].lower() not in PLAIN), "")


def scoped(spec, sources):
    """→ [(slide, "narrow" | "wide", what is wrong)]"""
    got, out = scope(sources), []
    if not got:
        return out
    word, things, inside, outside = got
    for n, s in body(spec):
        whole = told(s)
        figs = {flat(f[0]) for f in re.finditer(FIG, whole)}
        has = re.search(rf"(?i)\b{word.replace('-', '[- ]')}\b", whole)
        if figs & inside and not figs & outside and not has:
            out.append((n, "narrow", f"these figures are about {word} {things} only: say “{word} {things}” once on this slide"))
        if figs & outside and has and not WIDER.search(whole):
            out.append((n, "wide", f"{sorted(figs & outside)[0]} is not about {word} {things} alone: leave the word out here, or say that the figure is about all of them"))
    return out


def narrow(s, word, things):
    """the word is put where the slide first names the things: its second line, its body, a row's name, its headline last (a headline has the least room) → [(field, index, text)]"""
    order = {"dek": 0, "copy": 1, "bullets": 1, "items": 1, "rows": 2, "heading": 3}
    one = things[:-1] if things.endswith("s") else things
    hit = re.compile(rf"(?i)\b(?:(an?) )?(?:such |these |pending )*((?:motor |death |injury |accident |road )*(?:{things}|{one}))\b")
    out = []
    for k, i, t in sorted((x for x in texts(s) if x[0] in order), key=lambda x: order[x[0]]):
        if m := hit.search(t):
            at, new = m.start(2), word
            rest = t[at].lower() + t[at + 1:] if at == 0 else t[at:]
            head = t[:m.start(1)] + (("An" if word[0] in "aeiou" else "A") if m[1][0] == "A" else "an" if word[0] in "aeiou" else "a") + t[m.end(1):at] if m[1] and m.end(1) + 1 == at else t[:at]
            out.append((k, i, head + (new.capitalize() if at == 0 else new) + " " + rest))
    return out


def conditioned(s, sources):
    """rows that give a share and leave out what it is the share of, under a headline that says it: "Share of reserves at state-run companies: 25.8 %" → "These claims' share of
    reserves at …". The saved writer was told twice and left it, and the post would have stopped (E-684) → [(row, name)]"""
    from deal_words import COMMON, MAKE, PCT, home
    said, out, whole = sentences(sources), [], told(s)
    top = f"{s.get('heading') or ''} {s.get('dek') or ''}".lower()
    for i, r in enumerate(s.get("rows") or []):
        f = PCT.search(str(r.get("value") or "")) if isinstance(r, dict) else None
        m = MAKE.search(home(flat(f[0]), whole, said)) if f else None
        own = [w for w in re.findall(r"[a-z]{4,}", m["who"].lower()) if w not in COMMON | {"than", "more", "less", "that", "with", "from"}] if m else []
        name = str(r.get("name") or "") if isinstance(r, dict) else ""
        if not own or not all(w in top for w in own) or all(w in " ".join(map(str, r.values())).lower() for w in own) or re.match(r"(?i)these\b", name):
            continue
        noun = m["who"].split()[0].lower()
        rest = name[:1].lower() + name[1:] if re.match(r"(?:State|Private|Public|Share|Banks|Insurers|Lenders)\b", name) else name
        out.append((i, f"These {noun}’ {rest}" if rest.startswith("share ") else f"These {noun} at {rest}"))
    return out


def whole_of(spec, sources):
    """→ [(slide, why)]: a figure about all of them, on a slide between slides about the narrow ones"""
    got = scope(sources)
    if not got or not any(re.search(rf"(?i)\b{got[0]}\b", told(s)) for _, s in body(spec)):
        return []
    return [(n, f"this figure is about all {got[1]} of that kind, the other slides are about {got[0]} {got[1]}: say so in a few words") for n, s in body(spec)
            if {flat(f[0]) for f in re.finditer(FIG, told(s))} & got[3] and not WIDER.search(told(s))]


# ------------------------------------------------------------------ a figure keeps its year and its measure (E-688)
YEAR = r"FY ?\d\d(?!\d)"
STAYED = re.compile(r"(?i)\b(?:remained|stayed|held|unchanged|steady)\b")
AGO = re.compile(r"(?i)\b(?:a|the) year (?:earlier|before|ago)\b|\b(?:previous|prior|last|preceding) (?:financial |fiscal )?(?:year|fiscal)\b")
BOTH = re.compile(rf"(?i)\b(?:both|these|those|all) years\b|\b(?:throughout|since)\b|{YEAR}")
OF = re.compile(r"^\s*(?:%\s*)?of (?:the |their |its |all )?((?:[a-z-]+ ){0,2}?[a-z-]+)")
SAME_THING = (("reserves", "reserve", "set aside", "money", "reserved"), ("premium", "premiums"), ("deposits", "deposit"), ("loans", "loan", "credit", "lending"), ("revenue", "revenues", "sales"))


def fy(x):
    """the years a text names, "FY26" and "the year to March 2026" alike"""
    return {f"FY{m}" for m in re.findall(r"FY ?(\d\d)(?!\d)", x)} | {f"FY{m}" for m in re.findall(r"(?i)\byear (?:to|ended|ending) (?:31 )?March 20(\d\d)", x)}


def periods(sentence):
    """{a figure: the years the sentence gives it}: "rose to 110.3% of premium earned in FY26 from 93.2% in FY22 … remained at about 74%" → 110.3 % FY26, 93.2 % FY22, 74 % both.
    A figure followed by another before its year has none of its own"""
    figs = [m for m in re.finditer(FIG, sentence) if SUM.search(m[0]) and not re.search(r"FY ?$", sentence[:m.start()])]
    out = {}
    for i, m in enumerate(figs):
        end = figs[i + 1].start() if i + 1 < len(figs) else len(sentence)
        near = sentence[m.end():end]
        if y := re.search(rf"\b(?:in|during) ({YEAR})", near):
            out[flat(m[0])] = {y[1].replace(" ", "")}
        elif STAYED.search(sentence[figs[i - 1].end() if i else 0:m.start()]) and len(fy(sentence)) == 2:
            out[flat(m[0])] = fy(sentence)
    return out


def units(s):
    """the pieces of a slide that are read as one: headline with second line, each row, each sentence of the body"""
    out = [("top", f"{s.get('heading') or s.get('title') or ''} {s.get('dek') or ''}")]
    out += [(("rows", i), " ".join(str(r.get(c) or "") for c in ("name", "value", "change"))) for i, r in enumerate(s.get("rows") or []) if isinstance(r, dict)]
    return out + [((k, i), x) for k in ("copy", "bullets", "items") for i, v in enumerate(s.get(k) or []) if isinstance(v, (str, dict)) for x in SENT.split(v if isinstance(v, str) else " ".join(map(str, v.values())))]


def undated(spec, sources, pack=None, by=None):
    """→ [(slide, piece, figure, years, why)]: a figure the article ties to a year, printed without it, or with only another figure's year beside it"""
    from deal_words import own_articles
    from claims import stems
    out = []
    for n, s in body(spec):
        said, whole = sentences(own_articles(s, sources, pack, by)), stems(told(s))
        years = fy(told(s))
        for where, x in units(s):
            shown = [flat(m[0]) for m in re.finditer(FIG, x) if SUM.search(m[0])]
            for f in dict.fromkeys(shown):
                homes = [y for y in said if f in {flat(m[0]) for m in re.finditer(FIG, y)}]
                home = max(homes, key=lambda y: len(whole & stems(y)), default="")
                want = periods(home).get(f)
                if not want:
                    continue
                if len(want) == 1 and years and AGO.search(x) and int(min(want)[2:]) + 1 in {int(y[2:]) for y in years}:          # "₹1.76 trillion a year earlier", beside FY26
                    continue
                if not (BOTH.search(x) and (len(fy(x)) == 0 or fy(x) >= want) if len(want) > 1 else want <= fy(x) or years == want):          # the slide's one year may stand in another line
                    out.append((n, where, f, sorted(want), f"{f} is the figure for {' and '.join(sorted(want))}: this line leaves that out"))
    return out


PAIRS = ((r"state-run|state-owned|public[- ]sector|government-owned|psu", r"private(?:[- ]sector)?"), (r"deaths?|fatal", r"injur(?:y|ies|ed)"))
TURN = re.compile(r"(?i),? \b(?:while|whereas|against|compared (?:with|to)|versus|than|but|and(?= [^,;]*?[₹%\d]))\b |; ")


def groups(x, pair):
    return {i for i, p in enumerate(pair) if re.search(rf"(?i)\b(?:{p})\b", x)}


def owners(said, pair):
    """{a figure: which of the two groups the article gives it to}, a clause at a time: "₹10 lakh against ₹8.3 lakh for state-run companies". "Their motor claims rose to 110.3%"
    belongs to the one group the sentence before names. A figure of both, or of nobody named, is left out"""
    out = {}
    for prev, x in zip([[""], *([y] for y in said)], said):
        for part in TURN.split(x):
            who = groups(part, pair) or (groups(prev[0], pair) if re.match(r"(?:Their|They)\b", x) and x.startswith(part) else set())
            for m in re.finditer(FIG, part):
                if SUM.search(m[0]):
                    out.setdefault(flat(m[0]), set()).add(next(iter(who)) if len(who) == 1 else None)
    return {f: next(iter(w)) for f, w in out.items() if len(w) == 1 and None not in w}


def swapped(spec, sources, pack=None, by=None):
    """→ [(slide, why)]: a line that names one group only and prints the other group's figure (E-688)"""
    from deal_words import own_articles
    out = []
    for n, s in body(spec):
        said = sentences(own_articles(s, sources, pack, by))
        for pair in PAIRS:
            own = owners(said, pair)
            for _, x in units(s):
                who = groups(x, pair)
                out += [(n, f"“{x[:70]}”: {f} is the figure of the other group in the article") for f in dict.fromkeys(flat(m[0]) for m in re.finditer(FIG, x)) if len(who) == 1 and f in own and own[f] not in who]
    return list(dict.fromkeys(out))


def unmeasured(spec, sources, pack=None, by=None):
    """→ [(slide, why)]: a share whose slide never says of what: "110.3%" without the word premium"""
    from deal_words import PCT, home, own_articles
    out = []
    for n, s in body(spec):
        said, whole = sentences(own_articles(s, sources, pack, by)), told(s)
        for m in PCT.finditer(whole):
            at = home(flat(m[0]), whole, said)
            i = next((k.end() for k in PCT.finditer(at) if flat(k[0]) == flat(m[0])), -1)
            if i >= 0 and (of := OF.search(at[i:])):
                kin = next((g for w in of[1].split() for g in SAME_THING if w in g), ())
                noun = kin[0] if kin else ""
                if kin and not any(re.search(rf"(?i)\b{k}", whole) for k in kin):
                    out.append((n, f"{m[0]} is a share of {noun}: the slide never says so"))
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ dates (E-685)
MONTH = re.compile(rf"\b({'|'.join(MONTHS)})(?:[- ]end)?\b(?: \d{{1,2}},)?(?: (20\d\d))?")
LATEST = re.compile(r"(?i)\b(?:last|latest|newest|most recent)\s+(?:full |complete |official |available )*(?:count|figures?|tally|numbers?|data|total)\b")


def written(text):
    """the article's own date, from the line under its headline"""
    m = re.search(r"\b(20\d\d)-(\d\d)-(\d\d)", text[:600])
    return date(*map(int, m.groups())) if m else None


def year_of(month, about, facts=()):
    """(year, "printed" | "inferred" | "") of a month a line tells. about: [(sentence, the date of ITS article)] of what the line is about; facts: the slide's own facts. Printed beside
    the month there, it is evidence. Counted back from that article's date, it is inferred: the last month of that name over by then. Two answers, or a month told as to
    come, are no answer"""
    years = {int(m[2]) for x in [*facts, *(y for y, _ in about)] for m in MONTH.finditer(x) if m[1] == month and m[2]}
    if years:
        return (years.pop(), "printed") if len(years) == 1 else (None, "")
    k = MONTHS.index(month) + 1
    if any(re.search(rf"(?i)\b(?:by|until|till|from|next) (?:the end of )?{month}\b", y) for y, _ in about):
        return None, ""
    years = {day.year if k <= day.month else day.year - 1 for _, day in about if day}
    return (years.pop(), "inferred") if len(years) == 1 else (None, "")


def carried(s, line):
    """the slide itself, or for a line code brought from another slide the fact that line stood on there. A line reworded since keeps it as long as most of its words of substance stand"""
    got = [c for c in s.get("carried") or [] if isinstance(c, dict)]
    mine = claims.stems(line)
    like = lambda c: 1 if c.get("text") == line else len(mine & claims.stems(str(c.get("text") or ""))) / max(1, len(mine | claims.stems(str(c.get("text") or ""))))  # noqa: E731
    best = max(got, key=like, default=None)
    return {"cite": best["cite"], "fact": best.get("fact")} if best and like(best) >= .6 else s


def months_told(spec, sources, pack=None, by=None):
    """every month a slide prints → [(slide, the words, month, printed year or None, year, how it is known, the slide's text)]. A line is held against the articles of its own slide's
    facts, each with its own date, and there against the sentences it shares its substance or its day with. "elsewhere": the article prints that month and year of another matter, which
    proves nothing of this one: the line is held (E-692)"""
    from deal_words import own_articles, supports
    out = []
    slides = [(n, s) for n, s in enumerate(spec.get("slides") or [], 1)]                        # the cover and the follow slide too
    for n, s, k, i, line in [(n, s, k, i, t) for n, s in slides for k, i, t in texts(s)]:
        own = carried(s, line)                                                                          # a line brought from another slide stands on that slide's fact, not on this one's
        said = [(" ".join(y.split()), written(t)) for t in own_articles(own, sources, pack, by) for y in SENT.split(t)]
        facts = [y for c in fact_ids(own, pack) for y in SENT.split(str(((pack or {}).get(c) or {}).get("text") or ""))]
        for x in SENT.split(line):
            for m in MONTH.finditer(x):
                num = re.search(rf"(\d{{1,2}}) {m[1]}|{m[1]} (\d{{1,2}})(?!\d)", x)
                num = num and (num[1] or num[2])
                same = lambda y: bool(num and re.search(rf"\b{num} {m[1]}\b|\b{m[1]} {num}\b", y))  # noqa: E731,B023 — the same day of the same month
                about = [(y, d) for y, d in said if re.search(rf"\b{m[1]}\b", y) and (same(y) or supports(x.replace(m[0], ""), y, 2 if m[2] and m[0] in y else 3))]
                here = [f for f in facts if re.search(rf"\b{m[1]}\b", f) and (same(f) or supports(x.replace(m[0], ""), f, 1))]          # its own fact, where it speaks of the same matter
                if len({f[2] for y in here for f in MONTH.finditer(y) if f[1] == m[1]}) > 1:                  # one with a year and one without are two matters as well
                    here = [y for y in here if same(y) or supports(x.replace(m[0], ""), y, 3)]
                near = here if len(here) == 1 else [f for f in here if supports(x.replace(m[0], ""), f, 2)]                                    # the line, its fact, that fact's sentence in its own article
                about += [] if any(f[1] == m[1] and f[2] for y in here for f in MONTH.finditer(y)) else [(y, d) for y, d in said if (y, d) not in about and re.search(rf"\b{m[1]}\b", y) and any(supports(f.replace(m[1], ""), y, 3) for f in near)]
                year, how = year_of(m[1], about, here)
                if not year and m[2]:
                    led = " ".join(x[:m.start()].split()[-4:] + [m[0]])                                # one fact, two Decembers: each year stands with the words that led to it there (E-708)
                    if len(led.split()) >= 6 and any(re.search(rf"(?<!\w){re.escape(led)}(?!\w)", f) for f in here):
                        year, how = int(m[2]), "printed"
                if not year and m[2]:
                    if m[1] == "March" and re.search(rf"FY ?{m[2][2:]}\b[^.;,]{{0,20}}\b(?:end|ends|ended|closed)\b|\b(?:year|FY ?{m[2][2:]}) (?:to|ended|ending|that ended in)\b", x):
                        year, how = int(m[2]), "inferred"                                              # FY21 ends in March 2021
                    elif re.search(rf"(?i)(?:{'|'.join(MONTHS)}) ?(?:–|-|to) ?{m[0]}|{m[0]} (?:half-year|quarter)", x) and any(m[0] in y and re.search(r"(?i)half-year|first half|six months|quarter", y) for y, _ in said):
                        year, how = int(m[2]), "printed"                                               # "April–September 2026": "its September 2026 half-year results"
                    elif not about and any(f[1] == m[1] and f[2] == m[2] for y, _ in said for f in MONTH.finditer(y)):
                        year, how = int(m[2]), "elsewhere"
                out.append((n, m[0], m[1], int(m[2]) if m[2] else None, year, how, told(s)))
    return out


def dated(spec, sources, pack=None, by=None):
    """→ [(slide, what is wrong)]: a printed year with another year, or none, behind it; a month of an earlier year printed bare; "the last count" nobody called the last"""
    from deal_words import own_articles
    out = []
    day = max((d for t in sources for d in [written(t)] if d), default=None)                          # when the post is told: its newest article
    for n, words, month, printed, year, how, whole in months_told(spec, sources, pack, by):
        if how == "elsewhere":
            out.append((n, f"“{words}”: the article gives {month} {printed} of another matter only, so the year is a guess here"))
        elif printed and year and printed != year:
            out.append((n, f"“{words}”: the article speaks of {month} {year}" + (" (counted back from its date)" if how == "inferred" else "")))
        elif printed and not year:
            out.append((n, f"“{words}”: nothing this slide stands on gives {month} a year, so the year is a guess"))
        elif not printed and year and day and year < day.year and not re.search(r"\b20\d\d\b|\bFY|\byear\b", whole):
            out.append((n, f"“{words}” is {month} {year}, not this year's: print the year"))
    for n, s in body(spec):
        said = sentences(own_articles(s, sources, pack, by))
        out += [(n, f"“{m[0]}”: no article says there is no newer one. Say what date the count is from") for *_, t in texts(s) for m in LATEST.finditer(t) if not any(LATEST.search(y) for y in said)]
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ resolved is not fewer left (E-685)
LEFT = r"(?:pending|backlog|waiting|unsettled|unresolved|queue|open cases|cases left|claims left)"
FELL = re.compile(rf"(?i)\b{LEFT}\b[^.;]{{0,40}}\b(?:fell|falls?|fallen|dropped|drops?|down|shrank|shrunk|shrinks?|declin\w+|lower|cut|eased|reduced)\b|"
                  rf"\b(?:fewer|cut|cuts|reduc\w+|shrank|shrinks?|clear(?:ed|s) the|lower\w*|trimm\w+|down)\b[^.;]{{0,30}}\b{LEFT}\b")
OPEN = re.compile(r"(?i)\b(?:whether|if|would|could|may|might|watch|not|does|did|no)\b|\?")


def fell(spec, sources):
    """→ [(slide, sentence)]: fewer cases left, where no article says so of these cases. A fall the article gives for something else (grievances) is no support"""
    import claims
    said, out = [x for x in sentences(sources) if FELL.search(x) or re.search(r"(?i)\bpending\b", x) and re.search(r"(?i)\b(?:down|fell|declined|dropped)\b", x)], []
    small = claims.stems("pending fell down fewer number backlog waiting count cases claims november march september insurers")
    for n, s in body(spec):
        for x in (x for *_, t in texts(s) for x in SENT.split(t)):
            if FELL.search(x) and not OPEN.search(x):
                mine = claims.stems(x) - small
                if not any(mine and len(mine & claims.stems(y)) >= min(2, len(mine)) for y in said):
                    out.append((n, x))
    return out


# ------------------------------------------------------------------ whose report (E-685)
REPORT = re.compile(r"\b[Aa]ccording to (?:the |a )?(?P<who>[A-Z][\w .&]{3,60}?)(?:'s|’s)?(?: \([A-Z]{2,8}\)(?:'s|’s)?)? (?:latest |new |annual |half-yearly )?(?P<what>[A-Z][\w ]{3,50}? Report|report|study|survey|data)\b")


def reporter(sources):
    """(who, short names, what) of the report an article rests its opening figures on, when there is one"""
    for t in sources:
        if m := REPORT.search(" ".join(t.split())[:900]):
            short = re.search(rf"{re.escape(m['who'])} \(([A-Z]{{2,8}})\)", " ".join(t.split()))
            return m["who"].strip(), short[1] if short else "", m["what"]
    return None


def unnamed(spec, sources):
    """→ [(2, why)] when neither the cover nor slide 2 says whose report the figures come from"""
    got, slides = reporter(sources) if len(sources) == 1 else None, spec.get("slides") or []
    if not got or len(slides) < 3:
        return []
    who, short, _ = got
    early = " ".join(str(slides[0].get(k) or "") for k in ("title", "dek", "sub")) + " " + told(slides[1])
    core = re.sub(r" of India$", "", who)
    return [] if core in early or short and re.search(rf"\b{short}\b", early) else [(2, f"every figure of this post comes from one report: name it here ({who})")]


def owned(s, who):
    """"The report suggests …" on the slide that has to name the report: whose it is → [(field, index, text)]"""
    the = "" if who.lower().startswith("the ") else "The "
    return [(k, i, new) for k, i, t in texts(s) if k != "rows" for new in [re.sub(r"\bThe (?:latest )?report\b", f"{the}{who}’s report", t, count=1)] if new != t]


# ------------------------------------------------------------------ a takeaway is held against both its facts (E-693)
KEEPS = re.compile(r"(?i)\b(?:keeps?|kept|holds?|held|retains?|retained|earns?|earned|makes?|made|pockets?)\b (?:\w+ )?(?:more|less|most)\b")
ASIDE = re.compile(r"(?i)\b(?:set aside|sets aside|setting aside|reserves?(?! Bank)|reserved|provisions?)\b")
WIDE = re.compile(r"(?i)\bpremiums?\b|\bratio\b")


TURNS = re.compile(r"(?i)^\W*(?:yet|but|while|whereas|however|still|though|although|even so|in contrast|meanwhile)\b|\b(?:yet|but|while|whereas|however|though|although)\b")
EACH_ONE = re.compile(r"(?i)\b(?:per|each|every) (?:[a-z-]+ )?(?:claim|case)\b")


PARTS_OF = re.compile(r"(?i);|,? \b(?:yet|but|while|whereas|however|though|although)\b")
LABEL = re.compile(r"(?i)^\W*(?:in |for |during )?(?:FY ?\d\d|20\d\d)\b\s*[:,–—-]|\b(?:both|all|two|these) (?:[a-z-]+ )?(?:figures?|measures?|numbers?|ratios?|rows?|counts?)\b|\b(?:both|all) (?:are )?(?:for|in|from)\b|"
                   r"^\W*(?:in |for |during )?(?:FY ?\d\d|20\d\d)\W*$")
OVER = re.compile(r"(?i)\b(?:exceed\w*|(?:above|over|more than|higher than|topp\w+|overtook|outran)(?: the)?(?: [a-z]+)? premiums?)\b")


def years_of(x):
    return fy(x) | set(re.findall(r"\b20\d\d\b", re.sub(r"(?i)\byear (?:to|ended|ending) (?:31 )?March 20\d\d", "", x)))


def ratio_years(b, said):
    """the period a ratio stands on: in its own clause, or in a label the whole comparison shares ("In FY26, …", "FY26: …", "Both figures are for FY26."). A year that dates the reserves, or
    another row, is not the ratio's; a label with two periods says of neither figure which is its own (E-699)"""
    own = " ".join(p for p in PARTS_OF.split(b) if WIDE.search(p))
    if got := years_of(own):
        return got
    for x in [b, *said]:
        if len(got := years_of(x)) == 1 and LABEL.search(x):
            return got
    return set()


UNDER = re.compile(r"(?i)\b(?:(?:below|under|less than|lower than|short of|within)(?: the| their)?(?: [a-z]+)? premiums?)\b")
UP, DOWN = re.compile(r"(?i)\b(?:rose|risen|climbed|jumped|increased|grew|worsened|went up)\b"), re.compile(r"(?i)\b(?:fell|fallen|dropped|declined|eased|decreased|improved|went down)\b")


def by_group(said, pair):
    """{(group, year): the ratio in %}, read a clause at a time, so that one group's 110.3% never stands for the other's 74% (E-701)"""
    own, out = owners(said, pair), {}
    for y in said:
        if WIDE.search(y):
            named, alone = groups(y, pair), owners([y], pair)          # "Their claims rose to 110.3% …, while the ratio at private insurers remained at 74%": whoever they are, they are the other group
            for f, years in periods(y).items():
                other = 1 - next(iter(named)) if len(named) == 1 and re.search(r"\b(?:Their|They)\b", y) and TURN.search(y) else own.get(f)
                g = alone.get(f, other)
                if f.endswith("%") and g is not None:
                    out.update({(g, k): float(re.sub(r"[^\d.]", "", f)) for k in years})
    return out


def misread(spec, sources, pack=None, by=None):
    """→ [(slide, why)]: a ratio told in words ("private insurers' claims exceeded premium in FY26") against the figure the article gives that very group in that year, and against its own year
    before when the words say that it rose or fell. A line that names no group is held where the groups lie on both sides of 100%"""
    from deal_words import own_articles
    out = []
    for n, s in enumerate(spec.get("slides") or [], 1):
        own = sentences(own_articles(s, sources, pack, by))
        said = list(dict.fromkeys(y for k, _, x in texts(s) if k != "rows" for y in SENT.split(x) if y.strip())) + [
            " ".join(str(r.get(c) or "") for c in ("name", "value", *([] if years_of(f"{r.get('name')} {r.get('value')}") else ["change"]))) for r in s.get("rows") or [] if isinstance(r, dict)]          # "FY26 | above premium | 93.2% in FY22": the last cell has a year of its own
        top = [y for k in ("title", "heading", "dek", "sub") for y in SENT.split(str(s.get(k) or ""))]
        for pair in PAIRS:
            got = by_group(own, pair)
            if not got:
                continue
            for x in said:
                for part in PARTS_OF.split(x):
                    over, under = OVER.search(part), UNDER.search(part)
                    if not (over or under) and not (WIDE.search(part) and (UP.search(part) or DOWN.search(part))) or re.search(r"(?i)\bnot\b|n[’']t\b|\?", part):
                        continue
                    years, who = ratio_years(part, said), groups(part, pair)
                    if not who and (lead := next((y for y in top if y != x and WIDE.search(y) and len(groups(y, pair)) == 1 and re.search(r"\d%", y)), None)):          # "State-run claims reached 110.3% of premium in FY26. Claims alone exceeded premium there."
                        who, years = groups(lead, pair), years or years_of(lead)
                    mine = {k: v for k, v in got.items() if (not who or k[0] in who) and (not years or k[1] in years)}
                    if over and any(v <= 100 for v in mine.values()) or under and any(v >= 100 for v in mine.values()):
                        out.append((n, f"“{part.strip()[:70]}”: the article has " + ", ".join(f"{v:g}% for {pair_name(pair, g)} in {k}" for (g, k), v in sorted(mine.items())) + ": say whose claims and which year, or leave it out"))
                    for g in who if len(who) == 1 and WIDE.search(part) else ():
                        run = [v for (h, _), v in sorted(got.items()) if h == g]
                        if len(run) == 2 and (UP.search(part) and run[1] <= run[0] or DOWN.search(part) and run[1] >= run[0]):
                            out.append((n, f"“{part.strip()[:70]}”: the article has {run[0]:g}% and then {run[1]:g}% for {pair_name(pair, g)}"))
    return list(dict.fromkeys(out))


def pair_name(pair, g):
    return {0: "state-run ones", 1: "private ones"}[g] if pair is PAIRS[0] else ("death claims", "injury claims")[g]


def joined(spec, sources, extra=None, pack=None, by=None):
    """→ [(slide, why)]: "Private insurers keep more per claim, yet state-run insurers' claims exceed premium." sets money put aside for third-party claims beside a ratio of all motor
    claims, with neither named and no year, and "keep more" reads as profit. The comparison is read over the whole slide, also when its halves stand in the headline and the second line, in
    two sentences or in two rows (E-694); two statements that nothing sets against each other stay free. extra: a line not on any slide yet, judged alone as slide 0"""
    from deal_words import own_articles
    out = []
    for n, s in [(0, {"dek": extra})] if extra is not None else enumerate(spec.get("slides") or [], 1):
        own = own_articles(s, sources, pack, by)
        got = scope(own)
        aside = any(ASIDE.search(x) for x in sentences(own))
        rows = [" ".join(str(r.get(c) or "") for c in ("name", "value", "change")) for r in s.get("rows") or [] if isinstance(r, dict)]
        said = list(dict.fromkeys(y for k, _, x in texts(s) if k != "rows" for y in SENT.split(x) if y.strip()))
        whole = " ".join([*said, *rows])
        for y in [*said, *rows]:
            if aside and (m := KEEPS.search(y)) and re.search(r"(?i)\bclaims?\b|\bcases?\b", y) and not ASIDE.search(y):
                out.append((n, f"“{m[0]}” reads as profit: the article says it is set aside for claims"))
        if not got:
            continue
        part, all_of = [y for y in [*said, *rows] if POOL.search(y) or EACH_ONE.search(y)], [y for y in [*said, *rows] if WIDE.search(y)]
        pairs = [(a, b) for a in part for b in all_of if a == b or TURNS.search(a) or TURNS.search(b) or a in rows and b in rows
                 or any(len(groups(a, p)) == len(groups(b, p)) == 1 and groups(a, p) != groups(b, p) for p in PAIRS)]
        ratios = [y for y in sentences(own) if WIDE.search(y)]
        for b in dict.fromkeys(b for _, b in pairs):
            got_in = ratio_years(b, said)
            if ratios and got_in and not got_in & set().union(*map(years_of, ratios)) and any(map(years_of, ratios)):
                out.append((n, f"“{b[:60]}”: the article gives this ratio for no such year ({', '.join(sorted(got_in))})"))
        if pairs:
            want = [w for w, ok in ((f"“{got[0]}” for the money set aside", got[0] in whole.lower()), ("that the ratio is of all of them", WIDER.search(whole)),
                                    ("the ratio's year", all(ratio_years(b, said) for _, b in pairs))) if not ok]
            if want:
                a, b = pairs[0]
                out.append((n, f"“{a[:60]}”{'' if a == b else f' and “{b[:60]}”'} set{'s' if a == b else ''} two figures against each other that count different things: say {', '.join(want)}, or tell one of them"))
    return list(dict.fromkeys(out))


OLDEST = re.compile(r"\b((?:[a-z-]+ )?(?:claims|loans|cases|dues|deposits|accounts|bills)) (pending|unsettled|unpaid|overdue|open|outstanding) (?:for )?(?:over|more than|longer than) ((?:a|one|two|three|four|five|six|seven|eight|nine|ten) (?:years?|months?))\b")


def oldest(spec, sources):
    """one takeaway the post has shown: "₹20,758 crore is tied to claims pending over five years" → what to follow, in words only"""
    got = scope(sources)
    for _, s in body(spec):
        if m := OLDEST.search(str(s.get("heading") or "")):
            what = m[1].split()[-1]
            return f"The part to follow: {got[0] + ' ' if got and got[1] == what else ''}{what} {m[2]} for more than {m[3]}.", s
    return "", {}


# ------------------------------------------------------------------ the order (E-686)
def amounts(text):
    from deal_words import money
    return [v for _, v in money(text)]


def linked(fact, total):
    """2 a fact that says "of the ₹91,927 crore, …"; 1 a fact whose two parts add up to it; 0 neither"""
    got = amounts(fact)
    if any(abs(v - total) < .001 * total for v in got) and any(v < .999 * total for v in got):
        return 2
    return int(any(abs(a + b - total) < .001 * total for i, a in enumerate(got) for b in got[i + 1:]))


def order(slides, pack):
    """the slides' numbers in the order that follows from the cover's sum, or None when it stands already or there is no such sum. slides: the plan's, each with `cite`.
    First the parts of the sum, then what else is about the same pool, then the rest; the closing slide stays last and nothing changes inside a group"""
    if len(slides) < 6 or not all(s.get("cite") in pack for s in slides[:-1]):
        return None
    text = {k: str(r.get("text") or "") for k, r in pack.items()}
    head = f"{slides[0].get('heading') or slides[0].get('title') or ''} {slides[0].get('dek') or ''}"
    total = max((v for v in amounts(head) if v in amounts(text[slides[0]["cite"]])), default=0)
    if not total:
        return None
    mine, pool = slides[1:-2], bool(POOL.search(text[slides[0]["cite"]]))
    if any(s["cite"] == slides[0]["cite"] for s in mine) or max(linked(text[s["cite"]], total) for s in mine) < 2:
        return None
    rank = {id(s): 3 - linked(text[s["cite"]], total) if linked(text[s["cite"]], total) else 3 if pool and POOL.search(text[s["cite"]]) else 4 for s in mine}
    now = [slides.index(s) + 1 for s in sorted(mine, key=lambda s: rank[id(s)])]
    return None if now == list(range(2, len(slides) - 1)) else [1, *now, len(slides) - 1, len(slides)]


def reorder(plan, seq):
    """the plan in that order. What belongs to the place stays with it (component, structure's slide numbers), what belongs to the fact goes with it. A printed line that led to
    the old next slide goes where another line is left"""
    p = json.loads(json.dumps(plan))
    old, at = p["slides"], {n: i for i, n in enumerate(seq, 1)}
    places = [s.get("component") for s in old]
    new = [old[n - 1] for n in seq]
    for i, s in enumerate(new, 1):
        was = seq[i - 1]
        if i < len(seq) and seq[i] != was + 1 and s.get("openLine"):
            line = str(s.pop("openLine")).strip()
            for k in ("dek", "copy", "items", "bullets"):
                v = s.get(k)
                if isinstance(v, str) and line in v and len(v.replace(line, "").split()) >= 4:
                    s[k] = " ".join(v.replace(line, "").split())
                elif isinstance(v, list):
                    s[k] = [y for y in (" ".join(x.replace(line, "").split()) if isinstance(x, str) else x for x in v) if y]
        if i > 1 and seq[i - 2] != was - 1:
            s.pop("pays", None)
        s["n"], s["component"] = i, places[i - 1]
    p["slides"] = new
    deep = p.get("deep") if isinstance(p.get("deep"), dict) else {}
    for part in deep.values():
        if isinstance(part, dict) and part.get("slide") in at:
            part["slide"] = at[part["slide"]]
    st = p.get("structure") if isinstance(p.get("structure"), dict) else {}
    lines = lambda s: [x for *_, t in texts(s) for x in SENT.split(t)]  # noqa: E731
    if isinstance(st.get("LOCK-IN"), dict) and str(st["LOCK-IN"].get("text") or "") not in " ".join(lines(new[1])):
        st["LOCK-IN"]["text"] = (SENT.split(str(new[1].get("dek") or "")) or [""])[0] or new[1].get("heading")
    half = [x for s in new[1:len(new) // 2] for x in lines(s)]
    if st.get("REHOOK 1") and st["REHOOK 1"] not in " ".join(half):
        st["REHOOK 1"] = new[2].get("heading")
    return p


def settle_order(slug, plan, pack, wrong):
    """the accepted plan told from its sum to its parts, where that opens no new fault → (plan, note)"""
    seq = order(plan.get("slides") or [], pack) if on(slug) else None
    if not seq:
        return plan, ""
    new = reorder(plan, seq)
    bare = lambda p: {re.sub(r"\bslide \d+", "slide", str(x)) for x in wrong(p) or [] if not str(x).startswith(("house style: ", "clarity: "))}  # noqa: E731      taste never stops a plan; the same fault under a slide's new number is no new fault
    if bare(new) - bare(plan):
        return plan, ""
    return new, f"told from the cover's sum to its parts: the plan's slides {', '.join(map(str, seq[1:-2]))} are now 2 to {len(seq) - 2}"


# ------------------------------------------------------------------ the ending (E-686)
TRACK = re.compile(r"(?i)\b(?:watch|track|look for|check|the next|due (?:in|on|by)|whether|still (?:to|has|have|undecided|open))\b")


def closing(plan):
    """the plan's sentence on what comes next, kept for the slide words to be held against"""
    line = " ".join(str((plan.get("structure") or {}).get("CLOSING") or "").split())
    return line if TRACK.search(line) and 4 <= len(line.split()) <= 16 else ""


def ending(slug, spec, wrong):
    """the last story slide says what to watch. The planner wrote "Watch pending claims in the next RBI report." and the slide words put "Tribunals handle road accident
    compensation cases." in its place. The plan's line comes back at the end of the body, or for its last point, where that is refused for nothing → note"""
    slides, line = spec.get("slides") or [], str(spec.get("closing") or "")
    if len(slides) < 4 or not line or not on(slug):
        return ""
    n = len(slides) - 1
    s = slides[n - 1]
    if TRACK.search(told(s)):
        return ""
    k = {"bullets": "bullets", "numbered": "items"}.get(s.get("block"), "copy")
    v = s.get(k) if isinstance(s.get(k), list) else []
    before = set(map(str, wrong(n) or []))
    for new in ([*v, line], [*v[:-1], line]):
        if k != "copy" and len(new) > max(3, len(v)):
            continue
        s[k] = new
        if not set(map(str, wrong(n) or [])) - before:
            return f"slide {n}: it said nothing of what comes next, the plan's own line is back: {line}"
    s[k] = v
    if not v:
        s.pop(k)
    return ""


COUNT = re.compile(r"((?:[Mm]ore than |[Oo]ver |[Aa]bout |[Nn]early |[Aa]round |[Aa]lmost )?\d[\d.,]*(?: (?:million|lakh|crore|billion))?) ([^.]*?)\b(?:were|was|are|is) (pending|open|unpaid|outstanding|unsettled) at (?:the )?([^.,;]+)")
AHEAD = re.compile(r"(?i)\b(?:whether|watch|track|see if|next report)\b")


def baseline(slug, spec, wrong, end_wrong):
    """"Watch pending claims in the next RBI report." tells nobody what to hold the next count against. The cover's own second line gives it ("More than 1 million … claims were
    pending at March-end."), and the closing slide sets it beside this month's figure. The follow slide's second line, which says the closing point again, gives way to the plan's own finding
    where that holds against both its facts, or to the oldest part of the sum → notes (E-690, E-693)"""
    slides, line, notes = spec.get("slides") or [], str(spec.get("closing") or ""), []
    if len(slides) < 5 or not line or not on(slug) or slides[-1].get("type") != "end":
        return notes
    n, count = len(slides) - 1, " ".join(str(slides[0].get("dek") or "").split())
    s, about = slides[n - 1], claims.stems(line)
    k = {"bullets": "bullets", "numbered": "items"}.get(s.get("block"), "copy")
    v = s.get(k) if isinstance(s.get(k), list) else []
    m = COUNT.search(count)
    if m and len(claims.stems(count) & about) >= 2 and line in v and not any(re.search(r"\d", str(x)) for x in v):
        got = scope(articles(slug))
        what = f"{got[0]} {got[1]}" if got and got[1] in count else next((w for w in re.findall(r"[a-z]+s\b", m[2]) if w in line), "")
        new = what and f"The count at {m[4]}: {m[1][0].lower() + m[1][1:]} {what}."
        keep = [*[x for x in v[:v.index(line)]][-1:], line, new]
        for keep in (keep, [line, new]):
            src = {"text": new, "cite": slides[0].get("cite"), "fact": slides[0].get("fact"), "slide": 1}
            if new and attempt(spec, n, wrong, lambda s, x=keep, c=src: s.update({k: x, "carried": [*(s.get("carried") or []), c]})):
                notes.append(f"slide {n}: what to watch now has the count to hold the next one against: {new}")
                break
    end = slides[-1]
    dek, src = str(end.get("dek") or ""), articles(slug)
    if dek and claims.stems(dek) & about and AHEAD.search(dek):
        point = str((spec.get("insight") if isinstance(spec.get("insight"), dict) else {}).get("line") or "")
        if point and (why := joined(spec, src, point)):
            notes.append(f"slide {n + 1}: the plan's own finding is not used, {why[0][1]}: {point}")
            point = ""
        told_at = next((s for s in slides[1:n] if point and len(claims.stems(point) & claims.stems(told(s))) >= .6 * len(claims.stems(point))), {})
        for x, of, what in ((point, told_at, "the post's own finding"), (*oldest(spec, src), "the one part of the sum to follow")):
            c = [{"text": x, "cite": of["cite"], "fact": of.get("fact"), "slide": slides.index(of) + 1}] if of.get("cite") else []
            if x and not re.search(r"\d", x) and attempt(spec, n + 1, end_wrong, lambda s, x=x, c=c: s.update({"dek": x, "cta": x, **({"carried": c} if c else {})})):
                notes.append(f"slide {n + 1}: its second line said the closing point again, {what} stands there: {x}")
                break
    return notes


# ------------------------------------------------------------------ where deal_words asks
def faults(spec, sources, pack=None, by=None):
    """[(slide, what is wrong)]: lines no render may print. What a figure loses (its year, its measure, whose it is, what it counts) holds the post like a wrong figure does:
    the writer is told, and what is still open after its tries stays open (E-688)"""
    import status_words
    return [(n, x) for n, _, x in scoped(spec, sources)] + dated(spec, sources, pack, by) + [(n, f"“{x[:70]}”: the article says how many were resolved, not that fewer are left") for n, x in fell(spec, sources)] \
        + [(n, x) for n, *_, x in undated(spec, sources, pack, by)] + unmeasured(spec, sources, pack, by) + swapped(spec, sources, pack, by) + unnamed(spec, sources) + whole_of(spec, sources) + joined(spec, sources, None, pack, by) + misread(spec, sources, pack, by) + status_words.faults(spec, sources, pack, by)


def attempt(spec, n, wrong, change):
    """one change to slide n, kept when it opens no new fault → True"""
    s = spec["slides"][n - 1]
    before, was = set(map(str, wrong(n) or [])), json.loads(json.dumps(s))
    change(s)
    for k in s.get("lockedCopy") or {}:
        s["lockedCopy"][k] = s.get(k)
    if s != was and not set(map(str, wrong(n) or [])) - before:
        return True
    s.clear()
    s.update(was)
    return False


def add(k, i, text):
    return lambda s: put(s, k, i, text)


ORIGIN = re.compile(r"(?i)^(?:the|these|those) (?:averages?|figures?|numbers?|data|totals?|sums?) (?:come|comes|are|is|were) (?:taken )?from\b")


def context(spec, sources, nums, wrong, pack=None, by=None):
    """the year, the source and the count a line lost, put back in the article's own terms → notes"""
    out, mine = [], lambda n: nums is None or n in nums
    for n, where, f, want, _ in undated(spec, sources, pack, by):
        if not mine(n) or not any(m == n and w == where and g == f for m, w, g, *_ in undated(spec, sources, pack, by)):          # the year put in for the figure before it can have settled this one: "… in FY26. It was ₹34,519 crore the year before."
            continue
        s, years = spec["slides"][n - 1], " and ".join(want)
        ways = []
        if where == "top":
            for k in ("heading", "dek"):
                parts = SENT.split(str(s.get(k) or ""))
                i = next((i for i, x in enumerate(parts) if f in {flat(m[0]) for m in re.finditer(FIG, x)} and not fy(x)), None)
                if i is not None:
                    new = [*parts[:i], re.sub(r"([.!?]?)$", rf" in {years}\1", parts[i], count=1), *parts[i + 1:]]
                    ways.append(add(k, None, " ".join(new)))
        elif where[0] == "rows":
            r = s["rows"][where[1]]
            if not fy(str(r.get("name"))):
                ways.append(lambda s, i=where[1], r=r: put(s, "rows", (i, "name"), f"{r['name']}, {years}"))
        else:
            v = (s.get(where[0]) or [None] * (where[1] + 1))[where[1]]
            if isinstance(v, str) and not fy(v):
                ways.append(add(where[0], where[1], re.sub(r"([.!?]?)$", rf" in {years}\1", v, count=1)))
        if any(attempt(spec, n, wrong, w) for w in ways):
            out.append(f"slide {n}: {f} has its year again: {years}")
    for n, s in body(spec):                                    # "The averages come from the Reserve Bank's report …" under a line that names the report: the plan's own line to the next slide has more to say
        v, lead = s.get("copy"), str(s.get("openLine") or "")
        if mine(n) and isinstance(v, list) and len(v) == 1 and lead and ORIGIN.search(str(v[0])) and not re.search(r"\d", str(v[0])) and re.search(r"\breport\b", str(s.get("dek") or "")) and attempt(
                spec, n, wrong, lambda s, x=lead: s.update(copy=[x])):
            out.append(f"slide {n}: its body only named the report its second line names already, the plan's own line stands there: {lead}")
    got, who = scope(sources), reporter(sources) if len(sources) == 1 else None
    lost, wide = [n for n, _ in unnamed(spec, sources)], [n for n, _ in whole_of(spec, sources)]
    for n in sorted({*lost, *wide}):
        if not mine(n):
            continue
        s, whose = spec["slides"][n - 1], f"{'' if who and who[0].lower().startswith('the ') else 'The '}{who[0]}’s report" if who else ""
        kind = kind_of(sources, got) if got else ""
        every = f"all {kind + ' ' if kind else ''}{got[1]}{{}}, not only {got[0]} ones" if got else ""
        lines = [f"{whose} counts {every.format(' here')}."] if whose and n in wide else []                 # where the base changes, whose count it is comes with it; without it where there is no room
        lines += [f"This covers {every.format('')}."] if n in wide and n not in lost else [f"The figures are from {whose[0].lower() + whose[1:]}."] if n not in wide else []
        old = str(s.get("dek") or "").strip()
        for line in lines:
            ways = [add("dek", None, f"{old} {line}".strip()), *([add("copy", None, [*(s.get("copy") or []), line])] if s.get("block") in (None, "", "para") else [])]
            years, head = sorted(fy(old)), str(s.get("heading") or "")
            if old and not SUM.search(re.sub(YEAR, "", old)) and len(years) < 2:                 # no room beside a second line with no figure of its own ("Claims alone exceeded premium there in FY26."): it goes, its year moves up
                up = f"{head} in {years[0]}" if years and not fy(head) else head
                ways.append(lambda s, x=line, h=up: s.update(heading=h, dek=x))
            if any(attempt(spec, n, wrong, w) for w in ways):
                out.append(f"slide {n}: what its figure counts or whose it is stands there again: {line}")
                break
    return out


def mend(spec, sources, nums, wrong, pack=None, by=None):
    """the narrow word put in by code, taken back where it opens another fault → notes"""
    from deal_words import VAGUE
    got, out = scope(sources), []
    for n, s in body(spec):
        dek = str(s.get("dek") or "")
        keep = [x for x in SENT.split(dek) if not VAGUE.search(x) or re.search(r"\d", x)]
        if (nums is None or n in nums) and keep and " ".join(keep) != dek:                 # "The two insurer groups' totals differ too." says nothing and takes the room of what does
            before = set(map(str, wrong(n) or []))
            s["dek"] = " ".join(keep)
            if set(map(str, wrong(n) or [])) - before:
                s["dek"] = dek
            else:
                if "dek" in (s.get("lockedCopy") or {}):
                    s["lockedCopy"]["dek"] = s["dek"]
                out.append(f"slide {n}: a line that says something differs and not what is left out")
        if (nums is None or n in nums) and (names := conditioned(s, sources)):
            before, was = set(map(str, wrong(n) or [])), json.loads(json.dumps(s["rows"]))
            for i, name in names:
                s["rows"][i]["name"] = name
            if set(map(str, wrong(n) or [])) - before:
                s["rows"] = was
            else:
                out.append(f"slide {n}: its shares say what they are the share of: {names[0][1]}")
    if (nums is None or 2 in nums) and unnamed(spec, sources):
        s = spec["slides"][1]
        for k, i, new in owned(s, reporter(sources)[0])[:1]:
            before, was = set(map(str, wrong(2) or [])), json.loads(json.dumps(s))
            put(s, k, i, new)
            if k in (s.get("lockedCopy") or {}):
                s["lockedCopy"][k] = s[k]
            if set(map(str, wrong(2) or [])) - before:
                s.clear()
                s.update(was)
            else:
                out.append(f"slide 2: the report is named: {new[:80]}")
    for n, kind, _ in scoped(spec, sources) if got else ():
        if kind != "narrow" or nums is not None and n not in nums:
            continue
        s = spec["slides"][n - 1]
        before = set(map(str, wrong(n) or []))
        for k, i, new in narrow(s, got[0], got[1]):
            was = json.loads(json.dumps(s))
            put(s, k, i, new)
            if isinstance(s.get("lockedCopy"), dict) and k in s["lockedCopy"]:
                s["lockedCopy"][k] = s[k]
            if not set(map(str, wrong(n) or [])) - before:
                out.append(f"slide {n}: “{got[0]}” is said where the article means it: {new[:70]}")
                break
            s.clear()
            s.update(was)
    return out + context(spec, sources, nums, wrong, pack, by)


def main(slugs):
    import slide_build
    for slug in slugs:
        spec, pack, src = slide_build.load(slug), slide_build.facts(slug), articles(slug)
        rows = [f"slide {n}: {x}" for n, x in faults(spec, src, pack, by_source(slug))]
        rows += [f"order: {seq}"] if (seq := order(spec["slides"], pack)) else []
        print("\n".join(f"{slug}: {x}" for x in rows or ["PASS"]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
