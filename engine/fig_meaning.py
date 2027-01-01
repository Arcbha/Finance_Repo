"""engine/fig_meaning.py — what a figure SAYS, not only its digits (2026-12-18 review: the fact pack accepted "+5%" when both
sources printed "−5%"; a slide turned "Micron fell 5%" into "rose 5%" because another company rose elsewhere in the pack).

A figure is read in its clause: (number, unit, currency, direction, entities). Direction is the figure's sign, else the
direction word of its own clause (rose/fell/weaker …); entities are the clause's proper names (Micron, Nasdaq, Rupee).
compare(new, refs) says what a new text changes about figures the references state: sign/direction, unit, currency, and —
when the same number belongs to several names — whose figure it is. Used by fact_pack.check (a source backs a fact only if it
says the same thing), slide_build (only the slide's cited facts) and repair.meaning_problem.
"""
import re
from collections import Counter
from functools import lru_cache

FIG = re.compile(r"([+\-−–]?)\s?([₹$€£]?)\s?(\d[\d,]*(?:\.\d+)?)\s?(%|bps|cr\b|crore|lakh|bn\b|billion|mn\b|million|x\b|pts|points|"
                 r"tn\b|trillion)?", re.I)
UP = re.compile(r"\b(rose|risen|grew|grown|rise|rises|rising|up|gain|gains|gained|gaining|higher|jump|jumped|jumps|surge|surged|surges|climb|climbed|"
                r"climbs|rally|rallied|rallies|advance|advanced|soar|soared|added|stronger|strengthened|beat|increase|increased|increasing)\b", re.I)
DOWN = re.compile(r"\b(fell|fallen|fall|falls|falling|down|drop|dropped|drops|lower|decline|declined|declines|slump|slumped|slid|slide|"
                  r"lose|lost|loses|losing|sank|sink|plunge|plunged|tumble|tumbled|shed|weaker|weakened|cut|decrease|decreased|decreasing|declining|"
                  r"crash|crashed|dipped|dip)\b", re.I)
NEG = re.compile(r"\b(not|no|never|without)\b|n't", re.I)
CLAUSE = re.compile(r"(?<=[.!?;])\s+|\n|,\s|\s[—–]\s|\s(?:and|but|while|whereas|after|before|(?<!much )(?<!many )(?<!high )(?<!low )as(?! (?:much|many|high|low|of)\b)|vs\.?|versus|despite|though|although|even as)\s", re.I)
NOT_NAME = {"Operating", "Gross", "Consolidated", "Standalone", "Profitability", "Margins", "The", "A", "An", "For", "In", "On", "At", "Its", "It", "This", "That", "These", "Those", "Shares", "Stocks", "Stock",
            "Share", "Index", "Its", "Their", "Your", "You", "We", "Our", "What", "Why", "How", "When", "If", "So", "Then", "Up",
            "Down", "After", "Before", "Over", "Under", "From", "To", "Of", "By", "With", "Today", "Yesterday", "Tomorrow",
            "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "Fiscal", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Jan", "Feb", "Mar", "Apr", "May",
            "Jun", "Jul", "Aug", "Sep", "Sept", "Oct", "Nov", "Dec", "January", "February", "March", "April", "June", "July",
            "August", "September", "October", "November", "December", "IST", "Rs", "Cr", "Q1", "Q2", "Q3", "Q4", "IPO", "IPOs", "PSU", "PSUs",
            "DRHP", "RHP", "OFS", "According", "While", "Based", "Together", "Between", "Having", "Unlike", "Among", "Around", "Not", "Another", "Several", "Other", "Most",
            "All", "Both", "But", "And", "However", "Whereas", "Meanwhile", "Also", "Here", "There", "They", "He", "She", "As", "Since", "Despite", "Although",
            "Though", "About", "Nearly", "Almost", "Some", "Many", "More", "Is", "Are", "Can", "Will", "Retail", "Consumer", "Wholesale", "Headline", "Core", "Inflation",
            "Slower", "Faster", "Weaker", "Stronger", "Lower", "Higher", "Rising", "Falling"}
NAME = re.compile(r"\b[A-Z][\w&'’.-]*[A-Za-z0-9]|\b[A-Z]{2,}\b")
UNIT = {"crore": "cr", "points": "pts", "billion": "bn", "million": "mn", "trillion": "tn"}


RANGE = re.compile(r"(?<![\w.,\-–])([₹$€£]?)(\d[\d,]*(?:\.\d+)?)(?:-|\s?–\s?)(\d[\d,]*(?:\.\d+)?)(\s?(?:%|bps\b|crore\b|cr\b|lakh\b|billion\b|bn\b|million\b|mn\b|"
                   r"trillion\b|tn\b|percentage points?\b))", re.I)
# "a price band of ₹404-425 per share": the sign stands once, and "₹425" was no figure of the fact (E-361)
PRICES = re.compile(r"(?<![\w.,\-–])([₹$€£])(\d[\d,]*(?:\.\d+)?)(?:-|\s?–\s?)(\d[\d,]*(?:\.\d+)?)(?![\d%a-z-]|[.,]\d)", re.I)


# half the outlets print "over 90 per cent": read as a bare 90, it backed no fact that says 90% (E-307)
PER_CENT = re.compile(r"(\d)\s?(?:per\s?cent|pct)\b(?!age)", re.I)


def ranges(text):
    """"declined 7-17%" → "declined 7% to 17%": read as "7" and "-17%", a headline with both ends was refused (rehearsal of the gold-loan
    story, E-220)"""
    return PRICES.sub(r"\1\2 to \1\3", RANGE.sub(r"\1\2\4 to \1\3\4", PER_CENT.sub(r"\1%", str(text or ""))))


def rupees(text):
    """one way to write rupees everywhere: a fact with "Rs 2,629" and a plan asked for ₹ gave "Worked example (₹) uses … Rs 2,629" (E-180)"""
    return re.sub(r"\bRs\.?\s*(?=\d)", "₹", str(text or ""))


SENTENCE = re.compile(r"(?<=[.!?;])\s+|\n")


def clauses(text):
    return [c for c in CLAUSE.split(str(text or "")) if c and c.strip()]


# a sentence that opens on "The stock", "The company", "Its" speaks of the name before it: two of three saved stories lost correct
# facts to it ("Patanjali Foods shares fell …. The stock declined as much as 5.34%", edition cases, 2026-12-23)
SAME = re.compile(r"^\W*(?:it|its|they|their|the\s+(?:\S+\s+){0,3}?(?:stock|scrip|counter|shares?|company|firm|group|bank|lender|business|"
                  r"platform|buyback|offer|issue|deal|acquisition|order|board))\b", re.I)
# words with a capital that own no figure: where a share traded, a currency, where a company sits ("the Dublin-based company", E-175)
VENUE = re.compile(r"\b(?:on|at) (?:the )?(?:NSE|BSE)\b(?!['’]s)|\bUS dollars?\b|\b[A-Z][a-z]+-(?:based|headquartered)\b")


VENUES = {"bse", "nse", "exchange"}
EXAMPLES = re.compile(r"\W*(?:including|such as|like|among them)\s+[A-Z0-9]")
BARE = re.compile(r"\W*(?:and\s+|or\s+)?(?:[A-Z0-9][\w&'’.-]*)(?:\s+(?:[A-Z0-9][\w&'’.-]*|of|de|&))*\W*$")
IT = re.compile(r"\W*(?:(?:that|and|but|which|while)\s+)*(?:it|they)\b", re.I)


def named_clauses(text, carry=False):
    """(clause, names): a clause without a name carries the sentence's last one ("GIFT Nifty was at 25,781, up 0.29%"). carry (a
    source article only): a sentence about "the stock" or "the company" is about the name before it, else the headline's"""
    text = str(text or "")
    topic = canon(names(text.split("\n", 1)[0])) if carry and text.startswith("# ") else set()
    out, before = [], set()
    for sent in SENTENCE.split(text):
        # a sentence that names nobody ("On February 19, the lock-in for 48.79 crore shares expires") goes on about the last one named
        nobody = carry and not names(VENUE.sub("", sent))
        last = said = (before - VENUES or topic) if carry and (nobody or SAME.match(sent)) else set()
        first, held = set(), None
        for c in clauses(sent):
            own = canon(names(VENUE.sub("", c)), c)
            # "Pernod Ricard sells 32 brands, including Royal Stag, …, Jameson and Absolut, and has … 20 sites": the brands of an
            # example list own nothing after it, so the 20 sites stay Pernod's and the source's same figure backs it (E-334)
            if held is None and EXAMPLES.match(c):
                held = last
            elif held is not None and not BARE.match(c):
                last, held = held, None
            if held is not None:
                out.append((c, own or held))
                continue
            first = first or own
            # "Aditya Infotech, the company behind CP Plus, stands out with a 552% gain": the aside does not take the figure over
            n = own | said or (last | first if carry else last)
            if carry and own and IT.match(c):       # "that it might raise as much as $1 billion through a sale by the French parent" (E-307)
                n = n | last | first
            # "it had agreed to acquire AE Group, a Spanish maker, from CAPZA for ₹900 crore": the seller does not take the price over (E-262)
            if carry and own and re.match(r"\W*from\b[^.;]*\bfor (?:about |approximately |around |nearly )?[₹$€£]", c, re.I):
                n = n | last | first
            if carry and not n:                 # "Retail inflation accelerated to 6.17%" in "India bonds tread water" is India's (E-262)
                out.append((c, topic))
                continue
            last = n
            out.append((c, n))
        before = (last | first if carry else last) or before
    return out


# a period is no owner: "FY27" stood in for the company, so one company's FY27 figure backed another's and a right one was refused (E-237)
PERIOD_NAME = re.compile(r"(?:[QH][1-4]|9M)?FY\s?\d{2,4}(?:[-–/]\d{2})?|[QH][1-4]")
# "the S&P 500 and Nasdaq Composite advanced 1.2% and 1.5%, respectively": read as 1.2% for the Nasdaq (premarket-2026-12-17-v2, E-237)
WHO = r"((?:[A-Z][\w&.'’-]*)(?: (?:[A-Z][\w&.'’-]*|\d+))*)"
PAIR = re.compile(WHO + r" and (?:the )?" + WHO + r" ((?:(?!and\b)[a-z]+ ){1,4})([+−–-]?[₹$€£]?\d[\d,.]*\s?(?:%|[a-z]+)?) and ([+−–-]?[₹$€£]?\d[\d,.]*\s?(?:%|[a-z]+)?),? respectively")


def each_its_own(text):
    return PAIR.sub(r"\1 \3\4, while \2 \3\5", text)


# "Gold-loan lenders", "State-run banks", "Rate-sensitive shares" open a sentence: a kind of thing with a capital letter, never a company.
# A company's hyphen has a capital after it (INDO-MIM, Hewlett-Packard). Four lines on every gold-loan lender were refused (E-322)
KIND = re.compile(r"\b[A-Z][a-z]+(?:-[a-z]+)+\b")


SHORT_FOR = re.compile(r"((?:\b[\w-]+ ){1,6})\(([A-Z]{2,6})s?\)")


def own_short_form(m):
    """"variable-rate repo (VRR) operations": the letters stand for the common words before them, so they are nobody's name and the figure
    stays the RBI's (evening-2026-12-21-v5: the main fact was dropped, E-370). "Reserve Bank of India (RBI)" is a name and stays"""
    said = re.findall(r"[A-Za-z]+", m[1])
    for k in range(len(said)):
        tail = [w for w in said[k:] if w.lower() not in ("of", "and", "the", "for", "in", "to")]
        if "".join(w[0] for w in tail).upper() == m[2] and all(w.islower() for w in tail[1:]):
            return m[1]
    return m[0]


def names(clause):
    clause = SHORT_FOR.sub(own_short_form, clause)
    # "Tuesday's" is a day, not an owner, and "AI" owns no figure: "Nvidia was one of the biggest drags, with shares of the
    # artificial intelligence (AI) chipmaker falling 5.3%" is Nvidia's fall (2026-12-23: the lead story's fact was dropped)
    clause = KIND.sub(" ", clause)
    clause = re.sub(r"^\W*(?!Italy\b|Lilly\b)[A-Z][a-z]+ly(?=\W*$|,)", "", clause)                 # "Financially, the company's revenue …"
    return {w.strip(".'’") for w in NAME.findall(clause) if re.sub(r"['’]s$", "", w.strip(".'’")) not in NOT_NAME | {"AI", "Re"} | MEASURES
            and not PERIOD_NAME.fullmatch(re.sub(r"['’]s$", "", w.strip(".'’")))}


# what is measured, never whose it is: "For the financial year 2027, it estimates revenue of €43 million, EBITDA of €14 million" lost its
# company to a company called EBITDA, and a correct fact was dropped (evening-2026-12-21-v3, E-236). It must be the same measure instead
MEASURES = {"EBITDA", "EBTIDA", "EBIT", "PAT", "PBT", "EPS", "AUM", "NPA", "NPAs", "GNPA", "NNPA", "CAGR", "GMV"}
MEASURED = re.compile(r"\b(?:" + "|".join(sorted(MEASURES)) + r")\b")
OTHER_MEASURE = re.compile(r"\b(?:revenue|turnover|sales|income|net profit|loss|debt|order book)s?\b", re.I)


def same_measure(a, b):
    """the clauses speak of the same EBITDA, PAT …; a source's EBITDA is never a post's revenue"""
    mine, theirs = ({"EBITDA" if x == "EBTIDA" else x for x in MEASURED.findall(c)} for c in (a, b))
    return bool(mine & theirs) if mine else not (theirs and OTHER_MEASURE.search(a) and not OTHER_MEASURE.search(b))


# one name, many spellings (2026-12-18 discovery bench: 0 of 9 facts verified — the fact said "FIIs", the source "foreign
# portfolio investors"; "Nifty" vs "Nifty50"). Lower-case keys; a phrase is looked up in the clause, a word in its names.
ALIASES = {
    "fii": ("fii", "fiis", "fpi", "fpis", "foreign institutional investors", "foreign portfolio investors", "foreign investors",
            "overseas investors"),
    "dii": ("dii", "diis", "domestic institutional investors", "domestic institutions", "domestic investors"),
    "nifty": ("nifty", "nifty50", "nifty 50", "nse nifty"),
    "sensex": ("sensex", "bse sensex", "s&p bse sensex"),
    "rbi": ("rbi", "reserve bank", "reserve bank of india"),
    "us": ("us", "u.s", "u.s.", "united states", "america", "american"),
    "india": ("india", "indian"), "china": ("china", "chinese"), "japan": ("japan", "japanese"),       # "Swiss gold exports" (E-237)
    "switzerland": ("switzerland", "swiss"), "russia": ("russia", "russian"), "europe": ("europe", "european"),
    "nasdaq": ("nasdaq", "nasdaq composite"),
    "dow": ("dow", "dow jones", "djia"),
    "s&p 500": ("s&p", "s&p 500", "s&p500"),
    "rupee": ("rupee", "inr", "₹"),
    "dollar": ("dollar", "usd", "greenback"),
    "brent": ("brent", "brent crude"),
    "gift nifty": ("gift", "gift nifty", "sgx nifty"),
}
_ALIAS = {v: k for k, vs in ALIASES.items() for v in vs}


def canon(names_, clause=""):
    """the canonical names of a clause: aliases folded, plurals and possessives dropped, phrases read from the clause"""
    out = set()
    # "HonasaConsumer's September quarter performance": an article's link text runs two words together
    for n in [*names_, *(p for n in names_ for p in re.findall(r"[A-Z][a-z]{4,}", n) if re.fullmatch(r"(?:[A-Z][a-z]{4,}){2,}(?:['’]s)?", n))]:
        w = n.lower().strip(".'’")
        w = re.sub(r"['’]s$", "", w)
        out.add(_ALIAS.get(w) or _ALIAS.get(w[:-1] if w.endswith("s") and len(w) > 3 else w) or
                (w[:-1] if w.endswith("s") and len(w) > 3 else w))
    low = f" {clause.lower()} "
    for phrase, key in _ALIAS.items():
        if " " in phrase and f" {phrase} " in low:
            out.add(key)
    return out


CHANGE = ("%", "bps", "pts")
RUPEE = re.compile(r"\b(?:Rs\.?|INR)\s?(?=\d)", re.I)        # The Economic Times prints "Rs 2,170" for ₹2,170


def direction(sign, clause, unit=""):
    """a sign is a direction; a direction WORD belongs to a change (%, bps, points), never to an amount or a level
    ("fell 9% despite a ₹965 crore buyback": the buyback did not fall)"""
    if sign in ("+",):
        return "+"
    if sign in ("-", "−", "–"):
        return "-"
    if unit not in CHANGE:
        return None
    if NEG.search(clause):
        return None                       # "did not fall 5%": no direction claimed
    up, down = bool(UP.search(clause)), bool(DOWN.search(clause))
    return "+" if up and not down else "-" if down and not up else None


# "declined around 6% over the past week and 22% over the past month": the second figure has the first one's verb (E-386)
SAME_VERB = re.compile(r"\W*(?:and\s+)?(?:(?:by|around|about|nearly|almost|approximately|roughly|over|another|a further)\s+){0,2}\d[\d,.]*\s?(?:%|bps\b|points?\b)"
                       r"(?!.*\b(?:is|was|were|are|has|have|had|of|to|from)\b)", re.I)


# "₹5.5 lakh crore" for "5.5 trillion rupees" is the same sum in Indian words, and it stopped a plan (evening-2027-01-02-v3, E-727)
LAKH_CRORE = re.compile(r"(?i)(\d)\s?lakh[ -]crore\b")


def read(text, skip=None, carry=False):
    """[{num, unit, cur, dir, names, clause}] for every figure of the text (skip: a regex of non-figures, e.g. dates)"""
    out, moved = [], ""
    for c, who in named_clauses(each_its_own(ranges(RUPEE.sub("₹", LAKH_CRORE.sub(r"\1 trillion", str(text or ""))))), carry):
        cc = skip.sub(" ", c) if skip else c
        verb = UP.search(cc) or DOWN.search(cc) or NEG.search(cc)
        if not verb and moved and SAME_VERB.match(cc):
            cc = f"{moved} {cc}"
        both = UP.search(cc) and DOWN.search(cc)
        moved = "" if c.rstrip()[-1:] in ".!?;" or both or NEG.search(cc) else (verb[0] if verb and re.search(r"\d", cc) else moved if SAME_VERB.match(c) else "")
        for sign, cur, num, unit in FIG.findall(cc):
            n = num.replace(",", "").rstrip(".")
            u = (unit or "").lower()
            if len(n.replace(".", "")) < 2 and not u and not cur:      # lone digits ("3 banks", "2 days") are not figures to check, ₹3 is
                continue
            out.append({"num": n, "unit": UNIT.get(u, u), "cur": cur, "dir": direction(sign, cc, UNIT.get(u, u)), "names": who, "clause": c.strip()})
    return out


def same_number(a, b):
    """b equals a, or b is a rounded to b's last printed digit ("4.1%" for 4.14%, "24,420" for 24,420.18): a text may round
    its source, never print digits the source does not have"""
    from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
    try:
        source, printed = Decimal(a), Decimal(b)
        return source.is_finite() and printed.is_finite() and source.quantize(printed, rounding=ROUND_HALF_UP) == printed
    except InvalidOperation:
        return False


def match(f, refs, strict=False):
    """the reference figures that state f's number — narrowed to f's own name when the number belongs to several names
    (strict: a named figure must be the same name's in the reference)"""
    cands = [r for r in refs if same_number(r["num"], f["num"]) and (not strict or same_measure(f["clause"], r["clause"]))]
    named = [r for r in cands if f["names"] & r["names"] or MEASURED.search(f["clause"]) and same_measure(f["clause"], r["clause"])]
    if strict and f["names"]:
        # the owner may be named a clause away in the source ("Foreign investors were net sellers, offloading ₹3,000 crore")
        return named
    return named or cands


def conflict(f, cands, strict=False):
    """'' when some candidate says what f says; else the reason (strict: unit and currency must be printed alike)"""
    if not cands:
        return ""
    units = [r for r in cands if r["unit"] == f["unit"] or not strict and (not f["unit"] or not r["unit"])]
    if not units:
        return f"{f['num']}{f['unit']} changes its unit (sources: {cands[0]['num']}{cands[0]['unit']})"
    curs = [r for r in units if r["cur"] == f["cur"] or not strict and (not f["cur"] or not r["cur"])]
    if not curs:
        return f"{f['cur']}{f['num']} changes its currency"
    if f["dir"]:
        stated = [r for r in curs if r["dir"]]
        if strict and not stated:
            return "no direction confirmed in the source"
        if stated and not any(r["dir"] == f["dir"] for r in stated):
            word = "up" if f["dir"] == "+" else "down"
            return f"“{f['clause'][:60]}” says {f['num']}{f['unit']} went {word}; the source says the opposite"
    return ""


DAY = r"(?:\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2})\b"
START = re.compile(r"\b(?:after|since|from)\b(?:\s+[\w'’]+){0,4}\s+(" + DAY + ")", re.I)
ON_DAY = re.compile(r"((?:[\w'’]+\s+){0,4})\bon\s+(" + DAY + ")", re.I)
FROM_DAY = re.compile(r"\b(?:after|since|from|list\w*|debut\w*|bought|buy|buying)\b", re.I)


def moved_day(new_text, ref_texts):
    """a move counted from a day is no move of that day: "down 33% in 2026, after listing on 15 June" came back from the repair as
    "On 15 June 2026, shareholders were down 33%" (test 52, E-304)"""
    def key(day):
        return int(re.search(r"\d+", day)[0]), re.search(r"[A-Za-z]{3,}", re.sub(r"\d+(?:st|nd|rd|th)?", " ", day))[0][:3].lower()
    lines = lambda t: re.split(r"(?<=[.!?])\s+|\n", str(t or ""))  # noqa: E731
    moves = lambda t: {f["num"] for f in read(t) if f["unit"] == "%"}  # noqa: E731
    starts = [(key(d), moves(x)) for t in ref_texts for x in lines(t) for d in START.findall(x)]
    for x in lines(new_text):
        for before, day in ON_DAY.findall(x):
            hit = set() if FROM_DAY.search(before) else {n for k, nums in starts if k == key(day) for n in nums & moves(x)}
            if hit:
                return f"says the {sorted(hit)[0]}% move happened on {day}; the source counts it from the start on that day until later"
    return ""


def compare(new_text, ref_texts, skip=None):
    """problems a new text makes with figures the references state (numbers the references never print are not judged here)"""
    refs = [r for t in ref_texts for r in read(t, skip)]
    out = []
    for f in read(new_text, skip):
        why = conflict(f, match(f, refs))
        if why and why not in out:
            out.append(why)
    why = moved_day(new_text, ref_texts)
    return out + [why] if why else out


def short_forms(source_text):
    """{"National Stock Exchange": "NSE"}: a full name the source itself shortens in a bracket right after it"""
    out = {}
    for m in re.finditer(r"((?:[A-Z][\w&.-]*\s+(?:(?:of|and|for|the)\s+)*){2,8})\((?:the )?([A-Z]{2,7})\)", source_text):
        words = m[1].split()
        for i in range(len(words) - 1, -1, -1):
            if "".join(w[0] for w in words[i:] if w[0].isupper()) == m[2]:
                out[" ".join(words[i:])] = m[2]
                break
    # "HCL Technologies" in the first line, "HCLTech" in every other: one name, when the article prints both (evening-2026-12-27-v4, E-600)
    for m in re.finditer(r"\b([A-Z]{2,}|[A-Z][a-z]+)([A-Z][a-z]{2,})\b", source_text):
        if full := re.search(rf"\b{m[1]} {m[2]}[a-z]+\b", source_text):
            out[full[0]] = m[0]
    return out


def plain_short_forms(source_text):
    """{"NBFC"}: letters the source gives to common words. A fact that uses the letters alone names nobody either:
    "growth across the NBFCs" kept an owner called NBFC after the source's own bracket lost it (E-370)"""
    said = {m[2] for m in SHORT_FOR.finditer(source_text) if own_short_form(m) != m[0]}
    return {x for x in said - MEASURES if x.lower() not in _ALIAS}


OPENS = re.compile(r"(?:(?<=[.!?;] )|^)([A-Z][\w-]*)(?![\w&]| [A-Z])\b", re.M)          # "S&P" is a name, no small "s"


def lower_openers(fact_text, source_text):
    """"Pre-listing lock-ins worth $103 billion": a sentence's first word is no owner when the source writes it in small letters"""
    return OPENS.sub(lambda m: m[1].lower() if re.search(rf"(?<![\w-]){re.escape(m[1].lower())}(?![\w-])", source_text) else m[1], fact_text)


TELLS = r"(?:analysis|report|note|study|estimates?|research|survey|data)"


# "Global investment firm JPMorgan has warned", then "the brokerage estimates … 10%": the 10% is gold's, JPMorgan only says it (E-220)
BROKER = r"(?:[Bb]rokerage(?: firm| house)?|[Bb]roking firm|[Ii]nvestment (?:firm|bank)|[Rr]atings? agency|[Rr]esearch (?:firm|house))"


def tellers(source_text):
    """who only reports the figures ("according to an analysis by Nuvama Alternative …"): "Nuvama says" names no owner"""
    return {m[1] for m in re.finditer(rf"\b{TELLS} (?:by|from|of) (?:the )?([A-Z][\w&-]+)", source_text)} | \
           {m[1] for m in re.finditer(rf"\b([A-Z][\w&-]+)['’]s {TELLS}\b", source_text)} | \
           {m[1] for m in re.finditer(rf"\b{BROKER} (?:the )?([A-Z][\w&-]+)", source_text)}


PERIOD_MONTHS = "January February March April May June July August September October November December".split()
WORDS = re.compile(r"(?<![\w-])(?!(?:the|and|but|while|that|which|with|from|its|has|have|was|were|after|this|also|for)\b)[a-z]{3,}")
REFERS = re.compile(r"(?i)\b(?:it|its|they|their|the (?:company|firm|group|bank|lender|brokerage|strategists|analysts|stock|railways?|board|exchange)(?:['’]s)?)\b")
SUBJECT = re.compile(r"(?:The |In [\w ,-]+, |For [\w ]+, )?((?:[A-Z][\w&.’'-]*\s?)+)")
NEAR = 600                      # letters of the source on each side of the figure


# ---- the entities of one article, read once and used for every figure's owner ----
CAPITAL = re.compile(r"(?<![\w&.'’-])[A-Z][a-z]{2,}(?![\w&])")
MONTHS_RUN = re.compile(rf"\b(?:{'|'.join(PERIOD_MONTHS)})\s?[-–]\s?(?:{'|'.join(PERIOD_MONTHS)})\b")
PLACES = {"india", "china", "japan", "switzerland", "russia", "europe", "us", "asia", "asian", "global"}


# "As per the ANI report, the minimum number … is increased": who passes the news on is not whom it is about
AS_TOLD = re.compile(rf"\b(?:[Aa]s per|[Aa]ccording to|[Cc]iting) (?:the |an? )?[A-Z][\w&-]+ {TELLS}\b")


OWN_PAPER = {"stock", "stocks", "share", "shares", "scrip", "company", "firm"}       # a company's own share is no thing apart from it, as gold is


class Entities:
    """who one article names, read once from the article itself: a capital counts as a name where a sentence is already running, or where
    no article of the post writes the word small ("Further, the board …", "Profit after tax …" name nobody). `articles`: the post's other
    articles, as evidence only"""

    def __init__(self, source_text, articles=()):
        self.small = set(re.findall(r"(?<![\w-])[a-z]{3,}(?![\w-])", "\n".join([source_text, *map(str, articles)])))
        self.running = {m[1] for m in re.finditer(r"(?<=[a-z,] )([A-Z][a-z]{2,})(?![\w&])", source_text)}
        # "a preferential issue is over ₹100 crore" beside "(IPO)" and "(QIP)": letters for common words name nobody here either, so the
        # sentence goes on about Sebi, who made the rule
        self.letters = {y for t in (source_text, *map(str, articles)) for x in plain_short_forms(t) for y in (x.lower(), x.lower() + "s")}
        self.text = self.plain(source_text)
        m = re.match(r"# (\w{3,})\b", self.text)
        self.matter = m[1].lower() if m and m[1].lower() in self.small and m[1] not in self.running and m[1].lower() not in OWN_PAPER else ""
        self.sentences = self.owners()

    def plain(self, text):
        """the text with small letters where a capital names nobody"""
        text = MONTHS_RUN.sub(lambda m: m[0].lower(), text)
        return CAPITAL.sub(lambda m: m[0].lower() if m[0] not in self.running and m[0].lower() in self.small
                           and not re.match(r"['’]?s? [A-Z]", text[m.end():]) else m[0], text)

    def owners(self):
        """[(sentence, its own names, whom it may go on about)]. A sentence that names nobody, or says "the company" or "its", goes on about
        the ones just named or the one the article is mostly about ("… followed the company's announcement that it had agreed to buy …")"""
        rows = [(x, canon(names(AS_TOLD.sub("", VENUE.sub("", x))), x) - self.letters) for x in SENTENCE.split(self.text) if x.strip()]
        seen = Counter(n for _, own in rows for n in own - PLACES - VENUES)
        most = max(seen.values(), default=0)
        about = {n for n, k in seen.items() if k >= max(3, .6 * most)} | (rows[0][1] if self.text.startswith("# ") else set())
        self.common = (about | {self.matter}) - {""}
        venues = VENUES - about                                # an article about the NSE itself: there the exchange owns its figures
        main = {n for n in rows[0][1] if seen[n] >= .6 * most} if self.text.startswith("# ") else set()
        # "Queries sent to the ministry …": a word that only ever opens a sentence, once, may be no name at all
        sure = {n for n, k in seen.items() if k > 1} | canon(self.running) | canon({w for m in re.finditer(r"(?:[A-Z][\w&.-]+ )+[A-Z][\w&.-]+", self.text) for w in names(m[0])})
        out = []
        for k, (sent, own) in enumerate(rows):
            back = not own - PLACES or REFERS.search(sent)
            last = next((n & sure for _, n in reversed(rows[:k]) if n & sure), set())
            near, room = set(about), NEAR
            for x, n in reversed(rows[:k]):
                near, room = near | n, room - len(x)
                if room < 0:
                    break
            out.append((sent, own, near - venues if back else set(), last or main if not own - PLACES else set()))
        return out

    def subject(self, fact_text):
        """the names a fact opens with; a place counts only when it is all there is"""
        m = SUBJECT.match(fact_text)
        who = canon(names(m[1].strip() + " x"), m[1]) if m else set()
        return who - PLACES or who

    def about(self, who, row):
        return bool(who & (row[1] | row[2])) and not self.sister(who, row) or self.printed(who & self.common, row[0])

    def sister(self, who, row):
        """another company of the same house: "HDFC Bank" is no "HDFC Life", though "Vedanta" may be short for "Vedanta Aluminium"."""
        shared, left = who & row[1], who - row[1] - row[2]
        runs = [canon(names(m[0])) for m in re.finditer(r"[A-Z][\w&.-]+(?: [A-Z][\w&.-]+)+", row[0])]
        runs = [r for r in runs if r & shared]
        return bool(shared and left and runs) and all(r - who for r in runs) and not any(re.search(rf"\b{re.escape(w)}(?!\w| [A-Z])", row[0], re.I) for w in shared)

    @staticmethod
    def printed(who, sent):
        """the sentence has the name in small letters: "the railways", or gold"""
        return any(re.search(rf"(?i)(?<![\w-]){re.escape(w)}s?(?![\w-])", sent) for w in who)

    def other_matter(self, clause, fact_text):
        """the article is about a thing with a small letter ("gold"), the clause names it and the fact does not: under a name carried from
        an earlier sentence, "gold has declined 14%" is not Kitco's fall"""
        return bool(self.matter) and not names(clause) and self.printed({self.matter}, clause) and not self.printed({self.matter}, fact_text)

    def printing(self, num):
        """the sentences that print this number"""
        return [r for r in self.sentences if any(same_number(x[3].replace(",", "").rstrip("."), num) for x in FIG.finditer(ranges(RUPEE.sub("₹", r[0]))))]

    def owns(self, who, fact_text, skip=None):
        """a sentence that prints the fact's first figure is about whoever the fact opens with. A shared country, regulator or partner
        further along let a figure pass under another company's name"""
        figs = read(fact_text, skip)
        at = self.printing(figs[0]["num"]) if who and figs else []
        return not at or any(self.about(who, r) for r in at)

    def told_of(self, who, f, refs, fact_text):
        """the article's figures that say f in a clause naming nobody, inside a sentence about the fact's own subject: "The EBITDA margin
        expanded to 18.2%" is Bajaj Healthcare's, "Kedia … for ₹38.5 crore" is Kedia's although the fact names the seller beside it"""
        first = lambda c: next(iter(WORDS.findall(c.lower())), "")  # noqa: E731    "gold has declined 14%" under Kitco's name: another subject
        who = who or canon(names(VENUE.sub("", f["clause"]))) - PLACES or canon(names(VENUE.sub("", fact_text))) - PLACES          # "The share of the top 50 districts in new NSE registrations …"
        rows = [r[0] for r in self.printing(f["num"]) if who & (r[3] | r[2] & VENUES) & self.common or self.printed(who & self.common, r[0])]
        return [r for r in refs if who and same_number(r["num"], f["num"]) and same_measure(f["clause"], r["clause"])
                and not canon(names(VENUE.sub("", r["clause"]))) - PLACES and first(r["clause"]) in fact_text.lower() and any(r["clause"] in x for x in map(lambda x: ranges(RUPEE.sub("₹", x)), rows))]


@lru_cache(maxsize=64)
def entities(source_text, articles=()):
    return Entities(source_text, articles)


ASIDE = re.compile(r", (?:powered|backed|made|built|supplied|run|designed) by [^,.;\d]{3,60}, ")


def backs(fact_text, source_text, skip=None, articles=()):
    """a source backs a fact when it prints every figure of the fact saying the same thing (sign, unit, currency, direction),
    and names whoever the fact's figure belongs to"""
    fact_text, source_text = str(fact_text or ""), str(source_text or "")
    for short in plain_short_forms(source_text):
        fact_text = re.sub(rf"\b{short}s?\b", short.lower(), fact_text)
    for full, short in short_forms(source_text).items():
        for name in (full, re.sub(r"\s+(?:Limited|Ltd\.?)$", "", full)):       # a post writes "Hindustan Aeronautics", without "Limited"
            fact_text, source_text = fact_text.replace(name, short), source_text.replace(name, short)
    for who in tellers(source_text):
        fact_text = re.sub(rf"\b{re.escape(who)}(?: [A-Z&][\w&-]*)* (?:says|said|estimates|estimated|expects|notes|noted) (?:that )?", "", fact_text)
    # an aside the article prints word for word, ", powered by Cummins engines,", tells nothing apart: with it in, the range behind it
    # read as Cummins's, not the generator maker's whose sentence it is (E-514)
    for aside in ASIDE.findall(fact_text):
        if aside in source_text:
            fact_text, source_text = fact_text.replace(aside, " "), source_text.replace(aside, " ")
    known = entities(lower_openers(source_text, source_text), tuple(map(str, articles)))
    source_text, fact_text = known.text, known.plain(lower_openers(fact_text, source_text))
    figs, who = read(fact_text, skip), known.subject(fact_text)
    if not figs:
        return False
    refs = read(source_text, skip, carry=True)
    for f in figs:
        # "Kedia acquired 9.79 lakh shares in Bajaj Healthcare for ₹38.5 crore": the sum is the fact's own subject's too
        cands = [r for r in match(f, refs, strict=True) if not known.other_matter(r["clause"], fact_text)] or known.told_of(who, f, refs, fact_text)
        if not cands or conflict(f, cands, strict=True):
            return False
    return known.owns(who, fact_text, skip)
