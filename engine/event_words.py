#!/usr/bin/env python3
"""engine/event_words.py — wording rules for market events, shared by the plan, the slide words and the repair round (Archit 2026-12-23).

The figures of premarket-2026-12-23 were right and three sentences still misled: "shareholders must hold the shares by 29 December" (the
record date; shares bought that day arrive a day late), "today's close" on a post read before the market opens, and "Brent above $91 lifts
fuel costs" (the source gives a price, no cost). Two of the three were written by the repair round, after the first draft had passed.

  rules(facts)   the lines a prompt gets, only for the events its facts hold
  fix(...)       those three are put right by code, with no call, and only where the facts settle the wording
  check(...)     what is left and what code can't settle (dividend, IPO, results, fundraising, tariff): a finding that steers a rewrite the
                 writer makes anyway. It never stops a post by itself.

  python3 engine/event_words.py <slug> [...]     what it would change and say on a saved post, no AI
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
WEEKDAY = r"(?:Mon|Tue(?:s)?|Wed(?:nes)?|Thu(?:rs)?|Fri|Sat(?:ur)?|Sun)(?:day)?"
DATE = rf"(?:{WEEKDAY},? )?\d{{1,2}} {MONTH}(?: 20\d\d)?"
HEDGE = r"(?:could|may|might|can|would|if|whether|risks?|likely|expected|possible|potential(?:ly)?)"
COST = r"(?:costs?|bills?|margins?|profits?|inflation|fares?|(?:pump|fuel|petrol|diesel|ticket|consumer|retail) prices)"
UP = {"lifts": "lift", "raises": "raise", "increases": "increase", "pushes up": "push up", "drives up": "drive up", "squeezes": "squeeze",
      "hits": "hit", "hurts": "hurt", "cuts": "cut", "adds to": "add to"}
OIL = r"(?:brent|crude|oil)"
RAISES = re.compile(rf"(?i)\b({OIL}\b(?:(?! and )[^.;:,])*?) ({'|'.join(UP)})(?= (?:[\w'’-]+ ){{0,3}}?{COST}\b)")
ROSE = re.compile(rf"(?i)\b{OIL}\b(?:(?! and )[^.;:])*?\b(?:lifted|raised|increased|pushed up|drove up|squeezed|raising|lifting|pushing up|squeezing|"
                  rf"{'|'.join(UP)})\b (?:[\w'’-]+ ){{0,3}}?{COST}\b")
HOLD = re.compile(rf"\b(?:(?:[Ss]hareholders|[Ii]nvestors|[Hh]olders|[Oo]wners|[Yy]ou) )?(?:must|need to|have to|should) (?:(?:hold|own|have)\b[^.;,]*? "
                  rf"(?:by|before|until|till)|buy\b[^.;,]*? (?:by|on|before|until|till)) (?P<date>{DATE})")
# who a sentence speaks of, from its clause's start to the verb: "Indian Oil shareholders", "Shareholders of Vedanta", "All eligible investors".
# Code may only rewrite a clause whose whole subject it has read; the rest is the writer's (E-323)
GROUP = r"(?:[Ss]hareholders|[Ii]nvestors|[Hh]olders|[Oo]wners|[Ss]tockholders|[Yy]ou)"
OPENER = r"(?:[Ss]o|[Aa]nd|[Bb]ut|[Bb]ecause|[Ww]hile|[Tt]hat|[Tt]his means|[Tt]hen|[Hh]ere,?)"
NAMED = r"[A-Z][\w&.'’-]*(?: (?:&|and|of|[A-Z][\w&.'’-]*))*"
WHO = re.compile(rf"(?P<lead>(?:{OPENER} )*)(?P<who>(?:(?:[Aa]ll|[Ee]xisting|[Ee]ligible|[Rr]etail|[Tt]he|[Cc]urrent) )*(?:(?!{GROUP}\b)(?P<name>{NAMED}) )?{GROUP}(?: (?:of|in) (?P<of>{NAMED}))?)?\s*")
TO_GET = re.compile(r" (?:to (?:get|receive|earn|qualify|claim|be eligible)|for the)\b[^.;,]*")
BUY_BY = re.compile(rf"(?i)\bbuy(?:ing)?\b[^.;]*? (?:by|on|before|until|till) (?P<date>{DATE})")
# a day with its month, or a month alone; "may" and "march" are words, so the capital counts
DATED = re.compile(rf"\b(?:(?P<day>\d{{1,2}})(?:st|nd|rd|th)? (?P<mon>{MONTH})|(?P<mon2>{MONTH})(?: (?P<day2>\d{{1,2}})(?![\d%]|[.,]\d))?)\b(?!-)(?:,? (?P<year>20\d\d)\b)?")
TODAYS = re.compile(r"(?i)(?<!before )(?<!until )(?<!after )(?<!till )(?<!watch )(?<!into )(?<!for )(?<!by )(?<!at )\btoday[’']s (clos(?:e|ing (?:price|level)))\b")
CLOSED_TODAY = re.compile(r"\b((?:closed|ended|settled|finished)\b(?:(?! (?:on|yesterday)\b)[^.;,?]){0,40}?) today\b")
EVENTS = (
    ("buyback", r"\bbuy-?backs?\b|\brecord date\b|\bbonus (?:issue|shares?)\b",
     "Buyback, bonus or dividend: the record date is the day the shares must already be in the account; a share bought that day arrives a day "
     "late. Write \"the record date is <date>\", never \"hold or buy by <date>\"; name a last day to buy only if a fact gives it."),
    ("dividend", r"\bdividends?\b", "Dividend: declared, ex-date and paid are three different days; use the fact's own word for its date."),
    ("ipo", r"\bIPOs?\b|\bprice band\b|\bissue price\b", "IPO: price band or issue price, listing price and first-day close are three different prices; name which one it is."),
    ("results", r"\b(?:net )?profits?\b.*%|\brevenue\b.*%|\bsales\b.*%|\bquarter\w*\b", "Results: say whether a change is from a year ago or from the previous quarter, as the fact does."),
    ("oil", rf"(?i)\b{OIL}\b", "Oil or another raw material: the price is the fact, a company's cost is only a possible effect. Write \"could raise\", never \"raises\" or \"lifts\", unless a fact says costs rose."),
    ("raise", r"(?i)\b(?:to raise|fundrais\w*|fund-rais\w*|QIP|rights issue|approved raising)\b", "Fundraising: approved or planned is not raised; keep the fact's own word."),
    ("tariff", r"(?i)\b(?:tariffs?|dut(?:y|ies)|levy)\b", "Tariff: proposed, agreed and in force are different; keep the fact's own stage and never write that it applies already when it is proposed."))
SESSION = "This post is read before today's trading ends: a close is \"{day}'s close\", never \"today's close\"."


def on(slug):
    """the posts with the clearer first drafts, and any post on the code path (the midday test has no fact pack)"""
    import clear_copy
    if clear_copy.on(slug):
        return True
    got = json.loads((ROOT / "studio/model-routing.json").read_text()).get("controller") or {}
    return slug in (got.get("trial_slugs") or [])


def last_session(slug):
    """the weekday whose close a pre-market or midday post can print, or "" (post-market and evening posts have today's)"""
    m = re.match(r"(premarket|midday)-(\d{4}-\d{2}-\d{2})", str(slug))
    if not m:
        return ""
    import market_gate
    return market_gate.previous_market_day(date.fromisoformat(m[2])).strftime("%A")


def session_date(slug):
    """"18 December" of that weekday: a reader who opens the post later cannot place a bare "Friday" (first review, 2026-12-25)"""
    import market_gate
    day = market_gate.previous_market_day(date.fromisoformat(re.match(r"\w+-(\d{4}-\d{2}-\d{2})", str(slug))[1]))
    return f"{day.day} {day:%B}"


def rules(slug, facts):
    """the prompt lines for the events these facts hold"""
    text = " ".join(str(x) for x in facts)
    out = [line for _, when, line in EVENTS if re.search(when, text)]
    day = last_session(slug)
    told = day and re.search(rf"\b{session_date(slug).split()[0]} {session_date(slug).split()[1][:3]}", text)
    # the date only when a fact gives it: the figure check refuses a "18" its fact lacks (Account 2 review of PR 638, 2026-12-25)
    out += [SESSION.format(day=day) + (f" Each slide that names that day gives its date once: \"{day}, {session_date(slug)}\"." if told else "")] if day else []
    return "Wording of market events:\n" + "".join(f"- {x}\n" for x in out) if out else ""


def day_of(text):
    """(day, month) of a date in words; fact rows write "Tue 29 Dec 2026", slides "29 December\""""
    m = re.search(rf"(\d{{1,2}}) ({MONTH})", str(text))
    return (int(m[1]), m[2][:3]) if m else None


def record_days(facts):
    """the record dates the facts give, by the date standing nearest to the words"""
    out = set()
    for f in map(str, facts):
        for m in re.finditer(r"(?i)record date", f):
            near = sorted((min(abs(d.start() - m.end()), abs(m.start() - d.end())), day_of(d[0])) for d in re.finditer(rf"\d{{1,2}} {MONTH}", f))
            if near:
                out.add(near[0][1])
    return out


def costs_known(facts):
    """a fact itself says a cost, bill or price moved"""
    return any(re.search(rf"(?i)\b{COST}\b", str(f)) and re.search(r"(?i)\b(?:rose|risen|higher|increas\w+|up|raised|hiked|squeez\w+|fell|cut|narrow\w*)\b", str(f))
               for f in facts)


def with_year(text, slug, facts):
    """a day or month of an earlier year keeps its year. "Shares hit their December low" and "on 24 December" stood for 24 December 2025 on a
    post of 26 December 2026, two slides after that week's close of 24 December (midday-2026-12-26-v7): read without the year, the lowest
    price of the year was this week's. Only a date whose day has come round again since is touched, and only when no newer fact shares it"""
    post = re.match(r"\w+-(\d{4})-(\d{2})-(\d{2})", str(slug))
    if not post:
        return text
    post, told = date(*map(int, post.groups())), {}
    for f in map(str, facts):
        for m in DATED.finditer(f):
            mon = (m["mon"] or m["mon2"])[:3]
            told.setdefault(mon, set()).add((int(m["day"] or m["day2"] or 0), int(m["year"] or 0)))
    out, at, done = "", 0, set()
    for m in DATED.finditer(text):
        mon, day = (m["mon"] or m["mon2"])[:3], int(m["day"] or m["day2"] or 0)
        if m["year"]:
            done.add(mon)                                               # the line gives the year once already
            continue
        same = {(d, y) for d, y in told.get(mon, ()) if not day or not d or d == day}
        if mon in done or not same or len({y for _, y in same}) != 1 or re.match(rf"\s*(?:to|and|[-–])\s*(?:\d|{MONTH}\b)", text[m.end():]) or re.search(rf"(?:\b\d{{1,2}}|\b{MONTH})(?: \d{{1,2}})?\s*(?:\bto|\band|[-–])\s*$", text[:m.start()]):
            continue                                                    # a span is the writer's
        d, y = max(same)
        if not y or (post - date(y, "JanFebMarAprMayJunJulAugSepOctNovDec".index(mon) // 3 + 1, min(d or 28, 28))).days < 350:
            continue
        out, at = out + text[at:m.end()] + f"{',' if m['day2'] else ''} {y}", m.end()
        done.add(mon)
    return out + text[at:]


def fix(text, slug, facts):
    """the wordings code can settle; anything else comes back as it was"""
    if not isinstance(text, str) or not text:
        return text
    text = with_year(text, slug, facts)
    day = last_session(slug)
    if day:
        text = TODAYS.sub(lambda m: f"{day}'s {m[1]}", text)
        text = CLOSED_TODAY.sub(lambda m: f"{m[1]} on {day}", text)
    known = record_days(facts)

    out, at = "", 0
    for m in HOLD.finditer(text):
        verb = m.start() + re.search(r"\b(?:must|need to|have to|should) ", m[0]).start()
        begin = max([at, *(x.end() for x in re.finditer(r"[.!?;:,]\s+|\n", text[:verb]))])
        who = WHO.fullmatch(text[begin:verb])
        tail = TO_GET.match(text, m.end())
        end = tail.end() if tail else m.end()
        if day_of(m["date"]) not in known or not who or not re.match(r"\s*(?:$|[.!?;,)]|(?:but|so)\b)", text[end:]):
            continue                                                    # check() tells the writer
        lead = who["lead"]
        first = not lead and (not text[:begin].strip() or text[:begin].rstrip()[-1] in ".!?")
        whom = f" for {who['who'][0].lower() + who['who'][1:] if not who['name'] else who['who']}" if who["name"] or who["of"] else ""
        if not whom and (share := re.search(rf"\b(?:hold|own|have|buy) (?:the )?({NAMED}(?:['’]s)? (?:shares?|stock))\b", m[0])):
            whom = f" for {share[1]}"                                    # "You must hold Indian Oil shares by 30 December"
        out += text[at:begin] + lead + ("The" if first else "the") + f" record date{whom}{tail[0] if tail else ''} is {m['date']}"
        at = end
    text = out + text[at:]
    if not costs_known(facts):
        text = RAISES.sub(lambda m: m[0] if re.search(rf"(?i)\b{HEDGE}\b", m[1]) or company(text, m.start()) else f"{m[1]} could {UP[m[2].lower()]}", text)
    return text


def company(text, at):
    """the oil word at this place belongs to a company's name (Indian Oil, Oil India, Crude Carriers): what it raised is no guess about a cost"""
    return bool(re.search(r"[A-Z][\w&'’-]* $", text[:at]) and text[at:at + 3] == "Oil" or re.match(r"(?:Oil|Crude|Brent) (?!Crude\b)[A-Z]", text[at:]))


def check(lines, slug, facts):
    """what still misleads in one slide's printed lines, each a finding a writer can act on"""
    out, fact = [], " ".join(str(x) for x in facts)
    known = record_days(facts)
    for x in map(str, lines):
        cut = x[:70]
        if last_session(slug) and (TODAYS.search(x) or CLOSED_TODAY.search(x)):
            out.append(f"“{cut}”: today's session has not closed; the close is {last_session(slug)}'s")
        m = HOLD.search(x) or BUY_BY.search(x)
        if m and day_of(m["date"]) in known:
            out.append(f"“{cut}”: that is the record date, not the last day to buy; write “the record date is {m['date']}”")
        if (m := ROSE.search(x)) and not re.search(rf"(?i)\b{HEDGE}\b", m[0]) and not company(x, m.start()) and not costs_known(facts):
            out.append(f"“{cut}”: the facts give the oil price, not a cost; write “could raise”")
        if re.search(r"(?i)\bdividends?\b", x) and re.search(r"(?i)\bpaid\b|\bpays\b|\breceived\b", x) and re.search(r"(?i)\bdividends?\b", fact) \
                and not re.search(r"(?i)\bpa(?:id|ys|yment|yable|yout)\b|\breceived\b", fact):
            out.append(f"“{cut}”: the fact says the dividend is declared, not paid")
        if (m := re.search(r"(?i)\blist(?:s|ed) at (₹\s?[\d,.]*\d)", x)) and re.search(rf"(?i)(?:issue price|price band)[^.;]*{re.escape(m[1])}(?![\d,]*\d)", fact) \
                and not re.search(r"(?i)\blist(?:s|ed) at\b", fact):
            out.append(f"“{cut}”: {m[1]} is the issue price or price band, not the listing price")
        year, quarter = r"(?i)\byear[- ]on[- ]year\b|\byoy\b|\bfrom a year (?:ago|earlier)\b|\bfrom last year\b", r"(?i)\bquarter[- ]on[- ]quarter\b|\bqoq\b|\bfrom (?:the )?(?:last|previous) quarter\b"
        for said, other in ((year, quarter), (quarter, year)):
            if re.search(said, x) and re.search(other, fact) and not re.search(said, fact):
                out.append(f"“{cut}”: the fact compares with {'the previous quarter' if other == quarter else 'a year ago'}")
        if (m := re.search(r"(?i)^(.*?)\braise[sd] (?:₹|\$|Rs)", x)) and not re.search(rf"(?i)\b{HEDGE}\b", m[1]) and not re.search(r"(?i)\braised\b", fact) \
                and re.search(r"(?i)\b(?:to raise|plans?|approv\w+|propos\w+|seek\w*)\b", fact):
            out.append(f"“{cut}”: the money is approved or planned, not raised yet")
        if re.search(r"(?i)\b(?:tariffs?|dut(?:y|ies))\b", x) and re.search(r"(?i)\b(?:now (?:face|pay)|took effect|takes effect|is in force|are in force|imposed)\b", x) \
                and re.search(r"(?i)\b(?:proposed|not yet in force|could|may)\b", fact) and not re.search(r"(?i)\b(?:in force from|took effect|imposed|now face)\b", fact) \
                and not re.search(rf"(?i)\b(?:{HEDGE}|not|none|once|until|before)\b", x):
            out.append(f"“{cut}”: the fact says it is proposed, not in force")
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ slides
WORDS = ("heading", "title", "dek", "sub", "bullets", "copy", "items", "rows")


def facts_of(s, pack, whole=True):
    """the texts a slide's wording is judged by: its own facts, and for dates and costs every fact of the post"""
    row = lambda r: " ".join(str(r.get(k) or "") for k in ("text", "why", "background", "compare")) if isinstance(r, dict) else str(r)  # noqa: E731
    ids = s.get("cite") or []
    ids = [ids] if isinstance(ids, str) else ids
    own = [row(pack[c]) for c in ids if c in pack] + ([str(s["fact"])] if s.get("fact") else [])
    return own + ([row(r) for c, r in pack.items() if c not in ids and re.search(r"(?i)record date", row(r))] if whole else [])


def fix_value(v, slug, facts):
    if isinstance(v, list):
        return [fix_value(x, slug, facts) for x in v]
    if isinstance(v, dict):
        return {k: fix(x, slug, facts) if k in ("name", "text", "note") else x for k, x in v.items()}
    return fix(v, slug, facts)


def keep_group(s, k, new):
    """the slide's only mention of its affected group stood in the words that were replaced, and the plan was sent back for it (rehearsal of
    28 December's pre-market, found by Account 2)"""
    import edition
    who = str(s.get("who") or "").strip()
    named = lambda v: edition.group_named(edition.norm(who), {**s, "heading": s.get("heading") or s.get("title") or "", "copy": s.get("copy") or [], k: v})  # noqa: E731
    if not who or not named(s[k]) or named(new):
        return new
    put = lambda v: re.sub(r"(?i)\b(the record date)(?: for [^.;,]*?)? is\b", lambda m: f"{m[1]} for {who if who[:2].isupper() or ' ' in who and who[0].isupper() else who[0].lower() + who[1:]} is", v, count=1) if isinstance(v, str) else v  # noqa: E731
    return [put(x) for x in new] if isinstance(new, list) else put(new)


def apply(slides, slug, pack, nums=None):
    """code's corrections on the printed words → ["slide n: “old” → “new”"]; a locked heading or dek keeps its lock in step"""
    done = []
    for n, s in enumerate(slides, 1):
        if not isinstance(s, dict) or nums is not None and n not in nums:
            continue
        facts = facts_of(s, pack)
        for k in WORDS:
            if s.get(k) and (new := fix_value(s[k], slug, facts)) != s[k]:
                new = keep_group(s, k, new)
                pairs = zip(s[k], new) if isinstance(new, list) else [(s[k], new)]
                done += [f"slide {n}: “{a}” → “{b}”" for a, b in pairs if a != b]
                s[k] = new
                if k in (s.get("lockedCopy") or {}):
                    s["lockedCopy"][k] = new
        if isinstance(s.get("kicker"), str) and (new := with_year(s["kicker"], slug, facts)) != s["kicker"]:       # "December low" over that slide
            done.append(f"slide {n}: “{s['kicker']}” → “{new}”")
            s["kicker"] = new
    return done


def printed(s):
    out = []
    for k in WORDS:
        v = s.get(k)
        for x in v if isinstance(v, list) else [v]:
            out.append(" ".join(str(x[a]) for a in ("name", "value", "change", "text") if x.get(a)) if isinstance(x, dict) else str(x or ""))
    return [x for x in out if x]


def read(slides, slug, pack, nums=None):
    """{n: [finding]} over the slides"""
    out = {}
    for n, s in enumerate(slides, 1):
        if isinstance(s, dict) and (nums is None or n in nums) and (got := check(printed(s), slug, facts_of(s, pack))):
            out[n] = got
    return out


def main(slugs):
    import clear_copy
    for slug in slugs:
        if not (ROOT / "studio/carousels" / slug / "carousel.json").is_file():
            continue
        slides = json.loads((ROOT / "studio/carousels" / slug / "carousel.json").read_text())["slides"]
        pack = {r["id"]: r for r in clear_copy.pack_rows(slug)}
        changed = apply(slides, slug, pack)
        left = [f"slide {n}: {p}" for n, ps in read(slides, slug, pack).items() for p in ps]
        print(f"{slug}: {len(changed)} corrected by code, {len(left)} for the writer")
        for x in changed + left:
            print("  " + x)


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
