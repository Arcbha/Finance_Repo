#!/usr/bin/env python3
"""engine/word_parity.py — a new page never changes what the words say (Codex on the offline before/after grids, 30 December 2026; E-646). Free, no model.

  page(slide, html, labels)     every approved word of the slide stands on the page once and in its order, and the page prints no other word but the drawing's own
                                labels and the furniture. open_pages.make refuses a page that fails, so the slide keeps its band.
  scope(planned, option)        a cover that tells the planned cover's figure keeps what limits it: whose forecast, that it was reported, the period compared.
  against(approved, final)      two posts' visible fields side by side → [(slide, field, before, after)]: nothing is called the same because its layout is new.

  python3 engine/word_parity.py approved.json final.json      prints each changed field, exit 1 when one changed and approved.json does not list it as a correction"""
import html as h
import json
import re
import sys
from collections import Counter
from pathlib import Path

FIELDS = ("heading", "line", "dek", "cta", "copy", "bullets", "items", "rows")
FURNITURE = re.compile(r"^(?:the rupee|magazine|the rupee magazine|swipe\s*→?|\d\d / \d\d|→|•|\+|₹)$", re.I)
SAID = re.compile(r"(?i)\b(?:forecasts?|estimates?|expects?|sees|projects?|projected|said|says|told|data)\b")
NAME = re.compile(r"\b[A-Z][A-Za-z]+(?:\s[A-Z][A-Za-z]+)*")
LIMIT = (("that it was reported", re.compile(r"(?i)\breport(?:ed|s|ing)?\b")),
         ("that it is a forecast or a plan", re.compile(r"(?i)\b(?:may|could|might|forecast|estimate[sd]?|expect(?:s|ed)?|projected|proposed|plans?|scheduled|target(?:s|ed)?)\b")),
         ("the period it is compared with or counted in", re.compile(r"(?i)\bFY\s?\d\d|\byear(?:s)? (?:ago|earlier)|\b(?:this|last|previous) (?:fiscal|year|quarter|month)|\bin (?:19|20)\d\d\b|\b(?:January|February|March|April|June|July|August|September|October|November|December)\b")))


def flat(x):
    if isinstance(x, dict):
        return [y for k in ("name", "label", "value", "text", "change", "note") for y in flat(x.get(k))]
    if isinstance(x, list):
        return [z for y in x for z in flat(y)]
    return [" ".join(str(x).replace("*", "").split())] if x not in (None, "", True, False) else []


def words(x):
    return re.findall(r"[^\s]+", " ".join(flat(x)).replace("\u00a0", " "))


def printed(page):
    """the text of a page as a reader gets it, block by block"""
    body = re.sub(r"(?is)<(style|script)\b.*?</\1>", " ", page)
    return [t for x in re.findall(r">([^<>]+)<", body) if (t := " ".join(h.unescape(x).split()))]


def page(slide, html, labels=()):
    """→ [what the page loses or adds]"""
    if isinstance(slide.get("copy"), list):                 # a line that repeats the heading or the dek is printed once (compose.block)
        slide = {**slide, "copy": [x for x in slide["copy"] if x not in (slide.get("heading"), slide.get("dek"))]}
    want = [w for k in FIELDS if k != "cta" or slide.get("type") == "end" for w in words(slide.get(k))]
    follow = words([slide.get("follow3") or slide.get("follow")]) if isinstance(slide.get("follow3") or slide.get("follow"), str) else []
    have = [w for t in printed(html) if not FURNITURE.match(t) for w in t.split()]
    spare = Counter(have) - Counter(want)
    lost = Counter(want) - Counter(have)
    allowed = Counter(words(list(labels))) + Counter(follow)
    out = []
    if lost:
        out.append("the page loses “" + " ".join(lost.elements()) + "”")
    text = " ".join(have)
    if not lost and (torn := [x for k in FIELDS if k != "cta" or slide.get("type") == "end" for x in flat(slide.get(k)) if x not in text]):
        out.append("the page breaks up “" + "”, “".join(torn) + "”")
    if extra := list((spare - allowed).elements()):
        out.append("the page adds “" + " ".join(extra) + "”")
    return out


def figures(text):
    return {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"(?i)\bFY\s?\d\d|\b(?:19|20)\d\d\b", " ", text))}


def said(o):
    return " ".join(w for k in ("claim", "dek") for w in words((o.get(k) or {}).get("lines") if isinstance(o.get(k), dict) else None))


def source(text):
    """the name whose statement the line is: “Crisil Ratings' forecast”, “the ministry told”"""
    for m in SAID.finditer(text):
        before = re.sub(r"['’]s?(?=\s|$)", "", text[:m.start()]).rstrip()
        got = [x for x in NAME.finditer(before) if x.end() >= len(before) - 2]
        if got:
            return got[-1][0]
    return ""


def scope(planned, option):
    """planned: {"title", "dek"} of slide 1, option: one of cover-spec.json → [what the option leaves out of the same figure's meaning]"""
    plan, own = " ".join(flat([planned.get("title") or planned.get("heading"), planned.get("dek")])), said(option)
    if not figures(plan) & figures(own):
        return []                                             # another figure: attribution.py and the fact checks hold it to its own fact
    out = [name for name, at in LIMIT if at.search(plan) and not at.search(own)]
    if (who := source(plan)) and who.split()[0].lower() not in own.lower():
        out.append(f"whose statement it is ({who})")
    return out


def against(approved, final):
    """{"1": {field: text or list}} of both → [(slide, field, before, after)]"""
    out = []
    for n in sorted(set(approved) | set(final), key=int):
        a, b = approved.get(n) or {}, final.get(n) or {}
        out += [(int(n), k, flat(a.get(k)), flat(b.get(k))) for k in dict.fromkeys([*a, *b]) if words(a.get(k)) != words(b.get(k))]
    return out


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    a, b = (json.loads(Path(x).read_text()) for x in argv)
    told = {(c["slide"], c["field"]): c["why"] for c in a.get("corrections") or []}
    bad = 0
    for n, k, x, y in against(a["slides"], b["slides"]):
        why = told.get((n, k))
        bad += not why
        print(f"slide {n} {k}: {'CORRECTION, ' + why if why else 'CHANGED'}\n   - {' | '.join(x)}\n   + {' | '.join(y)}")
    print(f"{bad} unexplained change(s)")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
