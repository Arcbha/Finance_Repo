#!/usr/bin/env python3
"""engine/attribution.py — who does what in a rule story: somebody asks, the authority considers it, proposes it, or has decided it.

"RBI weighs an option before jewellery sales" stood over a fact that says lenders have sought it (evening-2026-12-26-v2, slide 4): nobody had
read that the RBI is looking at that measure. This compares each printed sentence that makes an authority act with the fact its slide cites.
Advisory (switch 33_attribution, off): it prints, it never stops a post and never asks a model.

    python3 engine/attribution.py <slug> …         the lines of these posts that say more than their fact
    python3 engine/attribution.py --all            every saved post that has facts"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

BODY = {"RBI": r"RBI|Reserve Bank(?: of India)?|(?:the |India['’]s )?central bank", "Sebi": r"Sebi|SEBI|Securities and Exchange Board(?: of India)?|(?:market|markets) regulator",
        "Irdai": r"IRDAI|Irdai", "CCI": r"CCI|Competition Commission(?: of India)?", "government": r"(?:the |India['’]s |central )?[Gg]overnment|Centre|(?:the )?(?:Union )?[Cc]abinet|[Ff]inance [Mm]inistry",
        "Fed": r"(?:US )?Fed(?:eral Reserve)?", "exchange": r"NSE|BSE"}
# what an authority does, weakest first. Auxiliaries and adverbs may stand between ("is still weighing", "has not yet decided")
LEVEL = {1: r"weigh(?:s|ed|ing)?|consider(?:s|ed|ing)?|explor(?:es?|ed|ing)|examin(?:es?|ed|ing)|stud(?:ies|ied|ying)|review(?:s|ed|ing)?|mull(?:s|ed|ing)?|look(?:s|ed|ing)? (?:at|into)|discuss(?:es|ed|ing)?|open to",
         2: r"propos(?:es?|ed|ing)|plans? to|planning to|drafts?|(?:seek(?:s|ing)?|sought) (?:public )?comments?|intends? to|favou?rs?",
         3: r"approv(?:es?|ed|ing)|allow(?:s|ed|ing)?|clear(?:s|ed|ing)|permit(?:s|ted|ting)?|eas(?:es|ed|ing)|relax(?:es|ed|ing)?|cuts?|lower(?:s|ed|ing)|rais(?:es|ed|ing)|"
            r"decid(?:es|ed)|agre(?:es|ed)|grant(?:s|ed|ing)?|bars?|barred|bans?|banned|introduc(?:es|ed|ing)|extend(?:s|ed|ing)|gives?|gave|lets?|orders?|ordered|reject(?:s|ed|ing)?"}
BETWEEN = r"(?:\s+(?:is|are|was|has|have|had|been|be|still|also|now|again|may|might|could|will|would|reportedly|not|yet|said|only|soon|being)){0,4}\s+"
ASKED = re.compile(r"(?i)\b(?:sought|seeks?|seeking|ask(?:s|ed|ing)?(?: for)?|request(?:s|ed|ing)?|urg(?:es?|ed|ing)|demand(?:s|ed|ing)?|want(?:s|ed)?|appeal(?:s|ed)?|lobb(?:y|ies|ied)|petition(?:s|ed)?|"
                   r"have proposed|has proposed|proposed several|suggest(?:s|ed|ions?))\b")
OPEN = re.compile(r"(?i)\b(?:proposals?|sought|seeking|asked|requested|awaits?|awaiting|subject to|pending|under review|considering|weighing|exploring|yet to)\b")
SAYS = {1: "is only looking at it", 2: "only proposes it", 3: "has decided it"}


def roots(text):
    return {re.sub(r"(?:ing|ly|ed|es|e|s)$", "", w) for w in re.findall(r"[a-z]{4,}", text.lower())}


def subject(line, who):
    """what the sentence is about, without the authority and its verb"""
    rest = re.sub(rf"\b(?:{BODY[who]})\b", " ", line)
    for verbs in LEVEL.values():
        rest = re.sub(rf"\b(?:{verbs})\b", " ", rest)
    return roots(rest) - roots("still also again soon that this their with from what when which")


def told(sentence):
    """→ [(body, level, modal)] for every authority the sentence makes the subject of an act"""
    out = []
    for body, names in BODY.items():
        for lv, verbs in LEVEL.items():
            for m in re.finditer(rf"\b(?:{names})\b\)?{BETWEEN}(?:{verbs})\b", " " + sentence):
                if not re.search(r"\b(?:not|yet)\b", m[0]):
                    out.append((body, lv, bool(re.search(r"\b(?:may|might|could|would)\b", m[0]))))
    return out


def level(text, body):
    """the furthest the text says this authority has gone (0: it does nothing there)"""
    return max((lv for b, lv, _ in told(text) if b == body), default=0)


def asked(text, body=None):
    """somebody other than the authority asks for something"""
    names = BODY.get(body, "|".join(BODY.values()))
    return any(not re.search(rf"\b(?:{names})\b{BETWEEN}?$", text[:m.start()] + " ") and not re.search(rf"\b(?:{names})\b\s*(?:has|have|had)?\s*$", text[:m.start()]) for m in ASKED.finditer(text))


def undecided(text):
    """a fact about something asked, proposed or awaited: a picture for it must not show it done"""
    return bool(OPEN.search(text)) and not any(lv == 3 and not m for _, lv, m in told(text))


def sentences(slide):
    out = [slide.get(k) for k in ("title", "heading", "dek", "sub")]
    for k in ("copy", "bullets", "items"):
        out += [x if isinstance(x, str) else (x or {}).get("text") for x in slide.get(k) or []]
    seen = []
    for x in out:
        for y in re.split(r"(?<=[.!?])\s+", str(x or "").replace("*", "")):
            if y and y not in seen:
                seen.append(y)
    return seen


LIMITS = (
    ("scheduled", r"\bscheduled\b", r"\b(?:without|no|lacks?|lacking) (?:any )?(?:service|flights?|air service)\b", r"\b(?:scheduled|regular|timetabled)\b",
     "the fact says there are no scheduled flights, the line says there is no service at all"),
    ("reported", r"\b(?:reported|reporting|re-?reported)\b", r"\b(?:frauds?|cases?)\b[^.]*\b(?:happened|occurred|took place|were committed)\b|\b(?:lost|loss|losses|stolen|stole)\b", r"\breport",
     "the fact gives what was reported, the line says it happened or was lost"),
    ("tax collected", r"\btax(?:es)? (?:collect\w*|mop-?up|receipts?|revenues?|paid)\b|\bcollections? (?:of|from|under)\b|\bcollect(?:ed|ions?)\b[^.]*\btax", r"\b(?:gains?|profits?|earnings)\b[^.]{0,40}(?:₹|\bcrore)|₹[^.]{0,30}\b(?:in|of|as) (?:long-term |short-term |capital )*(?:gains?|profits?)\b|\b(?:investors?|taxpayers?|people) (?:earned|made|gained)\b",
     r"\btax\b|\bcollect", "the fact gives the tax collected, the line gives it as the gain itself"),
)


# "Short-term gains tax is charged on sales held one year or less" (midday-2026-12-30-v2 slide 5, E-641): true of listed shares, wrong of land, gold or unlisted shares
HELD = re.compile(r"(?i)\b(?:held|hold(?:ing)?|own(?:ed|ing)?|sold|sales?|selling)\b[^.]*\b(?:within |over |than |up to |for )?(?:a|one|1|12|twelve)[- ](?:years?|months?)\b")
COVERED = re.compile(r"(?i)\b(?:listed|equity|equities|shares?|stocks?|mutual funds?|units)\b")
TAXED = re.compile(r"(?i)\b(?:short|long)-term\b|\bcapital gains?\b")


def unlimited(slides, facts):
    """→ [(slide, line, why)]: a line that drops the word that limits its fact, where the fact itself never says the wider thing"""
    out = []
    for n, s in enumerate(slides, 1):
        cites = s.get("cite") if isinstance(s.get("cite"), list) else re.findall(r"F\d+", str(s.get("cite") or ""))
        held = " ".join((facts.get(c) or {}).get("text") or "" for c in cites)
        for name, fact, wide, keeps, why in LIMITS:
            loose = [x for x in re.split(r"(?<=[.!?])\s+", held) if re.search(wide, x, re.I) and not (name == "tax collected" and re.search(keeps, x, re.I))]
            if re.search(fact, held, re.I) and not loose:
                out += [(n, x, why) for x in sentences(s) if re.search(wide, x, re.I) and not re.search(keeps, x, re.I)]
        out += [(n, x, "one year is the line for listed shares and equity funds, other assets have their own: name what it covers") for x in sentences(s) if TAXED.search(x) and HELD.search(x) and not COVERED.search(x)]
    return out


def check(slides, facts, article=""):
    """→ [{"slide", "line", "why"}]. facts: {id: {"text", "status"}}"""
    prose = "\n".join(x for x in (article or "").splitlines() if not re.match(r"(?:Link|Headline|Standfirst|Source|Published)\b", x))
    out, body_text = [], re.split(r"(?<=[.!?])\s+", prose)
    for n, s in enumerate(slides, 1):
        cites = s.get("cite") if isinstance(s.get("cite"), list) else re.findall(r"F\d+", str(s.get("cite") or ""))
        held = " ".join((facts.get(c) or {}).get("text") or "" for c in cites)
        if not held:
            continue
        for line in sentences(s):
            for who, lv, modal in told(line):
                have = level(held, who)
                if have >= lv or modal and have:
                    continue
                if not (undecided(held) or have):          # another verb for the same act ("lends" / "has injected"): not this check's business
                    continue
                wide = [x for x in body_text if level(x, who) >= lv]
                if any(subject(line, who) <= roots(x) for x in wide):       # the article itself says this of this authority
                    continue
                why = f"its fact ({', '.join(cites)}) says " + (f"the {who} {SAYS[have]}" if have else "others ask for it" if asked(held, who) else "it is a proposal and not whose")
                why += f", the line says the {who} {SAYS[lv].replace('only ', '')}"
                if wide and lv == 1:
                    why += f". The article says so of the subject in general: “{wide[0].strip()[:150]}”"
                out.append({"slide": n, "line": line, "why": why, "general": bool(wide) and lv == 1})
    return out


def post(slug):
    d = ROOT / "studio/carousels" / slug
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    spec, facts = rj(d / "carousel.json"), rj(d / "facts.json").get("facts") or []
    art = ROOT / "news/inbox" / slug / "article.md"
    article = art.read_text() if art.is_file() else "\n".join(f.read_text() for f in sorted((d / "sources").glob("*.md")))
    return check(spec.get("slides") or [], {f["id"]: f for f in facts if f.get("id")}, article)


def lines(got):
    return [f"· attribution · slide {g['slide']}: “{g['line']}”: {g['why']}" for g in got]


def main(argv):
    if not argv:
        print(__doc__); return 2
    slugs = [p.parent.name for p in sorted((ROOT / "studio/carousels").glob("*/facts.json"))] if argv == ["--all"] else argv
    n = 0
    for slug in slugs:
        got = post(slug)
        n += len(got)
        print("\n".join([slug, *lines(got)]) if got else "", end="\n" if got else "")
    print(f"{n} line(s) in {len(slugs)} post(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
