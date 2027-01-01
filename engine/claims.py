#!/usr/bin/env python3
"""engine/claims.py — whose figure it is, what kind of price it is, what it works out to, and what a deal still needs (Archit's brief of
25 December 2026, "financial and editorial integrity"; E-291). fig_meaning.py reads one figure in its clause; these read a slide
against the facts it stands on. No AI.

  owner      a right number under the wrong company: "Belrise Industries' margin is above 30%" when the fact gives that to AE Group
  not_close  a price of the trading day called a close, also when the same fact names a second day's close, which used to hide it
  distance   "around 30% below its ₹538 high" beside a close of ₹349.80: 35%, worked out here from the two prices
  forecast   an estimate, a target or a "could" printed as if it had happened; a headline answers for itself, with a figure or without (E-593)
  quarter    a figure of the second quarter told as the third's, or as another year's
  condition  what a deal still needs ("subject to regulatory approvals, including …"), kept in the source's words and told on a slide

  python3 engine/claims.py <slug> [...]     what the checks say about a saved post
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import clause_check  # noqa: E402
import fig_meaning  # noqa: E402
import meaning_words  # noqa: E402

# words of a company's name that name no company on their own
COMMON = set("group industries finance financial bank limited ltd india indian holding holdings investment investments motor motors metal metals steel power "
             "company corporation corp inc food foods consumer uk us global international services service enterprise enterprises new "
             "exchange board state union national nse bse ebitda pat fy27 fy26 fy28 january february march april may june july august september october november december cpi wpi gdp inflation "
             "net gross total elevated revenue profit loss sales order operating consolidated quarterly annual average spot crude gold silver oil temporary extra".split())


def own(names):
    return {n for n in names if n not in COMMON and len(n) > 1 and not re.fullmatch(r"[\d.,]+", n)}


def bare(fact):
    """the fact's sentence without the table's furniture: its key, who it matters to, and the list of values the audit reads"""
    parts = re.split(r" · values (?:(?! · [A-Z]\d{1,3} \| )[^`])*", str(fact or ""))          # the cover's `fact` holds two table rows (E-320)
    return " ".join(re.sub(r"^[|\s]*`?[A-Za-z][\w.-]{0,30}`?\s*\| (.*?)(?: \| .*)?$", r"\1", re.sub(r"^\s*[-*]\s+\**`?[A-Z]{1,3}\d{1,3}\b`?\**:?\s*", "", x.strip(" ·"))) for x in parts)


# ------------------------------------------------------------------ one company or two
SUFFIX = {"industries", "limited", "ltd", "company", "corporation", "corp", "inc", "group"}
RUN = re.compile(r"[A-Z][\w&-]*(?:\.(?=[A-Z]))?(?:(?: & | )[A-Z][\w&-]*)*(?:['’]s\b)?")


def runs(text):
    """the companies a line names, each as one whole name: "Vedanta Aluminium Metal", never its loose words"""
    named = fig_meaning.names(str(text or ""))
    out = []
    for m in RUN.finditer(str(text or "")):
        words = [w for w in re.sub(r"['’]s$", "", m[0]).split() if w == "&" or w in named or f"{w}'s" in named or f"{w}’s" in named]
        if own({w.lower() for w in words}) and " ".join(words) not in out:
            out.append(" ".join(words))
    return out


def same_company(a, b, loose=False):
    """a shared first word is no proof: Vedanta and Vedanta Aluminium Metal, or Tata Motors and Tata Motors Passenger Vehicles, are two
    companies with two prices (E-295). Only Limited, Industries and the like may be left out. loose (a refusal, never a correction): two
    shared opening words are taken for a short form, Vedanta Aluminium for Vedanta Aluminium Metal"""
    x, y = sorted(([w for w in n.lower().split() if w not in SUFFIX] or n.lower().split() for n in (a, b)), key=len)
    return x == y or loose and len(x) >= 2 and y[:len(x)] == x


# "JPMorgan estimates gold prices could decline 10%": the 10% is gold's
SAYS = re.compile(r"\b[A-Z][\w&.-]*(?: (?:& )?[A-Z][\w&.-]*)* (?=(?:says?|said|estimates?|estimated|expects?|expected|forecasts?|predicts?|sees|noted?|believes?)\b)")
OF_IT = re.compile(r"(?i)^\W*(?:its|their)\b")


# "Belrise Industries is buying a business that sold €25.74 million a year": the figure is the business's, which the line leaves unnamed. The heading has to name it (E-322)
DESCRIBED = r"(?i)\b(?:an?|another|the)\s+(?:[\w'’-]+\s+){0,4}?(?:business|company|firm|maker|group|unit|arm|lender|bank|supplier|producer|developer|operator|rival|target|subsidiary)\s+" \
            r"(?:that|which|whose|with|earning|making|selling|worth)\b[^,;]*?"


# a sum of several, told of a group the line counts itself: "three … IPOs open this week, together seeking ₹4,089 crore" stood under a heading that
# names one company and was refused as that company's (evening-2026-12-21-v4 slide 7)
COUNTED = re.compile(r"(?i)\b(?:two|three|four|five|six|seven|eight|nine|ten|\d+)\b[^.;]{0,60}?\b(?:ipos|issues|companies|banks|funds|deals|bonds)\b[^.;]*\b(?:together|combined|collectively|in all|in total)\b")


def owner(text, refs, pack_texts, subject=""):
    """text: one field of a slide, a line per row or sentence. refs: the slide's own facts. subject: the slide's heading, whose company a line
    without a name speaks of. A figure is refused when the fact gives it to a name the line does not speak of, and the line's own name
    either stands nowhere in that fact or has a figure of the same kind of its own there"""
    from fact_pack import NOT_FIGURES
    everything = "\n".join(pack_texts)
    plain = lambda t: fig_meaning.lower_openers(SAYS.sub("", bare(t)), everything)  # noqa: E731
    facts = [(own(fig_meaning.canon(fig_meaning.names(plain(t)), plain(t))), fig_meaning.read(plain(t), NOT_FIGURES)) for t in refs]
    together = [runs(x) for t in pack_texts for x in SENTENCES.split(plain(t))]
    known = own({n for t in pack_texts for r in fig_meaning.read(plain(t), NOT_FIGURES) for n in r["names"]})
    about = own(fig_meaning.canon(fig_meaning.names(subject), subject)) & known
    out = []
    for f in fig_meaning.read(fig_meaning.lower_openers(text, everything), NOT_FIGURES):
        mine = about if about and OF_IT.match(f["clause"]) else own(f["names"]) & known or about
        if not mine or f["unit"] == "" and not f["cur"]:              # a bare number ("364-day bills") has no owner to mix up
            continue
        if mine is about and COUNTED.search(next((x for x in SENTENCES.split(text) if f["clause"][:40] in x), "")) and any(
                COUNTED.search(t) and any(r["unit"] == f["unit"] and fig_meaning.same_number(r["num"], f["num"]) for r in fig_meaning.read(plain(t), NOT_FIGURES)) for t in refs):
            continue                         # "Three large-company and three small-business IPOs …, together seeking ₹4,089 crore": the IPOs' own sum
        found, fine = [], False
        described = re.search(DESCRIBED + re.escape(f["num"]), f["clause"].replace(",", ""))
        me = runs(subject) if mine is about else runs(f["clause"])
        for named, figures in facts:
            for r in figures:
                if r["unit"] != f["unit"] or not fig_meaning.same_number(r["num"], f["num"]):
                    continue
                theirs = own(r["names"]) & known
                if mine is about and any(re.search(rf"(?i)\b{re.escape(x)}", f["clause"]) for x in theirs):
                    # "Its Mobility business accounted for ₹26,300 crore": the line names the very owner the fact names
                    fine = True
                    continue
                if described and theirs & about and not mine & theirs:
                    fine = True
                    continue
                rival = any(mine & r2["names"] and r2["unit"] == r["unit"] and r2["num"] != r["num"] and not theirs & r2["names"] for r2 in figures)
                if len(me) == 1 and len(it := runs(r["clause"])) == 1 and mine & theirs and not same_company(me[0], it[0], loose=True) \
                        and any(me[0] in x and it[0] in x for x in together):
                    # Vedanta Aluminium Metal's figure told as Vedanta's: a fact that names both shows two companies, not a short form
                    found.append(r["clause"][:70])
                elif not theirs or mine & theirs or mine & named and not rival:
                    fine = True
                else:
                    found.append(r["clause"][:70])
        if found and not fine:
            line = f"“{f['clause'][:70]}” gives {f['cur']}{f['num']}{f['unit']} to another name than its fact does (“{found[0]}”)"
            out += [line] if line not in out else []
    return out


# ------------------------------------------------------------------ a price of the day is no close
CLOSE = re.compile(r"(?i)\b(?:clos(?:e|ed|es|ing)|ended|settled|finished)\b")
DAY_PRICE = re.compile(r"(?i)\bintraday\b|\bearly trade\b|\bin (?:morning |afternoon )?trade\b|\btouched\b|\btrad(?:ed|ing) (?:at|near|around)\b|\bat the open\b|\bopened (?:at|near)\b|"
                       r"\b(?:day|session)['’]?s? (?:high|low)\b|\bso far\b|\b\d{1,2}[:.]\d{2}\s?(?:IST|[ap]\.?m\b)|\bas of \d{1,2}(?::\d{2})?\s?[ap]\.?m\b")
PARTS = re.compile(r"(?<=[.!?;])\s+|\n|,\s(?!\d{3})|\s(?:after|before|from|against|versus|vs\.?|while|but|and|compared with|having)\s", re.I)
PRICE = re.compile(r"(?<![\d.,])[₹$€£]?\s?(\d[\d,]*(?:\.\d+)?)(?!\d|\s?(?:%|crore|lakh|million|billion|points))")


def not_close(text, refs):
    """the kind of price is read next to the price itself. The whole fact was read before, so "₹306.90 at 10:36 AM on 21 December, after
    closing at ₹311.40 on 18 December" held the word close and its morning price could be printed as one"""
    from fact_pack import NOT_FIGURES
    num = lambda x: float(x.replace(",", ""))  # noqa: E731
    day, shut = {}, set()
    for t in refs:
        for sent in re.split(r"(?<=[.!?])\s+|\n", bare(t)):
            kind = ""
            for part in PARTS.split(sent):
                kind = "close" if CLOSE.search(part) else "day" if DAY_PRICE.search(part) else kind
                times = re.sub(r"\b\d{1,2}[:.]\d{2}\b", " ", part)
                for x in PRICE.findall(NOT_FIGURES.sub(" ", times)):
                    if len(x.replace(",", "").split(".")[0]) >= 2:
                        shut.add(num(x)) if kind == "close" else day.setdefault(num(x), part.strip()) if kind == "day" else None
    out = []
    for sent in re.split(r"(?<=[.!?])\s+|\n", str(text or "")):
        for part in PARTS.split(sent):
            if CLOSE.search(part) and not DAY_PRICE.search(part) and not re.search(r"(?i)\bprevious close\b", part):
                hit = [x for x in PRICE.findall(NOT_FIGURES.sub(" ", part)) if num(x) in day and num(x) not in shut]
                out += [f"“{part.strip()[:80]}” calls {hit[0]} a close; the fact gives it as a price during the day (“{day[num(hit[0])][:70]}”)"] if hit else []
    return out


# ------------------------------------------------------------------ a distance worked out from its two prices
CLOSED_AT = re.compile(r"(?i)\b(?:closed|ended|settled)\s+(?:at|on)\s+₹\s?(\d[\d,]*(?:\.\d+)?)")
LEVEL = r"(?:high|peak|low)"
DISTANCE = re.compile(rf"(?i)(\d+(?:\.\d+)?)%\s+(below|under|lower than|above|over|higher than)\s+((?:[\w'’-]+\s+){{0,6}}?(?:₹\s?(\d[\d,]*(?:\.\d+)?)\s+{LEVEL}|{LEVEL}\s+of\s+₹\s?(\d[\d,]*(?:\.\d+)?)))")


def percent(price, level):
    return (price / level - 1) * 100


SENTENCES = re.compile(r"(?<=[.!?])\s+|\n")
AT_LEAST = re.compile(r"(?i)\b(?:over|more than|at least)\s+$")


def closes_of(pack_texts):
    """[(company, its close)]: the one company named before the price in its own sentence, else the one of the sentence before. A price
    beside two names belongs to neither here"""
    out = []
    for t in pack_texts:
        before = []
        for sent in SENTENCES.split(bare(t)):
            at = 0
            for m in CLOSED_AT.finditer(sent):
                who = runs(sent[at:m.start()]) or (before if at == 0 else [])
                out += [(who[0], float(m[1].replace(",", "")))] if len(who) == 1 else []
                at = m.end()
            before = runs(sent) or before
    return out


def speaks_of(text, at, subject):
    """the one company the sentence at this place names, else the sentence before, else the heading; "" when two are named"""
    start, said = 0, []
    for sent in SENTENCES.split(text):
        if start > at:
            break
        said, start = runs(sent) or said, text.find(sent, start) + len(sent)
    said = said or runs(subject)
    return said[0] if len(said) == 1 else ""


def distance(text, pack_texts, subject=""):
    """"N% below its ₹538 high" against the closes the facts give for that company, by its whole name. Off by more than a point and a half
    it is refused, with the right figure when there is one close to work it out from; the two prices prove a right one even when no source
    prints it. Whose price it is not clear: nothing is said, nothing is changed"""
    num = lambda x: float(x.replace(",", ""))  # noqa: E731
    text, out = str(text or ""), []
    everything = "\n".join(pack_texts)
    prices = closes_of(pack_texts)
    for m in DISTANCE.finditer(text):
        level, way = num(m[4] or m[5]), 1 if m[2].lower() in ("above", "over", "higher than") else -1
        who = speaks_of(fig_meaning.lower_openers(text, everything), m.start(), fig_meaning.lower_openers(subject, everything))
        closes = sorted({c for n, c in prices if who and same_company(who, n)})
        if not closes or not level:
            continue
        gaps = [percent(c, level) for c in closes]
        if min(abs(g - way * num(m[1])) for g in gaps) <= 1.5 or AT_LEAST.search(text[:m.start()]) and all(g * way >= num(m[1]) for g in gaps):
            out.append((m[0], "", False))
        elif len(closes) > 1:
            out.append((m[0], f"“{m[0]}”: none of the closes {', '.join(f'₹{c:,.2f}' for c in closes)} gives that against ₹{level:,.10g}: print the prices alone", True))
        else:
            gap = gaps[0]
            out.append((m[0], f"“{m[0]}”: a close of ₹{closes[0]:,.2f} against ₹{level:,.10g} is {abs(gap):.0f}% {'above' if gap > 0 else 'below'}: print about {abs(gap):.0f}%, or the two prices alone", True))
    return out


def right_share(part, why):
    """"35%" from a refusal of distance(), or "" when its prices give none or point the other way"""
    right = re.search(r"print about (\d+%)", why)
    down = bool(re.search(r"(?i)\b(?:below|under|lower)\b", part))
    return right[1] if right and right[1] != "0%" and (" below: " in why) == down else ""


SMALL = dict(zip("two three four five six seven eight nine ten eleven twelve".split(), range(2, 13)))
SPAN = r"(?:days?|weeks?|months?|years?|quarters?|sessions?|hours?|minutes?|times)"
SIZE = r"(?:lakh crore|lakh|crore|million|billion|trillion)"


def as_told(text, fact):
    """one count, two spellings: the fact says "in eight months" and the slide "8 months", or the slide "a crore people". The spelled size was
    refused, its correction "8 months" was refused as a figure the fact lacks, and the post stopped at the plan (midday-2026-12-20-v3,
    E-391). A length of time takes the fact's own word, a size takes digits → (text, the sizes now in digits that the fact spells)"""
    had, digits = str(text or ""), []
    for word, n in SMALL.items():
        for unit in {m[1].lower() for m in re.finditer(rf"(?i)\b{word}[ -]({SPAN})\b", fact)}:
            if not re.search(rf"(?i)(?<![\d.,]){n}[ -]{unit}\b", fact):
                had = re.sub(rf"(?i)(?<![\d.,₹$-]){n}([ -]){unit}\b", lambda m: ("%s" % (word.capitalize() if not had[:m.start()].strip() else word)) + m[1] + m[0].split(m[1], 1)[1], had)

    def size(m):
        n = 1 if m[1].lower() in ("a", "one") else SMALL[m[1].lower()]
        if re.search(rf"(?i)\b(?:{'a|one' if n == 1 else m[1]}) {m[2]}\b", fact):
            digits.append(str(n))
        elif not re.search(rf"(?<![\d.,]){n} {m[2]}\b", fact):
            return m[0]                                                        # nothing in the fact backs it: the check says so
        return f"{n} {m[2]}"
    return re.sub(rf"(?i)(?<!half )(?<!quarter of )\b(a|one|{'|'.join(SMALL)}) ({SIZE})\b", size, had), digits


ONLOOKER = re.compile(r"^(?P<who>[A-Z][\w’'& -]{0,50}?(?:shareholders|investors|holders|buyers|traders|readers)) (?:can|could|may|will) (?:now )?see (?:that )?"
                      r"(?P<rest>(?=(?:[\w’'&%₹.,-]+ ){1,9}?(?:is|are|was|were|has|have|had|rose|fell|grew|made|brought|earned|lost|gained|came|stood|opened|closed|reached)\b).+)$", re.I)


def onlookers(spec, slides=None):
    """"Shareholders can see lending services brought in 18.45% of that revenue": the group was put in front of the sentence because the desk
    asked for its name, and the reader then asked why shareholders are looking on. The sentence stands without them when another slide names
    them (evening-2026-12-24-v2, E-496) → {slide: note}"""
    from repair_round import group_told
    out = {}
    for n, s in enumerate(spec["slides"], 1):
        if n == 1 or s.get("type") == "end" or slides and n not in slides:
            continue
        for box, k in [(s, "dek")] * isinstance(s.get("dek"), str) + [(s[k], i) for k in ("copy", "bullets") if isinstance(s.get(k), list)
                                                                      for i, x in enumerate(s[k]) if isinstance(x, str)]:
            m = ONLOOKER.match(box[k])
            if not m or not group_told(spec, n, str(s.get("who") or m["who"])):
                continue
            was, box[k] = box[k], m["rest"][0].upper() + m["rest"][1:]
            if box is s and (s.get("lockedCopy") or {}).get("dek") == was:
                s["lockedCopy"]["dek"] = box[k]
            s["whoTold"] = True
            out[n] = f"“{m['who']} can see …” told without its onlookers"
    return out


def planned(s, fact):
    """a plan told as something that will happen, on any line of the slide → [what changed] (E-406)"""
    import meaning_words
    out = []
    for box, k in [(s, k) for k in ("heading", "dek") if isinstance(s.get(k), str)] + [
            (s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) for i, x in enumerate(s[k]) if isinstance(x, str)]:
        new = meaning_words.as_planned(box[k], [fact]) if fact else box[k]
        if new != box[k]:
            out.append(f"“{box[k]}” is a plan in its fact: “{new}”")
            box[k] = new
            if box is s and (s.get("lockedCopy") or {}).get(k):
                s["lockedCopy"][k] = new
    return out


def set_right(s, pack):
    """the plan's own heading or dek carries the wrong distance and no words call may change those lines: code prints the one its two prices
    give and adds it to the slide's fact, where the render looks figures up → [what changed]"""
    every, out = [r.get("text") or "" for r in pack.values()], []
    fact = str(s.get("fact") or (pack.get(str(s.get("cite") or "")) or {}).get("text") or "")
    for box, k in [(s, k) for k in ("heading", "dek", "openLine") if isinstance(s.get(k), str)] + [
            (s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) for i, x in enumerate(s[k]) if isinstance(x, str)]:
        new, digits = as_told(box[k], fact)
        if new == box[k]:
            continue
        out.append(f"“{box[k]}” counts as its fact does: “{new}”")
        box[k] = new
        if box is s and (s.get("lockedCopy") or {}).get(k):
            s["lockedCopy"][k] = new
        for n in digits:
            if s.get("fact"):
                s["fact"] += ("" if " · values " in s["fact"] else " · values") + " " + n
            else:
                s["worked"] = sorted({*(s.get("worked") or []), n})
    out += planned(s, fact) + head_kept(s, fact) + companys_own(s)
    for k in ("copy", "bullets"):
        for i, x in enumerate(s[k] if isinstance(s.get(k), list) else []):
            if x and (new := right_span(x, every)) not in ("", x):
                s[k][i] = new
                out.append(f"“{x}” now says this year, as its fact does")
    for k in ("heading", "dek"):
        text = right_span(s.get(k), every)
        if text != s.get(k) and text:
            out.append(f"“{s[k]}” now says this year, as its fact does")
            s[k] = text
            if (s.get("lockedCopy") or {}).get(k):
                s["lockedCopy"][k] = text
        text = str(s.get(k) or "")
        for part, why, bad in distance(text, every, str(s.get("heading") or "")):
            right = right_share(part, why) if bad else ""
            if not right:
                continue
            s[k] = text = text.replace(part, re.sub(r"^\d+(?:\.\d+)?%", right, part))
            if (s.get("lockedCopy") or {}).get(k):
                s["lockedCopy"][k] = s[k]
            if s.get("fact") and right not in s["fact"]:
                s["fact"] += ("" if " · values " in s["fact"] else " · values") + " " + right
            elif not s.get("fact"):                    # a plan's slide has no fact line yet: the plan check and merge() read it here
                s["worked"] = sorted({*(s.get("worked") or []), right})
            out.append(f"{part} is {right} by its own two prices")
    if any("now says this year" in x for x in out):                    # the slide's label and its named group told the listing too
        s.update({k: v for k, v in (("kicker", LISTED.sub("This year", str(s.get("kicker") or ""))), ("who", WHO_BOUGHT.sub(r"\1", str(s.get("who") or "")))) if v})
    return out


# ------------------------------------------------------------------ who stands behind a company, told once
DESCRIBED_BY = re.compile(r"(?<![\w-])(?<!\b[Aa] )(?<!\b[Aa]n )(?<!\b[Tt]he )([A-Z][\w&.’']*(?: [A-Z][\w&.’']*)?-(?:backed|owned|led|controlled|promoted|based|headquartered|listed)) (?=([A-Z][\w&’']+))")
STUTTER = re.compile(r"\b([A-Z][\w&]+)-(?:backed|owned|led|controlled|promoted) (?=\1\b)")


ROUNDABOUT = re.compile(r"\b([A-Z][\w&]+)[’']s ((?:[a-z]+ )?(?:business|company|firm|platform)) (?=[a-z])")


def not_roundabout(slides):
    """"PhonePe’s fintech business" stood in seven headlines for PhonePe itself (evening-2026-12-24-v2, E-435). A phrase in three or more
    lines that no fact of the post uses is the company's name; one that a fact uses ("Reliance’s retail business") is a part of it and
    stays → {phrase as printed: name}"""
    facts = " ".join(str(s.get("fact") or "") for s in slides if isinstance(s, dict)).replace("’", "'").lower()
    said = [m for s in slides if isinstance(s, dict) for k in ("heading", "title", "dek") for m in ROUNDABOUT.finditer(str(s.get(k) or ""))]
    count = {}
    for m in said:
        count.setdefault((m[1], m[2]), []).append(m)
    return {pair for pair, ms in count.items() if len(ms) >= 3 and facts.strip() and f"{pair[0]}'s {pair[1]}".lower() not in facts
            and pair[1] not in facts}


NOT_THEIRS = re.compile(r"\b(?:[Ii]ts |[Tt]he |[A-Z]\w+(?:[’']s)? )?(?:(?:[Ss]hare|[Ss]tock)?holders|[Ii]nvestors|[Oo]wners) (?:got|received|earned|made|took home) "
                        r"(₹[\d.,]+(?: (?:lakh )?crore| lakh)?) (?:in|of|as) (?:reported )?((?:[a-z-]+ )?(?:revenue|sales|turnover)|net (?:profit|income))\b")


OWNERS_TURNED = re.compile(r"\b(?:[Ii]ts |[Tt]he )?(?:(?:[Ss]hare|[Ss]tock)holders|[Ii]nvestors|[Oo]wners) (went|moved|swung|turned) (from (?:a )?(?:net )?"
                           r"(?:loss|profit)\b[^.]*? to (?:a )?(?:net )?(?:loss|profit)\b)")


def companys_own(s):
    """"Its shareholders got ₹4,889 crore in reported revenue": revenue and profit are the company's, nobody was paid them. The line had to
    name its readers and gave them the company's sales (evening-2026-12-24-v2, E-436) → [what changed]"""
    out = []
    for box, k in [(s, k) for k in ("heading", "dek") if isinstance(s.get(k), str)] + [
            (s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) for i, x in enumerate(s[k]) if isinstance(x, str)]:
        new = NOT_THEIRS.sub(lambda m: ("The company" if not m.start() or m.string[:m.start()].rstrip()[-1:] in ".!?" else "the company") + f" reported {m[1]} in {m[2]}", box[k])
        new = OWNERS_TURNED.sub(lambda m: ("The company" if not m.start() or m.string[:m.start()].rstrip()[-1:] in ".!?" else "the company") + f" {m[1]} {m[2]}", new)
        if new != box[k]:
            out.append(f"“{box[k]}” gives the company's own figure to its owners: “{new}”")
            box[k] = new
            s["whoTold"] = True                        # the group it named by force stands on the other slides (edition.copy_errors)
            if box is s and (s.get("lockedCopy") or {}).get(k):
                s["lockedCopy"][k] = new
    return out


CELL = re.compile(r"^(?:The company|It|[A-Z][\w&’'.-]*(?: [A-Z][\w&’'.-]*){0,3}) (?:made|reported|posted|had|recorded) (?:an? )?"
                  r"((?:[a-z]+ ){0,2}(?:profit|loss|revenue|sales|income|turnover)) of ((?:₹|\$)?[\d.,]*\d(?: (?:lakh )?(?:crore|lakh|million|billion|trillion))?)\.?$")


def short_cells(spec):
    """a table cell holds a figure and what it is: "The company made a net profit of ₹201 crore." stood in one, squeezed its label onto four
    lines and stopped the render (evening-2026-12-24-v2, E-438) → "₹201 crore net profit", and the post's notes that quote it follow
    → [what changed]"""
    out = []
    for s in spec.get("slides") or []:
        for r in s.get("rows") or [] if s.get("block") == "rows" else []:
            m = CELL.match(r["value"].strip()) if isinstance(r, dict) and isinstance(r.get("value"), str) else None
            if m:
                old, r["value"] = r["value"], f"{m[2]} {m[1]}"
                out.append(f"“{old}” is a sentence in a table cell: “{r['value']}”")
                for k in ("dinnerNumber", "rupeeMaths"):
                    if isinstance(spec.get(k), dict) and str(spec[k].get("text") or "").strip() == old.strip():
                        spec[k]["text"] = r["value"]
    return out


def described_once(spec, todo=None):
    """"EQT-backed Straive" stood in every headline and most deks of one post, although the name alone is enough once a slide has said who
    backs it (E-408): the cover and the first inner slide keep the description, later slides print the name → [what changed]"""
    slides, met, out = spec.get("slides") or [], set(), []

    roundabout = not_roundabout(slides)

    def told(text, n):
        if n > 1:
            text = ROUNDABOUT.sub(lambda m: m[1] + " " if (m[1], m[2]) in roundabout else m[0], text)

        def drop(m):
            pair = (m[1], re.sub(r"[’']s?$", "", m[2]))              # "EQT-backed Straive's growth" is the same company
            if n == 1 or pair not in met:
                if n > 1:
                    met.add(pair)
                return m[0]
            return ""
        return DESCRIBED_BY.sub(drop, STUTTER.sub("", text))

    for n, s in enumerate(slides, 1):
        if not isinstance(s, dict):
            continue
        fine, before = todo is None or n in todo, len(out)
        for box, k in [(s, k) for k in ("heading", "title", "dek") if isinstance(s.get(k), str)] + [
                (s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) for i, x in enumerate(s[k]) if isinstance(x, str)]:
            new = told(box[k], n)                       # read on every slide, so an untouched slide still counts as the first telling
            if new == box[k] or not fine:
                continue
            out.append(f"slide {n}: “{box[k]}” now reads “{new}”")
            box[k] = new
            if box is s and (s.get("lockedCopy") or {}).get(k):
                s["lockedCopy"][k] = new
        if len(out) > before:                           # the plan's own notes on the slide name the same people as the lines it prints
            s.update({k: DESCRIBED_BY.sub("", s[k]) for k in ("who", "openLine") if isinstance(s.get(k), str)
                      and s[k] not in " ".join(str(s.get(f) or "") for f in ("heading", "dek", "copy"))})
    return out


# ------------------------------------------------------------------ what a deal still needs
DEAL = re.compile(r"(?i)\b(?:sell(?:s|ing)?\b[^.;]{0,60}?\b(?:subsidiary|arm|unit|division|stake)|agree[ds]? (?:on \d{1,2} \w+(?: \d{4})? )?to (?:buy|acquire|sell|merge|take)|to (?:buy|acquire|merge)|acquisition|acquir\w+|merger|share purchase agreement|stake sale|takeover|demerger|amalgamat\w+|open offer|"
                  # Yes Bank and SMBC, "increase its stake from 24.9% to 62%" and "to own 62% stake": no deal by the words above, and no slide said it still needs approvals (E-661)
                  r"(?:raise|raising|increase|increasing|lift|lifting) (?:its|their) (?:stake|holding|shareholding)|to own (?:an? )?\d[\d.]*% (?:stake|of))\b")
NEEDS = re.compile(r"(?i)\b(?:subject to|conditional (?:on|upon)|pending|awaits?|awaiting|needs?|requires?)\b[^.;]{0,120}?\b(?:approvals?|clearances?|closing conditions|conditions precedent|authori[sz]ations?|"
                   r"consents?|nod)\b")
SAID = re.compile(r"(?i)\b(?:approv\w+|clearances?|conditions?|authori[sz]\w+|consents?|regulators?|nod|subject to)\b")
QUOTED = re.compile(r"^(?:the company (?:further |also )?said that |it (?:further |also )?said that |what .*?\? )", re.I)


OWN_BOARD = re.compile(r"(?i)\bboard\b[^.;]{0,40}?\bapprov\w+|\bboard-approved\b|\bapprov\w+ by (?:the|its) board\b")          # the seller's own yes is not the approval that is missing


def condition_sentences(texts):
    """{source: its sentences that say what the deal still needs, the most telling first}"""
    out = {}
    for sid, t in texts.items():
        head = t.split("\n", 1)[0]
        got = [QUOTED.sub("", s.strip(" “”\"")) for s in re.split(r"(?<=[.!?”])\s+|\n+", t) if NEEDS.search(s) and re.search(r"(?i)\b(?:deal|acquisition|transaction|merger|completion|purchase|takeover|stake)\b", s)]
        got = [s[:1].upper() + s[1:] for s in got if 5 <= len(s.split()) <= 45 and (DEAL.search(head) or DEAL.search(s))]
        if got:
            out[sid] = sorted(dict.fromkeys(got), key=lambda s: (-len(re.findall(r"\b[A-Z][a-z]+", s[1:])), len(s)))
    return out


def keep_condition(rows, texts, deep=True):
    """a deal that still needs approvals keeps that fact, in the article's own sentence. The fact check held it back because it has no
    figure ("no_checkable_figure"), and the finished post on Belrise Industries never said its purchase needs Spanish approval. deep: a post on one story gets a fact row of its own; a roundup's deal carries the line as
    `background`, so no story is counted twice"""
    held = condition_sentences(texts)
    ok = [r for r in rows if r.get("status") == "OK"]
    deal = next((r for r in ok if DEAL.search(r.get("text") or "") and any(s in held for s in r.get("verified_in") or r.get("cited") or [])), None)
    if not deal:
        return rows
    if told := next((r for r in ok if NEEDS.search(r.get("text") or "")), None):
        told["needs"] = told["text"]
        return rows
    sid = next(s for s in deal.get("verified_in") or deal.get("cited") if s in held)
    line = held[sid][0]
    if not deep:
        deal.update(needs=line, background=line)
        return rows
    row = next((r for r in rows if r.get("status") != "OK" and NEEDS.search(r.get("text") or "")), None)
    if row is None:
        top = max([int(re.sub(r"\D", "", str(r.get("id"))) or 0) for r in rows], default=0)
        row = {"id": f"F{top + 1:02d}", "who": deal.get("who") or ""}
        rows.append(row)
    import fact_pack
    row.update(text=line, figures=sorted("".join(x) for x in fact_pack.norm_figs(line)), verified_in=[sid], cited=[sid], sources=[sid], status="OK", reason="condition", needs=line)
    return rows


def condition(slides, pack):
    """a post that tells a deal says once what it still needs"""
    need = next((r for r in pack.values() if r.get("status", "OK") == "OK" and r.get("needs")), None)
    lines = [str(x) for s in slides[:-1] for k in ("title", "heading", "dek", "copy", "bullets", "items", "rows") for x in (s.get(k) if isinstance(s.get(k), list) else [s.get(k)]) if x]
    if not need or not any(DEAL.search(x) for x in lines) or any(SAID.search(OWN_BOARD.sub("", x)) for x in lines):
        return ""
    return f"the deal still needs something and no slide says so: fact {need['id']} (“{need['needs'][:140]}”)"


SHORT = re.compile(r"\b((?i:subject to|conditional (?:on|upon)|pending|awaiting))\s+((?:(?!\b(?:including|such as|which|who|and the)\b)[\w'’-]+\s+){0,6}?(?:approvals?|clearances?|closing conditions|"
                   r"conditions precedent|authori[sz]ations?|consents?))\b(?:\s+and\s+((?:[\w'’-]+\s+){0,2}(?:approvals?|clearances?|conditions))|"
                   r"( (?:from|by|of) (?:the )?(?:[A-Z][\w&]*(?: of(?= [A-Z]))?\s?)+))?")


def short_condition(line):
    """the source's words in one short sentence: "The deal is still subject to regulatory and contractual approvals." """
    m = SHORT.search(line or "")
    if not m and (n := re.search(r"\b(?:requires?|needs?)\s+((?:(?!\b(?:its|their|the)\b)[\w'’-]+\s+){0,5}?(?:approvals?|clearances?|consents?))\b", line or "")):
        return f"The deal still needs {n[1]}."
    return f"The deal is still {m[1].lower()} {m[2]}{' and ' + m[3] if m[3] else (m[4] or '').rstrip()}.".replace("still pending", "still waiting for").replace("still awaiting", "still waiting for") if m else ""


def add_condition(spec, pack, fine):
    """the slide words are in and none says what the deal still needs: code adds the source's short line to the last slide of that deal that
    takes it, after its words or in place of its last line. fine(n): the slide still passes its checks → the slide's number, or 0"""
    slides = spec["slides"]
    need = next((r for r in pack.values() if r.get("needs")), {})
    say = short_condition(need.get("needs"))
    if not say or not condition(slides, pack):
        return 0
    cites = lambda s: s.get("cite") if isinstance(s.get("cite"), list) else [s.get("cite")]  # noqa: E731
    mine = [n for n in range(len(slides) - 1, 1, -1) if any(c == need["id"] or DEAL.search((pack.get(c) or {}).get("text") or "") for c in cites(slides[n - 1]))]
    for n in mine:
        s = slides[n - 1]
        key = {"para": "copy", "bullets": "bullets", "numbered": "items"}.get(s.get("block"))
        had = s.get(key) if key else None
        if not isinstance(had, list) or not had or not all(isinstance(x, str) for x in had):
            continue
        for new in ([*had, say], [*had[:-1], say]):
            s[key] = new
            if fine(n):
                return n
        s[key] = had
    return 0


def saved(spec, pack, fine):
    """a post whose words are written: its wrong distances and its missing condition put right → [what changed]"""
    slides = spec["slides"]
    out = [f"slide {n}: {x}" for n, s in enumerate(slides[:-1], 1) if n > 1 for x in set_right(s, pack)]
    if any(s.get("builtBy") == "slide_build" for s in slides) and (n := add_condition(spec, pack, fine)):
        out.append(f"slide {n}: what the deal still needs, in the source's words")
    return out


def field_text(v):
    return "\n".join(" ".join(str(x) for x in (i.values() if isinstance(i, dict) else [i]) if x) for i in v) if isinstance(v, list) else str(v or "")


# ------------------------------------------------------------------ a forecast stays a forecast
FORECAST = re.compile(r"(?i)\b(?:expect\w*|estimat\w*|forecast\w*|project(?:s|ed|ions?)|predict(?!abl)\w*|could|may(?! \d)|might|likely|target\w*|aims?|guidance|proposed|proposes)\b")
HEDGE = re.compile(r"(?i)\b(?:expect\w*|estimat\w*|est\.|forecast\w*|project(?:s|ed|ions?)|predict(?!abl)\w*|could|may(?! \d)|might|would|will|likely|target\w*|aims?|aiming|goal|guid(?:ance|es|ed)|"
                   r"seen|sees|plans?|planned|propos\w+|if|set to|to (?:buy|raise|invest|spend|acquire|sell|build)|up to|as much as|bets?|odds|chance|probability|pric(?:es|ing) in|awaits?|outlook|agree[sd]?|"
                   r"potential\w*|can|due|schedul\w*|wants?)\b")


HEAD_HEDGE = re.compile(HEDGE.pattern[:-3] + r"|weigh(?:s|ed|ing)?|consider(?:s|ed|ing)?|seeks?|sought|asks?|asked|mulls?|eyes|faces|risks?|hopes?|draft|pegs?|unlikely|to (?!their\b|the\b|its\b|this\b|that\b|about\b|nearly\b|around\b|over\b|new\b)[a-z]{3,})\b")
HEAD_FORECAST = re.compile(FORECAST.pattern.replace("|proposed|proposes", ""))          # "its proposed ₹720 crore IPO" names the sale, and so may a headline
TELLER = re.compile(r"(?i)\b(?:expects?|estimates?|forecasts?|predicts?|projects?|sees|says?|said|reckons|believes?|warns?|according to)\b|\?|^\W*(?:if|whether|will|can|could|watch)\b")     # rules the whole line
PROPOSED = re.compile(r"(?i)(?<!(?:the|its|his|her|any|new) )(?<!(?:an|as) )(?<!\ba )(?<!their )(?<!['’]s )\b(?:has |have |had )?(?:proposed|proposes)\b(?! [\w₹$,.-]+ (?:ipo|deal|merger|issue|buyback|acquisition)\b)")
MAYBE = re.compile(r"(?i)\b(?P<h>could|may(?! \d)|might|(?:is|are|was|were) (?:likely|expected|projected|estimated|forecast|seen)(?= to\b)|expects?|estimates?|forecasts?|projects?|targets?|aims)\b")
MOVES = {"down": r"slows?|slowed|eases?|eased|moderat(?:es?|ed)|cools?|cooled|cuts?|reduc(?:es?|ed)|shrinks?|shrank|narrow(?:s|ed)?|falls?|fell|drops?|dropped|declin(?:es?|ed)|slips?|slipped|slides?|slid|dips?|dipped|weakens?|weakened|loses?|lost",
         "up": r"rises?|rose|grows?|grew|gains?|gained|climbs?|climbed|jumps?|jumped|surg(?:es?|ed)|increas(?:es?|ed)|widens?|widened|expands?|expanded|accelerat(?:es?|ed)|doubl(?:es?|ed)|improv(?:es?|ed)|raises?|raised|lifts?|lifted"}
MOVES = {k: re.compile(rf"(?i)(?<![\w-])(?:{v})(?![\w-])") for k, v in MOVES.items()}
DECIDES = re.compile(r"(?i)\b(?:sets?|gives?|fixes|orders?|makes?|bans?|approves?|ties|brings?|extends?|allows?|lets|gets?|tightens?|eases?|changes?|adds?|starts?|ends?|requires?)\b")
# what only a fact says of a thing that did move: "closed down 0.1%", "banks lowered home loan rates"
MOVED = {"down": re.compile(r"(?i)\b(?:down|lower(?:s|ed)?|weaker|below|lowest)\b"), "up": re.compile(r"(?i)\b(?:up|higher|stronger|above|highest)\b(?! to\b)")}
LATER = re.compile(r"(?i)\b(?:next|coming|by|soon|ahead|(?:in|from) (?:20\d\d|early|late|(?:Jan|Febr)uary|March|April|May|June|July|August|(?:Sept|Nov|Dec)ember|October))\b")
IN_FORCE = re.compile(r"(?i)\b(?:which|that)\s+(?:[\w&.’'-]+\s+){1,3}$")
THEN = re.compile(r"(?i),\s(?!\d{3})|;\s|\s(?:as|while|after|before|but|and|when|because|though|although|despite|which|amid)\s")
SMALL_WORDS = set("will would could might must shall have been this that with from they their them these those than more less after before about around over under into onto also when where which while first next last year month".split())


def stems(text):
    """the words a line is about, in a form that "listed", "listing" and "listings" share"""
    return {re.sub(r"(?:ings?|ed|es|s|e)$", "", w)[:7] for w in re.findall(r"[a-z][a-z-]{3,}", text.lower()) if w not in SMALL_WORDS and not any(m.fullmatch(w) for m in MOVES.values())}


def way(text):
    return {k for k, m in MOVES.items() if m.search(text)}


def unsettled(head, rows):
    """(the part of the headline, the source's own hedge word, the source's words) where a headline tells as happening or decided what its fact
    only estimates or proposes, figure or none. "Sebi gives newly listed companies a later start" for "…, Sebi proposed" (midday-2026-12-25-v2);
    "retail credit growth slows" for "could reduce overall retail credit growth" (evening-2026-12-26-v2), which a "weighs" about something else
    in the same headline must not clear"""
    if TELLER.search(head):
        return None
    sentences = [x for r in rows for x in SENTENCES.split(bare(r.get("text"))) if x.strip()]
    for part in THEN.split(head):
        if HEAD_HEDGE.search(part) or clause_check.NOT_SAID.search(part):
            continue
        about, moves = stems(part), way(part)
        for x in sentences:
            if (m := PROPOSED.search(x)) and not (IN_FORCE.search(x[:m.start()]) and re.search(r"(?i)(?<!will )(?<!would )\b(?:takes?|took|in(?:to)?) (?:effect|force)\b", x)):
                who = re.search(r"([A-Z][\w&.’'-]*)\W*$", x[:m.start()])
                deed = about - (stems(who[1]) if who else set())
                near = len(deed & stems(x))
                done = who and any(who[1] in y and len(deed & stems(y)) >= near for y in sentences if not PROPOSED.search(y) and not MAYBE.search(y))
                if who and not done and re.match(rf"\W*(?:The )?{re.escape(who[1])}\b", part) and near >= (1 if DECIDES.search(part) else 2):
                    return part.strip(), m[0].strip(), x
        first = min((v.start() for m in MOVES.values() if (v := m.search(part))), default=0)
        subject = stems(part[:first]) if first and not LATER.search(part) else set()
        sure, maybe, moved = [], [], False
        for x in sentences:
            so_far = ""
            for c in THEN.split(x):
                m = MAYBE.search(c)
                deed = re.match(r"\W*(?:to )?([a-z]{3,})\b", c[m.end():]) if m else None
                so_far = "" if m else so_far + " " + c                   # "growth across banks and NBFCs eased": the subject stands before the "and"
                if not m and subject and subject <= stems(so_far) and any(MOVES[k].search(c) or MOVED[k].search(c) for k in moves):
                    moved = True                                         # it did happen; that it may go further is another matter
                if moves & way(c) or deed and re.search(rf"\b{re.escape(deed[1])}e?s\b", part):
                    (maybe if m else sure).append((len(about & stems(c if m else so_far)), m["h"] if m else "", c))
        best = max(maybe, default=(0, "", ""))
        if not moved and best[0] >= 2 and best[0] > max((n for n, *_ in sure), default=0):
            return part.strip(), best[1], best[2]
    return None


def doubted(part, word):
    """the same words with the source's doubt kept, or "" where code can't word it: "retail credit growth may slow" """
    if re.search(r"(?i)propos", word):
        if m := re.fullmatch(r"(.+?) (?:gives|grants|offers|allows) (.+?) (an? .+)", part):
            return f"{m[1]} proposes {m[3]} for {m[2]}"
        return re.sub(r"\bsets\b", "proposes", part, count=1) if re.search(r"\bsets\b", part) else ""
    v = next((v for m in MOVES.values() if (v := m.search(part))), None)
    return f"{part[:v.start()]}may {plain_verb(v[0])}{part[v.end():]}" if v and plain_verb(v[0]) in BASES else ""


def head_kept(s, fact):
    """the headline gets that wording by code, no call, where it still fits on its two lines → [what changed]"""
    head = str(s.get("heading") or "")
    found = unsettled(head, [{"text": fact}]) if fact else None
    new = found and doubted(*found[:2])
    if not new or len((line := head.replace(found[0], new)).split()) > (9 if s.get("n") == 1 else 12) or len(line) > HEAD_FITS or unsettled(line, [{"text": fact}]):
        return []
    s["heading"] = line
    if (s.get("lockedCopy") or {}).get("heading"):
        s["lockedCopy"]["heading"] = line
    return [f"“{head}” is “{found[1]}” in its fact: “{line}”"]


HEAD_FITS = 62              # letters on two lines; the plan's own limits are 12 words, 9 on the cover
PAST = {"fell": "fall", "rose": "rise", "grew": "grow", "slid": "slide", "shrank": "shrink", "lost": "lose"}


def plain_verb(v):
    v = v.lower()
    return PAST.get(v) or next((b for b in (re.sub(r"(?:es|ed|s|d)$", "", v), re.sub(r"(?:s|d)$", "", v)) if b in BASES), v)


BASES = set("slow ease moderate cool cut reduce shrink narrow fall drop decline slip slide dip weaken lose rise grow gain climb jump surge increase widen expand accelerate double improve raise lift".split())


def forecast(s, rows):
    """"AE Group's margin is above 30%" for "is estimated above 30%": the slide prints the figure of an estimate, a target or a "could" and no
    word on it says so. The headline answers for itself: a "sees" in the body is no cover for it"""
    from fact_pack import NOT_FIGURES
    head = "\n".join(field_text(s.get(k)) for k in ("title", "heading"))
    told = head + "\n" + "\n".join(field_text(s.get(k)) for k in ("dek", "rows", "items", "bullets", "copy"))
    for text, hedge, source in ((head, HEAD_HEDGE, HEAD_FORECAST), (told, HEDGE, FORECAST)):
        if hedge.search(text):
            continue
        said = {(f["num"], f["unit"]) for f in fig_meaning.read(text, NOT_FIGURES)}
        for r in rows:
            for f in fig_meaning.read(bare(r.get("text")), NOT_FIGURES):
                if (word := source.search(f["clause"])) and (f["num"], f["unit"]) in said:
                    return [f"prints {f['num']}{f['unit']} as a fact; its source says “{word[0]}” (“{f['clause'][:80]}”): keep that word"]
    if found := unsettled(head, rows):
        part, word, source = found
        return [f"the headline tells “{part[:60]}” as settled; its source says “{word}” (“{source.strip()[:80]}”): say “{doubted(part, word) or ('proposes' if 'propos' in word.lower() else 'may')}”"]
    return []


# ------------------------------------------------------------------ which quarter a figure is of
PROMISE = re.compile(r"(?i)\b(?:keeps?(?! (?:\w+ing|less|more|fewer)\b)|retains?|(?:stays?|remains?) (?:safe|secure|protected|available|the same|unchanged|unaffected)|continues? to (?:get|receive|have)|"
                     r"will (?:not lose|keep(?! \w+ing\b)|always|still (?:get|receive|have|pay|buy|be (?:able|sold|available)))|won['’]t (?:lose|change|be)|no (?:change|impact|disruption|effect|risk)|unaffected|unchanged|safe|secured?|protect(?:s|ed)|"
                     r"guarantee[ds]?|ensures?|assure[ds]?|always|never|without (?:any )?(?:risk|loss|disruption))\b")
OPEN = re.compile(r"(?i)^\W*(?:watch|see|next|ask|check|track|if|will|can|does|do|is|are)\b|\bwhether\b|\?")
KEPT = re.compile(PROMISE.pattern + r"|(?i:\bcontinu\w*|\bmaintain\w*|\bcommit\w*|\bkept\b|\bheld\b|\bleft\b|\bretained\b)")
# what a borrower hands over, not a promise: "government bonds as a guarantee", "a loan secured by property" (E-326)
PLEDGE = re.compile(r"(?i)\bas (?:a |the |their )?(?:guarantee|security)\b|\bsecured (?:(?:by|against|on|with)\b|(?:loans?|debt|bonds?|credit|lending|lenders?|borrow\w*)\b)")
# where a reader's attention goes, not a promise: "the figure owners keep in mind", "keeps the focus on margins" (E-329)
HEED = re.compile(r"(?i)\bkeep(?:s|ing)?\s+(?:(?:[\w’'%₹.,-]+\s+){0,4}?in (?:mind|view|sight|focus)\b|(?:close )?(?:track|tabs|watch)\b|(?:an?|one|both|their|a close)\s+(?:close\s+)?eyes?\b|"
                  r"(?:the |their |its )?(?:focus|spotlight|attention)\b)")
SOME = re.compile(r"(?i)\b(?:select|some|certain|partly|partial\w*|limited)\b")
SO = re.compile(r"(?i)[,;] (?:so|which is why|that is why|therefore)\s")


CROWD = r"(?:share|stock|unit|bond|policy)?holders|investors|customers|lenders|borrowers|depositors|employees|workers|farmers|patients|regulators?"
# "shareholders back a sale" when no article speaks of a vote: the slide has to name its group, and a writer made it act (E-318)
DECIDED = re.compile(rf"(?i)\b(?P<who>{CROWD})\b(?:\s+(?:in|of|at)(?:\s+[A-Z][\w&.-]*){{1,5}})?(?:\s+(?:have|has|had|also|now|already|will|are|is|were|was))*\s+"
                     r"(?P<did>back(?:s|ed|ing)?|approv(?:e|es|ed|ing)|support(?:s|ed|ing)?|endors(?:e|es|ed|ing)|vot(?:e|es|ed|ing)|agree(?:s|d|ing)?|accept(?:s|ed|ing)?|"
                     r"welcom(?:e|es|ed|ing)|cheer(?:s|ed|ing)?|reject(?:s|ed|ing)?|oppos(?:e|es|ed|ing)|demand(?:s|ed|ing)?)\b")
REACTED = re.compile(r"(?i)^(?:back|support|welcom|cheer|demand)")                            # a mood; every other deed is a decision with a record
SAME_DEED = ((("back", "approv", "support", "endors", "vot", "agree", "accept"),
              r"back(?:s|ed|ing)?\b|approv|support|endors|vot(?:e|ing)|agree|accept|nod\b|clear(?:s|ed|ance)|go-ahead|green[- ]?(?:light|signal|lit)|consent|sanction|permi(?:ssion|tted)|passed\b"),
             (("welcom", "cheer"), r"welcom|cheer"), (("reject", "oppos"), r"reject|oppos|turned down|refus|voted against|den(?:y|ied)|block"), (("demand",), r"demand|asked for"))
# a slide says "regulators" where the article names one, and "shareholders" where it says members or investors
SAME_GROUP = {"regulator": r"regulator|\bsebi\b|\brbi\b|reserve bank|central bank|\bcci\b|competition (?:commission|authority)|\bcade\b|\birdai\b|\bfda\b|\bnclt\b|tribunal|ministry|"
                           r"government|authorit(?:y|ies)|stock exchanges?|\bcourt|commission\b|watchdog",
              "shareholder": r"(?:share|stock)holder|investor|\bmembers\b|unitholder", "stockholder": r"(?:share|stock)holder|investor", "investor": r"investor|(?:share|stock|unit)holder",
              "lender": r"lender|\bbanks?\b|creditor", "employee": r"employee|worker|staff|union", "worker": r"employee|worker|staff|union"}
STILL_OPEN = re.compile(r"(?i)\b(?:subject to|pending|await\w*|needs?|requir\w+|seek\w*|sought|yet to|appl(?:y|ied|ication)|conditional|if|unless|until|would|may|could|will|expect\w*|to be|must)\b")
OPEN_LINE = re.compile(r"(?i)\b(?:will|would|may|could|if|must|yet|once|until|needs?|subject to|pending)\b")


def decided(line, source):
    """the group a line lets decide or react, when no sentence of the article says that group did. An approval the article gives in other
    words ("SEBI's nod", "cleared by the Competition Commission") stands; one that is only awaited is no approval (PR 650's check turned
    "Regulators approved the sale" into "Regulators saw the sale"; Archit 25 Dec 23:23 IST, E-388)"""
    m = DECIDED.search(line)
    if not m:
        return ""
    who, did = m["who"].lower().rstrip("s"), m["did"].lower()
    deeds = next((d for keys, d in SAME_DEED if any(did.startswith(k) for k in keys)), re.escape(did[:5]))
    group = SAME_GROUP.get(who) or re.escape(who)
    done = not REACTED.match(did) and not OPEN_LINE.search(line)
    said = any(re.search(rf"(?i){group}", x) and (d := re.search(rf"(?i)\b(?:{deeds})", x)) and not (done and awaited(x, d)) for x in source)
    return "" if said else m["who"]


def awaited(sentence, deed):
    """the clause of this deed says it is still to come: "subject to approval by the regulator", never "approved the plan, which needs …\""""
    start = max(sentence.rfind(c, 0, deed.start()) for c in ",;:") + 1
    ends = [k for k in (sentence.find(c, deed.end()) for c in ",;:") if k > 0]
    return bool(STILL_OPEN.search(sentence[start:deed.end()]) or re.match(r"(?i)[^,;:]{0,30}\b(?:is |are )?(?:pending|awaited|required|needed)\b", sentence[deed.end():min(ends, default=len(sentence))]))


NOTHING = re.compile(r"(?i)\b(?:no|nothing) (?:[\w-]+ ){0,3}?(?:is|are|was|were|has been|have been) (?:yet |being |so far )?(?:promised|guaranteed|assured)\b|"
                     r"\b(?:not|never) (?:yet |been |being )?(?:promised?|guaranteed?|committed)\b")          # "No change is promised yet" promises nothing


def stronger(s, articles):
    """a body line that promises, or gives a cause, the article does not. "Brazilian customers keep their supply" against "plan to
    collaborate to ensure continued access to select Lupin medicines"; "The buyer is a subsidiary of Biolab, so Lupin agreed to divest"
    against an article that joins the two nowhere (E-317). The review found such lines after every picture was bought"""
    import clear_copy
    import fact_pack
    if not articles:
        return []
    source = [x for a in articles for x in fact_pack.sentences(a)]
    pairs = [" ".join(source[i:i + 2]) for i in range(len(source))]
    near = lambda words, group: max(group, key=lambda x: len(words & clear_copy.content(x)), default="")  # noqa: E731
    out = []
    for line in (x for text in clear_copy.body(s) for x in fact_pack.sentences(str(text).replace("*", ""))):
        if who := decided(line, [*source, *fact_pack.sentences(bare(s.get("fact")))]):
            out.append(f"“{line[:80]}” lets {who.lower()} decide or react, and the article says nothing of it: name them as the people it affects")
        if OPEN.search(line) or clear_copy.is_gift(line):
            continue
        plain = HEED.sub(" ", PLEDGE.sub(" ", NOTHING.sub(" ", line)))
        want = clear_copy.content(PROMISE.sub(" ", plain))
        if PROMISE.search(plain) and want:
            best = near(clear_copy.content(line), source)
            held = clear_copy.content(best)
            unsure = [w for r in (fact_pack.MAYBE, SOME) if (w := r.search(best)) and not r.search(line)]
            if len(want & held) < 0.6 * len(want) or unsure or not KEPT.search(best):
                out.append(f"“{line[:80]}” promises more than the article: say only what the fact says"
                           + (f", as unsure as “{best[:140]}”" if unsure and len(want & held) >= 0.6 * len(want) else ""))
        parts = SO.split(line, maxsplit=1)
        if len(parts) == 2 and min(len(clear_copy.content(x)) for x in parts) >= 2:
            told = clear_copy.content(parts[1])
            event = near(told, source)
            if len(told & clear_copy.content(event)) >= 0.7 * len(told):      # what follows "so" is the article's own news, not what it means for the reader
                first = clear_copy.content(parts[0])
                if not any(clear_copy.REASON.search(p) and len(told & clear_copy.content(p)) >= 0.6 * len(told) and len(first & clear_copy.content(p)) >= 0.6 * len(first)
                           for p in pairs):
                    out.append(f"“{line[:80]}” gives a cause the article does not: tell the two apart, without “so”")
    return out


def settle(s, articles, fact=""):
    """what `stronger` refuses, put right without a call: the sentence goes when the body still says something, a false "so" becomes two
    sentences, and a body of one such sentence gives way to its fact → [what was done]"""
    import fact_pack
    done, source = [], [x for a in [*articles, bare(s.get("fact")), fact] for x in fact_pack.sentences(str(a or ""))]

    def seen(x):                        # "Shareholders in Lupin back a sale" → "see a sale": true whoever decided. An approval, a vote or a
        # refusal is never reworded: unbacked, its whole sentence goes below (E-388)
        m = DECIDED.search(x) if isinstance(x, str) and decided(x, source) else None
        if not m or not REACTED.match(m["did"]) or not re.match(r"\s+(?:an?|the|its|their|this)\b", x[m.end("did"):]) or m["did"].lower().endswith("ing"):
            return x
        done.append(f"“{x[:60]}” lets {m['who'].lower()} decide, so they see it instead")
        return x[:m.start("did")] + ("saw" if m["did"].lower().endswith("ed") else "see") + x[m.end("did"):]
    for k in ("copy", "bullets", "items"):
        if isinstance(s.get(k), list):
            s[k] = [seen(x) for x in s[k]]
    if s.get("block") != "para" or not isinstance(s.get("copy"), list) or not all(isinstance(x, str) for x in s["copy"]) or not stronger(s, articles):
        return done
    judge = lambda x: stronger({"block": "para", "copy": [x]}, articles)  # noqa: E731
    left = []
    for x in (y for text in s["copy"] for y in fact_pack.sentences(text)):
        if judge(x) and len(parts := SO.split(x, maxsplit=1)) == 2:
            two = [parts[0].rstrip(" .") + ".", parts[1][:1].upper() + parts[1][1:]]
            if not any(judge(y) for y in two):
                left += two
                done.append(f"“{x[:60]}” said as two facts")
                continue
        if judge(x):
            done.append(f"“{x[:60]}” left out: the article does not say it")
        else:
            left.append(x)
    fact = " ".join(str(fact).split())
    if not left and fact and len(fact.split()) <= 25 and not judge(fact):
        left = [fact.rstrip(" .") + "."]
    if not left:
        return []
    s["copy"] = [" ".join(left)]
    return done


ORDER = {"first": 1, "second": 2, "third": 3, "fourth": 4, "last": 4, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4}
MONTH = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
MON = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
FY = r"(?:fy|financial year|fiscal year|fiscal)[ ’']?(?:20)?(\d\d)(?:[-–/](?:20)?(\d\d))?\b"
QUARTERS = re.compile(
    rf"(?i)\b(?:(?P<code>[qh][1-4])|(?P<word>first|second|third|fourth|1st|2nd|3rd|4th)[- ](?P<unit>quarter|half)\b)(?:[ ,-]*(?:of |in )?(?:the )?(?:{FY}|(?P<cal>20\d\d)\b(?![-–/])))?"
    rf"|\b(?P<from>{MON}) ?(?:[-–]|to) ?(?P<to>{MON}) (?P<y1>20\d\d )?(?:quarter|period)\b(?: of (?P<y1b>20\d\d))?"
    rf"|\b(?P<mon>{MON}) (?P<y2>20\d\d )?quarter\b(?: of (?P<y2b>20\d\d))?"
    rf"|\bquarter (?:that )?end(?:ed|ing) (?:on |in )?(?:\d{{1,2}} )?(?P<end>{MON})(?: \d{{1,2}}\b,?)?(?: (?P<y3>20\d\d))?")
OTHER_TIME = re.compile(r"(?i)\b(?:year ago|year earlier|a year before|last year|previous year|previous financial year|year-ago|previous quarter|quarter ago|quarter earlier|preceding quarter|sequential\w*|quarter-on-quarter|same (?:quarter|period))\b")


BASE = re.compile(r"(?i)\b(?:from|than|over|against|versus|vs\.?|since|compared (?:with|to))\s+(?:the\s+|its\s+)?$")          # "10% from September quarter levels"


def quarters(text):
    """[(part, {(end month, year or None)})]: "Q2 FY27", "the second quarter", "the September 2026 quarter" and "July to September 2026
    quarter" as one thing. India's financial year ends in March; a quarter "of 2026", or one with no year, may be the calendar's"""
    out = []
    for m in QUARTERS.finditer(str(text or "")):
        if BASE.search(text[:m.start()]):                # what the figure is measured from, not when it was reached
            continue
        if m["code"] or m["word"]:
            n = int(m["code"][1]) if m["code"] else ORDER[m["word"].lower()]
            half = (m["code"] or m["unit"])[0].lower() == "h"
            if half and n > 2:
                continue
            fy = next((int(g) for g in (m[5], m[4]) if g), None)            # FY2026-27 is FY27
            step = 6 if half else 3
            month = (step * n + 2) % 12 + 1
            ends = {(month, 2000 + fy - (month > 3))} if fy is not None else {(step * n, int(m["cal"]))} if m["cal"] else {(month, None), (step * n, None)}
            out.append((("H" if half else "Q") + str(n), ends))
        else:
            mon, year = m["to"] or m["mon"] or m["end"], m["y1"] or m["y1b"] or m["y2"] or m["y2b"] or m["y3"]
            if mon.lower() in ("may", "march") and mon[0].islower():
                continue
            out.append(("", {(MONTH[mon[:3].lower()], int(year) if year else None)}))
    return out


def one_quarter(a, b):
    """can the two be the same quarter? By their number when both have one, else by the month it ends in; a year counts when both give it"""
    years = lambda p: {y for _, y in p[1] if y}  # noqa: E731
    apart = years(a) and years(b) and not years(a) & years(b)
    if a[0] and b[0]:
        return a[0] == b[0] and not apart
    return a[0][:1] != "H" and b[0][:1] != "H" and not apart and bool({m for m, _ in a[1]} & {m for m, _ in b[1]})


def quarter(text, refs):
    """a figure told for another quarter than its source gives it: "₹120 crore in the third quarter" for the second. Quarters and years
    were taken off before figures were compared, so any quarter passed (E-298). The figure's own clause speaks first, then its sentence
    when that names one quarter; a clause on the year or quarter before is not judged"""
    from fact_pack import NOT_FIGURES

    def told(t):
        for sent in SENTENCES.split(t):
            whole = quarters(sent)
            for f in fig_meaning.read(sent, NOT_FIGURES):
                if f["unit"] or f["cur"]:
                    before = OTHER_TIME.search(f["clause"]) and f["unit"] != "%"
                    yield f, None if before else quarters(f["clause"]) or (whole if len(whole) == 1 else [])

    theirs = [x for t in refs for x in told(bare(t))]
    known = [q for t in refs for q in quarters(bare(t))]
    out = []
    for f, mine in told(str(text or "")):
        if not mine or len(mine) != 1:
            continue
        same = [q for r, q in theirs if r["unit"] == f["unit"] and fig_meaning.same_number(r["num"], f["num"])]
        # the source's own quarter for this figure, or, where its sentence names none, any quarter it speaks of
        if None in same:
            continue
        fits = known if any(not q for q in same) else [x for q in same for x in q]
        if same and fits and not any(one_quarter(mine[0], x) for x in fits):
            out.append(f"“{f['clause'][:80]}” gives {f['cur']}{f['num']}{f['unit']} to another quarter than its fact does")
    return out


def right_quarter(rows, texts):
    """a fact whose figure no source of it gives for that quarter is held"""
    for r in rows:
        told = [texts[x] for x in dict.fromkeys([*(r.get("verified_in") or []), *(r.get("cited") or [])]) if x in texts]
        if r.get("status") == "OK" and told and quarters(r.get("text")) and quarter(r["text"], told):
            r.update(status="HOLD", reason="quarter_not_in_source")
    return rows


# ------------------------------------------------------------------ over which time a change ran
SPANS = {
    "since listing": re.compile(r"(?i)\bsince (?:(?:its|the|their) )?(?:(?:stock |market |trading )?(?:listing|debut|ipo)\b|it (?:listed|debuted))|\b(?:from|below|above|over|under|than|against|on) (?:its|the|their) (?:listing|debut)(?:[- ]day)? price\b|\b(?:bought|buying|invested|got in) (?:in |at |on )?(?:the |its )?(?:listing|ipo|debut)\b"),
    "this year": re.compile(r"(?i)\byear[- ]to[- ]date\b|\bytd\b|\bthis year\b|\bso far in 20\d\d\b|\bsince (?:january|(?:the )?(?:start|beginning) of (?:the year|20\d\d))\b"),
    "from a year earlier": re.compile(r"(?i)\byear[- ](?:on|over)[- ]year\b|\byoy\b|\b(?:from|than|over|against|compared (?:with|to)) (?:a|the same (?:period|quarter|month)(?: of)?(?: the)?(?: a)?|last|the previous) year(?:[- ](?:ago|earlier|before))?\b"),
    "this week": re.compile(r"(?i)\b(?:this|for the|in the|over the|last|past) week\b|\bweekly\b"),
    "this month": re.compile(r"(?i)\b(?:this|for the|in the|over the|last|past) month\b|\bmonthly\b|\bmonth[- ](?:on|over)[- ]month\b"),
}
RECORD = re.compile(r"(?i)\b(?:best|worst|biggest|largest|highest|lowest|first|sharpest|steepest|strongest|weakest|most|longest)\b")      # "best day since listing" dates the record
DATED = r"\b(?: (?:in|on) (?:\d{1,2} )?" + MON + r"(?: \d{1,2}\b,?)?(?: 20\d\d)?)?"
LISTED = re.compile(r"(?i)\bsince (?:(?:its|the|their) )?(?:(?:stock |market |trading )?(?:listing|debut|ipo)|it (?:listed|debuted))" + DATED + r"|\bfrom (?:its|the|their) (?:listing|debut)(?:[- ]day)? price\b")   # "33% below its debut price" is left to the writer

BUYERS = re.compile(rf"(?i)(?:\bon \d{{1,2}} {MON}(?: 20\d\d)?, )?((?-i:(?:[A-Z][\w&.'’-]* )*))\b(shareholders|investors|holders) who bought (?:in |at |on )?(?:the |its )?(?:listing|ipo|debut){DATED} (are|were) (down|up) (\d[\d.]*%)")

WHO_BOUGHT = re.compile(r"(?i)\b(shareholders|investors|holders) who bought (?:in |at |on )?(?:the |its )?(?:listing|ipo|debut)\b.*")


def spans(text):
    """[(figure, {over which time})] for every % change of the text; its own clause speaks first, then the sentence when it holds one %"""
    from fact_pack import NOT_FIGURES
    out = []
    for sent in SENTENCES.split(str(text or "")):
        figs = [f for f in fig_meaning.read(sent, NOT_FIGURES) if f["unit"] == "%"]
        for f in figs:
            told = lambda x: {k for k, r in SPANS.items() if not (k == "since listing" and RECORD.search(x)) and r.search(x)}  # noqa: E731
            out.append((f, told(f["clause"]) or (told(sent) if len(figs) == 1 else set())))
    return out


def span(text, refs):
    """"down 33% since listing" for a fact that says "down 33% year-to-date": the share had lost 29.5% since its listing (E-320)"""
    theirs, out = [x for t in refs for x in spans(bare(t))], []
    for f, mine in spans(text):
        same = [s for r, s in theirs if fig_meaning.same_number(r["num"], f["num"])]
        if mine and same and all(same) and not any(mine & s for s in same):
            out.append(f"“{f['clause'][:80]}” counts {f['num']}% {min(mine)}; its fact counts it {min(set().union(*same))}")
    return out


def right_span(text, refs):
    """the text with "since listing" told as "this year", where that puts it right. "Shareholders who bought at listing were down 33%" gives
    buyers a loss no fact gives them: "The stock was down 33% this year for shareholders"."""
    def buyers(m):
        first = "The" if not text[:m.start()].strip() or text[:m.start()].rstrip()[-1] in ".!?" else "the"
        whose = f"{m[1]}{m[2].lower()}" if m[1] else m[2].lower()       # "Vedanta shareholders who bought …" keeps its company (E-323)
        # the group stands at the end: the who rule refuses an opening "For shareholders, …", so the line stopped the render (E-340)
        return f"{first} stock {'is' if m[3].lower() == 'are' else 'was'} {m[4].lower()} {m[5]} this year for {whose}"
    text = text if isinstance(text, str) else ""
    new = BUYERS.sub(buyers, LISTED.sub("this year", text))
    wrong = lambda x: span(x, refs) or fig_meaning.moved_day(x, refs)  # noqa: E731
    return new if new != text and wrong(text) and not wrong(new) and "this year this year" not in new else text


def slide(s, rows, pack, fields=("kicker", "title", "heading", "dek", "rows", "items", "bullets", "copy")):
    """[problem] of one slide against the facts it cites (rows) and the whole table (pack)"""
    if not rows:
        return []
    refs, every, head, out = [r.get("text") or "" for r in rows] + [str(s.get("fact") or "")], [r.get("text") or "" for r in pack.values()], str(s.get("heading") or ""), []
    for k in fields:
        if text := field_text(s.get(k)):
            out += [f"{k}: {x}" for x in fig_meaning.compare(text, refs) + owner(text, refs, every, head) + not_close(text, refs) + quarter(text, refs) + span(text, refs) + [why for _, why, bad in distance(text, every, head) if bad]]
            told = refs + [str(r.get(x) or "") for r in rows for x in ("why", "background", "compare")]
            words = meaning_words.swapped(text, told, edition_year(pack), slide=True, head=k in ("heading", "rows"), table=every)
            out += [f"{k}: {x}" for x in words or clause_check.opposite(text, told) + clause_check.promised(text, told)]          # one fault, one message
    return out + forecast(s, rows)


def edition_year(pack):
    """the year most of the post's facts speak of: a date on a slide seldom prints its own"""
    years = re.findall(r"\b20\d\d\b", " ".join(str(r.get("text") or "") for r in pack.values()))
    return int(max(years, key=years.count)) if years else None


NOT_AS_FACT = "says more than its fact"            # preflight.financial knows these lines by it: no sign-off passes over one


def against(slug, spec):
    """the finished post against its saved fact table, at the render and at the sign-off; a post without one is not judged here"""
    import fact_pack
    f = fact_pack.ROOT / "studio/carousels" / slug / "facts.json"
    if not f.is_file():
        return []
    import slide_build
    pack = slide_build.facts(slug)
    out = [f"slide {n}: {NOT_AS_FACT}: {x}" for n, s in enumerate(spec["slides"][:-1], 1) for x in slide(s, [pack[c] for c in slide_build.cites(s) if c in pack], pack)]
    need = condition(spec["slides"], pack)
    import deal_words
    out += deal_words.stops(slug, spec, pack)
    return out + [need] if need else out


def main(slugs):
    import slide_build
    for slug in slugs:
        try:
            found = against(slug, slide_build.load(slug))
        except (OSError, ValueError) as exc:
            found = [f"not read: {exc}"]
        print("\n".join(f"{slug}: {x}" for x in found or ["PASS"]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
