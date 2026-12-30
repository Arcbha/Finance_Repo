#!/usr/bin/env python3
"""engine/copy_contract.py — every word rule of a carousel in one reading, each finding as data (Archit's plan of 2026-12-24, step 7).

    python3 engine/copy_contract.py <slug> [--json]        free: reads the saved words, prints what is wrong, exit 1 when a rule is broken

The rules themselves stay where they are (slide_build, edition, editorial, event_words, voice, grammar, carousel …) and none is worded
twice. What changes is who reads them: the first draft, a repair and the free replay ask here, so no step can miss a rule that a later
one enforces. Before this file a repair read two thirds of the first draft's rules, and the rest came back from the render's audit.

  read(spec, nums, pack)     [finding]: {"rule", "slide", "field", "observed", "allowed", "local", "say"}
  slide_lines(spec, n, pack) the same for one slide, as the sentences a writer is given

`local`: code can put it right without a model and without touching a figure. A line no rule here knows is kept as rule "other".
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

# (rule, what its sentence looks like, field when the sentence names none, what is allowed, code can fix it)
RULES = (
    ("heading-length", r"heading \d+ words|short headline", "heading", "at most 12 words, naming the subject", False),
    ("dek-length", r"dek \d+ sentence|dek sentence of", "dek", "at most 2 sentences, 26 words, 16 a sentence", False),
    ("body-length", r"words on the slide|exceed the shipped length|words on the slide under the dek", "body", "the slide's word limit", True),
    ("paragraph-lines", r"paragraph runs to|-line paragraph", "copy", "three printed lines", True),
    ("list-length", r"block \w+ has \d+ entries|with \d+ items", "body", "3 to 5 entries", False),
    ("missing-field", r"^no (?:heading|dek|art prompt|kicker)|has no (?:items|copy|rows|bullets)|every row needs|is not one of (?:rows|the allowed)|"
                      r"missing (?:fact citation|approved fact)|`dek`|cite \[", None, "every field of the slide filled", False),
    ("layout-repeat", r"layout \S+ repeats", "layout", "another layout than the slides beside it", True),
    ("figure-outside-facts", r"not in this slide's fact rows|numbers outside fact|not verified by two sources|is not in the fact table", None,
     "only figures of the slide's own facts, as printed there", False),
    ("figure-direction", r"the source says the opposite|changes its (?:unit|currency)|belongs to .+ in the|sources? (?:give|say)", None,
     "the direction, unit and currency of the fact", False),
    ("figure-repeated", r"appears in both|already said on slide|is already on slide|prints .+ a second time|leave .+ out of the body", None,
     "one home for each figure", False),
    ("line-repeated", r"says slide \d+ again|repeats this slide's own heading|dek repeats headline", None, "a new line", False),
    ("percent-of-what", r"^% of what|% move with no period", None, "what the percentage is of, or since when", False),
    ("basis-points", r"basis points", None, "percentage points", True),
    ("unexplained-term", r"^explain |never explained|abbreviation nobody|unexplained \(|standalone definition|detached Fed", None,
     "the term explained where it is first used", False),
    ("currency-mix", r"both in dollars and in rupees", None, "one currency, or the other in brackets", False),
    ("session-close", r"session has not closed", None, "the last session that has closed", False),
    ("next-market-day", r"says tomorrow, when", None, "the next market day by name", True),
    ("event-wording", r"record date|not a cost; write|declared, not paid|issue price or price band|the fact compares with|"
                      r"approved or planned|proposed, not in force|tells the deal as settled|is a ceiling in the article", None, "what the fact says happened", False),
    ("advice", r"advice or certainty", None, "no advice, no certainty", False),
    ("outlet", r"names a news outlet", None, "no news outlet", False),
    ("who", r"affected group|own move|as a label|never as an opening .For", None, "the people it concerns, inside a sentence", False),
    ("negative", r"says what did not happen", None, "what happened", False),
    ("names-nothing", r"headline names nothing|name the thing first|ends on ‘this/that’|not a full sentence|replace the metaphor", None,
     "who did what, by name", False),
    ("other-story", r"another story|stranger|belongs to", None, "only this slide's story", False),
    ("copied-line", r"stands in a newspaper page", None, "our own words", False),
    ("follow-field", r"follow slide prints", "line", "the printed field and its twin say the same", True),
    ("picture-text", r"picture prompt asks for readable", "art", "no names, numbers or logos in a picture", True),
    ("points-at-the-page", r"points at the page", None, "the news itself, never where it stands", False),
    ("picture-plan", r"picture", "picture", "a real subject for the slide", False),
)
RULES = tuple((r, re.compile(p, re.I), f, a, local) for r, p, f, a, local in RULES)
FIELD = re.compile(r"^(kicker|heading|dek|rows|items|bullets|copy|art)\b")
QUOTE = re.compile(r"[‘“]([^’”]{3,})[’”]|'([^']{3,})'")
PRINTED = ("kicker", "heading", "dek", "rows", "items", "bullets", "copy", "line", "cta")
DOLLARS = re.compile(r"(?<!\()\$\s?\d[\d,.]*\s?(?:billion|million|trillion|bn|mn)\b")
RUPEES = re.compile(r"(?<!\()₹\s?\d[\d,.]*\s?(?:lakh crore|crore|lakh|cr)\b", re.I)
POINTER = re.compile(r"[^.!?]*\b(?:follows?|shown|listed|given|explained|details|figures?|numbers?|see|read)\s+(?:just\s+)?(?:below|above|here|overleaf|"
                     r"on the (?:next|last) slide)\s*(?:[.!:]|$)", re.I)
TWINS = {"heading": "line", "dek": "cta"}        # carousel.py prints the follow slide's `line` and `cta`


def text_of(v):
    return " ".join(text_of(x) for x in (v.values() if isinstance(v, dict) else v)) if isinstance(v, (list, dict)) else str(v or "")


def own_rules(n, s):
    """rules no other reader has"""
    import slide_build
    out = []
    body = text_of([s.get(k) for k in ("heading", "dek", "rows", "items", "bullets", "copy")]).replace("*", "")
    d, r = DOLLARS.search(body), RUPEES.search(body)
    if d and r:
        out.append(f"amounts stand both in dollars and in rupees (‘{d[0]}’, ‘{r[0]}’): use one, or put the other in brackets behind it")
    said = [text_of(x).strip() for k in ("heading", "dek", "copy") for x in (s[k] if isinstance(s.get(k), list) else [s.get(k)]) if x]
    p = next((m for x in said if (m := POINTER.search(x))), None)
    if p and s.get("type") != "end":
        out.append(f"‘{p[0].strip(' .')}’ points at the page: say the news instead, or drop the sentence")
    if s.get("type") == "end":
        out += [f"the follow slide prints `{b}`, and `{a}` says something else (‘{str(s[b])[:40]}’)" for a, b in TWINS.items()
                if s.get(a) and s.get(b) and s[a] != s[b]]
    if s.get("art") and not s.get("seedreamAssets") and slide_build.asks_for_text(s["art"]):
        out.append("the picture prompt asks for readable names or numbers")
    return out


def slide_lines(spec, n, pack, advice=False, own=None):
    """every rule read on slide n → the sentences, each once. advice: clear_copy's lines too, which steer a writer and stop nothing.
    own: slide_build.own_checks' lines when the caller has read them already"""
    import edition
    import event_words
    import editorial
    import next_day
    import slide_build
    import voice
    slides, slug = spec["slides"], spec.get("slug") or ""
    s = slides[n - 1]
    got = own_rules(n, s) + next_day.read(s, slug)
    if s.get("type") != "end":
        got = (slide_build.own_checks(spec, [n], pack, slide_build.layouts()).get(n, []) if own is None else own) + got
        got += [x.split(": ", 1)[-1] for x in edition.copy_errors(n, {**s, "fact": s.get("fact") or ""})]
        got += event_words.read(slides, slug, pack, [n]).get(n, []) if event_words.on(slug) else []
    prefix = f"slide {n}: "
    got += [x[len(prefix):] for x in editorial.writing_issues(spec) if x.startswith(prefix)]
    lines = [text_of(x) for k in PRINTED if s.get(k) for x in (s[k] if isinstance(s[k], list) else [s[k]])]
    got += editorial.copy_issues(list(dict.fromkeys(x for x in lines if not x.startswith("GIFT Nifty"))))
    got += [f"“{x}” stands in a newspaper page we keep: say it in other words" for _, x in voice.copied(" \n ".join(lines))]
    if advice:
        import clear_copy
        got += clear_copy.read(slides, pack, [n], slug).get(n, [])
    return list(dict.fromkeys(got))


def locked_only(s, f):
    """a finding that stands wholly in the plan's locked heading or dek: the words call may not touch it"""
    import slide_build
    locked = {k: text_of(v).replace("*", "") for k, v in (s.get("lockedCopy") or {}).items()}
    if "dek" in locked and slide_build.LINE_FAULT.search(f["say"]):
        return True
    if f["rule"] in ("names-nothing", "heading-length") and "heading" in locked and f["field"] in ("heading", ""):
        return True
    quoted = [next(x for x in m if x).rstrip("…").replace("*", "") for m in QUOTE.findall(f["say"])]
    return bool(quoted) and all(any(q[:40] in v for v in locked.values()) for q in quoted)


def draft_lines(spec, n, pack, own):
    """the single check as the words call reads it: `own` (slide_build.own_checks) in its own wording, then every other rule's line that
    `own` has not told yet and that this call may put right"""
    s = spec["slides"][n - 1]
    if s.get("type") == "end":
        return own
    twice = ("who", "heading-length", "dek-length", "line-repeated")          # worded once by `own` and once by the dry run
    told = {(f["rule"], f["field"]) for f in (finding(n, s, x) for x in own) if f["rule"] in twice}
    out = list(own)
    for x in slide_lines(spec, n, pack, own=own):
        f = finding(n, s, x)
        if f["rule"] == "who" and not s.get("who") or "numbers outside fact" in x:
            continue                            # no group in the plan: its own check asks for one, this call could only invent it. Figures:
                                                # `own` reads them against the cited rows, before the slide's `fact` is filled in
        if x in out or (f["rule"], f["field"]) in told or f["rule"] in ("missing-field", "layout-repeat") or locked_only(s, f):
            continue
        out.append(x)
    return out


def finding(n, s, say):
    """one sentence as data: which rule, which field, what stands there and what may"""
    say = re.sub(rf"^slide {n}: ", "", str(say))
    rule, field, allowed, local = next(((r, f, a, loc) for r, p, f, a, loc in RULES if p.search(say)), ("other", None, "", False))
    named = FIELD.match(say)
    quoted = [next(x for x in m if x) for m in QUOTE.findall(say)]
    if named:
        field = named[1]
    if not field:
        field = next((k for q in quoted for k in PRINTED if q.rstrip("…")[:30] in text_of(s.get(k)).replace("*", "")), "")
    number = re.search(r"\d+", say) if rule.endswith(("length", "lines")) else None
    return {"rule": rule, "slide": n, "field": field, "observed": quoted[0] if quoted else number[0] if number else "", "allowed": allowed,
            "local": local, "say": say}


def read(spec, nums=None, pack=None, advice=False):
    """[finding] over the story slides (or nums) and the follow slide"""
    slides = spec["slides"]
    out = []
    for n in nums or range(2, len(slides) + 1):
        out += [finding(n, slides[n - 1], x) for x in slide_lines(spec, n, pack or {}, advice)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    import slide_build
    found = read(slide_build.load(a.slug), None, slide_build.facts(a.slug))
    if a.json:
        print(json.dumps(found, ensure_ascii=False, indent=1))
    else:
        for f in found:
            print(f"✗ slide {f['slide']} · {f['rule']}{' · ' + f['field'] if f['field'] else ''}{' · code can fix' if f['local'] else ''}: {f['say']}")
        print(f"copy contract {a.slug}: {'PASS' if not found else f'{len(found)} finding(s)'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
