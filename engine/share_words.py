#!/usr/bin/env python3
"""engine/share_words.py: whose share, of what, at which moment (switch 38_deal_words, asked by deal_words.py; E-712).

OFF BY DEFAULT with its switch. No model is called here. The UPI trial of 1 January 2027 printed two November shares that add up to 76.3 % on slide 2, and on slide 5 a joint share of 76.81 %
that its article gives with no date: a reader sees one thing with two values. Its cover said "The 30% UPI limit", which reads as a limit on what a person may pay.

  moment    a joint share whose article names no moment never takes the month of the two shares beside it, and is never told next to them as if it were their sum
  limit     a limit on a company's share is told with what it limits; it is never the reader's own limit, never a share somebody has, never one the two must meet together
  fraction  "three in four" is a figure: one of the article's own has to stand that near (E-721)
  breach    before its date has come a limit is not broken. "Above the limit" says by when it has to be met

  python3 engine/share_words.py <slug> [...]     what the rules say about a saved post, and what the plan would be told; nothing is changed
"""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from claims import stems  # noqa: E402
from deal_words import SENT, articles, flat, on, texts  # noqa: E402

PCT = re.compile(r"(?<![\d.,])(\d+(?:\.\d+)?)\s?(?:%|per cent|percent)")
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
MOMENT = re.compile(rf"\b{MONTH}\b|\b(?:19|20)\d\d\b|\bFY ?\d\d\b|\bQ[1-4]\b")
JOINT = re.compile(r"(?i)\b(?:combined|together|jointly?|between them|the (?:two|pair|duo)(?: \w+)? (?:hold|held|handled|handle|account|had|have|has|control|controlled|must|need)|collective(?:ly)?)\b")
SHARE = re.compile(r"(?i)\bshare\b(?! (?:prices?|sales?|buy-?backs?|capital)\b)|\b(?:shares of|stake|holding|ownership|volumes?)\b")
LIMIT = re.compile(r"\b(?i:caps?|capped|ceiling|limits?|threshold)\b|\blimited to\b")
NEAR = r"(?:[\w()’'/-]+ ){0,7}"
ON_SHARE = re.compile(rf"(?i)\b(?:cap|ceiling|limit|threshold) (?:on|for|of) {NEAR}(?:share|stake|holding|ownership)\b|\b(?:share|stake|holding|ownership) (?:cap|ceiling|limit|threshold)\b|\b(?:share|stake|holding|ownership)s? {NEAR}(?:is|are|was|were|be|been) (?:capped|limited) (?:at|to)\b")
LATER = re.compile(rf"(?i)\b(?:till|until|by|before)\b[^.;]{{0,25}}?(?:\b{MONTH}\b|\b20\d\d\b)|\b(?:extend\w*|deadline|more time|another year|time to (?:comply|meet)|one more year|extra year|years? to (?:comply|meet))\b")
BROKEN = re.compile(r"(?i)\b(?:breach\w*|violat\w+|break(?:s|ing)?|broke|broken|flout\w*|defy|def(?:ies|ied|ying)|illegal\w*|unlawful\w*|non-?complian\w+)\b")
MOVED = re.compile(r"(?i)\b(?:rose|rise|rises|risen|fell|fall|gain\w*|up|down|jump\w*|slip\w*|drop\w*|climb\w*|surg\w+|shed|lost|added|grew|growth)\b(?: (?:by|about|around|nearly|as much as|over|more than))* $")
ABOVE = re.compile(r"(?i)\b(?:exceed\w*|above|over|past|beyond|cross(?:es|ed)?|top(?:s|ped)?|more than)\b")
MINE = re.compile(r"(?i)\byour (?:own )?(?:[\w’'-]+ ){0,4}(?:limit|cap|ceiling|payments?|transfers?|money|balance)\b|\b(?:you|users?|customers?|people|payers?|anyone|everyone) (?:can(?:not)?|can't|may|must|will|could|should|are)?\s?(?:only |still |not )*(?:allowed to )?"
                  r"(?:use|send|pay|spend|transfer|make|hold|move|put|keep|invest|save|limited)\b")
MEETS = re.compile(r"(?i)\b(?:caps?|capped|ceiling|limit\w*|threshold|maximum|allowed?|below|under|rule|at most|no more than|up to|more than|above|over|exceed\w*|reach|(?:get|come|fall|shrink|cut|go) (?:down )?to|mark|line|within|comply|meet)\b")
NAME = re.compile(r"\b[A-Z][\w&.]*(?:[ -](?:[A-Z][\w&.]*|of(?= [A-Z])))*")


def whole_names(text):
    """"led by PhonePe and Google. Pay with 31.4%": a stop the page put inside a name its article writes whole elsewhere is taken out (the saved UPI article, 1 January 2027)"""
    return re.sub(r"\b([A-Z][a-z]+)\. ([A-Z][a-z]+)\b", lambda m: f"{m[1]} {m[2]}" if len(re.findall(rf"\b{m[1]} {m[2]}\b", text)) > 1 else m[0], text)


def split(text):
    return [" ".join(x.split()) for x in SENT.split(re.sub(r"([.!?][”’\"]?)(?=[A-Z“])", r"\1 ", whole_names(str(text))))]


def pcts(x):
    return [(Decimal(m[1]), m.start(), m.end()) for m in PCT.finditer(x)]


def key(name):
    return re.sub(r"\W", "", name).lower()


def moments(x):
    return {re.sub(r"\s", "", m[0]) for m in MOMENT.finditer(x)}


def names_in(x):
    return list(dict.fromkeys(m[0] for m in NAME.finditer(x)))


def parts(said):
    """[{name: (share, name as written)} with the moments of its sentence]: "PhonePe leading with a share of 44.9% and GooglePay with 31.4%" """
    out = []
    for i, x in enumerate(said):
        figs = pcts(x)
        if len(figs) < 2 or not SHARE.search(x) or JOINT.search(x):
            continue
        got = {}
        for m in NAME.finditer(x):
            f = next(((v, a) for v, a, b in figs if a >= m.end()), None)
            later = next((k for k in NAME.finditer(x, m.end()) if f and k.start() < f[1] and key(k[0]) not in ("upi",) and not MOMENT.fullmatch(k[0])), None)
            if f and not MOVED.search(x[:f[1]]) and not later and f[1] - m.end() <= 45 and not MOMENT.fullmatch(m[0]):
                got[key(m[0])] = (f[0], m[0])
        if len(got) >= 2:
            # "The third-largest player Paytm had …": a next sentence of the same table adds its name, the moment stays
            out.append({"shares": got, "moments": moments(x), "said": x})
    return out


HIGH = re.compile(r"(?i)\b(?:peak(?:ed|s)?|(?:all-time |record )?high|highest|record)(?: (?:share|level|reading|point|combined|joint|market|of|at|was|is|stood)){0,5} (?:about |around |nearly )?$")
HIGH_AFTER = re.compile(r"(?i)^(?: (?:combined|joint|market|share)){0,3},? (?:(?:at|was) (?:its|the|their) )?(?:peak|(?:all-time|record) high|highest)\b")
NOT_YET = re.compile(r"(?i)\b(?:could|would|may|might|will|expected|forecast\w*|projected|estimated?|target\w*|by 20\d\d)\b")


def peak(said, who, total, when_, table):
    """the joint share's high, only where the article itself calls that figure one, for the same companies and the same measure, and not after the shares it is read beside → Decimal or None.
    "Fell from 81% to 76.81%" names an earlier reading, not a peak (E-717)"""
    years = [int(m) for m in when_ if m.isdigit()]
    for x in said:
        here = {key(n) for n in names_in(x)}
        if not all(k in here for k in who) or not JOINT.search(x) or not SHARE.search(x):
            continue
        for v, a, b in pcts(x):
            if v <= total or not (HIGH.search(x[:a]) or HIGH_AFTER.search(x[b:])):
                continue
            part = re.split(r"[,;]| and | but | while ", x[:a])[-1] + x[a:b] + re.split(r"[,;]| and | but | while | to ", x[b:])[0]
            clause = re.split(r"; |, (?:and|but|while) | while | but ", x[:a])[-1] + re.split(r"; |, (?:and|but|while) | while | but ", x[a:])[0]
            if not (JOINT.search(clause) or SHARE.search(clause) or re.match(r"(?i)\s*(?:(?:down|up|it|they|their|from)\b|peak)", clause)):          # "…, and UPI use hit a record high of 92 %"
                continue
            if NOT_YET.search(part) or years and any(int(m) > max(years) for m in moments(part) if m.isdigit()):
                continue
            other = lambda t: set(re.findall(r"(?i)\b(?:value|revenue|profit|users?|merchants?|deposits?|loans?)\b", t.lower()))  # noqa: E731
            if other(x) - other(table):                  # a share of the value is not a share of the payments
                continue
            return v
    return None


def pair(sources):
    """the joint share and the parts it is read beside → {"names", "joint": [all its figures], "last", "sum", "when": moments of the parts, "dated": the joint share's own} or None"""
    said = [x for t in sources for x in split(t)]
    table = parts(said)
    for x in said:
        figs = pcts(x)
        if not figs or not JOINT.search(x) or not SHARE.search(x):
            continue
        here = {key(n) for n in names_in(x)}
        for t in table:
            who = [k for k in t["shares"] if k in here]
            if len(who) < 2:
                continue
            total = sum((t["shares"][k][0] for k in who), Decimal(0))
            last = next((v for v, a, _ in figs if re.search(r"(?i)\bto\s+(?:about |around |nearly )?$", x[:a])), min((v for v, *_ in figs), key=lambda v: abs(v - total)))
            if abs(total - last) > 5:                        # two other shares, not these two added up; a further figure of the sentence is somebody else's
                continue
            own = moments(x)
            written = {key(y): y for y in names_in(x)}
            return {"names": [written.get(k, t["shares"][k][1]) for k in who], "joint": [v for v, *_ in figs], "last": last, "sum": total, "when": t["moments"], "basis": t["said"], "dated": own, "said": x, "parts": [t["shares"][k][0] for k in who], "peak": peak(said, who, total, t["moments"], t["said"]),
                    "off": abs(total - last) > Decimal("0.1") and not (own & {m for m in t["moments"] if not m.isdigit()})}
    return None


def limit(sources):
    """a limit on a share → {"figure", "said", "later": its date has not come, "own": whether the article speaks of the limit of the two together} or None"""
    said = [x for t in sources for x in split(t)]
    if not any(ON_SHARE.search(x) for x in said):
        return None
    for x in said:
        if re.search(r"(?i)\bminimum\b|\bat least\b", x):                 # a least share is another rule: to be above it is to keep it
            continue
        for v, a, b in pcts(x):
            if re.match(rf"(?i)[ -]{NEAR}(?:cap|ceiling|limit|threshold)\b", x[b:]) or re.search(r"(?i)\b(?:cap|capped|ceiling|limit|limited|threshold) (?:[\w()’'/-]+ ){0,6}(?:of|at|to|is|was) (?:about |just |only )?$", x[:a]):
                about = [y for y in said if LIMIT.search(y) and (v in {p for p, *_ in pcts(y)} or SHARE.search(y))]
                real = [y for y in said if v in {p for p, *_ in pcts(y)} and not LIMIT.search(y)]
                if real:
                    continue
                return {"figure": v, "said": x, "later": any(LATER.search(y) for y in said if LIMIT.search(y) or re.search(r"(?i)\bcompl(?:y|iance)\b", y)) and not any(BROKEN.search(y) and v in {p for p, *_ in pcts(y)} for y in said),
                        "together": any(JOINT.search(y) and v in {p for p, *_ in pcts(y)} for y in about), "people": any(MINE.search(y) for y in about)}
    return None


def lines(s):
    """every sentence a slide prints, a row read as one"""
    out = [(k, i, x) for k, i, t in texts(s) if k != "rows" for x in split(t)]
    return out + [("rows", i, " ".join(str(r.get(c) or "") for c in ("name", "value", "change"))) for i, r in enumerate(s.get("rows") or []) if isinstance(r, dict)]


def show(v):
    return f"{v.normalize():f}%"


def when(got):
    m = sorted(got["when"], key=lambda x: x.isdigit())
    return " ".join(m)


def pair_scope(text, got):
    """A UPI transaction count cannot establish a share by value or in another month."""
    if not got:
        return ""
    if re.search(r"(?i)\b(?:rupees?|money|spend|spending|value|amounts?)\b", text) and not re.search(r"(?i)\b(?:rupees?|money|spend|spending|value|amounts?)\b", got["basis"]):
        return "the cited shares do not establish a share by value"
    # A separate deadline sentence need not date the share.
    text = " ".join(part for part in split(text) if not re.search(r"(?i)\b(?:until|deadline|extension)\b", part) or fractions(part) or any(abs(float(v)-float(got["sum"])) < .06 for v, *_ in pcts(part)))
    if got["when"] and {x.lower() for x in moments(text)} - {x.lower() for x in got["when"]}:
        return "the joint share needs the period of its component figures"
    return ""


def faults(spec, sources):
    """[(slide, what is wrong)]"""
    out, slides = [], spec.get("slides") or []
    got, cap = pair(sources), limit(sources)
    if got:
        for n, s in enumerate(slides, 1):
            whole = " ".join(x for _, _, x in lines(s))
            if not (JOINT.search(whole) or re.search(r"(?i)\btwo apps\b", whole) or all(k in key(whole) for k in map(key, got["names"]))):
                continue
            total = float(got["sum"])
            if any(abs(float(v)-total) < .06 for v, *_ in pcts(whole)) or any(lo <= total <= hi and not change for _, _, lo, hi, change in fractions(whole)):
                if why := pair_scope(whole, got):
                    out.append((n, why))
    if got and got["off"]:
        shown = {n: {v for _, _, x in lines(s) for v, *_ in pcts(x)} for n, s in enumerate(slides, 1)}
        apart = any(sum(p in f for f in shown.values()) for p in got["parts"])
        for n, s in enumerate(slides, 1):
            if got["last"] not in shown[n]:
                continue
            bad = [x for _, _, x in lines(s) if got["last"] in {v for v, *_ in pcts(x)} and moments(x) - got["dated"]]
            if not bad:
                whole = " ".join(x for *_, x in lines(s))
                bad = [whole] if moments(whole) & got["when"] - got["dated"] else []
            if bad:
                out.append((n, f"the article gives {show(got['last'])} without saying of which month it is: “{bad[0][:70]}”"))
            elif apart:
                out.append((n, f"{' and '.join(map(show, got['parts']))} add up to {show(got['sum'])} in {when(got)}, and {show(got['last'])} has no date in the article: two values for one thing. Say {show(got['sum'])} with its month, or leave the other out"))
    if cap:
        f, told = cap["figure"], False                # once a slide after the cover has said of what, a later one need not
        for n, s in enumerate(slides, 1):
            said = lines(s)
            whole = " ".join(x for *_, x in said)
            about = LIMIT.search(whole) and (f in {v for v, *_ in pcts(whole)} or SHARE.search(whole))
            for k, i, x in said:
                has = f in {v for v, *_ in pcts(x)}
                if (has or about and LIMIT.search(x)) and MINE.search(x) and not cap["people"]:
                    out.append((n, f"“{x[:80]}”: the limit is on a company's share, never on what a person may use or pay"))
                elif has and not MEETS.search(x if k != "rows" else f"{x} {s.get('heading') or ''}"):
                    out.append((n, f"“{x[:80]}”: {show(f)} is the limit, not a share anybody has"))
                elif has and JOINT.search(x) and not cap["together"]:
                    out.append((n, f"“{x[:80]}”: the article does not say that the limit is for them together"))
                if cap["later"] and BROKEN.search(x) and (has or LIMIT.search(x) or about or re.search(r"(?i)\brules?\b", x)):
                    out.append((n, f"“{x[:80]}”: the date to meet the limit has not come, so nothing is broken yet"))
            if f in {v for v, *_ in pcts(whole)} and LIMIT.search(whole) and not SHARE.search(whole) and not (n > 1 and told):
                out.append((n, f"{show(f)} is a limit on a share: say a share of what, in the headline or the line under it"))
            told = told or n > 1 and bool(LIMIT.search(whole) and SHARE.search(whole))
            top = f"{s.get('title') or s.get('heading') or ''} {s.get('sub') or s.get('dek') or ''}"
            if cap["later"] and ABOVE.search(top) and LIMIT.search(top) and not LATER.search(top):
                out.append((n, "says they are above the limit and not by when they have to meet it: give the date in the headline or the line under it"))
    return list(dict.fromkeys([*out, *untold(spec, sources)]))


# ------------------------------------------------------------------ "three in four" is a figure too (E-721)
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "a": 1, "an": 1}
PART = {"half": 2, "halves": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4, "fourth": 4, "fifth": 5, "fifths": 5, "tenth": 10, "tenths": 10}
SOME = re.compile(r"(?i)\b(?P<how>more than|over|above|nearly|almost|just under|under|less than|about|around|roughly)?\s?\b(?:(?P<n>one|two|three|four|five|six|seven|eight|nine|\d{1,2})(?: |-)(?:in|out of)(?: |-)(?:every )?(?P<m>two|three|four|five|six|seven|eight|nine|ten|\d{1,2})\b(?![\d.,%]*\d)(?! (?:lakh|crore|days?|months?|years?|weeks?))"
                  r"|(?<!in )(?P<k>a|one|two|three|four)[ -](?P<p>thirds?|quarters?|fifths?|tenths?)(?= (?:of|as|less|fewer|more|cheaper|lower|higher|below|above)\b|[.,;]|$)"
                  r"|(?<!first )(?<!second )(?<!last )(?<!latter )(?<!this )(?<!next )(?<!each )(?<!point; )(?P<h>half)\b(?!-year|-point|[ -](?:a|an|yearly|century)\b| of (?:FY|20\d\d|the (?:year|month|decade|session|day))| ended| year))")
BY = re.compile(r"(?i)\b(?:by|shrink|shrinks|cut|fell|falls?|down|lose|lost|drop\w*|rose|(?<!added )(?<!adds )(?<!add )(?<!make )(?<!makes )(?<!made )(?<!making )up|grew)\b[^.]{0,14}$")           # "added up: about three in four" is a sum, not a rise
AMOUNT = re.compile(r"(?<![\d.,])(\d[\d,]*(?:\.\d+)?)\s?(lakh crore|trillion|billion|crore|lakh|million|tonnes|MW)?\b(?!\s?(?:%|per cent))")


def fractions(x):
    """[(what it says, its value, low, high, is it a change)] of a line"""
    out = []
    for m in SOME.finditer(x):
        n = NUM.get((m["n"] or m["k"] or "a").lower()) or int(m["n"])
        d = (NUM.get(m["m"].lower()) or int(m["m"])) if m["m"] else 2 if m["h"] else PART[m["p"].lower()]
        if not d or n >= d or d == 1:
            continue
        v, how = 100 * n / d, (m["how"] or "").lower()
        low, high = (v, v + 12) if how in ("more than", "over", "above") else (v - 8, v) if how in ("nearly", "almost", "just under", "under", "less than") else (v - 3, v + 3)
        out.append((m[0].strip(), v, low, high, bool(BY.search(x[:m.start()]))))
    return out


def untold(spec, sources):
    """a fraction in words that no figure of the article gives: "three in four" wants a share near 75% of the same thing, a pair's sum or two amounts that stand so; the article's own words will do"""
    out, said = [], [x for t in sources for x in split(t)]
    got = pair(sources)
    for n, s in enumerate(spec.get("slides") or [], 1):
        rows = lines(s)
        whole = " ".join(x for *_, x in rows)
        names, w = {key(k) for k in names_in(whole)}, stems(whole)
        for _, _, x in rows:
            for what, v, low, high, change in fractions(x):
                plain = re.sub(r"(?i)^(?:more than|over|above|nearly|almost|just under|under|less than|about|around|roughly) ", "", what).lower()
                near = [y for i, y in enumerate(said) if names & {key(k) for k in names_in(y)} or len(w & stems(y)) >= 3
                        or i and re.match(r"(?:It|Its|They|Their)\b", y) and names & {key(k) for k in names_in(said[i - 1])}]          # "Its profit fell …" goes with the sentence before
                if any(plain in y.lower() for y in near):
                    continue
                vals = [float(p) for y in near for p, *_ in pcts(y)]
                if JOINT.search(x) or re.search(r"(?i)\btwo\b(?! in\b)", x):                # both together: their sum, where one sentence gives the two shares
                    vals += [float(got["sum"])] if got else [float(a) + float(b) for y in near if SHARE.search(y) for (a, *_), (b, *_) in zip(pcts(y), pcts(y)[1:])]
                fits = [p for p in vals if low <= p <= high]
                if change:                                     # a fall of a third is told as 34.9%, or as two figures that stand so
                    fits = [1 for y in near for p, i, _ in pcts(y) if low <= p <= high and BY.search(y[:i].rstrip() + " ") or low <= p <= high and re.search(r"(?i)\b(?:declin|fall|drop|ris|grow|gain|slid|slip|jump|surg|plung)\w*\b[^.]{0,20}$", y[:i])]
                    fits += [1 for a in vals for b in vals if a > b > 0 and low <= 100 * (a - b) / a <= high]
                if not fits:
                    for y in near:
                        am = [(float(m[1].replace(",", "")), (m[2] or "").lower()) for m in AMOUNT.finditer(y)]
                        fits = [1 for y in near for p, i, _ in pcts(y) if low <= p <= high and BY.search(y[:i].rstrip() + " ") or low <= p <= high and re.search(r"(?i)\b(?:declin|fall|drop|ris|grow|gain|slid|slip|jump|surg|plung)\w*\b[^.]{0,20}$", y[:i])]
                    fits += [1 for a, u in am for b, t in am if u == t and b > a > 0 and low <= 100 * ((b - a) if change else a) / b <= high]
                if not fits:
                    out.append((n, f"“{what}” in “{x[:70]}”: no figure of the article gives that: say its own share, or the fraction it comes nearest to"))
    return out


def of_what(line, sources):
    """"The 30% UPI limit waits" → "The 30% UPI share limit waits": the article's own word for what is limited, before the limit"""
    cap = limit(sources)
    if not cap or cap["figure"] not in {v for v, *_ in pcts(line)} or SHARE.search(line) or not LIMIT.search(line):
        return line
    word = next((m[0].lower() for t in sources for x in split(t) for o in [ON_SHARE.search(x)] if o for m in [re.search(r"(?i)\b(?:share|stake|holding|ownership)\b", o[0])] if m), "share")
    return re.sub(rf"(?i)({re.escape(show(cap['figure']))} (?:[\w’'-]+ ){{0,3}}?)(cap|ceiling|limit)\b", rf"\1{word} \2", line, count=1)


def note(sources):
    """what the plan is told before it writes a line, only where the article holds such a pair or such a limit"""
    out = []
    got, cap = pair(sources), limit(sources)
    if got and got["off"]:
        out.append(f"- {' and '.join(got['names'])}: {' and '.join(map(show, got['parts']))} in {when(got)}, which add up to {show(got['sum'])}. The article gives their joint share as {show(got['last'])} and does not date it. "
                   f"One thing has one value in a post: tell {show(got['sum'])} with its month, and leave {show(got['last'])} out.")
    if cap:
        out.append(f"- The {show(cap['figure'])} limit is on a company's share. The cover says a share of what. It is not a limit on what a person may pay, and " + ("its date has not come: nobody has broken it. " if cap["later"] else "")
                   + "A slide that says somebody is above it says by when it has to be met.")
    return "\n" + "\n".join(out) + "\n" if out else ""


def sums(slug, text):
    """the sum of two shares of one month, where a text prints it: worked out here, so no fact has to hold it → [figure]"""
    got = pair(articles(slug)) if slug and on(slug) else None
    return [show(got["sum"])] if got and got["off"] and got["sum"] in {v for v, *_ in pcts(text)} else []


def vouched(s, got):
    """the fact line of a slide takes the figure code worked out, as the plan's own do (editorial_coordinator.merge) → {"fact"} or {}"""
    fact = str(s.get("fact") or "")
    if " · values " not in fact:
        return {}
    more = [x for x in [show(got["sum"]), *sorted(m for m in got["when"] if m.isdigit())] if x not in fact.rsplit(" · values ", 1)[1].split()]
    return {"fact": " ".join([fact, *more])}


def settle(slug, spec, wrong, nums=None):
    """two values for one thing put right by code: the sum of the two shares, with their month, in place of the undated joint share → notes"""
    from story_line import attempt
    if not on(slug):
        return []
    sources, out = articles(slug), []
    for n, x in faults(spec, sources):
        if "say a share of what" in x and (nums is None or n in nums):
            s = spec["slides"][n - 1]
            for k in ("sub", "dek", "title", "heading"):
                new = of_what(str(s.get(k) or ""), sources)
                twin = {"sub": "dek", "dek": "sub"}.get(k)
                if new != str(s.get(k) or "") and attempt(spec, n, wrong, lambda s, k=k, new=new, old=s.get(k), t=twin: s.update({k: new, **({t: new} if t and s.get(t) == old else {})})):
                    out.append(f"slide {n}: the limit says of what: {new}")
                    break
    got = pair(sources)
    if not got or not got["off"] or not got["when"]:
        return out
    a, b = (got["names"] + [""])[:2]
    for n, _ in [x for x in faults(spec, sources) if show(got["last"]) in x[1]]:
        s = spec["slides"][n - 1]
        if n == 1 or len(got["names"]) != 2 or nums is not None and n not in nums:
            continue
        names = [next((w for w in names_in(" ".join(x for *_, x in lines(s))) if key(w) == key(k)), k) for k in (a, b)]
        high = got["peak"]
        head = f"{names[0]} and {names[1]}'s joint share was {show(got['sum'])} in {when(got)}"
        dek = "That is their two shares added up" + (f", down from a peak of {show(high)}." if high and high != got["last"] else ".")
        keep = {k: [x for x in s.get(k) or [] if not isinstance(x, str) or got["last"] not in {v for v, *_ in pcts(x)}] for k in ("copy", "bullets", "items") if isinstance(s.get(k), list)}
        was = json.loads(json.dumps(s))
        if attempt(spec, n, wrong, lambda s: s.update({"heading": head, "dek": dek, **keep, "worked": sorted({*(s.get("worked") or []), show(got["sum"])}), **vouched(s, got)})):
            out.append(f"slide {n}: one thing, one value: {was.get('heading')} → {head}")
    return out


def cover(slug, opt):
    """what a cover option's own words say wrong about a share or its limit → [line], for the cover call's own correction"""
    if not on(slug):
        return []
    for k in ("dek", "claim"):                              # the article's word put in by code where the lines as they are measured have room
        rows = (opt.get(k) or {}).get("lines") if isinstance(opt.get(k), dict) else None
        if isinstance(rows, list) and rows and (new := of_what(" ".join(map(str, rows)), articles(slug))) != " ".join(map(str, rows)):
            wide, put = max(map(len, map(str, rows))), [""]
            for w in new.split():
                put = put[:-1] + [f"{put[-1]} {w}".strip()] if len(f"{put[-1]} {w}".strip()) <= wide else put + [w]
            if len(put) <= len(rows) and max(map(len, put)) <= wide:
                opt[k]["lines"] = put
    line = lambda k: " ".join(map(str, (opt.get(k) or {}).get("lines") or [])).replace("*", "") if isinstance(opt.get(k), dict) else ""  # noqa: E731
    return [x for _, x in faults({"slides": [{"type": "cover", "title": line("claim"), "sub": line("dek")}]}, articles(slug))]


def main(slugs):
    import slide_build
    for slug in slugs:
        print("\n".join(f"{slug}: slide {n}: {x}" for n, x in faults(slide_build.load(slug), articles(slug))) or f"{slug}: PASS")
        print(note(articles(slug)).strip())


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
