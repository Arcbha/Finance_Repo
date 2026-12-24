#!/usr/bin/env python3
"""Findings on the slide words that name their own remedy, put right by code before the writer is asked again.

Six saved writing sessions, played again (carousel_replay.py, 2026-12-24), asked DeepSeek for: the bracket of a term whose plain words the
finding itself gave; "according to CME FedWatch", an abbreviation nobody needs; a kicker of another story; and a figure that stood in the
plan's fixed headline and again in its fixed dek, which the writer may not touch (E-231). slide_build.plan calls settle() after every answer.
A change stays only when it opens no new finding."""
import re

TERM = re.compile(r"^“(.+?)” is never explained: add “(.+?)” in the sentence that uses it")
ABBREVIATION = re.compile(r"^“([A-Z]{3,6})” is an abbreviation nobody explains")
KICKER = re.compile(r"^kicker “.+?” belongs to another story")
BODY = {"para": "copy", "bullets": "bullets", "numbered": "items"}


def cells(s):
    """the lines of a slide code may add to or cut: (box, key), the body before the dek"""
    body = s.get(BODY.get(s.get("block"), ""))
    return [(body, i) for i, x in enumerate(body) if isinstance(x, str)] * isinstance(body, list) + ([(s, "dek")] if isinstance(s.get("dek"), str) else [])


def bracket(s, term, plain):
    """"Brent rose" → "Brent (the world oil price) rose", at the first place that takes it"""
    import clear_copy
    for box, key in cells(s):
        hit = clear_copy.find(term, box[key])
        if hit and not box[key].startswith("GIFT Nifty"):
            end = hit.end() + len(re.match(r"(?: (?:crude|oil|futures|index)\b)*", box[key][hit.end():])[0])      # "Brent crude (…)"
            yield box, key, f"{box[key][:end]} ({plain}){box[key][end:]}"


def unsourced(s, ab):
    """"… stand at 85%, according to CME FedWatch." → "… stand at 85%." """
    says = re.compile(rf",?\s+(?:according to|as per|per)\s+(?:the\s+)?(?:[A-Z][\w&]*\s+)*{ab}\b(?:\s+[A-Z][\w&]*)*(?=\s*(?:[.,;]|$))")
    for box, key in cells(s):
        if says.search(box[key]):
            yield box, key, says.sub("", box[key])


def own_kicker(s):
    """the names a slide's headline opens on: "Advanced Micro Devices falls 8%" → "Advanced Micro Devices" """
    m = re.match(r"(?:[A-Z][\w&.-]*(?:['’]s)?\s+){1,4}", str(s.get("heading") or "") + " ")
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


def clear(text, year):
    """one line as a newcomer reads it: whose quarter, and an inflation rate that is a rate"""
    # "inflation rose 3.8% … after rising 3.9%" under "Inflation slows" read as a contradiction (premarket-2026-12-24, slide 4)
    new = RISING.sub(lambda m: ("I" if m[0][0] == "I" else "i") + "nflation was ", text)
    if new != text:
        new = re.sub(r", after (?:rising|advancing|increasing|climbing) (?=\d)", ", after ", new)
    new = re.sub(r"(?i)\b(wholly|fully) owned through (?:other|its other|several|various) group (?:companies|firms|entities)\b", r"\1 owned", new)
    if year and not re.search(r"\bFY\s?\d|\b20\d{2}\b", new):          # "… in the second quarter." → "… in the second quarter of FY27."
        new = re.sub(rf"(?i)\b{QUARTER}(?=[.,;:)]|$)", lambda m: f"{m[0].replace('-', ' ')} of {year[which(m[0])]}" if which(m[0]) in year else m[0], new, count=1)
    return new


def tidy(spec, nums, check):
    """wording readers stumbled over that needs no writer (E-238): a quarter gets the year its fact gives, an inflation rate "was" 3.8%,
    an empty row leaves a table that can spare it. check(n) → what stops the stage: a change that opens something is taken back"""
    out = []
    for n in nums:
        s = spec["slides"][n - 1]
        year, before = years(s.get("fact")), set(check(n))
        for k in ("heading", "dek", "copy", "bullets", "items", "rows"):
            was = s.get(k)
            if isinstance(was, str):
                new = clear(was, year)
            elif isinstance(was, list):
                new = [clear(x, year) if isinstance(x, str) else {a: clear(b, year) if isinstance(b, str) else b for a, b in x.items()}
                       if isinstance(x, dict) else x for x in was]
                if k == "rows" and len(kept := [x for x in new if not (isinstance(x, dict) and VAGUE.search(str(x.get("value") or "")))]) >= 2:
                    new = kept
            else:
                continue
            if new == was:
                continue
            s[k] = new
            if set(check(n)) - before:
                s[k] = was
                continue
            if (s.get("lockedCopy") or {}).get(k) == was:
                s["lockedCopy"][k] = new
            out.append(f"slide {n}: a clearer {k}")
    return out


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
                if say in now or now - before:
                    box[key] = was
                    continue
                if key == "dek" and (s.get("lockedCopy") or {}).get("dek") == was:
                    s["lockedCopy"]["dek"] = new
                out.append(f"slide {n}: {what}")
                break
    return out
