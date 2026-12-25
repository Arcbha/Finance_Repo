"""What a wrong fact looks like: one meaning of a true sentence changed, everything else kept."""
import re
MON = "January February March April May June July August September October November December".split()
DAYS = "Monday Tuesday Wednesday Thursday Friday".split()
FLIP = [("rose", "fell"), ("rises", "falls"), ("rise", "fall"), ("gained", "lost"), ("gains", "losses"), ("jumped", "plunged"), ("climbed", "dropped"),
        ("up", "down"), ("higher", "lower"), ("increased", "decreased"), ("profit", "loss"), ("raised", "cut"), ("above", "below"),
        ("accelerated", "slowed"), ("bought", "sold"), ("buyers", "sellers"), ("widened", "narrowed"), ("stronger", "weaker")]
UNITS = [("crore", "lakh"), ("lakh crore", "crore"), ("billion", "million"), ("trillion", "billion"), ("percentage points", "%"), ("₹", "$"), ("$", "₹"), ("€", "$")]
BASES = [("year-on-year", "quarter-on-quarter"), ("quarter-on-quarter", "year-on-year"), ("year-to-date", "since listing"), ("from a year earlier", "from the previous quarter"),
         ("intraday", "closing"), ("month-on-month", "year-on-year"), ("in 2026", "since listing"), ("a year", "a month"), ("annual", "monthly"), ("weekly", "daily")]
METRIC = [("net profit", "revenue"), ("revenue", "net profit"), ("EBITDA", "net profit"), ("sales", "profit"), ("deposits", "loans"), ("exports", "imports"), ("imports", "exports"),
          ("wholesale", "retail"), ("Retail inflation", "Wholesale inflation"), ("equity", "debt")]
SURE = [(r"\b(?:could|may|might) be\b", "is"), (r"\b(?:is|are) (?:expected|likely|set|scheduled|due) to\b", "will"), (r"\bplans to\b", "will"), (r"\bproposes to\b", "will"), (r"\bproposed\b", "approved"),
        (r"\bestimated (?:at|above|to be)\b", "at"), (r"\b(?:could|may|might)\b", "will"), (r"\bagreed to (buy|sell)\b", r"completed its deal to \1"),
        (r"\bconsider(?: and approve)?\b", "approve"), (r"\bdraft\b", "final"), (r"\bsubject to [^,.;]+", "with no conditions")]
WORDN = [("first", "second"), ("second", "third"), ("third", "fourth"), ("two", "three"), ("three", "four"), ("four", "five")]


def swap(t, a, b, case=False):
    ea = (r"(?<!\w)" if a[0].isalpha() else "") + re.escape(a) + (r"(?!\w)" if a[-1].isalpha() else "")
    m = re.search(ea, t, 0 if case else re.I)
    return None if not m else t[:m.start()] + (b[0].upper() + b[1:] if m[0][0].isupper() else b) + t[m.end():]


def mutants(t, others=()):
    """[(kind, wrong sentence)]; others: names of other companies in the same article"""
    out = []
    nums = [m for m in re.finditer(r"(?<![\w.,])\d[\d,]*(?:\.\d+)?(?![\w.]*\d)", t)]
    for m in nums:
        after, before = t[m.end():m.end() + 14], t[max(0, m.start() - 12):m.start()]
        v = m[0].replace(",", "")
        if re.match(rf"\s*(?:{'|'.join(MON)}|{'|'.join(x[:3] for x in MON)})\b", after) or re.search(rf"(?:{'|'.join(MON)}) $", before):
            d = int(float(v))
            if 1 <= d <= 31 and "." not in v:
                out.append(("wrong day of the month", t[:m.start()] + str(d - 1 if d > 1 else 2) + t[m.end():]))
            continue
        if re.fullmatch(r"20[23]\d", v):
            out.append(("wrong year", t[:m.start()] + str(int(v) - 1) + t[m.end():])); continue
        if re.search(r"(?:FY|Q|H|Nifty |BSE |NSE |Regulation |Section )$", before):
            continue
        dec = len(v.split(".")[1]) if "." in v else 0
        n = f"{float(v) * 1.1 + (1 if not dec else 0):,.{dec}f}"
        out.append(("wrong figure", t[:m.start()] + (n if "," in m[0] else n.replace(",", "")) + t[m.end():]))
    for kind, table in (("wrong direction", FLIP), ("wrong unit or currency", UNITS), ("wrong comparison base", BASES), ("wrong measure", METRIC), ("wrong count in words", WORDN)):
        got = [x for a, b in table if (x := swap(t, a, b))] + ([x for a, b in table if (x := swap(t, b, a))] if kind == "wrong direction" else [])
        out += [(kind, x) for x in got[:2]]
    for i, mo in enumerate(MON):
        if re.search(rf"\b{mo}\b", t) and (mo != "May" or re.search(r"\d May|May \d|in May", t)):
            out.append(("wrong month", re.sub(rf"\b{mo}\b", MON[i - 1], t, count=1)))
    for i, d in enumerate(DAYS):
        if re.search(rf"\b{d}\b", t):
            out.append(("wrong weekday", re.sub(rf"\b{d}\b", DAYS[i - 1], t, count=1)))
    if m := re.search(r"\b([QH])([1-4])(?= ?FY|\b)", t):
        out.append(("wrong quarter", t[:m.start(2)] + str(int(m[2]) % (2 if m[1] == "H" else 4) + 1) + t[m.end(2):]))
    if m := re.search(r"\bFY(?:20)?(\d\d)\b", t):
        out.append(("wrong financial year", t[:m.start(1)] + f"{int(m[1]) - 1:02d}" + t[m.end(1):]))
    for pat, b in SURE:
        if re.search(pat, t):
            out.append(("a plan or estimate told as settled", re.sub(pat, b, t, count=1))); break
    mine = [o for o in others if re.search(rf"\b{re.escape(o)}\b", t)]
    alt = [o for o in others if o not in mine and not any(o in x or x in o for x in mine)]
    if mine and alt:
        out.append(("wrong company", re.sub(rf"\b{re.escape(mine[0])}\b", alt[0], t)))
    return [(k, x) for k, x in out if x != t]
