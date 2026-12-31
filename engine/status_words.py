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


def names(x, article=""):
    """who a line speaks of. A word that is only capital because it opens the sentence ("Insurers raised …") is a name when the article writes it so in mid-sentence too"""
    return {re.sub(r"(?:'s|’s|s)$", "", m[0]).lower() for m in NAMED.finditer(x) if m[0] not in NO_NAME and not WHEN.fullmatch(m[0])
            and (re.search(r"[a-z0-9,] $", x[:m.start()]) or re.search(rf"[a-z,] {re.escape(re.sub('s$', '', m[0]))}", article))}


def proven(done, f, act, x, y, before="", after="", who=frozenset()):
    """does the article's sentence y tell this act as done, by the same one, of the same thing and in the same period as line x? before, after: the sentences y may lean on ("The company …")"""
    if forecast(y, f):
        return False
    at, last = next(i for g, i in figures(y) if g == f), lambda i: max((j for _, j in figures(y) if j < i), default=-1)  # noqa: E731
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
    when = lambda t: {m[0].lower().replace(" ", "") for m in WHEN.finditer(t)}  # noqa: E731
    return not when(x) or not when(y) or bool(re.search(r"(?i)\bthis (?:calendar |financial |fiscal )?(?:year|quarter|month)\b", y)) or bool(when(x) & when(y))


def of_moves(x, top, said):
    """an amount told as repaid, spent, raised, bought … that no sentence of the article tells as that. Every sentence with the amount is asked, in any order: one that only gives a balance
    neither proves nor excuses it → [why]"""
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
            if homes and not any(proven(done, f, act, x, y, b, c, who) for y, b, c in homes):
                out.append(f"“{x[:70]}”: the article gives {f}, and nowhere says that it was {m[0].lower()}: say what the article says of it")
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
        ahead = [forecast(y, f) for y in near]
        ahead += [False] * any(share[y] >= 3 and not forecast(y, f) for y in homes)
        if all(ahead) and not AHEAD.search(x) and not LOOSE.search(x) and (WAS.search(x) or not AHEAD.search(top)):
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


def faults(spec, sources, pack=None, by=None):
    """[(slide, what is wrong)] over every slide, the cover and the follow slide too"""
    out = []
    for n, s in enumerate(spec.get("slides") or [], 1):
        said = [" ".join(y.split()) for t in own_articles(s, sources, pack, by) for z in t.split("\n") for y in SENT.split(re.sub(r"([.!?][”\"])(?=[A-Z])", r"\1 ", z).replace(".” ", "”. ")) if y.strip()]
        for x, top in lines(s):
            out += [(n, w) for w in of_figures(x, top, said) + of_moves(x, top, said) + of_acts(x, top, said)]
    return list(dict.fromkeys(out))


def main(slugs):
    import slide_build
    for slug in slugs:
        print("\n".join(f"{slug}: slide {n}: {x}" for n, x in faults(slide_build.load(slug), articles(slug), slide_build.facts(slug), by_source(slug)) or [(0, "PASS")]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
