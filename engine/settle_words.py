#!/usr/bin/env python3
"""Findings on the slide words that name their own remedy, put right by code before the writer is asked again.

Six saved writing sessions, played again (carousel_replay.py, 2026-12-24), asked DeepSeek for: the bracket of a term whose plain words the
finding itself gave; "according to CME FedWatch", an abbreviation nobody needs; a kicker of another story; and a figure that stood in the
plan's fixed headline and again in its fixed dek, which the writer may not touch (E-231). slide_build.plan calls settle() after every answer.
A change stays only when it opens no new finding."""
import json
import re

TERM = re.compile(r"^“(.+?)” is never explained: add “(.+?)” in the sentence that uses it")
ABBREVIATION = re.compile(r"^“([A-Z]{3,6})” is an abbreviation nobody explains")
KICKER = re.compile(r"^kicker “.+?” belongs to another story")
BODY = {"para": "copy", "bullets": "bullets", "numbered": "items"}


def opened(before, now):
    """what a change made worse. "53 words on the slide" that is 51 now, or a list of refused figures one shorter, is no new finding: the bare
    comparison of the lines took every good change back on a slide that was over its limit too (test 41's replay, E-250)"""
    out, form = [], lambda x: re.sub(r"[\d.,]+", "#", re.sub(r"\[[^\]]*\]", "[]", x))  # noqa: E731
    was = {}
    for x in before:
        was.setdefault(form(x), []).append(x)
    listed = lambda x: set(re.findall(r"'([^']*)'", (re.search(r"\[[^\]]*\]", x) or [""])[0]))  # noqa: E731
    size = lambda x: float((re.search(r"\d+", x) or ["0"])[0])  # noqa: E731
    for x in now:
        old = was.get(form(x))
        if x in before or old and any(listed(x) <= listed(o) and size(re.sub(r"\[[^\]]*\]", "", x)) <= size(re.sub(r"\[[^\]]*\]", "", o)) for o in old):
            continue
        out.append(x)
    return out


def cells(s):
    """the lines of a slide code may add to or cut: (box, key), the body before the dek"""
    body = s.get(BODY.get(s.get("block"), ""))                  # a table has no lines to add to (test 41 crashed here, E-250)
    return ([(body, i) for i, x in enumerate(body) if isinstance(x, str)] if isinstance(body, list) else []) + ([(s, "dek")] if isinstance(s.get("dek"), str) else [])


def bracket(s, term, plain):
    """"Brent rose" → "Brent (the world oil price) rose", at the first place that takes it"""
    import clear_copy
    import gift_nifty
    for box, key in cells(s):
        hit = clear_copy.find(term, box[key])
        if hit and not gift_nifty.ours(box[key]):
            end = hit.end() + len(re.match(r"(?: (?:crude|oil|futures|index)\b)*", box[key][hit.end():])[0])      # "Brent crude (…)"
            yield box, key, f"{box[key][:end]} ({plain}){box[key][end:]}"


def unsourced(s, ab):
    """"… stand at 85%, according to CME FedWatch." → "… stand at 85%." """
    says = re.compile(rf",?\s+(?:according to|as per|per)\s+(?:the\s+)?(?:[A-Z][\w&]*\s+)*{ab}\b(?:\s+[A-Z][\w&]*)*(?=\s*(?:[.,;]|$))")
    for box, key in cells(s):
        if says.search(box[key]):
            yield box, key, says.sub("", box[key])


MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def as_told(text, source):
    """a year the fact leaves out goes ("a hike in January 2027" for the fact's "in January": the 2027 was refused as a figure), and so does
    a wire's clock ("by 0030 GMT")"""
    told = {x.replace(",", ""): x for x in re.findall(r"\d[\d,]*,\d{3}\b(?:\.\d+)?", source)}      # "5,06,60,446" for the fact's 50,660,446
    text = re.sub(r"\d[\d,]*,\d{3}\b(?:\.\d+)?", lambda m: told.get(m[0].replace(",", ""), m[0]), text)
    if re.search(r"(?i)\b(?:previous|last|prior) (?:financial )?year\b|\byear (?:ago|earlier)\b", source):     # its FY27 beside "the previous year"
        for y in set(re.findall(r"FY\s?(?:20)?(\d\d)\b(?![-–])", source)):
            text = re.sub(rf"(?:\bin )?\b(?:[HQ][1-4]\s?)?FY\s?(?:20)?{int(y) - 1:02}\b", lambda m: m[0] if m[0].removeprefix("in ") in source else "a year earlier", text)
    text = re.sub(r"(?:,? (?:by|at|as of|as at))? \d{4} GMT\b", "", text)
    return re.sub(rf"\b({MONTHS}),? (20\d\d)\b", lambda m: m[1] if m[1] in source and not re.search(rf"{m[1]},? {m[2]}", source)
                  else m[0], text)


def own_kicker(s):
    """the names a slide's headline opens on: "Advanced Micro Devices falls 8%" → "Advanced Micro Devices" """
    m = re.match(r"(?:[A-Z][\w&.-]*(?:['’]s)?\s+){2,4}", str(s.get("heading") or "") + " ")
    if m:
        yield s, "kicker", re.sub(r"['’]s$", "", m[0].strip())


def once(s):
    """a figure of the fixed headline that stands in the fixed dek too leaves the dek, with the words that hang on it"""
    import slide_build
    locked = s.get("lockedCopy") or {}
    if locked.get("heading") and locked.get("dek") and s.get("dek"):
        probe = {"heading": s.get("heading"), "block": "para", "copy": [s["dek"]]}
        if slide_build.heading_echo(probe) and probe.get("copy") and probe["copy"][0] != s["dek"]:
            yield s, "dek", probe["copy"][0]


MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATED = re.compile(rf"(?:(?P<how>As of|At the end of|By|On|In) )(?P<day>(?:\d{{1,2}} )?(?:{MONTHS})(?: \d{{1,2}})?(?:,? \d{{4}})?|FY\d{{2,4}}), (?:the |its |their )?(?P<what>[a-z][a-z -]{{2,40}}?) "
                   r"(?:was|were|is|are|stood at|totalled|totaled|came to|reached)(?: at)? (?P<much>[₹$€£]?[\d,.]*\d(?: (?:lakh crore|crore|lakh|million|billion))?)\.?")


def dated(line, heading):
    """the headline prints the figure, so its line in the list only dates it: "As of March 2026, the total order book was ₹45,000 crore."
    → "The total order book figure is as of March 2026." The desk and two paid repairs each gave the first form, each was refused for the
    figure told twice, and the slide's three other answers went with it (midday-2026-12-17-v3)"""
    m = DATED.fullmatch(line.strip()) if isinstance(line, str) else None
    if not m or not re.search(rf"(?<![\d.,]){re.escape(m['much'])}(?![\d]|[.,]\d)", str(heading or "")):
        return line
    return f"The {m['what']} figure is {'as of' if m['how'] in ('As of', 'On') else m['how'].lower()} {m['day']}."


TOLD = re.compile(r"^“(.+?)” (?:repeats this slide's own heading|prints \S+ a second time on this slide)")


def without(s, said):
    """a list of three or more loses the line that tells the heading again: "The buyback is capped at ₹965 crore" under "Patanjali Foods
    proposes a ₹965 crore buyback cap" cost test 42 two corrections (E-253). Only a line with no figure of its own"""
    head = f"{s.get('heading') or ''} {s.get('dek') or ''}"
    figs = lambda t: set(re.findall(r"\d[\d,]*(?:\.\d+)?", t))  # noqa: E731
    for k in ("items", "bullets"):
        ls = s.get(k)
        if s.get("block") == {"items": "numbered"}.get(k, k) and isinstance(ls, list) and len(ls) >= 3:
            for i, x in enumerate(ls):
                if isinstance(x, str) and x.startswith(said) and figs(x) and figs(x) <= figs(head):
                    yield s, k, ls[:i] + ls[i + 1:]


QUARTER = r"(?:(?:first|second|third|fourth)[- ]quarter|Q[1-4])"
YEAR = re.compile(rf"(?i)\b({QUARTER})(?: \([^)]*\))? (?:of |in )?(?:the )?(?:(FY\s?\d{{2,4}}(?:[-–]\d{{2}})?)|(?:financial year|fiscal) (20\d{{2}}(?:[-–]\d{{2}})?)|(20\d{{2}}(?:[-–]\d{{2}})?))\b")
ORDER = {"first": "1", "second": "2", "third": "3", "fourth": "4"}
RISING = re.compile(r"(?i)\binflation (?:rose|advanced|increased|climbed|gained)(?: by)? (?=\d[\d.]*\s?% (?:in the|over|on the|year|from a year))")
# rows a reader learns nothing from: "Final price: Can change under the agreement" (evening-2026-12-21-v3)
VAGUE = re.compile(r"(?i)^(?:it )?(?:can|may|might|could|will) (?:still )?(?:change|vary|differ)\b|^(?:included|varies|applicable|as agreed|to be (?:decided|announced|confirmed)|"
                   r"not (?:yet )?(?:known|disclosed|given|stated)|tba|tbd|pending)\.?$")


def which(quarter):
    return re.sub(r"\D", "", quarter) or ORDER[quarter.lower().split("-")[0].split()[0]]


def years(source):
    """{"2": "FY27"}: the year a fact gives each quarter it names; two years for one quarter tell nothing"""
    out = {}
    for q, a, b, c in YEAR.findall(str(source or "")):
        out.setdefault(which(q), set()).add(a or (f"FY{b}" if b else c))
    return {q: next(iter(y)) for q, y in out.items() if len(y) == 1}


def clear(text, year, source=""):
    """one line as a newcomer reads it: whose quarter, and an inflation rate that is a rate"""
    # "inflation rose 3.8% … after rising 3.9%" under "Inflation slows" read as a contradiction (premarket-2026-12-24, slide 4)
    text = as_told(text, source) if source else text
    new = RISING.sub(lambda m: ("I" if m[0][0] == "I" else "i") + "nflation was ", text)
    if new != text:
        new = re.sub(r", after (?:rising|advancing|increasing|climbing) (?=\d)", ", after ", new)
    new = re.sub(r"(?i)\b(wholly|fully) owned through (?:other|its other|several|various) group (?:companies|firms|entities)\b", r"\1 owned", new)
    if year and not re.search(r"\bFY\s?\d|\b20\d{2}\b", new):          # "… in the second quarter." → "… in the second quarter of FY27."
        new = re.sub(rf"(?i)\b{QUARTER}(?=[.,;:)]|$)", lambda m: f"{m[0].replace('-', ' ')} of {year[which(m[0])]}" if which(m[0]) in year else m[0], new, count=1)
    return new


MOVED = re.compile(r"(?i)^(up|down)(?= from ([₹$€£]?)([\d,]+(?:\.\d+)?)\s?(%|crore|lakh|million|billion)?(?!\w))")


def right_way(row):
    """{"value": "3.8%", "change": "up from 3.9%"} → "vs 3.9%": both figures were the fact's, the word was not, and the figure check let it
    pass because the source says "advanced" (test 41, E-250). "vs" claims no direction, so no check has to know a rate from a rise"""
    had = MOVED.search(str(row.get("change") or "").strip())
    now = re.fullmatch(r"([₹$€£]?)([\d,]+(?:\.\d+)?)\s?(%|crore|lakh|million|billion)?", str(row.get("value") or "").strip())
    if not had or not now or (had[2], had[4]) != (now[1], now[3]):
        return row
    a, b = (float(x.replace(",", "")) for x in (now[2], had[3]))
    return row if a == b or (had[1].lower() == "up") == (a > b) else {**row, "change": "vs" + str(row["change"]).strip()[had.end() + 5:]}


def no_bare_move(row):
    """"US PCE inflation, October · 3.9% · rose" under "US price growth slows": a change that is only a direction says nothing (test 41)"""
    bare = re.fullmatch(r"(?i)(?:rose|fell|up|down|higher|lower|gained|increased|decreased|advanced)\.?", str(row.get("change") or "").strip())
    return {k: v for k, v in row.items() if k != "change"} if bare else row


def tidy(spec, nums, check):
    """wording readers stumbled over that needs no writer (E-238): a quarter gets the year its fact gives, an inflation rate "was" 3.8%,
    an empty row leaves a table that can spare it. check(n) → what stops the stage: a change that opens something is taken back"""
    out = []
    for n in nums:
        s = spec["slides"][n - 1]
        source = str(s.get("fact") or "")
        year, before = years(source), set(check(n))
        for k in ("heading", "dek", "copy", "bullets", "items", "rows"):
            was = s.get(k)
            if isinstance(was, str):
                new = clear(was, year, source)
            elif isinstance(was, list):
                new = [clear(x, year, source) if isinstance(x, str) else {a: clear(b, year, source) if isinstance(b, str) else b for a, b in x.items()}
                       if isinstance(x, dict) else x for x in was]
                if k == "rows":
                    new = [no_bare_move(right_way(x)) if isinstance(x, dict) else x for x in new]
                if k == "rows" and len(kept := [x for x in new if not (isinstance(x, dict) and VAGUE.search(str(x.get("value") or "")))]) >= 2:
                    new = kept
            else:
                continue
            if new == was:
                continue
            s[k] = new
            if opened(before, check(n)):
                s[k] = was
                continue
            if (s.get("lockedCopy") or {}).get(k) == was:
                s["lockedCopy"][k] = new
            out.append(f"slide {n}: a clearer {k}")
    return out


def polish(spec, nums, stops, found):
    """tidy, then settle. Both only better words the writer already gave: an error in here gives those words back and is reported, it never
    stops a paid run again (test 41, E-250)"""
    kept = {n: json.dumps(spec["slides"][n - 1], ensure_ascii=False) for n in nums}
    try:
        return tidy(spec, nums, stops) + settle(spec, nums, found)
    except Exception as e:  # noqa: BLE001
        for n, s in kept.items():
            spec["slides"][n - 1].clear()
            spec["slides"][n - 1].update(json.loads(s))
        return [f"nothing, settle_words.py failed and the writer's words stand: {type(e).__name__}: {e}"]


def settle(spec, nums, found):
    """found(n) → slide n's findings, the ones that stop the stage and the ones that only steer. → [what changed]"""
    out = []
    for n in nums:
        s = spec["slides"][n - 1]
        for say in found(n):
            if m := TERM.match(say):
                tries, what = bracket(s, m[1], m[2]), f"{m[1]} explained in a bracket"
            elif m := ABBREVIATION.match(say):
                tries, what = unsourced(s, m[1]), f"the source line with {m[1]} left out"
            elif KICKER.match(say):
                tries, what = own_kicker(s), "a kicker of its own story"
            elif m := TOLD.match(say):
                tries, what = without(s, m[1]), "a line that told the heading again left out"
            elif "appears in both" in say:
                tries, what = once(s), "a figure told once"
            else:
                continue
            before = set(found(n))
            if say not in before:                                           # an earlier change settled it
                continue
            for box, key, new in tries:
                was, box[key] = box[key], new
                now = set(found(n))
                if say in now or opened(before, now):
                    box[key] = was
                    continue
                if key == "dek" and (s.get("lockedCopy") or {}).get("dek") == was:
                    s["lockedCopy"]["dek"] = new
                out.append(f"slide {n}: {what}")
                break
    return out
