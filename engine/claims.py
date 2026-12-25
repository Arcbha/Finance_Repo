#!/usr/bin/env python3
"""engine/claims.py — whose figure it is, what kind of price it is, what it works out to, and what a deal still needs (Archit's brief of
25 December 2026, "financial and editorial integrity"; E-291). fig_meaning.py reads one figure in its clause; these read a slide
against the facts it stands on. No AI.

  owner      a right number under the wrong company: "Belrise Industries' margin is above 30%" when the fact gives that to AE Group
  not_close  a price of the trading day called a close, also when the same fact names a second day's close, which used to hide it
  distance   "around 30% below its ₹538 high" beside a close of ₹349.80: 35%, worked out here from the two prices
  forecast   an estimate, a target or a "could" printed as if it had happened
  condition  what a deal still needs ("subject to regulatory approvals, including …"), kept in the source's words and told on a slide

  python3 engine/claims.py <slug> [...]     what the checks say about a saved post
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import fig_meaning  # noqa: E402

# words of a company's name that name no company on their own
COMMON = set("group industries finance financial bank limited ltd india indian holding holdings investment investments motor motors metal metals steel power "
             "company corporation corp inc food foods consumer uk us global international services service enterprise enterprises new "
             "exchange board state union national nse bse ebitda pat fy27 fy26 fy28 january february march april may june july august september october november december cpi wpi gdp inflation "
             "net gross total elevated revenue profit loss sales order operating consolidated quarterly annual average spot crude gold silver oil temporary extra".split())


def own(names):
    return {n for n in names if n not in COMMON and len(n) > 1 and not re.fullmatch(r"[\d.,]+", n)}


def bare(fact):
    """the fact's sentence without the table's furniture: its key, who it matters to, and the list of values the audit reads"""
    parts = re.split(r" · values [^`]*", str(fact or ""))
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
        found, fine = [], False
        me = runs(subject) if mine is about else runs(f["clause"])
        for named, figures in facts:
            for r in figures:
                if r["unit"] != f["unit"] or not fig_meaning.same_number(r["num"], f["num"]):
                    continue
                theirs = own(r["names"]) & known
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


def set_right(s, pack):
    """the plan's own heading or dek carries the wrong distance and no words call may change those lines: code prints the one its two prices
    give and adds it to the slide's fact, where the render looks figures up → [what changed]"""
    every, out = [r.get("text") or "" for r in pack.values()], []
    for k in ("heading", "dek"):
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
            out.append(f"{part} is {right} by its own two prices")
    return out


# ------------------------------------------------------------------ what a deal still needs
DEAL = re.compile(r"(?i)\b(?:agree[ds]? to (?:buy|acquire|sell|merge|take)|to (?:buy|acquire|merge)|acquisition|acquir\w+|merger|share purchase agreement|stake sale|takeover|demerger)\b")
NEEDS = re.compile(r"(?i)\b(?:subject to|conditional (?:on|upon)|pending|awaits?|awaiting|needs?|requires?)\b[^.;]{0,120}?\b(?:approvals?|clearances?|closing conditions|conditions precedent|authori[sz]ations?|"
                   r"consents?|nod)\b")
SAID = re.compile(r"(?i)\b(?:approv\w+|clearances?|conditions?|authori[sz]\w+|consents?|regulators?|nod|subject to)\b")
QUOTED = re.compile(r"^(?:the company (?:further |also )?said that |it (?:further |also )?said that |what .*?\? )", re.I)


def condition_sentences(texts):
    """{source: its sentences that say what the deal still needs, the most telling first}"""
    out = {}
    for sid, t in texts.items():
        head = t.split("\n", 1)[0]
        got = [QUOTED.sub("", s.strip(" “”\"")) for s in re.split(r"(?<=[.!?”])\s+|\n+", t) if NEEDS.search(s) and re.search(r"(?i)\b(?:deal|acquisition|transaction|merger|completion|purchase|takeover|stake)\b", s)]
        got = [s[:1].upper() + s[1:] for s in got if 8 <= len(s.split()) <= 45 and (DEAL.search(head) or DEAL.search(s))]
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
    if not need or not any(DEAL.search(x) for x in lines) or any(SAID.search(x) for x in lines):
        return ""
    return f"the deal still needs something and no slide says so: fact {need['id']} (“{need['needs'][:140]}”)"


SHORT = re.compile(r"\b((?i:subject to|conditional (?:on|upon)|pending|awaiting))\s+((?:(?!\b(?:including|such as|which|who|and the)\b)[\w'’-]+\s+){0,6}?(?:approvals?|clearances?|closing conditions|"
                   r"conditions precedent|authori[sz]ations?|consents?))\b(?:\s+and\s+((?:[\w'’-]+\s+){0,2}(?:approvals?|clearances?|conditions))|"
                   r"( (?:from|by|of) (?:the )?(?:[A-Z][\w&]*(?: of(?= [A-Z]))?\s?)+))?")


def short_condition(line):
    """the source's words in one short sentence: "The deal is still subject to regulatory and contractual approvals." """
    m = SHORT.search(line or "")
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
FORECAST = re.compile(r"(?i)\b(?:expect\w*|estimat\w*|forecast\w*|project(?:s|ed|ions?)|predict\w*|could|may(?! \d)|might|likely|target\w*|aims?|guidance|proposed|proposes)\b")
HEDGE = re.compile(r"(?i)\b(?:expect\w*|estimat\w*|est\.|forecast\w*|project(?:s|ed|ions?)|predict\w*|could|may(?! \d)|might|would|will|likely|target\w*|aims?|aiming|goal|guid(?:ance|es|ed)|"
                   r"seen|sees|plans?|planned|propos\w+|if|set to|to (?:buy|raise|invest|spend|acquire|sell|build)|up to|as much as|bets?|odds|chance|probability|pric(?:es|ing) in|awaits?|outlook|agree[sd]?|"
                   r"potential\w*|can|due|schedul\w*|wants?)\b")


def forecast(s, rows):
    """"AE Group's margin is above 30%" for "is estimated above 30%": the slide prints the figure of an estimate, a target or a "could" and no
    word on it says so"""
    from fact_pack import NOT_FIGURES
    told = "\n".join(field_text(s.get(k)) for k in ("title", "heading", "dek", "rows", "items", "bullets", "copy"))
    if HEDGE.search(told):
        return []
    said = {(f["num"], f["unit"]) for f in fig_meaning.read(told, NOT_FIGURES)}
    for r in rows:
        for f in fig_meaning.read(bare(r.get("text")), NOT_FIGURES):
            if (word := FORECAST.search(f["clause"])) and (f["num"], f["unit"]) in said:
                return [f"prints {f['num']}{f['unit']} as a fact; its source says “{word[0]}” (“{f['clause'][:80]}”): keep that word"]
    return []


def slide(s, rows, pack, fields=("kicker", "title", "heading", "dek", "rows", "items", "bullets", "copy")):
    """[problem] of one slide against the facts it cites (rows) and the whole table (pack)"""
    if not rows:
        return []
    refs, every, head, out = [r.get("text") or "" for r in rows] + [str(s.get("fact") or "")], [r.get("text") or "" for r in pack.values()], str(s.get("heading") or ""), []
    for k in fields:
        if text := field_text(s.get(k)):
            out += [f"{k}: {x}" for x in owner(text, refs, every, head) + not_close(text, refs) + [why for _, why, bad in distance(text, every, head) if bad]]
    return out + forecast(s, rows)


def against(slug, spec):
    """the finished post against its saved fact table, at the render and at the sign-off; a post without one is not judged here"""
    import fact_pack
    f = fact_pack.ROOT / "studio/carousels" / slug / "facts.json"
    if not f.is_file():
        return []
    import slide_build
    pack = slide_build.facts(slug)
    out = [f"slide {n}: {x}" for n, s in enumerate(spec["slides"][:-1], 1) for x in slide(s, [pack[c] for c in slide_build.cites(s) if c in pack], pack)]
    need = condition(spec["slides"], pack)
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
