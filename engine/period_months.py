"""A financial period in months a newcomer can read: "H1FY27" is April to September 2026 (E-524).

Siemens closes its year in September, so the months are never assumed. They are written behind the code when the facts are checked, and only
when an article that the fact itself cites dates the period, or the figure is the Indian state's own.

    note(rows, texts)            "in H1FY27" → "in H1FY27 (April to September 2026)", in each confirmed fact with that evidence
    bare(text)                   the fact as it stood before
    on_slides(spec, nums, bad)   a slide that prints the code gets its fact's months, unless that opens a new finding"""
import json
import re

M = "January February March April May June July August September October November December".split()
MON = "|".join(M)
CODE = re.compile(r"\b(?:(?P<part>[QH][1-4])[ -]?)?FY[ -]?(?:20)?(?P<a>\d\d)(?:[-–/](?:20)?(?P<b>\d\d))?\b")
SAID = rf"(?:year to March 20\d\d|(?:{MON})(?: 20\d\d)? to (?:{MON}) 20\d\d)"
NOTED = re.compile(rf"({CODE.pattern}) \((?P<said>{SAID})\)")
PARTS = {"Q1": (4, 6), "Q2": (7, 9), "Q3": (10, 12), "Q4": (1, 3), "H1": (4, 9), "H2": (10, 3)}
YEAR_END = re.compile(rf"(?i)\byear (?:ended|ending|ends|to) (?:on |in )?(?:\d{{1,2}}(?:st)? )?({MON})\b")
ENDED = re.compile(rf"(?i)\b(?:(quarter)|half(?:-year)?|six months) (?:ended|ending|to) (?:on |in )?(?:\d{{1,2}} )?({MON})(?: \d{{1,2}})?,? (20\d\d)|\b({MON}) (20\d\d) (?:(quarter)|half)")
STATE = re.compile(r"(?i)\b(?:fiscal deficit|of GDP|NBFCs)\b")
ABROAD = re.compile(r"\b(?:US|U\.S\.|America\w*|UK|Brit\w+|Japan\w*|Chin\w+|Euro\w*|German\w*|Pakistan\w*)\b")
INSIDE = re.compile(rf"(?i)(?:\b(?:quarter|half|months)(?: of)?|\b(?:{MON})) $")       # "the second half of FY27" is a part of that year


def ends(m):
    """(year, month) the code ends in when the year closes in March"""
    month = PARTS[m["part"]][1] if m["part"] else 3
    return 2000 + int(m["b"] or m["a"]) - (month > 3), month


def dated(m, fact, articles):
    told = "\n".join([fact, *articles])
    closes = {x[1].capitalize() for x in YEAR_END.finditer(told)}
    if closes:
        return closes == {"March"}
    if STATE.search(fact) and not ABROAD.search(fact):
        return True
    if not m["part"]:
        return False
    # the article dates the newest half or quarter it codes, and this is that one: "September 2026 half-year results" beside "H1FY27"
    kind = m["part"][0] == "Q"
    seen = [(int(x[3] or x[5]), M.index((x[2] or x[4]).capitalize()) + 1) for x in ENDED.finditer(told) if bool(x[1] or x[6]) == kind]
    coded = [ends(x) for x in CODE.finditer(told) if x["part"] in PARTS and (x["part"][0] == "Q") == kind]
    return bool(seen) and max(seen) == max(coded) == ends(m)


def months(m):
    year, last = ends(m)
    if not m["part"]:
        return f"year to March {year}"
    return f"{M[PARTS[m['part']][0] - 1]}{f' {year - 1}' if m['part'] == 'H2' else ''} to {M[last - 1]} {year}"


def bare(text):
    return NOTED.sub(lambda m: m[1], str(text or ""))


def note(rows, texts):
    for r in rows:
        text = str(r.get("text") or "")
        if r.get("status") != "OK" or NOTED.search(text):
            continue
        cited, done = [texts[x] for x in dict.fromkeys([*(r.get("verified_in") or []), *(r.get("cited") or [])]) if x in texts], set()

        def say(m):
            if m["part"] and m["part"] not in PARTS or months(m) in done or INSIDE.search(text[:m.start()]) or not dated(m, text, cited):
                return m[0]
            done.add(months(m))
            return f"{m[0]} ({months(m)})"

        r["text"] = CODE.sub(say, text)
    return rows


def told(line, fact):
    """a half or a quarter anywhere; a whole year only where "the year to March 2026" fits: "in FY26.", never "FY26 profit\""""
    known = {months(m): m["said"] for m in NOTED.finditer(str(fact or ""))}
    line = bare(line)

    def say(m):
        if m["part"] and m["part"] not in PARTS or months(m) not in known:
            return m[0]
        if m["part"]:
            return months(m)
        before, after = line[:m.start()], line[m.end():]
        if not re.match(r"[.,;:)]|$| (?:from|and|against|compared|versus)\b", after):
            return m[0]
        return f"the {months(m)}" if re.search(r"(?i)\b(?:in|for|during|over) $", before) else months(m) if before.endswith(", ") else m[0]

    return CODE.sub(say, line)


def on_slides(spec, nums, bad):
    """bad(n) → the findings of slide n. Headlines are the plan's and stay → [what changed]"""
    import settle_words
    out = []
    for n in nums:
        s = spec["slides"][n - 1]
        if not NOTED.search(str(s.get("fact") or "")):
            continue
        was = bad(n)
        boxes = [(s, "dek"), *((s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) for i in range(len(s[k]))),
                 *((r, k) for r in s.get("rows") or [] if isinstance(r, dict) for k in ("name", "change"))]
        for box, key in boxes:
            old = box.get(key) if isinstance(box, dict) else box[key]
            new = told(old, s["fact"]) if isinstance(old, str) else old
            if new == old:
                continue
            box[key] = new
            page = json.dumps([s.get(k) for k in ("heading", "dek", "copy", "bullets", "items")], ensure_ascii=False)
            if settle_words.opened(was, bad(n)) or any(page.count(x) > 1 for x in re.findall(SAID, new)):
                box[key] = old
                continue
            if key == "dek" and (s.get("lockedCopy") or {}).get("dek") == old:
                s["lockedCopy"]["dek"] = new
            out.append(f"slide {n}: its period in months, “{new[:80]}”")
    return out
