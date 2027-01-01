#!/usr/bin/env python3
"""engine/status_words.py — what kind of truth a line tells: decided or pending, happened or only reported, the tax or what is taxed, a fact or a forecast (switch 38_deal_words, E-694).

A figure can be right and the sentence wrong: "Frauds of ₹48,379 crore happened in FY26" where that is what banks REPORTED that year, "Investors made ₹1.81 trillion" where that is the
tax on it, "Inflation rose to 6.30%" where economists expect it. Every line is held against the sentences of its own articles that print the same figure, or tell the same act. No model,
no price list of stories: the article's own words decide.

    python3 engine/status_words.py <slug> …"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402
from deal_words import SENT, articles, by_source, own_articles, texts  # noqa: E402

UNIT = r"(?:%|percent|per cent|lakh crore|crore|lakh|trillion|billion|million)"
NUMBER = re.compile(rf"(?:[₹$€£]|\bRs\.? ?|INR ?)?\s?(\d[\d,]*(?:\.\d+)?)(?:(?:\s?(?:-|–|to|and)\s?\d[\d,.]*)(?=\s?{UNIT}))?\s?({UNIT})?")
AHEAD = re.compile(r"(?i)\b(?:project(?:s|ed|ions?)|forecast\w*|expect\w*|estimate[sd]? (?:that|to|at)|(?:is|are) (?:seen|set|likely)|seen [a-z]+ing|likely|sees|may|might|could|would|will|aim\w*|target\w*|plan(?:s|ned|ning)?|hopes?|outlook|potential\w*|eye[sd]?|eyeing)\b")
LOOSE = re.compile(r"(?i)\bpropos\w+|\bup to\b|\bimpl(?:y|ies)\b|\bchance\b|\bodds\b|\bdue\b|\bcomes? up\b|\bupcoming\b|\boffer(?:s|ed|ing)?\b|\bselling\b")          # a line that says itself that it is not over
WAS = re.compile(r"(?i)\b(?:rose|fell|grew|saved|earn(?:s|ed)?|hit|reached|jumped|dropped|slipped|has|have|had|was|were|is|are|made|cut|did|stood|climbed|eased|felt|won|sold|bought|paid|[a-z]{3,}ed)\b")
BASE = re.compile(r"(?i)\b(?:from|against|compared (?:with|to)|up from|down from|versus|than|following|after)\s*(?:about |around |nearly |(?:the |its |a |an )?(?:current |earlier |previous )?)(?:[₹$€£]|Rs\.? ?|INR ?)?\s*$")
CLAUSE = re.compile(r"(?i)(?:, (?:while|but|and|whereas|which|with)\b|; | and (?=(?:is|are|was|were|has|have|had|would|will)\b))")
EVENT = re.compile(r"(?i)\b(?:frauds?|complaints?|incidents?|breaches|thefts?|scams?|accidents?|cases)\b")
REPORTED = re.compile(r"(?i)\breport(?:ed|ing)\b|\bregistered\b|\bfiled\b")
HAPPENED = re.compile(r"(?i)\b(?:occurr\w+|took place|take place|happen\w*|committed|lost|stolen)\b")
TAX = re.compile(r"(?i)\b(?:tax(?:es)?|GST|STT|duty|duties|cess|levy|levies)\b")
TAKEN = re.compile(r"(?i)\b(?:tax|GST|STT|duty|cess|levy)\b(?: [a-z-]+){0,3} (?:collections?|receipts?|revenues?|mop-up)\b|\bcollect(?:ions?|ed)\b")
TAXED = re.compile(r"(?i)\b(?:gains?|gained|profits?|incomes?|earnings|sales|sold|spent|spending|spend|turnover|bought|consumption|imports?|exports?|trades?)\b")
WHO = {"shareholders": r"(?:share)?holders?|investors", "regulator": r"regulators?|regulatory(?! filing)|Sebi|SEBI|RBI|Reserve Bank|CCI|Competition Commission|Irdai|IRDAI", "exchanges": r"(?:stock )?exchanges?|BSE|NSE",
       "tribunal": r"tribunal|NCLT", "board": r"board|directors", "lenders": r"lenders?|creditors", "government": r"government|cabinet|Cabinet|ministry"}
YES = r"(?:approved|cleared|okayed|passed|backed)"
NOD = re.compile(rf"(?i)\b{YES}\b|\b(?:got|received|secured|won|given|gave|granted)\b[^.;]{{0,30}}\b(?:nod|approval|clearance)\b")
NEEDS = re.compile(r"(?i)\bsubject to\b|\bawait\w*|\buntil\b[^.;]{0,30}\bapproval|\b(?:seeks?|sought|seeking|requisite|required|need\w*|yet to|if)\b|\bpropos\w+|\bplans? to\b|\bplanned\b|\bintends?\b|\bwill\b|\bwould\b|\bto (?:acquire|buy|merge|delist|sell|list)\b")
ACTS = {"buying": r"acquir\w+|bought|buy|buys|purchas\w+|t(?:ake|ook|aken) over", "merging": r"merg\w+", "splitting": r"demerg\w+|spun off|split off", "leaving the exchange": r"delist\w*", "listing": r"\blisted\b|\blisting\b|\blist\b|now trades?",
        "selling": r"\bsold\b|\bsell\b|divest\w+"}
DONE = re.compile(r"(?i)(?<!be )(?<!the )(?<!to )(?<!not )\b(?:(?:has|have|had|now) (?:been )?)?(acquired|bought|purchased|taken over|took over|merged|demerged|delisted|listed|sold|divested|completed)\b(?! (?:entity|company|firm|group|unit|by\b))|\bnow trades?\b")


# what is done with an amount: told as done. Each act is proven by its own words only: a balance is no repayment, a nod for an offer is no money raised
MOVES = {"repaid": r"cleared|repaid|settled|retired|paid (?:off|down|back)|paid|wiped out|extinguished|discharged",
         "spent": r"invested|spent|poured|put in|ploughed",
         "raised": r"raised|mobili[sz]ed|garnered", "taken in": r"collected|brought in|received|earned|fetched|pocketed|netted|banked|got|generated",
         "bought": r"bought|acquired|purchased|picked up|took over",
         "sold": r"sold|divested|offloaded",
         "built": r"built|constructed|completed|finished|opened",
         "lent": r"lent|disbursed|provided",
         "paid out": r"distributed|returned|handed (?:out|back)"}
NOT_DONE = r"(?:\b(?:to|be|being|will|would|could|may|might|can|if|once|when|until|unless|not|never|yet|expected|likely|set|due|plan\w*|propos\w+|aim\w*|n[’']t)(?: \w+)? )$"
OBJECT = {"debt": r"debts?|loans?|borrowings?|dues|liabilit\w+|certificates|bonds?", "sales": r"sales|revenues?|turnover", "profit": r"profits?|earnings", "dividend": r"dividends?", "tax": r"tax(?:es)?|GST|duty"}
WHEN = re.compile(r"\bFY ?\d\d\b|\bQ[1-4]\b|\b(?i:first|second|third|fourth) quarter\b|\b20\d\d\b|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b")
NAMED = re.compile(r"\b[A-Z][A-Za-z&]+\b")
NO_NAME = set("The This That These Those It Its They Their In On At By For From And But Yet While After Before Of A An As If When More Less Headline Standfirst Crore Rs INR USD Both All Some".split())


# the nouns an article tells the same thing with
TOLD = {"taken in": r"collections?|revenues?|receipts|raised|mobili[sz]ed|garnered", "raised": r"mobili[sz]ation|fund-?rais\w+|issuances?", "spent": r"expenditure|spending|outlays?|cost", "repaid": r"repayments?", "bought": r"purchases?|acquisition of", "sold": r"sales? of"}


MONTHS = "January February March April May June July August September October November December".split()
MONTH = "|".join(MONTHS)
ORDER = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def spans(t):
    """{"quarter": …, "month": …, "year": …} a text names, so that they can be held against each other. A financial year is the two calendar years it lies in; "July to September" is a quarter"""
    out, x = {"quarter": set(), "month": set(), "year": set(), "fy": set()}, t
    for m in re.finditer(rf"\b({MONTH})(?:\s?(?:-|–|to|through)\s?)({MONTH})\b", x):
        if (MONTHS.index(m[2]) - MONTHS.index(m[1])) % 12 == 2 and MONTHS.index(m[1]) % 3 == 0:
            out["quarter"].add((MONTHS.index(m[1]) // 3 + 3) % 4 + 1)
            x = x.replace(m[0], " ")
    out["quarter"] |= {int(q) for q in re.findall(r"\bQ([1-4])", x)} | {ORDER[q.lower()] for q in re.findall(r"(?i)\b(first|second|third|fourth)[- ]quarter\b", x)} | {(MONTHS.index(m) // 3 + 3) % 4 + 1 for m in re.findall(rf"\b({MONTH})[- ]quarter\b", x)}
    out["month"] = {m[1] for m in re.finditer(rf"\b({MONTH})\b(?![- ]quarter)", x)}
    out["fy"] = {int(y) for y in re.findall(r"FY ?(?:20)?(\d\d)(?!\d)", x)}
    out["year"] = {int(y) for y in re.findall(r"\b(20\d\d)\b(?!-\d)", x)}
    return out


def dated(y, today):
    """"Q1 this financial year" with the year it means, counted from the article's own date (year, month): the quarter beside it still counts, and so does the year (E-702).
    "The previous year" is counted from another year in the text and stays as it is"""
    if not today:
        return y
    year, month = today
    def put(m):
        back = m[1].lower() == "last"
        return f"{m[0]} FY{(year + (month > 3) - back) % 100:02d}" if m[2] else f"{m[0]} {year - back}"
    return re.sub(r"(?i)\b(this|(?:the )?current|last) (?:(financial|fiscal) |calendar )?(?:year|fiscal\b)(?! (?:FY|20)\d)", put, y)


def same_time(x, y, near=""):
    """may what y tells of its period stand for the period line x gives? Each kind is held against its own kind: Q1 FY26 is not Q2 FY26 although both say FY26. A quarter the article gives nowhere
    near is not proven by the year alone"""
    a, b = spans(x), spans(y)
    around_it = spans(near)
    for k in ("quarter", "month", "fy", "year"):
        if a[k] and b[k] and not a[k] & b[k]:
            return False
    if a["quarter"] and not b["quarter"]:
        quarter = {(MONTHS.index(m) // 3 + 3) % 4 + 1 for m in b["month"]}
        if not (quarter or around_it["quarter"]) & a["quarter"]:
            return False
    lies = lambda s: {y for f in s["fy"] for y in (1999 + f, 2000 + f)} or s["year"]  # noqa: E731
    return not lies(a) or not lies(b) or bool(lies(a) & lies(b))


BY = re.compile(r"(?i)\b(?:with|using|from|through|via|out of|by (?:selling|using|issuing)|(?:funded|financed|paid for) (?:by|with|from)|thanks to|because of|due to|on the back of|after|following)\s+"
                r"((?:(?!\b(?:in|on|at|during|for|and|while|but|as|to)\b)[^,;.]){3,70})")
FUNDED = re.compile(r"(?i)^(?P<a>[^.;]{3,60}?) (?:paid for|funded|financed|covered) (?:it|this|that|the (?:repayment|debt|purchase|deal|loans?))\b|\b(?:money|funds|cash|payment|repayment|sum) (?:came|comes|was drawn|were drawn) from (?P<b>[^.;,]{3,60})")
SPENT = re.compile(r"(?i)\b(?:used|uses|using|tapped|tapping|drew on|spent|put) (?P<a>[^,;.]{3,60}?) (?:to|towards?|into)\s*(?:\w+\s*)?$|^(?P<b>[^,;.]{3,60}? (?:money|proceeds|funds|cash|loans?))\s*(?:ha(?:s|ve|d) )?(?:fully |also )?$")          # "used the IPO to clear …", "IPO money cleared …"
USED_TO = re.compile(r"(?i)\b(?:used|tapped|drew on) (?P<by>[^,;.]{3,60}?) to (?P<do>clear|repay|prepay|retire|settle|buy|acquire|raise|invest|pay)\b(?P<rest>(?:[^,;.]|[,.](?=\d))*)")
PAST = {"buy": "bought", "pay": "paid", "repay": "repaid", "prepay": "prepaid", "raise": "raised", "retire": "retired", "acquire": "acquired", "settle": "settled", "clear": "cleared", "invest": "invested"}
CAUSE = re.compile(r"(?i)\b(?:thanks to|because of|due to|on the back of|by (?:selling|using|issuing)|using|with|through|via)\s+([^,;.]{3,70})")
PLAIN = set("money fund funds proceeds proceed cash net amount sum its their the new own help public higher lower more people investors investor".split())


def backed(phrase, y):
    """the article's clause y names the same means: every short name in capitals, and at least half of what else the phrase says"""
    caps = {w for w in re.findall(r"\b[A-Z]{2,}[a-z]?\b", phrase)}
    if any(not re.search(rf"\b{re.escape(w.rstrip('s'))}", y) for w in caps):
        return False
    want = {w for w in claims.stems(phrase) if w not in PLAIN and not re.fullmatch(r"[\d.,]+", w)}
    return not want or 2 * len(want & claims.stems(y)) >= len(want)


KIN = {"repaid": r"repay\w*|debts?|loans?|dues|borrowings?", "bought": r"acqui\w+|purchase\w*|buy\w*|takeover", "spent": r"invest\w*|spend\w*|expan\w+|capex|projects?|plants?|factor\w+", "built": r"build\w*|construct\w+|projects?|plants?|factor\w+", "paid out": r"dividends?|buybacks?"}
NOT = r"(?:\b(?:not|never|no|none|without|rather than|instead of)\b|n[’']t\b)"


def elsewhere(x, act):
    """does a source of money come with a purpose that is not this act: "for a separate acquisition", "to buy a company"?"""
    m = re.search(r"(?i)\b(?:for|to|towards?|into)\b (.*)", x)
    return bool(m) and (bool(re.search(r"(?i)\b(?:separate|another|other|different)\b", m[1])) or any(re.search(rf"(?i)\b(?:{w})\b", m[1]) for k, w in KIN.items() if k != act) and not re.search(rf"(?i)\b(?:{KIN.get(act, 'it')})\b", m[1]))


def funded(c, act):
    """the source that the sentence after the act affirms for that very act; "" when it denies it, plans it or gives it to something else (E-702)"""
    m = FUNDED.search(c)
    if not m or AHEAD.search(c):
        return ""
    if m["b"]:
        return "" if elsewhere(c[m.start("b"):], act) else re.split("(?i)" + NOT, m["b"])[0]
    what = c[m.end("a"):m.end()]          # "funded the purchase" after a repayment is another act
    if act in KIN and re.search(r"\bthe \w+$", what) and not re.search(rf"(?i)\b(?:{KIN[act]}|deal)$", what):
        return ""
    return re.split(r"(?i)\bbut\b", m["a"])[-1] if re.search("(?i)" + NOT + r".*\bbut\b", m["a"]) else "" if re.search("(?i)" + NOT, m["a"]) else m["a"]


def linked(y, done, act=""):
    """the words of the article's sentence y that say what the finished act was done with: "through a QIP", "in its IPO", "the IPO raised …", "₹2,500 crore QIP". A bare mention ("before the IPO",
    "Reliance, which plans an IPO, …", "not with the IPO") is none"""
    out = [y[m.end():m.end() + 80] for m in re.finditer(r"(?i)\b(?:with|using|from|through|via|out of|by|in (?:a|an|its|the|their)|thanks to|because of|due to|on the back of|after|following)\s", y)
           if not re.search(r"(?i)\b(?:not|never|rather than|instead of|and not|without|help)\s*$", y[:m.start()])]
    out = [re.split(r"(?i)\b(?:before|ahead of|and not|but not|not|rather than|instead of|while|whereas|which|who|despite|without)\b|[;,](?!\d)", w)[0] for w in out]
    out = [w for w in out if not elsewhere(w, act)]
    out += [m[1] for m in re.finditer(rf"(?i)(?:^|, |\band )([^,;]{{3,60}}?) (?:ha(?:s|ve|d) )?(?:{done})\b", y)] + re.findall(r"(?i)(?:crore|lakh|illion) ((?:[\w-]+ ?){1,4})", y)
    return " · ".join(re.sub(r"(?i)\b(?:before|ahead of|despite|without|not)\b.*", "", w) for w in out)


def plainly(x):
    """"used the IPO to clear ₹8,800 crore of debt" says both that it was cleared and with what: read as "cleared ₹8,800 crore of debt with the IPO"."""
    return USED_TO.sub(lambda m: f"{PAST[m['do'].lower()]}{m['rest'].rstrip()} with {m['by']}", x)


def means(x, lead=""):
    """what a line says an act was done with, through or because of, after its verb (x) or before it (lead); a date or another amount is none"""
    first = [m["a"] or m["b"] for m in SPENT.finditer(lead)] or [m[1] for m in CAUSE.finditer(lead)]
    return [w.strip() for w in first if not WHEN.match(w.strip()) and not re.match(r"[₹$€£\d]", w.strip())] + [m[1].strip() for m in BY.finditer(x) if not WHEN.match(m[1].strip()) and not re.match(r"(?:about |around )?[₹$€£\d]", m[1].strip()) and re.search(r"[a-z]{3}|[A-Z]{2}", m[1])]


def names(x, article=""):
    """who a line speaks of. A word that is only capital because it opens the sentence ("Insurers raised …") is a name when the article writes it so in mid-sentence too"""
    return {re.sub(r"(?:'s|’s|s)$", "", m[0]).lower() for m in NAMED.finditer(x) if m[0] not in NO_NAME and not WHEN.fullmatch(m[0])
            and (re.search(r"[a-z0-9,] $", x[:m.start()]) or re.search(rf"[a-z,] {re.escape(re.sub('s$', '', m[0]))}", article))}


def proven(done, f, act, x, y, before="", after="", who=frozenset(), period=True):
    """does the article's sentence y tell this act as done, by the same one, of the same thing and in the same period as line x? before, after: the sentences y may lean on ("The company …")"""
    if forecast(y, f):
        return False
    at, last = next(i for g, i in figures(y) if g == f), lambda i: max((j for _, j in figures(y) if j < i), default=-1)  # noqa: E731
    if act == "sold" and re.search(PAPER, x) and re.search(PAPER + r"|\b(?:QIP|IPO)\b", y):
        done += "|raised|raises|issued|allotted"          # a company that raises money with a share issue sells shares
    told = [m for m in re.finditer(rf"(?i)\b(?:{done}{'|' + TOLD[act] if act in TOLD else ''})\b", y)          # "₹10,000 crore, including ₹2,500 crore already invested" proves the second sum alone
            if not re.search("(?i)" + NOT_DONE, y[:m.start()]) and (m.start() < at or last(m.start()) == at)]
    if not told and re.match(r"(?:The|That|This) (?:amount|total|sum|figure)\b", y):          # "The amount of ₹1.93 lakh crore …" stands on the sentence before it
        told = [m for m in re.finditer(rf"(?i)\b(?:{done}{'|' + TOLD[act] if act in TOLD else ''})\b", before) if not re.search("(?i)" + NOT_DONE, before[:m.start()]) and not AHEAD.search(before)]
        if act in TOLD and {g for g, _ in figures(after)} & {g for g, _ in figures(y)}:          # or on the one after it, which names the sum it goes on about
            told += re.findall(rf"(?i)\b(?:{TOLD[act]})\b", after)
    if not told:
        return False
    theirs = names(y, f"{before} {y} {after}")
    if who and theirs and not who & theirs and not any(re.search(rf"(?i)\b{re.escape(w)}", y) for w in who) and not (re.match(r"(?i)(?:the|it|its|they)\b", y) and any(re.search(rf"(?i)\b{re.escape(w)}", before) for w in who)):
        return False
    kinds = lambda t: {k for k, w in OBJECT.items() if re.search(rf"(?i)\b(?:{w})\b", t)}  # noqa: E731
    if kinds(x) and kinds(y) and not kinds(x) & kinds(y):
        return False
    clause, i = around(y, at)
    first = next((k for _, k in figures(clause) if k > i), len(clause))
    if not period:
        return True
    period = clause[i:first] if any(spans(clause[i:first]).values()) else clause if any(spans(clause).values()) else y          # "₹5 crore in Q1 FY26 and ₹8 crore in Q2 FY26": each sum its own
    return same_time(x, period, f"{before} {y} {after}")


def of_moves(x, top, said):
    """an amount told as repaid, spent, raised, bought … that no sentence of the article tells as that. Every sentence with the amount is asked, in any order: one that only gives a balance
    neither proves nor excuses it → [why]"""
    today = next(((int(m[1]), int(m[2])) for y in said if (m := re.search(r"\b(20\d\d)-(\d\d)-\d\d", y))), None)
    line, x, top, said = x, *(dated(plainly(y), today) for y in (x, top)), [dated(plainly(y), today) for y in said]          # the writer is shown the words as written
    out, whole = [], " ".join(said)
    who = names(x, whole) or names(top, whole)
    sums = lambda t: [(f, i) for f, i in figures(t) if re.search(r"crore|lakh|illion", unit_of(f))]  # noqa: E731
    here = sums(x)
    if not here and x.rstrip(".") in top and any(re.search(rf"(?i)\b(?:{w})\b", x) for w in OBJECT.values()) and len(sums(top)) == 1:          # "… has cleared its debt." and then "The amount was ₹8,800 crore."
        here = [(sums(top)[0][0], None)]
    for f, at in here or figures(x):
        part, place = (x, 10 ** 6) if at is None else around(x, at)
        after = [i for _, i in figures(part) if i > place]
        if not re.search(r"crore|lakh|illion", unit_of(f)):          # a share or a price is no sum of money that somebody moved
            continue
        for act, done in MOVES.items():
            m = next((m for m in re.finditer(rf"(?i)\b(?:{done})\b", part) if not re.search("(?i)" + NOT_DONE, part[:m.start()]) and (m.start() < place or not any(i < m.start() for i in after))), None)
            if not m or "?" in x or AHEAD.search(part) or re.search(r"(?i)\bpropos\w+|\bagreed\b", part):
                continue
            homes = [(y, said[i - 1] if i else "", said[i + 1] if i + 1 < len(said) else "") for i, y in enumerate(said) if any(g == f for g, _ in figures(y))]
            proofs = [(y, b, c) for y, b, c in homes if proven(done, f, act, x, y, b, c, who)]
            told = [*means(part[m.end():], part[:m.start()]), *([] if at is None else [m2["a"] or m2["b"] for y in SENT.split(top) if y.rstrip(".") != x.rstrip(".") and (m2 := FUNDED.search(y))])]
            for phrase in told if proofs else ():          # that it was done is told; with what, only where the same finished act says so. "The IPO is expected to pay for it" is no proof (E-700)
                if not any(backed(phrase, linked(around(y, next(i for g, i in figures(y) if g == f))[0], f'{done}|{TOLD.get(act, done)}', act)) or (src := funded(c, act)) and backed(phrase, src) for y, b, c in proofs):
                    out.append(f"“{line[:70]}”: the article says that {f} was {m[0].lower()}, and not that it was done with or through “{phrase[:40]}”")
            if act == "repaid" and (g := GOT.search(x)) and g[0].endswith("paid"):          # "The company was paid ₹90 crore" is money it got, and of_receivers() reads that
                continue
            got = CAME_IN.search(x) if act == "taken in" else None          # "It issued shares worth ₹90 crore. The fund received the shares and it received the money.": the next sentence says who got which
            if got and any(claims.stems(got["to"]) & claims.stems(w) for _, b, c in homes for y in (b, c) for w in receivers(y, passed(CAME_IN, got, x) == "shares")):
                continue
            if homes and not proofs:
                if any(proven(done, f, act, x, y, b, c, who, period=False) for y, b, c in homes):
                    out.append(f"“{line[:70]}”: the article says that {f} was {m[0].lower()}, and in another period: give the one it gives")
                    break
                out.append(f"“{line[:70]}”: the article gives {f}, and nowhere says that it was {m[0].lower()}: say what the article says of it")
                break
    return out


def figures(text):
    """[(value with its unit, where it starts)]; "8-9%" gives 8% and 9%, the currency's sign is left out"""
    out = []
    for m in NUMBER.finditer(text):
        unit = {"percent": "%", "per cent": "%"}.get((m[2] or "").lower(), (m[2] or "").lower())
        out.append((m[1].replace(",", "").rstrip(".") + unit, m.start()))
        for x in re.finditer(r"\d[\d,]*(?:\.\d+)?", m[0][m.end(1) - m.start():]):
            out.append((x[0].replace(",", "") + unit, m.start()))
    return [(f, i) for f, i in out if unit_of(f) or len(f) > 3 and not re.fullmatch(r"(?:19|20)\d\d", f)]                       # a bare small number is anything


def unit_of(f):
    return re.sub(r"[\d.]", "", f)


def around(text, i):
    """the clause a figure stands in, and the figure's place in it"""
    at = 0
    for m in CLAUSE.finditer(text):
        if m.start() >= i:
            return text[at:m.start()], i - at
        at = m.start()
    return text[at:], i - at


def forecast(home, f):
    """True: the article tells this figure as to come; False: as a fact"""
    home = re.sub(r", (?:which|who)\b[^,\d]*,", "", home)          # "Reliance, which plans the Jio IPO, cleared …": the plan is not of the act
    if re.match(r"(?:#|Headline:)", home) and re.search(r" to [a-z]{3,}", home):          # "CEPA to open Rs 4.65 lakh crore market"
        return True
    for g, i in figures(home):
        if g == f:
            part, j = around(home, i)
            return bool(AHEAD.search(part[:j]) or re.search(r"(?i)^\W*[\d.,]*\W*(?:[a-z]+ )?(?:is |are )?(?:forecast|projected|expected)\b", part[j:j + 40])) and not BASE.search(re.sub(r"\d[\d.,]*\s?(?:-|–|to)\s?$", "", part[:j]))
    return False


def nearest(home, f, *kinds):
    """which of the words stands nearest to the figure in its sentence"""
    i = next((i for g, i in figures(home) if g == f), 0)
    far = [min((abs(m.start() - i) for m in k.finditer(home)), default=9999) for k in kinds]
    return far.index(min(far)) if min(far) < 9999 else None


def lines(s):
    """[(sentence, what else the reader has with it)]: the headline and its second line together, a row with both"""
    top = f"{s.get('title') or s.get('heading') or ''}. {s.get('dek') or s.get('sub') or ''}"
    out = [(" ".join(str(r.get(c) or "") for c in ("name", "value", "change")), top) for r in s.get("rows") or [] if isinstance(r, dict)]
    return out + [(x, top) for k, _, t in texts(s) if k != "rows" for x in SENT.split(t)]


def of_figures(x, top, said):
    """what is wrong with the kind of truth of a line's figures → [why]"""
    out = []
    for f, at in figures(x):
        homes = [y for y in said if any(g == f for g, _ in figures(y))]
        if not homes:
            continue
        share = {y: len(claims.stems(f"{x} {top}") & claims.stems(y)) for y in homes}
        near = [y for y in homes if share[y] >= max(share.values()) - (max(share.values()) > 3)]          # the same number may stand elsewhere, of something else
        if all(forecast(y, f) and STANDS.search(y[:next(i for g, i in figures(y) if g == f)]) for y in near) and not any(re.search(rf"(?i)\b(?:{d})\b", x) for d in MOVES.values()):
            continue          # "is expected to clear its ₹8,800 crore debt": the clearing is to come, the debt is there
        ahead = [forecast(y, f) for y in near]
        ahead += [False] * any(share[y] >= 3 and not forecast(y, f) for y in homes)
        yes = (m := NOD.search(x)) and re.search(rf"(?i)\b(?:{'|'.join(WHO.values())})\b", x[:m.start()])          # a yes is given to what is still to come; whether it was given is of_acts' question
        if all(ahead) and not yes and not AHEAD.search(x) and not LOOSE.search(x) and (WAS.search(x) or not AHEAD.search(top)):
            out.append(f"“{x[:70]}”: {f} is a forecast in the article: say who expects it, or could")
        if not any(ahead) and re.search(r"(?i)\b(?:will|is expected to|are expected to|is likely to|could|may) (?:be|reach|hit|rise to|fall to|touch) (?:about |around )?\W{0,2}$", x[:at]):
            out.append(f"“{x[:70]}”: {f} is a fact in the article, not something to come")
        if EVENT.search(x + top) and all(EVENT.search(y) for y in near):
            kinds = {nearest(y, f, REPORTED, HAPPENED) for y in near} - {None}
            if kinds == {0} and HAPPENED.search(x) and not REPORTED.search(x):
                out.append(f"“{x[:70]}”: {f} is what was reported then, not what happened then")
            if kinds == {1} and REPORTED.search(x) and not HAPPENED.search(x):
                out.append(f"“{x[:70]}”: {f} is what happened then, not what was reported then")
        if all(TAKEN.search(y) for y in near) and not TAX.search(x) and not re.search(r"(?i)\bcollect", x) and (TAXED.search(x) or not TAX.search(top)):
            out.append(f"“{x[:70]}”: {f} is the tax collected, not what was taxed")
    return out


def gave(y, names):
    """the article's sentence says that this body gave its yes: it stands before the verb, or after "by" or "from" """
    if re.search(r"(?i)\ball (?:the )?(?:necessary |required |requisite |regulatory |remaining |pending )*(?:approvals|clearances) (?:were|have been|had been|are) (?:now )?(?:received|obtained|secured|granted|given|in place)\b", y):
        return True                                           # "after all approvals were received" names nobody and leaves nobody out
    return not re.search(r"(?i)\bsubject to\b|\bseek|\bsought\b|\buntil\b", y) and any(
        re.search(rf"(?i)\b(?:{names})\b", y[max(0, m.start() - 70):m.start()]) or re.search(rf"(?i)\b(?:by|from)\b[^.;]{{0,40}}\b(?:{names})\b", y[m.start():m.end() + 60]) for m in NOD.finditer(y))


def of_acts(x, top, said):
    """an approval or a deal told as done that the article still has to come → [why]"""
    if NEEDS.search(x) or re.search(r"(?i)\bstill\b|\bnot\b|\?", x):
        return []
    out = []
    if NOD.search(x):
        for who, names in WHO.items():
            if re.search(rf"(?i)\b(?:{names})\b(?: [a-z]+){{0,4}}? {YES}\b|\b{YES} by (?:[a-z]+ ){{0,2}}(?:{names})\b", x) and not any(gave(y, names) for y in said):
                due = any(NEEDS.search(y) and re.search(r"(?i)\bapprov\w+|\bnod\b|\bclearance\b", y) for y in said)
                out.append(f"“{x[:70]}”: " + (f"the article has that approval still to come ({who})" if due else f"the article tells of no such approval ({who})"))
    if (m := DONE.search(x)) and not re.search(r"(?i)\b(?:shares?|stakes?|units|those|stocks?) $", x[:m.start()]):
        for act, words in ACTS.items():
            if not re.search(rf"(?i){words}", m[0]):
                continue
            same = [y for y in said if re.search(rf"(?i){words}", y) and len(claims.stems(x) & claims.stems(y)) >= 2]
            told = [y for y in same if any(re.search(rf"(?i){words}", d[0]) for d in DONE.finditer(y)) and not re.search(r"(?i)\bif\b|\bonce\b|\bwould\b", y)
                    and (not figures(x) or {f for f, _ in figures(x)} & {f for f, _ in figures(y)})]
            deal = [y for y in said if re.search(rf"(?i)\bthe (?:proposed |planned |voluntary )*(?:{words})", y)]          # "The merger is subject to approvals …" names nobody
            if not told and any(NEEDS.search(y) for y in same + deal):
                out.append(f"“{x[:70]}”: the article has this only as planned, it still needs its approvals")
    return out


STANDS = re.compile(r"(?i)\b(?:clear|repay|prepay|settle|retire|pay (?:off|back|down)|cut|reduce) (?:its|their|the)(?: [a-z-]+){0,2} \W{0,2}(?:Rs\.? ?)?$")
# who can get money: {who a line names: (whom the article must name as the receiver, what of the act itself says so, the same for shares)}. A bank is a lender and a creditor, a creditor need not be a bank (E-703)
HOLD = r"dividends?|buybacks?|offers? for sale|OFS|selling|sellers?|(?:share|stake) sales?"
ROLES = {r"banks?|bankers?": (r"banks?|bankers?", "", ""), r"lenders?|creditors?": (r"lenders?|creditors?|banks?|bankers?|NBFCs?|bondholders?", r"loans?|debts?|borrowings?|dues", ""),
         r"bondholders?|debenture holders?": (r"bondholders?|debenture holders?", r"bonds?|debentures?", ""), r"shareholders?|stockholders?": (r"(?:share|stock)holders?", HOLD, "bonus|rights"),
         r"institutions?|(?:mutual )?funds?": (r"institution\w*|(?:mutual |foreign )?funds?|FPIs?|FIIs?", "", r"QIP|placements?|institution\w*"),
         r"investors?": (r"investors?|(?:share|stock|unit|bond)holders?|funds?|FPIs?|FIIs?|institutions?|promoters?", HOLD, r"QIP|IPO|placements?|public issue|bonus|rights"),
         r"suppliers?|vendors?": (r"suppliers?|vendors?", "", ""), r"employees?|workers?|staff": (r"employees?|workers?|staff|workforce", r"wages?|salar\w+", "ESOPs?"),
         r"customers?|buyers?|consumers?|users?|clients?": (r"customers?|buyers?|consumers?|users?|clients?|subscribers?", r"refunds?", ""), r"founders?|promoters?": (r"founders?|promoters?", "", ""),
         r"owners?|holders?|sellers?": (r"owners?|(?:share|stock|unit)?holders?|sellers?|promoters?|founders?|investors?", HOLD, "bonus|rights|split"), r"farmers?": (r"farmers?|growers?", "", ""),
         r"government|centre|exchequer|treasury|taxman": (r"government|centre|exchequer|treasury|taxman|ministry|department", r"tax\w*|disinvestment", ""), r"compan(?:y|ies)|firms?|issuers?": (r"compan(?:y|ies)|firms?|issuers?", r"fresh issues?|new shares|proceeds|raised?", ""), r"insurers?": (r"insurers?|insurance compan\w+", "premiums?", ""),
         r"victims?|families|claimants?": (r"victims?|famil\w+|claimants?|kin", r"compensation", ""), r"partners?|contractors?|landlords?|dealers?|brokers?|exporters?|importers?|states?": (None, "", "")}
ROLE = "|".join(ROLES)
STOPS = r"(?=[.,;:!?]|$| \W?\d| (?:in|on|at|for|after|before|by|as|and|with|that|who|when|from|over|while|but|because|first|instead|too)\b)"
TO = re.compile(rf"(?i)\b(?:went|goes|flow(?:ed|s)|(?:was|were|been|is|are) (?:paid|handed|given|returned|sent|transferred|sold|issued|allotted|lent))(?: out| back| straight| mostly| mainly| all| largely)* to (?P<to>[^.,;:]{{3,60}}?){STOPS}")
PAID_WHOM = re.compile(rf"(?i)\b(?:paid|repaid|pays?|repays?|compensated|reimbursed|refunded|handed|gave)(?: off| back| out)?(?: to)? (?P<to>(?:(?:its|the|their|his|her|some|all|many|most|other|[a-z]+) ){{0,3}}(?:{ROLE})){STOPS}")
GOT = re.compile(rf"(?i)^(?P<to>(?:[a-z'’]+ ){{0,3}}(?:{ROLE})) (?:have |has |had |already |also )*(?:(?:were|was|been) (?:paid|repaid)\b|(?:got|received|pocketed|collected)\b(?=[^.;]*(?:₹|\bmoney\b|\bcash\b|\bpayments?\b|\bproceeds\b|\bfunds\b|\bamount\b|\bcrore\b|\bsum\b|\bshares?\b|\bstakes?\b|\bunits\b|\bbonds\b)))")
VAGUE = set("its the their his her some all many most other large big small new own old existing former various several two three few these those a an of current present selling earlier people everyone those".split())


def evidence(s, x, said, who):
    """the article's sentences that speak of the act this slide tells: those with one of its amounts and the ones beside them, never one about another company. All of them where the slide has no amount"""
    if s.get("title"):          # a cover speaks of the whole story
        return said
    whole = " ".join(said)
    sums = {f for y in [x, *(z for _, _, z in texts(s))] for f, _ in figures(y) if re.search(r"crore|lakh|illion", unit_of(f))}
    at = {i for i, y in enumerate(said) if sums & {f for f, _ in figures(y)}}
    near = sorted({j for i in at for j in (i - 1, i, i + 1) if 0 <= j < len(said)}) if at else range(len(said))
    ours = lambda y: not (them := {w for w in names(y, whole) if not re.search(ROLE, w)}) or not who or bool(who & them) or any(re.search(rf"(?i)\b{re.escape(w)}", y) for w in who)  # noqa: E731
    return [said[j] for j in near if j in at or ours(said[j]) or re.match(r"(?:The|It|Its|They|Their|This|That)\b", said[j])]


OVER_TO = re.compile(r"(?i)\b(?:paid|repaid|handed|given|gave|went|goes?|flow\w*|returned|sent|transferred|sold|issued|allotted|allocated|distributed|disbursed|credited|made|payments?|repayments?|payouts?|transfers?|sale|dividends?)\b"
                     r"(?P<mid>(?:(?!\b(?:by|from|via|through|confirm\w*|process\w*|said|says)\b)[^;,]|,(?=\d)){0,70}?) (?:to|among(?:st)?) (?P<to>[^.;,]{2,60})")
OWED = re.compile(r"(?i)\b(?:repaid|paid(?: off| back)?|compensated|reimbursed|refunded|cleared|settled|retired) (?P<to>[^\d₹$;,.]{3,40})")
OF_WHAT = re.compile(r"(?i)\b(?:repaid|paid(?: off| back)?|cleared|settled|retired|repayments?)\b[^.;,]{0,30}?(?:[\d.,]+)? ?(?:crore|lakh|million|billion)? (?:of|in|on) (?P<to>[^.;,]{3,50})")
CAME_IN = re.compile(r"(?i)(?P<to>[^.;,]{2,60}?) (?:has |have |had |already |also |now )*(?:(?:were|was|been) (?:paid|repaid|reimbursed|compensated)\b|(?:received|got|gets?|pocketed|collected)\b(?! (?:confirmation|notice|word|instructions?|orders?|approval|requests?))"
                     r"(?=(?:(?!\b(?:and|but|while|as)\b)[^.;]){0,40}(?:₹|Rs\b|\bmoney\b|\bcash\b|\bpayments?\b(?! (?:orders?|instructions?|requests?|advice))|\bproceeds\b|\bfunds\b|\bamount\b|\bsum\b|\bshares?\b|\bstakes?\b|\bunits\b|\bbonds\b|\bdues\b)))")
TAKEN_BY = re.compile(r"(?i)\b(?:received|collected|pocketed) by (?P<to>[^.;,]{2,50})")
OTHER_SUM = re.compile(r"(?i)\b(?:separate|separately|another|other|different|fees?|charges?|interest)\b")




COIN = r"(?i)₹|\bRs\b|\b(?:money|cash|payments?|repayments?|payouts?|proceeds|amount|sum|dues|dividends?|refunds?|crore|lakh|funds)\b"
PAPER = r"(?i)\b(?:shares?|stakes?|stock|units?|bonds?|debentures?|equity)\b"


def thing(text):
    """what is handed over in these words: "shares", "money", or None where they name neither or both without saying which. "₹2,500 crore of shares" and "shares worth ₹2,500 crore" are shares, "₹90 crore for
    the shares" is money"""
    paper, coin = re.search(PAPER, text), re.search(COIN, text)
    if paper and coin:
        if re.search(r"(?i)\b(?:crore|lakh|million|billion|amount|worth|value) (?:of|worth of|in) (?:[a-z]+ ){0,3}?" + PAPER[4:], text) or re.search(PAPER + r" (?:worth|valued|of|issue|for) [^.;]{0,20}?(?:₹|Rs|crore)", text) and not re.search(r"(?i)\b(?:money|cash|proceeds)\b", text):
            return "shares"
        return "money" if re.search(r"(?i)(?:₹|crore|lakh|money|cash|payment|proceeds|amount|sum)\W*(?:[a-z]+ ){0,2}(?:for|from|against)\b[^.;]*?" + PAPER[4:], text) else None
    return "shares" if paper else "money" if coin else None


def nearest_thing(text):
    """thing() of the last clause that names one: "sold the shares, and the money went to …" is about the money"""
    return next((g for c in reversed(re.split(r"(?i)[;.]|,(?!\d)|\b(?:and|while|but|which|that)\b", text)) if (g := thing(c))), None)


def receivers(y, shares=False, past=True):
    """the words of the article's sentence y that name who got the money, or the shares: "paid to X", "repaid X", "₹500 crore of X loans", "X received the money", "received by X". What was handed over is read
    from the same clause, and a sentence that does not tell which of the two it was proves neither (E-705). Who confirmed, processed or arranged a payment is none of them, nor one who will get it only
    later (E-704)"""
    out = []
    for k in (OVER_TO, OWED, OF_WHAT, CAME_IN, TAKEN_BY):
        for m in k.finditer(y):
            lead = y[max(0, m.start() - 40):m.start()]
            if re.search("(?i)" + NOT + r"\W*(?:\w+\W+){0,3}$", lead) or re.search("(?i)" + NOT, m[0].split(m["to"])[0]) or past and (AHEAD.search(lead) or re.search(r"(?i)\b(?:to|be)\W*$", lead)):
                continue
            if k is OVER_TO and re.search(r"(?i)\b(?:notice|letters?|cop(?:y|ies)|documents?|reports?|details|questions?)\b", m["mid"]):
                continue          # "gave notice to its banks"
            if (k is OVER_TO and thing(m[0][:m.start("to") - m.start()]) or passed(k, m, y)) != ("shares" if shares else "money"):
                continue
            who = m["to"] if k is not CAME_IN else re.split(r"(?i)\b(?:said|says?|confirmed|that|whose|which|and|while|as)\b", m["to"])[-1]
            if k is CAME_IN and not who.strip():          # "The fund paid cash and got the shares"
                who = re.split(r"(?i)\b(?:paid|gave|sold|bought|sent|took|handed)\b", m["to"])[0]
            who = re.split(r"(?i)\b(?:by|from|via|through|after|before|when|while|as|for|in|on|at|and(?! (?:(?:its|the|other|some|their) )*(?:" + ROLE + r")\b)|instead|rather|not)\b", who)[0]
            if who.strip() and not re.search(r"(?i)\b(?:fees?|charges?|guarantees?|accounts?)\b", who):
                out.append(who.strip())
    return out


def passed(k, m, y):
    """what went from hand to hand in this match of one of the patterns"""
    if k in (OWED, OF_WHAT, PAID_WHOM) and not re.match(r"(?i)(?:gave|handed)\b", m[0]) or re.search(r"(?i)\b(?:paid|repaid|reimbursed|compensated)$", m[0]):
        return thing(y[m.end():m.end() + 40]) if re.search(r"(?i)\bpaid\W+in (?:shares|stock)", y[m.start():m.end() + 20]) else "money"
    if k in (CAME_IN, GOT, PAID_WHOM):
        said = re.split(r"(?i)[.;]|\b(?:and|but|while|as)\b", y[m.end():])[0]
        return next((g for c in re.split(r",(?!\d)", said) if (g := thing(c))), None)          # "received the shares, worth ₹90 crore": the first thing named is the one
    if k is TAKEN_BY:
        return nearest_thing(y[:m.start()])
    if re.match(r"(?i)(?:sold|issued|allotted|allocated)\b", m[0]) or re.search(r"(?i)\b(?:sold|issued|allotted|allocated)\b[^.;,]* to", m[0]):
        return nearest_thing(y[:m.start("to")]) if re.search(COIN + "|" + PAPER[4:], y[:m.start("to")]) else "shares"
    return nearest_thing(y[:m.start("to")])


def of_receivers(s, x, top, said):
    """who a line says got the money, and the article does not: "The money went to its banks" where it only tells that ₹500 crore was repaid, or that its bankers confirmed it (E-703, E-704) → [why]"""
    if "?" in x or re.search(r"(?i)\b(?:not|may|might|could|would|will|if)\b", x):
        return []
    out, whole = [], " ".join(said)
    mine = {f for y in [x, *(z for _, _, z in texts(s))] for f, _ in figures(y)}
    by = [m for m in [*TAKEN_BY.finditer(x), *OVER_TO.finditer(x)] if re.search(rf"(?i)\b(?:{ROLE})$", m["to"].strip()) and not re.search(r"(?i)\b(?:to|will|be)\W*$", x[:m.start()])]
    seen = set()
    for m in [*TO.finditer(x), *PAID_WHOM.finditer(x), *GOT.finditer(x), *by]:
        phrase = m["to"].strip()
        if re.match(r"(?i)(?:about |around |a |just )?[\W\d]*\d", phrase) or re.match(r"(?i)(?:zero|work|market|court|waste|plan|sleep)\b", phrase):
            continue
        if m.re is TO and not re.search(r"(?i)\b(?:money|cash|funds?|payments?|repayments?|proceeds|amount|sum|dividends?|refunds?|crore|lakh|half|rest|most|all|it|this|that|paid)\b|₹|" + PAPER[4:], x[:m.start("to")]):
            continue          # "The confidential filing went to the market regulator" is no money
        if m.start("to") in seen:
            continue
        seen.add(m.start("to"))
        shares, past = (passed(m.re, m, x) or nearest_thing(top)) == "shares", not re.search(r"(?i)\b(?:goes|gets?|is|are|pays?)\b", m[0])
        home = evidence(s, x, said, names(x, whole) | names(top, whole))
        same = [y for y in home if not (OTHER_SUM.search(y) and not OTHER_SUM.search(x) and not mine & {f for f, _ in figures(y)})]          # "It also paid a separate fee of ₹2 crore to its banks"
        near, got = " ".join(home), " · ".join(w for y in same for w in receivers(y, shares, past))
        role = next((k for k in ROLES if re.search(rf"(?i)\b(?:{k})$", phrase)), None)
        who, act, goods = ROLES[role] if role else (None, "", "")
        act, goods = ("", goods) if shares else (act, "")
        rest = [w for w in re.findall(r"[A-Za-z][\w-]+", re.sub(rf"(?i)\b(?:{role})$", "", phrase) if role else phrase) if w.lower() not in VAGUE]
        said_so = bool(role) and (role.startswith("compan") and not shares and bool(re.search(r"(?i)\b(?:fresh issue|new shares)\b", x)) or bool(re.search(rf"(?i)\b(?:{who or re.escape(phrase.split()[-1].rstrip('s')) + 's?'})\b", got)) or any(k and re.search(rf"(?i)\b(?:{k})\b", near) for k in (act, goods)))
        if not (said_so and all(claims.stems(w) <= claims.stems(near) for w in rest) if role else claims.stems(" ".join(rest)) <= claims.stems(got)):
            out.append(f"“{x[:70]}”: the article does not say that it went to “{phrase[:40]}”: leave out who got it")
    return out


BARE = {"repaid": r"clear|repay|prepay|settle|retire|pay (?:off|back|down)", "bought": r"buy|acquire|purchase|take over", "raised": r"raise|mobili[sz]e", "sold": r"sell|divest|offload", "spent": r"invest|spend", "built": r"build|construct|open|complete"}
YET = r"(?:may|might|could|will|to) (?:soon |now |also |fully |then )*(?:{})\b(?P<what>[^.,;]*)"


def of_overtaken(x, top, said):
    """a line that still expects what the article tells as finished: "Reliance may clear its debt" over "cleared ₹8,800 crore of debt". One that speaks of more, of something else or of a sum the
    article does not yet tell as done stays (E-703) → [why]"""
    if "?" in x or re.search(r"(?i)\b(?:more|further|another|rest|remaining|next|again|was|were|had)\b", x):
        return []
    out, caps = [], lambda z: {w for w in NAMED.findall(z) if w not in NO_NAME and not WHEN.fullmatch(w)}  # noqa: E731
    who = caps(x) or caps(top)
    drop = claims.stems("entire whole full all total money crore lakh rupees with")
    for act, bare in BARE.items():
        m = re.search(r"(?i)\b" + YET.format(bare), x)
        what = claims.stems(re.split(r"(?i)\b(?:with|using|in|by|from|through|on|at|for|via)\b", re.sub(r"[₹$]?\d[\d.,]*", " ", m["what"]))[0]) - drop if m else set()
        if not what:
            continue
        same = [y for y in said if 2 * len(what & claims.stems(y)) > len(what) and (not who or who & caps(y) or re.match(r"(?:The|It|Its|They)\b", y))]
        due = [y for y in same if re.search(r"(?i)\b" + YET.format(bare), y) and AHEAD.search(y)]
        done = [y for y in same if not LOOSE.search(y) and re.search(rf"(?i)\b(?:{MOVES[act]})\b", y) and any(proven(MOVES[act], f, act, "", y) for f, _ in figures(y) if re.search(r"crore|lakh|illion", unit_of(f)))]
        paid = {f for y in done for f, _ in figures(y)}
        if done and all({f for f, _ in figures(y)} & paid for y in due):
            out.append(f"“{x[:70]}”: the article tells this as done: “{done[0][:80]}”")
    return out


def told(s, sources, pack=None, by=None):
    """the sentences of the articles this slide cites"""
    return [" ".join(y.split()) for t in own_articles(s, sources, pack, by) for z in t.split("\n") for y in SENT.split(re.sub(r"([.!?][”\"])(?=[A-Z])", r"\1 ", z).replace(".” ", "”. ")) if y.strip()]


def of_events(spec, sources, pack=None, by=None):
    """[(slide, what is wrong)]: who is said to have got the money, and what is still expected although it is done"""
    return list(dict.fromkeys((n, w) for n, s in enumerate(spec.get("slides") or [], 1) if s for said in [told(s, sources, pack, by)] for x, top in lines(s)
                              for w in of_receivers(s, x, top, said) + of_overtaken(x, top, said)))


def faults(spec, sources, pack=None, by=None):
    """[(slide, what is wrong)] over every slide, the cover and the follow slide too"""
    out = []
    for n, s in enumerate(spec.get("slides") or [], 1):
        said = told(s, sources, pack, by)
        for x, top in lines(s):
            out += [(n, w) for w in of_figures(x, top, said) + of_moves(x, top, said) + of_acts(x, top, said)]
    return list(dict.fromkeys(out + of_events(spec, sources, pack, by)))


def main(slugs):
    import slide_build
    for slug in slugs:
        print("\n".join(f"{slug}: slide {n}: {x}" for n, x in faults(slide_build.load(slug), articles(slug), slide_build.facts(slug), by_source(slug)) or [(0, "PASS")]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
