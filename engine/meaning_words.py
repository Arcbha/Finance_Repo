"""Words that change what a figure means, read against the words of its source: "rose" for "fell", "net profit" for "revenue", "will" for
"could", "crore" for "lakh crore", October for November, a third month for a second. The figure checks compare numbers, so each of these
passed them. A word is refused only when the source says its opposite and never says the word itself; a source with both, or neither, is
left to the reader.

    swapped(text, refs)      [what is wrong] of a line against the texts it stands on
    near(text, article)      the sentences of an article a fact stands on: those that print its figures
"""
import datetime
import re

W = lambda x: re.compile(rf"(?i)\b(?:{x})\b")  # noqa: E731
# "growth" is no direction: growth itself may be lower ("lower growth of 3%")
PAIRS = [(W(x), W(y)) for x, y in (
    (r"rose|risen|ris(?:es|ing)|gain(?:s|ed|ing)?|jump(?:s|ed)?|climb(?:s|ed|ing)?|surg(?:e|es|ed|ing)|up(?! to)|advanc(?:e|es|ed|ing)|rall(?:y|ies|ied|ying)|increas\w+|grew|grow(?:s|n|ing)?|rise|higher",
     r"fell|fall(?:s|en|ing)?|los(?:t|es?|ing|s(?:es)?)|drop(?:s|ped|ping)?|declin\w+|slid(?:e|es)?|slip(?:s|ped)?|slump\w*|plung\w+|down|decreas\w+|tumbl\w+|sank|shed|dip(?:s|ped)?|minus|lower"),
    (r"accelerat\w+|quicken\w*|sped up", r"slow(?:s|ed|er|ing)?|cool(?:s|ed|ing)?|eas(?:es|ed|ing)|moderat\w+"),
    (r"wid(?:er|en(?:s|ed|ing)?)|grew|deepen\w*|increas\w+|worsen\w*", r"narrow(?:s|ed|er|ing)?|shr[aiu]nk\w*|eas(?:ed|ing)"),
    (r"above|(?:over|past)(?= ?[₹$€£\d])(?! ?\d+ (?:day|week|month|quarter|year|session)s?\b)|exceed\w*|beyond|tops|topped|premium|beat(?:s|ing)?", r"below|under|beneath|discount|miss(?:es|ed)?"),     # "above ₹400" may be true of a share that is down
    (r"profits?|profitab\w+|earned|earnings|PAT", r"loss(?:es)?|loss-making|lost"),
    (r"(?:net )?profits?|PAT|EBITDA|EBIT|earnings|bottom line", r"revenues?|sales|turnover|top line|income"),
    (r"export\w*|shipments?|goods", r"import\w*"),
    (r"retail|consumer|CPI", r"wholesale|WPI|producer"),
    (r"debt|bonds?|debentures?|borrow\w*", r"equit(?:y|ies)|shares?|stocks?"),      # "sold Indian equities" was no word for shares (premarket-2026-12-28, E-715)
    (r"year[- ](?:on|over)[- ]year|yoy|(?:year|last year)[- ](?:ago|earlier|before)|(?:last|previous) year|(?:corresponding|same) (?:period|quarter)|(?:from|than|over) last year|12 months",
     r"quarter[- ](?:on|over)[- ]quarter|qoq|sequential\w*|(?:previous|preceding|prior) quarter|quarter (?:ago|earlier|before)|month[- ](?:on|over)[- ]month|mom|(?:from|than|over) the (?:previous|prior) month|month (?:ago|earlier|before)"),
)]
# one way round only: "proposed" for "approved" is careful, "approved" for "proposed" is a deed nobody did
DEEDS = [(W(x), W(y)) for x, y in (
    (r"approv(?:es|ed|ing|al)|cleared|sanctioned", r"propos\w+|consider\w*|plan(?:s|ned)?|seek\w*"),
    (r"completed|closed the deal|has (?:bought|sold|acquired)", r"agree\w*|will (?:buy|sell|acquire)|to (?:buy|sell|acquire)|plan(?:s|ned)?|propos\w+"),
)]
# only one way round: "could" for "will" is careful, "will" for "could" is a promise
UNSURE = r"(?:could|may|might|(?:likely|expected|estimated|predicted|projected|forecast|proposed|planned|set|aiming|hoping|seeking|considering|plans?|proposes?|aims?|hopes?|intends?|seeks?|wants?) to)"
WILL = re.compile(r"(?i)\bwill (?:now |also |soon |then |likely )?(?!not\b)(?:be )?([a-z]{3,})")

ACTS = re.compile(r"\b(?:The )?([A-Z][\w&.’'-]*(?: [A-Z][\w&.’'-]*)*) will (?!not\b|(?:need|have) to\b)[a-z]{3,}")
NOT_YET = re.compile(r"(?i)\b(?:whether|if|until|unless|once|when|before|after)\b[^.!?;]*$")          # "whether the board approves" tells no deed
OTHERS = re.compile(r"(?i)\b(?:higher|lower)(?=\s+(?!than\b|by\b|at\b|on\b|in\b|as\b|for\b|after\b|from\b|and\b|to\b)[a-z])")     # "bets on higher US rates" says nothing of gold

GENERAL = set("shares share stock stocks shareholders investors indian india retail prices price market markets from with after this that year crore lakh".split())

MONTHS = "january february march april may june july august september october november december".split()
MON = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)"
MONTH = re.compile(rf"\b{MON}\b")
SPAN = re.compile(rf"\b({MON})\b(?: \d{{1,2}})?,?(?: 20\d\d)?\s?(?:[-–]|to|and|until|through)\s?(?:\d{{1,2}} )?({MON})\b")
PART = re.compile(r"(?i)\b(?:(?P<w>first|second|third|fourth)[- ](?P<u>quarter|half)|(?P<c>[QH][1-4])|(?P<m>" + MON + r") quarter)")
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
DAY = re.compile(r"\b(" + "|".join(DAYS) + r")\b")
DATE = re.compile(rf"\b(?:(\d{{1,2}})(?:st|nd|rd|th)? ({MON})|({MON}) (\d{{1,2}})(?!\d))\b,?(?: (20\d\d))?")
WORD = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
WORD.update({w: i for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth".split(), 1)})
WORD.update({f"{n}{e}": n for n in range(1, 32) for e in ("st", "nd", "rd", "th")})
COUNT = re.compile(r"(?i)\b(" + "|".join(WORD) + r"|\d{1,2})[- ]((?:straight|consecutive|successive|running|annual|weekly|monthly) )?(?:losing |winning |trading |falling |rising )?(session|day|week|month|quarter|year)s?\b(?! of (?:20|FY))(?!-end)")
MONEY = re.compile(r"(?i)(₹|\$|€|£|Rs\.? ?|US\$)? ?(\d[\d,]*(?:\.\d+)?)(?:[\s-]?(lakh crore|crore|cr|lakh|trillion|tn|billion|bn|million|mn|m|percentage points?|basis points?|bps|per cent|%)(?![a-z]))?(?: (rupees|dollars|euros))?")
SAME_UNIT = {"lakh crore": "trillion", "cr": "crore", "bn": "billion", "mn": "million", "m": "million", "tn": "trillion", "per cent": "%", "bps": "basis points", "basis point": "basis points", "percentage point": "percentage points"}
VALUES = re.compile(r" · values .*")          # the bare numbers a plan keeps beside its fact have no unit
PLUS = re.compile(r"\+(?=[₹$€£]?\d)")
MINUS = re.compile(r"(?<![\w%])[-−–](?=[₹$€£]?\d)")
COIN = {"rs": "₹", "rs.": "₹", "us$": "$", "rupees": "₹", "dollars": "$", "euros": "€"}


def month(x):
    return next(i for i, m in enumerate(MONTHS, 1) if m.startswith(x.lower()[:3]))


def months(text):
    """every month a text names or spans: "the September quarter" holds July, Q3 of an Indian year holds October"""
    got = {month(m[0]) for m in MONTH.finditer(text)}
    for m in SPAN.finditer(text):
        a, b = month(m[1]), month(m[2])
        got |= {(a + i - 1) % 12 + 1 for i in range((b - a) % 12 + 1)}
    for m in PART.finditer(text):
        if m["m"]:
            got |= {(month(m["m"]) - i - 1) % 12 + 1 for i in range(3)}
            continue
        n, long = (WORD[m["w"].lower()], 6 if m["u"].lower() == "half" else 3) if m["w"] else (int(m["c"][1]), 6 if m["c"][0] in "Hh" else 3)
        for start in (3, 0):                          # India's year, and the calendar's
            got |= {(start + long * (n - 1) + i) % 12 + 1 for i in range(long)}
    return got


def weekdays(text, year=None):
    """[(day, month, weekday)] of each date; a date with no year takes the year given"""
    out = []
    for m in DATE.finditer(text):
        y = int(m[5]) if m[5] else year
        try:
            out.append((m, DAYS[datetime.date(y, month(m[2] or m[3]), int(m[1] or m[4])).weekday()] if y else ""))
        except ValueError:
            pass
    return out


def last_open(m, year=None):
    """the weekday of the last session before a date: a move of Thursday 17 December is told against Wednesday's close, a base the reader needs and
    the article leaves out. Market holidays count (midday-2026-12-17-v3 went back to Sol for it)"""
    from morning import last_close
    try:
        return DAYS[last_close(datetime.date(int(m[5] or year), month(m[2] or m[3]), int(m[1] or m[4]))).weekday()]
    except (TypeError, ValueError):
        return ""


def counts(text):
    return [(int(WORD.get(m[1].lower(), m[1])), m[3].lower(), m[0]) for m in COUNT.finditer(text)]


def money(text):
    out = []
    for m in MONEY.finditer(text):
        unit = (m[3] or "").lower()
        coin = (m[1] or m[4] or "").strip().lower()
        out.append((float(m[2].replace(",", "") or 0), SAME_UNIT.get(unit, unit), COIN.get(coin, coin), m[0].strip()))
    return out


def subject(text):
    return {w.lower() for w in re.findall(r"[A-Za-z]{4,}", text)} - GENERAL


HEDGE = re.compile(r"(?i)^(?:could|may|might|(?:plans|proposes|aims|hopes|intends|seeks|wants) to)$")


def as_planned(text, refs):
    """the line with its source's own "plans to" where it says "will": "The RBI will favour these VRR loans" stood in a finished post while the
    article says the RBI plans to (evening-2026-12-21-v5 slide 7, E-406). Only a hedge that fits in will's place, else the line as it is"""
    text = str(text or "")
    for _ in range(3):
        hit = next((m for x in swapped(text, refs, slide=True, days=False) if (m := re.match(r"“([^”]*\bwill\b[^”]*)” where its source says “([^”]*)”$", x))), None)
        hedge = re.search(UNSURE, hit[2], re.I) if hit else None
        if not hedge or not HEDGE.match(hedge[0]) or hit[1] not in text:
            break
        text = text.replace(hit[1], re.sub(r"\bwill\b", hedge[0].lower(), hit[1], count=1), 1)
    return text


YIELD = re.compile(r"(?i)\b(?<!dividend )(?<!earnings )(?<!rental )yields?\b")
BOND_PRICE = re.compile(r"(?i)\bbond ?holders?\b|\b(?:bond|debt|gilt) (?:prices?|values?)\b|\bprices? of (?:\w+ )?(?:bonds?|debt|gilts?)\b")


def one_way(text):
    hit = [rx.search(PLUS.sub(" rose ", MINUS.sub(" fell ", text))) for rx in PAIRS[0]]
    return None if bool(hit[0]) == bool(hit[1]) else ("up", hit[0]) if hit[0] else ("down", hit[1])


def bond_price(held, told):
    """a bond's price moves against its yield: "bondholders lose value as bond prices fall" is what "the yield rose" means, and was refused
    for "lose", while "bond prices rise" passed (E-525). → None when the line or the fact is about something else, else [what is wrong]"""
    if not BOND_PRICE.search(held) or YIELD.search(held) or BOND_PRICE.search(told):
        return None
    yields = [w for s in re.split(r"(?<=[.!?])\s+|\n", told) if YIELD.search(s) and (w := one_way(s))]
    if not yields:
        return None
    mine = one_way(held)
    return [f"“{mine[1][0]}” of a bond's price where its source says the yield “{yields[0][1][0].strip()}”: the price goes the other way"] \
        if mine and all(w[0] == mine[0] for w in yields) else []


def swapped(text, refs, year=None, slide=False, head=False, table=(), whole=(), days=True):
    """slide: a line of a slide against the facts it cites, where a sentence that explains something may use any word: only a heading or a
    sentence with a figure is held to the facts' words. table: every fact of the post, whose months the slide may name. whole: the articles in full, for
    the years a fact may name. days: judge weekdays (a fact whose day code has put right is not judged again)"""
    text, told = str(text or "").replace("*", "").replace("’", "'"), "\n".join(VALUES.sub("", str(r or "")) for r in refs).replace("’", "'")
    if not text.strip() or not told.strip():
        return []
    out = []
    theirs = {n for n, *_ in money(told)}
    head = head and bool(subject(text) & subject(told))          # a heading on another matter than the fact is not this check's
    held = text if head or not slide else " ".join(x for x in re.split(r"(?<=[.!?])\s+|\n", text) if any((u or c) and n in theirs for n, u, c, _ in money(x)))
    held = OTHERS.sub(" ", held)
    moved = re.sub(r"(?i)\blower\b", "lower fell", re.sub(r"(?i)\bhigher\b", "higher rose", PLUS.sub(" plus rose ", MINUS.sub(" minus ", told))))
    # "opened with a downside gap, 9% below the previous close" is a fall: "opens lower" was refused for a "rally" further on in the article, and
    # the post stopped at its plan (midday-2026-12-24-v2, E-493)
    for side, word in (("down", "fell"), ("up", "rose")):
        level = {"down": "below", "up": "above"}[side]
        moved = re.sub(rf"(?i)\b(?:{side}side gap|gap[- ]{side}|{level} (?:the |its )?(?:previous|prior|last)(?: (?:day|session)(?:'s)?)? clos(?:e|ing)\b)", rf"\g<0> {word}", moved)
    bond = bond_price(held, told)
    out += bond or []
    for x, y in PAIRS if bond is None else PAIRS[1:]:
        for one, other in ((x, y), (y, x)):
            m = one.search(held)
            if m and not other.search(held) and not one.search(moved) and (n := other.search(moved)):
                out.append(f"“{m[0]}” where its source says “{n[0]}”")
    for one, other in DEEDS:
        if (m := one.search(text)) and not NOT_YET.search(text[:m.start()]) and not other.search(text) and not one.search(told) and (n := other.search(told)):
            out.append(f"“{m[0]}” where its source says “{n[0]}”")
    for m in WILL.finditer(text):               # "will buy" for "could buy": the same deed, and nowhere told as sure
        verb, all_told = re.escape(m[1][:-2] if m[1].endswith("ed") else m[1]), "\n".join([told, *whole])
        n = re.search(rf"(?i)\b{UNSURE} (?:be )?{verb}\w*", all_told)
        if n and not re.search(rf"(?i)\bwill (?:\w+ )?(?:be )?{verb}", all_told):
            out.append(f"“{m[0]}” where its source says “{n[0]}”")
    # the same actor and another verb: "The RBI will favour these loans" for "the RBI plans to prioritise" (evening-2026-12-21-v5, E-417)
    all_told = "\n".join([told, *whole])
    for m in ACTS.finditer(text) if not out and not re.search(r"(?i)\bwill\b", all_told) else ():
        if (n := re.search(rf"\b{re.escape(m[1])}(?: Ltd| Limited)? {UNSURE}", all_told)) and not NOT_YET.search(text[:m.start()]):
            out.append(f"“{m[0]}” where its source says “{n[0]}”")
    if (known := months(told)) and (odd := [m[0] for m in MONTH.finditer(text if slide else DATE.sub(' ', text)) if month(m[0]) not in known | months("\n".join(table))]):
        out.append(f"“{odd[0]}” is a month its source does not name")
    named = [int(x) for x in re.findall(r"\b20\d\d\b", " ".join(whole))]
    year = year or max(named, default=None) or next((int(x) for x in re.findall(r"\b20\d\d\b", text + " " + told)), None)
    every = "\n".join([told, *table])
    named = {m[1] for m in DAY.finditer(every)} | {d for _, d in weekdays(every, year) if d}
    if slide:                                                     # "before Thursday's open", told of Wednesday's close: the next day needs no source
        named |= {DAYS[(DAYS.index(d) + (3 if d == "Friday" else 1)) % 7] for d in named}
        named |= {before for x, d in weekdays(told, year) if d and (before := last_open(x, year)) and re.search(rf"(?i)\b(?:vs|versus|against|from|above|below|over|than) {before}'s clos(?:e|ing)\b", text)}
    for m, d in weekdays(text, year):
        said = re.search(r"\b(" + "|".join(DAYS) + r"),? (?:the |on )?$", text[:m.start()])
        # "Friday, January 1" in a December article is next year's: its own fact prints that very day (midday-2026-12-26-v2, E-492)
        day = (int(m[1] or m[4]), month(m[2] or m[3]))
        printed = said and any((int(x[1] or x[4]), month(x[2] or x[3])) == day and re.search(rf"\b{said[1]},? (?:the |on )?$", every[:x.start()]) for x in DATE.finditer(every))
        if d and said and said[1] != d and not printed:
            out.append(f"{m[0]} was a {d}, not a {said[1]}")
    years = {int(x) for x in re.findall(r"\b20\d\d\b", "\n".join([told, *table, *whole]))}
    years |= {2000 + int(x) for y in re.findall(r"\b(?:FY|Q[1-4] ?|H[12] ?)(?:20)?(\d\d)(?:[-/](?:20)?(\d\d))?\b", "\n".join([told, *table, *whole])) for x in y if x}
    if not slide and years and (odd := [x for x in re.findall(r"(?<![-/\d])20\d\d\b(?![-/]\d)", text) if int(x) not in years | {year} and int(x) < max(years)]):
        out.append(f"“{odd[0]}” is a year its source does not name")
    dates = {(int(m[1] or m[4]), month(m[2] or m[3])) for m in DATE.finditer("\n".join([told, *table]))}
    for m in DATE.finditer(text):
        d = (int(m[1] or m[4]), month(m[2] or m[3]))
        if d not in dates and (same := sorted(x for x in dates if x[0] == d[0])) and slide:
            out.append(f"“{m[0].strip()}” where its source says {same[0][0]} {MONTHS[same[0][1] - 1].title()}")
    if days and named and not named & set(DAY.findall(held)) and (odd := [m[1] for m in DAY.finditer(held) if m[1] not in named and m[1] not in {d for _, d in weekdays(text, year)}]):
        out.append(f"“{odd[0]}” is a day its source does not name")
    theirs = counts(told)
    for n, noun, said in counts(text):
        same = [x for x in theirs if x[1] == noun] if n != 1 or "first" in said.lower() else []
        if same and all(x[0] != n for x in same):
            out.append(f"“{said}” where its source says “{same[0][2]}”")
    refs_money = money(told)
    for n, unit, coin, said in money(text):
        same = [x for x in refs_money if x[0] == n and (unit or x[1] != "%")]        # a duty of 110% may be told as ₹110 on ₹100
        if (unit or coin) and same and not any(x[1] == unit and (not coin or not x[2] or x[2] == coin) or not x[1] and not x[2] for x in same):
            out.append(f"“{said}” where its source says “{same[0][3]}”")
    return list(dict.fromkeys(out))


def near(text, article, around=0):
    from fact_pack import NOT_FIGURES, sentences  # noqa: F401
    s = sentences(article)
    mine = {n for n, unit, coin, _ in money(text) if unit or coin or n > 31 and not 2000 <= n < 2100}
    hit = [i for i, x in enumerate(s) if mine & {n for n, *_ in money(x)}]
    return [s[j] for i in hit for j in range(i - around, i + around + 1) if 0 <= j < len(s)]


SHARE_MOVED = re.compile(r"(?i)\b(?:the|its|their|[\w’'&.-]+[’']s?) share of (?P<part>[^.;:()]{3,80}?)(?=,|\s+(?:nearly |almost |more than |also |has |have |had )*"
                         r"(?:doubled|tripled|rose|grew|fell|dropped|declined|increased|decreased|improved|climbed|jumped|slipped|was|is|stood|went|widened|expanded)\b)")
WHOLE_NAMED = re.compile(r"(?i)\b(?:in|within|to|across|among|as a|out of|total|overall|all|revenues?|sales|turnover|income|profits?|earnings|market|volumes?|value"
                         r"|investors?|holders?|holdings?|shareholders?|customers?|users?|women|people|accounts?|loans?|deposits?|assets|payments?|transactions?"
                         r"|exports?|imports?|output|production|capacity|spending|costs?|expenses|investments?|trades?|trading|orders?|registrations?)\b")


def share_of_nothing(text):
    """a part whose share moved and no word on what it is a share of: "The share of lending services nearly doubled, from 9.49% to 18.45%."
    stood in the article, became "PhonePe's share of lending services" and then "of PhonePe's business", and the reader asked "share of
    what?" in three looks (evening-2026-12-24-v2, E-459). → the part, or nothing"""
    text = str(text or "")
    for m in SHARE_MOVED.finditer(text):
        if "%" in text[m.end():] and not re.match(r"(?i)(?:it|this|that|them)\b", m["part"]) and not WHOLE_NAMED.search(m["part"]) and not re.search(r"(?i)% of |\bof (?:its |the |total )*(?:revenue|sales|income|profit|business)\b", text):
            return m["part"].strip()
    return ""
