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
AHEAD = re.compile(r"(?i)\b(?:project(?:s|ed|ions?)|forecast\w*|expect\w*|estimate[sd]? (?:that|to|at)|(?:is|are) (?:seen|set|likely)|seen [a-z]+ing|likely|sees|may|might|could|would|will|aim\w*|target\w*|plan(?:s|ned|ning)?|hopes?|outlook|potential\w*)\b")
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
            out += [(n, w) for w in of_figures(x, top, said) + of_acts(x, top, said)]
    return list(dict.fromkeys(out))


def main(slugs):
    import slide_build
    for slug in slugs:
        print("\n".join(f"{slug}: slide {n}: {x}" for n, x in faults(slide_build.load(slug), articles(slug), slide_build.facts(slug), by_source(slug)) or [(0, "PASS")]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
