#!/usr/bin/env python3
"""engine/worth.py — is a line worth reading, once it is right? (switch 38_deal_words, E-696)

Accuracy (story_line.py, status_words.py) holds a post. This never does. It asks what a slide brings that no earlier slide brought and what exactly the reader should look for at the
end, tells the writer once, in the round it has anyway, and lets code put right the two wordings that need no writer. No line is asked for in a set form.

    python3 engine/worth.py <slug> …"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402

ASK = """
- Before you order the slides, settle what the reader is really asking, what in the facts would surprise them, what explains it, and what cuts the other way. These are four things to know,
  not four slides, headings or phrases: say each in the words of this story, where it helps most, and leave out one the facts do not hold. Add "reader": {"question": "<at most 12 words>",
  "surprise": <slide>, "explanation": <slide>, "counterpoint": <slide>}, with 0 for one that is missing.
- Read every line aloud after writing it. A note to yourself ("ratio stayed there", "to check later counts") is not a sentence for a reader. The last story slide names one thing to look for
  and where or when it will show.
"""
PARTS = ("surprise", "explanation", "counterpoint")
AHEAD = re.compile(r"(?i)\b(?:watch|track|look for|look out|check|follow|next|due|whether|when|until|yet to|still (?:to|has|have|must|need\w*|undecided|open)|upcoming|will|would|could|by (?=[A-Z0-9]))\b")
PLACE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December|Q[1-4]|FY ?\d\d|20\d\d|Monday|Tuesday|Wednesday|Thursday|Friday)\b|"
                   r"(?i:\b(?:reports?|results?|filings?|data|counts?|meetings?|votes?|hearings?|orders?|rulings?|decisions?|approvals?|nod|auctions?|listings?|deadlines?|budget|policy|quarters?|months?|weeks?|tomorrow|circulars?|"
                   r"statements?|levels?|prices?|offers?|deliver\w+|launch\w*|tenders?)\b)")
CHOICE = re.compile(r"(?i)\b(?:watch|see|track|check|look for|wait for|decides?) (?:out for |to see )?(?:whether|which|who|how|if|what|when)\b|\bmust (?:still )?(?:approve|clear|decide|rule|vote)\b|"
                    r"\b(?:meets?|board meeting|record date|hearing|verdict|vote)\b[^.]{0,40}\b\d{1,2}\b|\bneeds? [^.]{0,40}\b(?:clearance|approval|nod)\b|\b(?:lifts?|ends?|opens?|starts?|expires?) (?:on|by) \d")
SAME = re.compile(r"(?i)^(?:the )?(?:ratio|share|figure|level|number|count|rate)?\s*(?:stayed|remained|held|was|is) (?:there|the same|unchanged|steady|flat)\.?$")
YEARS = re.compile(r"\bFY ?\d\d\b|\b20\d\d\b")
LATER = re.compile(r"(Follow .+?) to (?:check|track|see|watch|follow|get) (?:the )?(?:later|future|further|upcoming|subsequent|next) ([a-z][a-z -]*?)(counts|numbers|figures|results|reports|updates|totals|readings|orders|filings)\.?$")


def on(slug):
    import deal_words
    return deal_words.on(slug)


def keep(plan, spec):
    """the plan's own answer to what the reader asks, kept to be read back; a slide it names that is not there is dropped"""
    got = plan.get("reader") if isinstance(plan.get("reader"), dict) else {}
    n = len(spec.get("slides") or [])
    out = {k: got[k] for k in PARTS if isinstance(got.get(k), int) and not isinstance(got.get(k), bool) and 1 < got[k] < n}
    q = " ".join(str(got.get("question") or "").split())
    if q and len(q.split()) <= 16:
        out["question"] = q
    if out:
        spec["reader"] = out


def one_story(slides, slug=""):
    """a roundup's last story is a story of its own, and owes no ending to the others"""
    return not re.match(r"(?:premarket|postmarket|daily)", slug) and not any(s.get("pick") or s.get("story") for s in slides[1:-1] if isinstance(s, dict))


def brought(s):
    """(what the slide's lines are about, its figures)"""
    from story_line import told
    x = told(s)
    return claims.stems(x), {re.sub(r"[ ,]", "", m) for m in re.findall(r"\d[\d,.]*\d|\d", x)}


def review(slides, slug=""):
    """{slide: [line]}: a slide with nothing an earlier one did not tell, and an ending with nothing to look for. Told to the writer, never a stop"""
    from story_line import told
    out, words, figs = {}, *(brought(slides[0]) if slides else (set(), set()))
    end = len(slides) - 1 if slides and slides[-1].get("type") == "end" else len(slides)
    for n, s in enumerate(slides[1:end], 2):
        w, f = brought(s)
        if len(w) >= 4 and not f - figs and len(w - words) < max(3, len(w) // 4):
            out.setdefault(n, []).append("tells nothing an earlier slide has not told: what does the reader learn here that is new?")
        words, figs = words | w, figs | f
    if end >= 4 and one_story(slides, slug):
        x = told(slides[end - 1])
        if not (CHOICE.search(x) or AHEAD.search(x) and PLACE.search(x)):
            out.setdefault(end, []).append("ends without saying what to look for next and where or when it will show: name that one thing, from the facts")
    return out


def polish(slug, spec, wrong, end_wrong):
    """the wordings code can put right by itself, kept only where they open no fault → notes"""
    from story_line import attempt
    out, slides = [], spec.get("slides") or []
    if not on(slug):
        return out
    for n, s in enumerate(slides[1:], 2):
        for i, r in enumerate(s.get("rows") or []):
            if isinstance(r, dict) and SAME.search(str(r.get("change") or "").strip()) and len(set(YEARS.findall(str(r.get("name"))))) >= 2 and re.search(r"\d", str(r.get("value"))):
                said = r["change"]
                if attempt(spec, n, wrong, lambda s, i=i: s["rows"][i].pop("change")):
                    out.append(f"slide {n}: “{said}” only repeats a row that names both years: it goes")
    if slides and slides[-1].get("type") == "end" and (m := LATER.match(str(slides[-1].get("line") or ""))):
        new = f"{m[1]} for the next {m[2]}{m[3][:-1]}."
        if attempt(spec, len(slides), end_wrong, lambda s: s.update(line=new)):
            out.append(f"slide {len(slides)}: the follow line reads as a sentence: {new}")
    return out


def main(slugs):
    import slide_build
    for slug in slugs:
        spec = slide_build.load(slug)
        print(slug, spec.get("reader") or "")
        print("\n".join(f"  slide {n}: {x}" for n, p in review(spec["slides"]).items() for x in p) or "  every slide adds something, and the ending names what to look for")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
