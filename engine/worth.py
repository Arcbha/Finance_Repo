#!/usr/bin/env python3
"""engine/worth.py — is a line worth reading, once it is right? (switch 38_deal_words, E-696)

Accuracy (story_line.py, status_words.py) holds a post. This never does. It asks what a slide brings that no earlier slide brought and what exactly the reader should look for at the
end, tells the writer once, in the round it has anyway, and lets code put right the two wordings that need no writer. No line is asked for in a set form.

    python3 engine/worth.py <slug> …"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402

ASK = """
- Before you order the slides, settle what the reader is really asking, what in the facts would surprise them, what explains it, and what cuts the other way. These are four things to know,
  not four slides, headings or phrases: say each in the words of this story, where it helps most, and leave out one the facts do not hold. Add "reader": {"question": "<at most 12 words>",
  "surprise": <slide>, "explanation": <slide>, "counterpoint": <slide>, "open": "<the last slide's line>"}, with 0 for a slide that is missing.
- The last slide's own line ("open", and that slide's dek word for word) leaves the reader with one true thing about where this stands: what has been decided and what has not, or what to check
  and where. At most 14 words, no figure. It is never a promise of what they will learn, see or find out: the post has told it by then, or it has not.
- Every headline after the cover says what its own slide adds. One that only says the cover's news again is a wasted slide: put there the reason, the count, the other side.
- Read every line aloud after writing it. A note to yourself ("ratio stayed there", "to check later counts") is not a sentence for a reader. The last story slide names one thing to look for
  and where or when it will show.
"""
PROMISE = re.compile(r"(?i)^(?:learn|see|find out|discover|explore|understand|get|catch up|read|know)\b(?! (?:the|your|a|an) (?:offer|filing|record|draft|date))|"
                     r"(?:\b(?:can|could|will|to)|['’]ll) (?:now |also |then |always )?(?:see|learn|find out|discover|explore|understand|keep track|make sense|catch up|get (?:the|an?|another|our)|read|know|show|explain|unpack|help|decode|track)\b|"
                     r"\bfollow our\b|\byou join\b|^we (?:track|unpack|follow|decode|show)\b|\bget (?:the|an?|another|our) [^.]*\b(?:look|reasons?|stor(?:y|ies)|explained|explainers?|breakdown)\b|\b(?:explainers?|roundup|update)\b[^.]*\b(?:shows?|tracks?|helps?|brings?)\b")
UNKNOWN = re.compile(r"(?i)\b((?:whether|when|which)\b[^.?!]+)[.?!]?$")
AGAINST = re.compile(r"(?i)\b(?:experts?|analysts?|critics?|lawyers?|economists?|executives?|users?|customers?|investors?|industry|brokers?|lenders?|smaller|newer|rivals?)\b[^.]*\b(?:not (?:very |be |easily )*(?:feasible|practical|possible|easy|enough|fair)|can(?:no|['’])t\b|cannot|penali\w+|unfair|harder|difficult|"
                     r"warn\w*|caution\w*|doubt\w*|oppos\w+|criticis\w+|object\w*|argue[sd]?|unlikely)\b")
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
    last = " ".join(str(got.get("open") or "").split())
    if last and len(last.split()) <= 16 and not hollow(last) and not re.search(r"\d", last):
        out["open"] = last
    if out:
        spec["reader"] = out
    else:
        spec.pop("reader", None)


def hollow(line):
    """a last line that promises and tells nothing: "You'll see how …", "Learn how …", "Readers can keep track of …" """
    return bool(PROMISE.search(" ".join(str(line).split())))


def other_side(sources, most=2):
    """what the article holds against its own news, in its own words. The UPI article of 1 January 2027 had three such sentences; none has a figure, so none became a fact and no slide could tell
    the other side (E-714) → [sentence]"""
    from share_words import split
    out = []
    for t in sources:
        for x in split(re.sub(r"(?m)^#.*$", "", str(t))):
            n = len(x.split())
            if 9 <= n <= 45 and AGAINST.search(x) and not re.search(r"(?i)\b(?:shares?|stock|index|nifty|sensex) (?:fell|rose|slipped|gained|closed|ended|traded)\b|\b(?:buy|sell|hold) (?:rating|call)|stop[- ]?loss|^(?:also read|disclaimer)", x):
                out.append(x)
    return out[:most]


def side_note(sources):
    got = other_side(sources)          # a few lines more in a call that is made anyway
    return ("\n- The article holds this against the news. Where it fits, one slide tells it in plain words, as what somebody says and never as a fact of ours, and with no name of a paper:\n" + "".join(f"  · {x}\n" for x in got)) if got else ""


SIZED = re.compile(r"(?i)\b(?:above|below|over|under|more|less|fewer|only|half|twice|double|none|nobody|not|yet|but|still|because|after|why|how)\b")


def retold(slides):
    """the slides whose headline says the cover's news again: names apart, at most one word the cover has not, no figure of its own and no comparison → [slide]"""
    if not slides:
        return []
    from claims import stems
    first, out = slides[0], []
    top = f"{first.get('title') or first.get('heading') or ''} {first.get('dek') or first.get('sub') or ''}"
    figs = lambda x: {m.strip(".,") for m in re.findall(r"\d[\d,.]*", re.sub(r"\b\d{1,2} (?=January|February|March|April|May|June|July|August|September|October|November|December)", "", x))}  # noqa: E731
    months = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    for n, s in enumerate(slides[1:], 2):
        h = str(s.get("heading") or "")
        if s.get("type") == "end" or n == len(slides) or not h:
            continue
        names = {w for m in re.finditer(rf"(?<!\w)(?!{months})[A-Z][\w&.’'-]*(?: (?!{months})[A-Z][\w&.’'-]*)*", h) if m.start() or " " in m[0] or re.match(r"[A-Z]{{2,}}".replace("{{", "{").replace("}}", "}"), m[0]) for w in stems(m[0])}
        w = stems(h) - names
        if any(" " in m[0] and not stems(m[0]) & stems(top) for m in re.finditer(r"[A-Z][\w&.’'-]*(?: [A-Z][\w&.’'-]*)+", h)):          # another company is news by itself
            continue
        if len(stems(h)) >= 3 and w and len(w - stems(top)) <= 1 and not figs(h) - figs(top) and not {m.lower() for m in SIZED.findall(h)} - {m.lower() for m in SIZED.findall(top)}:
            out.append(n)
    return out


def ends(slug, plan):
    """the plan's last line, where it only promises: the plan's own open point in its place, or what is open in the promise itself ("You'll see whether …" → "Still open: whether …") → note"""
    slides = plan.get("slides") or []
    last = slides[-1] if slides and isinstance(slides[-1], dict) else {}
    was = " ".join(str(last.get("dek") or "").split())
    if not on(slug) or not was or not hollow(was):
        return ""
    got = plan.get("reader") if isinstance(plan.get("reader"), dict) else {}
    new = " ".join(str(got.get("open") or "").split())
    if not new or hollow(new) or re.search(r"\d", new) or len(new.split()) > 16:
        m = UNKNOWN.search(was)
        new = f"Still open: {m[1]}." if m and len(m[1].split()) <= 13 else ""
    if not new:
        return ""
    last["dek"] = new
    return f"slide {len(slides)}: its line promised and told nothing (“{was}”), the open point stands there: {new}"


def at_plan(slug, plan, wrong):
    """after the plan has passed: an ending that only promises is put right, and a headline that tells the cover again is left to the slide words call, which writes that slide anyway → notes"""
    if not on(slug):
        return []
    was, before = json.loads(json.dumps(plan["slides"][-1])), set(map(str, wrong(plan) or []))
    out = [ends(slug, plan)]
    if out[0] and set(map(str, wrong(plan) or [])) - before:
        plan["slides"][-1], out = was, []
    for n in retold(plan["slides"]):
        s = plan["slides"][n - 1]
        if "heading" not in (s.get("reword") or {}):
            s.setdefault("reword", {})["heading"] = ["it says the cover's news again: say what this slide adds (the reason, the count, the other side), from this slide's own fact"]
            out.append(f"slide {n}: “{s.get('heading')}” tells the cover's news again: its headline is left to the slide words call")
    return [x for x in out if x]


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
    for n in retold(slides):
        out.setdefault(n, []).append("its headline says the cover's news again: say there what this slide adds")
    if end < len(slides):
        last = slides[-1]
        # A planned dek can differ from the rendered CTA. Check the actual
        # line and CTA separately, and the burn-in copy for moving cards.
        copy = last.get("copy") if last.get("clip") else None
        visible = ([copy] if isinstance(copy, str) else copy) or [last.get("line"), last.get("cta") or last.get("dek")]
        if any(hollow(x) for x in visible if x):
            out.setdefault(len(slides), []).append("its last line promises what the reader will see or learn: say what is decided and what is not, or what to check and where")
    for n, s in enumerate(slides[1:end], 2):
        w, f = brought(s)
        if len(w) >= 4 and not f - figs and len(w - words) < max(3, len(w) // 4):
            out.setdefault(n, []).append("tells nothing an earlier slide has not told: what does the reader learn here that is new?")
        words, figs = words | w, figs | f
    if end >= 4 and one_story(slides, slug):
        x = told(slides[end - 1])
        if len(slides) > end:
            last = slides[-1]
            closing = " ".join(str(x) for x in visible if x)
            takeaway = claims.stems(closing) - claims.stems("follow The Rupee Magazine for more")
            if len(takeaway) >= 4 and len(takeaway - claims.stems(x)) <= 1:
                out.setdefault(end+1, []).append("the closing line repeats the previous slide. Give a specific next check, who issues it and what remains uncertain, or end on the consequence.")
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
