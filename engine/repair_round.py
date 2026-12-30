#!/usr/bin/env python3
"""engine/repair_round.py — the controller's one limited repair round (2026-12-23).

Until now a failed render, loop or review ended the controller: a test stopped, a live post went to the open-ended planner (tests
4-10 of premarket-2026-12-22: up to 108 requests each). Every finding now has one owner, and these are worked on here:

  code    engine/autofix.py (ink, layout, the follow footer), a currency sign copied from the slide's own fact, unprinted row notes
  copy    ONE DeepSeek call for all the slides whose words still fail; figures stay locked, Sol's headline and dek open only when
          the finding names them (repair.unlocked). A slide whose answer was refused gets one more try in a second, smaller call,
          told why. Once per build request, whichever stage needs it first.
          A finding that asks for a figure of another confirmed fact opens that fact for the slide; the slide's record names it.
          The cover's claim and dek are part of it: same figures, same picture, the lines no longer than they were. The page is
          set again by cover_build.py and the saved clip is laid under the new words; if that would need a new clip, no repair
  picture ONE new Seedream picture for a slide whose own picture was refused, its brief naming what was refused; once per slide and
          build request. The cover's picture is the editor's pick and stays
  clip    ONE new Seedance take when the cover loop was refused, told why; once per build request
  left    facts, plan, engine, the cover's picture: named with the owner; nothing is started for them

Words come first. A picture or a clip is bought only when nothing else is left open, because the post would wait anyway and the next
build may change that slide.

Only the changed slides are recomposed. The failed stage then runs once more: a render costs nothing; a second Sonnet review is
bought only when every finding was dealt with and the new render has no open gate, and it looks at the changed slides only
(engine/recheck.py). A repair that adds a failing gate, or leaves the
render worse, is rolled back. What is left is printed and saved, and the post waits there for the next build request.

  studio/carousels/<slug>/.repair-round.json    the round of this build request: per stage what was fixed and what is left
  python3 engine/repair_round.py <slug>         prints it · produce.py run calls after_failure()
"""
import contextlib
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402
import clear_copy  # noqa: E402
import event_words  # noqa: E402
import gift_nifty  # noqa: E402
import meaning_words  # noqa: E402
import next_day  # noqa: E402
import paid_calls  # noqa: E402
import repair  # noqa: E402
import reviewer_words  # noqa: E402
import sameness  # noqa: E402
import settle_words  # noqa: E402
import still_cover  # noqa: E402

STAGES = ("render", "loop", "review")
BODY = {"rows": "rows", "numbered": "items", "bullets": "bullets", "para": "copy"}
SYSTEM = """You fix the words of a few slides of ONE Instagram carousel for Indian retail investors (The Rupee Magazine).
Return ONLY a JSON object, no prose: {"slides": {"<n>": {"set": {"<field>": <new value>}, "why": "<one line>"}}}.
Each slide lists what is wrong with it and the fields you may change. Change only what clears those findings; leave every other
field out of "set".
Rules: every figure exactly as the slide or its facts print it (no new number, not even one you
worked out, no rounding, no new date or clock time), and keep every figure
unless a finding asks to remove it; keep a figure's direction; keep company names in full and the slide's `who`, when it has one, in the words;
never name or hint at a news outlet; plain full sentences a 12-year-old could repeat; a heading is at most 12 words, says what
happened and holds a name (a company, an index, a commodity such as Brent) or a figure: when its figure has to go, its name stays; a dek is 1-2 sentences, at most 26 words and 16 words a sentence, and never repeats the heading; all the fields
in may_change together stay within words_for_may_change (count the ones you leave as they are) and each within its number in word_limits: count the words before you answer, and drop an explanation rather than go over; sentence case, no emoji, no exclamation, no advice to buy or sell. Lists keep their number of
entries, but a paragraph (`copy`) may drop a line that says nothing new; for rows only the `name` may change, in the same order.
A figure in `must_not_print` appears in none of the slide's fields: change every field that has it. A line in `stays_as_it_is` is printed below your `copy`: never repeat it. A slide with `refused` failed its checks with `your_answer`: answer it again without that fault.
Slide 1 is the cover: its `claim` and `dek` are lists of printed lines. Return them as lists with no more lines than now and no
line longer than its `line_max` characters; the claim is at most 9 words and must be clear with nothing else read; keep the *stars*
around one stressed word when the claim has them. The picture stays as it is, so the words must still fit it."""
NOT_WORDS = re.compile(r"supply a cited|cite must match|source reference|missing approved fact|not in the fact table"
                       r"|is not on the slide", re.I)
LAYOUT = re.compile(r"\b(headline|heading|numeral|body|layout|composition|type|text|font|card|panel|pill|footer|row|rows|column|crop|"
                    r"loop|animation|split|grid|chart|table)\b", re.I)
NO_PICTURE = re.compile(r"\b(missing|blank|empty|no) (image|picture|photo)|\b(image|picture|photo) (is |looks )?(missing|blank|empty)", re.I)
PICTURE = re.compile(r"\b(picture|image|photo|art|artwork|illustration|animation|loop|crop)\b", re.I)


def folder(slug):
    return ROOT / "studio/carousels" / slug


def read(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


# ---- the round's record: one per build request

def state_file(d):
    return Path(d) / ".repair-round.json"


def current(d):
    """this build request's round; a round of an earlier request (or, outside a build, of an earlier session) is over"""
    got = read(state_file(d))
    if paid_calls.request_id():
        return got if got.get("req") == paid_calls.request_id() else {}
    return got if got and not paid_calls.dead(got) else {}


def save(d, stage, row, asked=None, bought=()):
    """asked: the one copy call left; bought: "clip" / "picture-<n>" asked for. Both are written before anything leaves"""
    got = current(d)
    stages = {**got.get("stages", {}), stage: row}
    asked = got.get("asked", False) if asked is None else asked
    paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": asked, "stages": stages,
                                          "bought": sorted({*got.get("bought", []), *bought})})


# ---- findings: {slide, owner, what, drop}

def finding(owner, what, slide=None, drop=()):
    return {"owner": owner, "slide": slide, "what": " ".join(str(what).split())[:500], "drop": sorted(drop)}


def words_owner(d, spec, n):
    """copy when the engine composes the slide's words, else who does own them"""
    import compose
    S = spec["slides"]
    if not isinstance(n, int) or not 1 <= n <= len(S):
        return "plan"
    if n == 1:
        return "copy" if cover_of(d, spec) else "cover"
    own = (Path(d) / "build" / f"custom-{n}.html").exists() and not (S[n - 1].get("drawn") or S[n - 1].get("pictureOrder"))
    return "copy" if compose.composable(S[n - 1], n, len(S)) and not own else "plan"


def own_picture(d, spec, n):
    """slide n (never the cover) shows a picture bought for its own brief, so another one can take its place"""
    import compose
    S = spec["slides"]
    if not isinstance(n, int) or not 1 < n <= len(S) or not compose.composable(S[n - 1], n, len(S)):
        return False
    have = [str(x) for x in S[n - 1].get("seedreamAssets") or []]
    return bool(S[n - 1].get("art")) and len(have) == 1 and f"/{Path(d).name}/assets/seedream/" in have[0] \
        and not Path(have[0]).name.startswith("echo-")


def art_owner(d, spec, n, said):
    return "picture" if own_picture(d, spec, n) and not LAYOUT.search(str(said)) else "art or engine"


# "Regenerate the picture with no lettering …": an order for the picture itself, whatever else its sentence names ("the picture band")
REDRAW = re.compile(r"(?i)^(?:please )?(?:regenerate|recompose|redraw|repaint|remake|redo|replace|swap|change|make)\b(?:(?!\b(?:dek|body|head\w+|words?|lines?|text|type|caption|footer)\b)[^.]){0,25}?\b(?:picture|image|photo|art|artwork|illustration)\b")
CLIP = re.compile(r"\b(loop|clip|animation|take|motion)\b", re.I)       # on slide 1: the cover's clip, not a layout fault (E-202)
ORDER = re.compile(r"(?<=[.!?;])\s+(?=[A-Z])|(?<=[.!?]['\"’”])\s+(?=[A-Z])")


SWAP = re.compile(r"(?i)^(?:please )?(?:replace|swap|change) (?:the |an? )?(?P<old>[^.;:“”\"]{4,90}?) (?:with|for|to) (?P<new>[^.;:“”\"]{8,})\.?$")


def seen_not_read(s, change):
    """"Replace the dusk glass towers with a painted queue of company doors": no word says picture, but what goes stands in the slide's picture
    and not in its lines. Sent to the writer, it bought two answers about towers nobody had written and the picture stayed; on slide 5 the
    order to take foreign flags off was struck off as done when the words changed (midday-2026-12-25-v2)"""
    m = SWAP.match(change.strip())
    if not m or REPLACE.match(change):
        return False
    stems = lambda t: {re.sub(r"(?:ies|s)$", "", w) for w in re.findall(r"[a-z]{4,}", str(t).lower())}  # noqa: E731
    brief = s.get("picture") if isinstance(s.get("picture"), dict) else {}
    old, shown = stems(m["old"]), stems(f"{s.get('art')} {brief.get('subject')}")
    return bool(old & shown - stems(json.dumps(printed(s), ensure_ascii=False))) and not old & stems(json.dumps(printed(s), ensure_ascii=False))


def desk_orders(d, spec, n, change):
    """one desk fix → [(owner, order)]. "Regenerate the picture … Replace the body with: '…'" is a picture and a rewrite; read as one, the
    word "body" made it nobody's, and the 7:00 post of 24 December stopped with garbled lettering code could have replaced (E-201)"""
    if n == 1 and CLIP.search(change) and spec["slides"][0].get("clip"):
        return [("animation", change)]
    owner = words_owner(d, spec, n)
    if owner == "copy" and own_picture(d, spec, n) and seen_not_read(spec["slides"][n - 1], change):
        return [("picture", change)]
    parts = [x for x in ORDER.split(change) if x.strip()]
    draw = [x for x in parts if REDRAW.search(x)]
    if owner == "copy" and not draw and REPLACE.match(change):        # "Change the dek to match the picture": words, whatever they must match
        return [("copy", change)]
    if owner != "copy" or not draw or not own_picture(d, spec, n):
        return [(art_owner(d, spec, n, change) if owner == "copy" and PICTURE.search(change) else owner, change)]
    keep = [x for x in parts if x not in draw and re.match(r"(?i)keep\b|leave\b", x)]
    rest = [x for x in parts if x not in draw and x not in keep]
    return [("picture", " ".join(draw + keep))] + ([("copy", " ".join(rest))] if rest else [])


# ---- the cover's words (cover-spec.json's chosen option; its picture and clip are never touched)

def poster_dir(d, spec):
    s1 = (spec.get("slides") or [{}])[0]
    return Path(d).parents[1] / "posters" / (s1.get("poster") or f"{Path(d).name}-cover")


def cover_of(d, spec):
    """{"path", "spec", "option"} when the engine built this cover from a spec and its picture is already bought, else None"""
    p = poster_dir(d, spec)
    try:
        cs = json.loads((p / "cover-spec.json").read_text())
        pick = (Path(d) / ".cover-pick").read_text().strip()
        bought = {c["id"]: c.get("seedreamAsset") or c.get("artworkReference")
                  for c in json.loads((p / "concepts/concepts.json").read_text())["concepts"]}
    except (OSError, ValueError, KeyError, TypeError):
        return None
    o = next((x for x in cs.get("options") or [] if x.get("id") == pick), None)
    if not o or not bought.get(pick) or not (o.get("claim") or {}).get("lines"):
        return None
    return {"path": p / "cover-spec.json", "spec": cs, "option": o, "pick": pick}


def cover_lines(o):
    return {k: list(o[k]["lines"]) for k in ("claim", "dek") if (o.get(k) or {}).get("lines")}


def said(lines):
    return " ".join(str(x) for x in lines).replace("*", "").strip()


def line_max(lines):
    return max(len(str(x).replace("*", "")) for x in lines)


def room(block):
    """the characters a line of this cover block may hold: as many as its longest line has now, or as many as its width takes at its size.
    midday-2026-12-17-v2: “whose price moves” (17) was refused beside “against a moving” (16) in a block with room for 17, and the second
    answer, “gold that moves”, was the one the desk then refused (E-303)"""
    w, size = block.get("w"), block.get("size")
    return max(line_max(block["lines"]), int(w / (0.56 * size)) if isinstance(w, (int, float)) and size else 0)


def refit(lines, count, width):
    """the same words over at most `count` lines of `width` characters, as even as they go, or None. A figure never ends a line, so
    it stays with its unit"""
    ws, best = " ".join(lines).split(), None
    if any("*" in w for w in ws):
        return None
    for cuts in (c for k in range(count) for c in itertools.combinations(range(1, len(ws)), k)):
        out = [" ".join(ws[a:b]) for a, b in zip((0, *cuts), (*cuts, len(ws)))]
        if line_max(out) <= width and not any(re.search(r"\d$", x) for x in out[:-1]) and (best is None or line_max(out) < line_max(best)):
            best = out
    return best


# weight, letter-spacing (cover_build.page), and the smallest size code may set: gate "Type ladder" holds a dek at 44, give or take 2. A dek set at
# 41 px read well and took the whole repair back (midday-2026-12-17-v2, E-343)
FACE = {"claim": (800, -.03, 999), "dek": (500, 0, 42)}


def seat(block, k, lines):
    """the block that prints these words on as many lines as it has now, measured in the cover's own font: over the frame's whole width,
    and a dek down to 42 px. → {"lines", "w", "size"}, or None when they do not fit. Counting letters refused "Belrise Industries
    had its best day since listing." in a cover with room for it (test 56, E-309)"""
    from compose import text_px
    from cover_build import W
    x, w, size = block.get("x"), block.get("w"), block.get("size")
    if not all(isinstance(v, (int, float)) for v in (x, w, size)):
        return None
    ws, count, wide = " ".join(lines).split(), len(block["lines"]), W - 2 * x
    weight, spacing, least = FACE[k]
    px = lambda t, at: text_px(t.replace("*", ""), at, weight, spacing) * 1.01  # noqa: E731
    if any(t.count("*") % 2 for t in ws) or not px("x", size):
        return None
    ways = [[" ".join(ws[a:b]) for a, b in zip((0, *c), (*c, len(ws)))] for n in range(count) for c in itertools.combinations(range(1, len(ws)), n)]
    ways = [t for t in ways if not any(re.search(r"\d$", x) for x in t[:-1])]
    whole = [t for t in ways if all(re.search(r"[.!?,;:]$", x) for x in t)]        # each line a phrase of its own reads best
    for some in (whole, ways):
        for at in range(int(size), min(int(size), least) - 1, -1):
            best = min(some, key=lambda t: max(px(x, at) for x in t), default=None)
            if best and (need := max(px(x, at) for x in best)) <= wide:
                return {"lines": best, "w": max(int(w), min(int(wide), int(need) + 8)), "size": at}
    return None


def cover_full_name(o, found, pack):
    """"name the company in full: Belrise Industries, replacing the short Belrise": the exact words are given, so code writes them in the
    cover's claim and dek → {field: lines}. Only a name the facts hold, and never where two companies in the facts start with that word:
    "Vedanta" may be Vedanta Limited or Vedanta Aluminium"""
    from carousel import alone
    facts, out = " ".join(str(r.get("text") or "") for r in pack.values()), {}
    names = lambda first: {m[1] for m in re.finditer(rf"\b{re.escape(first)}\s+([A-Z][\w&]+)", facts)}  # noqa: E731
    for f in found:
        if not re.search(r"(?i)\b(?:in full|full (?:company )?name)\b", f["what"]):
            continue
        for m in re.finditer(r"\b([A-Z][\w&]+) ([A-Z][\w&]+)\b", f["what"]):
            if names(m[1]) != {m[2]} or not re.search(rf"\b{re.escape(m[1])}\b(?! {re.escape(m[2])})", f["what"]):
                continue
            for k, lines in cover_lines(o).items():
                old = out.get(k, lines)
                text = " ".join(old)
                new = alone(m[0]).sub(lambda hit: hit[0].replace(m[1], m[0], 1), text)
                if new != text and (block := seat(o[k], k, [new])):
                    out[k] = block["lines"]
    return out


def plural(line):
    """"That is 18 of the 97 airports" under a headline about money: the reader takes "That" for the money. "These are 18 of …" can only be the airports"""
    return re.sub(r"^(?:That is|That’s|That's|This is) (?=(?!1 )\d{1,3} of (?:the|its|India)\b)", "These are ", line)


def cover_own_words(d, o):
    """the headline and dek the review itself wrote for the cover → {field: lines} in the cover's own seat, with the accent on the word that
    had it. A headline that lost that word, or does not fit, is left to the words call (E-341)"""
    desk = read(Path(d) / "cold-read.json").get("desk")
    given = {}
    for f in [x for k in ("clearer", "fixes") for x in ((desk if isinstance(desk, dict) else {}).get(k) or []) if isinstance(x, dict)]:
        if f.get("slide") == 1 and isinstance(f.get("set"), dict):
            given.update({k: v for k, v in f["set"].items() if isinstance(v, str) and v.strip()})
    out = {}
    for k, name in (("claim", "headline"), ("dek", "dek")):
        text, was = given.get(name), " ".join(cover_lines(o).get(k) or [])
        star = re.search(r"\*([^*]+)\*", was)
        if not text or text == was.replace("*", ""):
            continue
        if star:
            text, hits = re.subn(rf"(?<!\w){re.escape(star[1])}(?!\w)", star[0], text, count=1)
            if not hits or " " in star[1]:
                continue
        if block := seat(o[k], k, [text]):
            out[k] = block["lines"]
    was = said(cover_lines(o).get("dek") or [])
    if "dek" not in out and (new := plural(was)) != was and any(
            c.get("slide") == 1 and repair.flat(str(c.get("line", ""))) == repair.flat(was) for c in read(Path(d) / "cold-read.json").get("confusions") or []):
        if laid := refit([new], len(o["dek"]["lines"]), room(o["dek"])) or (seat(o["dek"], "dek", [new]) or {}).get("lines"):
            out["dek"] = laid                         # "That" read as the money above it, not the airports (E-623)
    return out


MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
MONTHS_OF = re.compile(rf"\b(?:{MONTHS})(?:\s?(?:–|-|to|and)\s?(?:{MONTHS}))? 20\d\d\b")


def periods(s, others):
    """the months the slides on the cover's own fact print for it: "April–September 2026"."""
    import slide_build
    mine = set(slide_build.cites(s))
    return {m[0] for x in others if mine & set(slide_build.cites(x)) for m in MONTHS_OF.finditer(json.dumps(printed(x), ensure_ascii=False))}


def with_values(fact, texts):
    new = [x for x in sorted(repair.numbers(texts)) if x not in str(fact or "").split()]
    return f"{fact}{'' if ' · values ' in str(fact) else ' · values'} {' '.join(new)}" if fact and new else fact


def shorter_dek(o, lines, told):
    """a cover dek with more in it than its seat holds: what the claim prints already goes, then its last thoughts, never what is new in it.
    Asked for the months of the profit, both answers gave them beside the old loss and the old IPO date, 125 letters for a seat of 72, and a
    finished post ended needs-repair (evening-2026-12-24-v2). told: the figures the other slides print; a thought with another one stays"""
    was, claim, text = said(o["dek"]["lines"]), said(o["claim"]["lines"]), said(lines)
    for fig in re.findall(r"[₹$€£][\d,.]*\d(?: (?:lakh crore|crore|lakh|million|billion))?", claim):
        text = re.sub(rf"\b(The|Its|This|That) {re.escape(fig)} (?=[a-z])", r"\1 ", text)
    parts = [x[0].upper() + x[1:].rstrip(".") + "." for t in re.split(r"(?<=[.!?])\s+", text) for x in re.split(r"(?:,|;) (?:and|but) (?=(?:an?|the|its?|this|that) )", t) if x.strip()]
    new = [bool(repair.numbers(x) - repair.numbers(was)) for x in parts]
    ways = [w for n in range(len(parts), 0, -1) for w in itertools.combinations(range(len(parts)), n)]
    for w in ways if any(new) else ():
        out = [x for x, m in enumerate(parts) if x not in w]
        if not any(new[x] or repair.numbers(parts[x]) - set(told) for x in out) and (block := seat(o["dek"], "dek", [" ".join(parts[x] for x in w)])):
            return block["lines"]
    return None


def cover_patch(s1, o, patch, sources, companies=(), others=()):
    """→ (claim / dek lines to print, why refused): shape first, then the same figure and meaning checks as any slide. others: the post's
    other slides; a period they print may go on the cover, and a figure they print may leave its dek"""
    now = cover_lines(o)
    if not isinstance(patch, dict) or not patch or set(patch) - set(now):
        return None, "empty answer" if not patch else "changed something other than the claim and the dek"
    for k, v in patch.items():
        if not isinstance(v, list) or not v or not all(isinstance(x, str) and x.strip() for x in v):
            return None, f"{k} must be a list of lines"
        if len(v) > len(now[k]) or line_max(v) > room(o[k]):
            # the 7:00 post of 24 December: a dek two characters too wide on its second line, with room on its first, was refused twice
            laid = refit(v, len(now[k]), room(o[k])) if k == "dek" else None
            if not laid and (block := seat(o[k], k, v)):
                laid = block["lines"]
            if not laid and k == "dek" and others and "claim" in now:
                laid = shorter_dek(o, v, {x for y in others for x in repair.numbers(printed(y))})
            if not laid:
                long = max((x.replace("*", "") for x in v), key=len)
                return None, f"the new {k} does not fit where the old one stood: at most {len(now[k])} line(s) of {room(o[k])} " \
                             f"characters, and ‘{long}’ has {len(long)}"
            patch = {**patch, k: laid}
            v = laid
        gone, came = repair.numbers(now[k]) - repair.numbers(v), repair.numbers(v) - repair.numbers(now[k])
        dated = [x for x in periods(s1, others) if x in said(v)] if k == "dek" else []
        if came - repair.numbers(dated) or gone and not (dated and came and gone <= {x for y in others for x in repair.numbers(printed(y))}):
            return None, f"the {k}'s figures changed"
        if dated:                                   # on the slide's record, as slide 2 has it (slide_build.context_figures)
            sources = [*sources, *dated]
            s1 = {**s1, "fact": with_values(s1.get("fact"), dated)}
    name = {"claim": "heading", "dek": "dek"}
    old = {name[k]: said(v) for k, v in now.items()}
    new = {name[k]: said(v) for k, v in {**now, **patch}.items()}
    _, why = repair.check_patch({**old, "fact": s1.get("fact")}, {k: v for k, v in new.items() if v != old[k]}, sources)
    if why:
        return None, why
    from carousel import short_names                 # the audit's own rule, before the round is rendered: there it cost every other repair (E-301)
    short = lambda t: short_names(companies, [(1, x) for x in t.values()], "")  # noqa: E731
    if (cut := short(new)) and not short(old):
        return None, re.sub(r"^slide 1: ", "", cut[0])
    import edition

    def wrong(t):
        # keyed without the figures, told with them: "a dek sentence of # words (≤ #" gave the second try no limit to keep (E-587)
        return {re.sub(r"\d[\d,.]*", "#", x): x for x in edition.copy_errors(1, {"title": t["heading"], "dek": t.get("dek", ""),
                                                                                 "fact": s1.get("fact") or ""})}
    was, now_wrong = wrong(old), wrong(new)
    worse = [now_wrong[k] for k in sorted(now_wrong) if k not in was]
    return ({k: [x.strip() for x in v] for k, v in patch.items()}, "") if not worse else (None, "adds: " + worse[0])


def clip_is_paid(pdir):
    """the saved Seedance take is the one this cover would ask for (same plate without its words, same action): laying new words
    over it buys nothing"""
    import asyncio
    import hashlib
    import tempfile
    import poster
    import seedance
    import soft_motion
    d, spec = poster.load(pdir.name)
    m = spec.get("motion") or {}
    if m.get("engine", "seedance") != "seedance":
        return True
    clip = pdir / "assets/seedance/loop.mp4"
    if read(pdir / "loop.json").get("model") == soft_motion.MODEL:
        return True                                # made by code: the new words get it again for nothing
    if not clip.is_file():
        return False
    with tempfile.TemporaryDirectory() as t:
        plate, sent = Path(t) / "plate.png", Path(t) / "sent.png"
        asyncio.run(poster.shoot_plate(d, spec, Path(t) / "full.png", plate))
        poster.seedance_plate(plate, sent)
        plate_sha = hashlib.sha256(sent.read_bytes()).hexdigest()
    said = (m.get("action"), m.get("still") or "", m.get("avoid") or "")
    return bool(seedance.bought(clip, plate_sha, [seedance.video_prompt(*said, short=x) for x in (True, False)]))


def run_engine(*argv):
    r = subprocess.run([sys.executable, str(ROOT / "engine" / argv[0]), *argv[1:]], cwd=ROOT, capture_output=True, text=True)
    return "" if r.returncode == 0 else ((r.stdout + r.stderr).strip().splitlines() or [f"exit {r.returncode}"])[-1][:200]


def rebuild_cover(slug, pdir, pick, looped, refused=""):
    """the page and still with the new words, then the saved clip under them → "" or why not. refused: the clip goes too (new_take)"""
    # which cut the review refused was said of the old words: the cuts are measured again on the new ones, the one that clears them first.
    # Kept, it skipped that cut, and gold loans' earring rose over a word of the new dek (midday-2026-12-17-v2, E-345)
    motion = {k: v for k, v in (read(pdir / "poster.json").get("motion") or {}).items() if k not in ("review", "model_used", "cut")}
    why = run_engine("cover_build.py", "finish", slug, pick)
    if why or not looped:
        return why
    p = read(pdir / "poster.json")
    p["motion"] = motion                       # the action the clip was bought for; the reviewer looks at the new loop again
    paid_calls.write_json(pdir / "poster.json", p)
    if refused:
        return new_take(pdir, refused)
    if not clip_is_paid(pdir):
        return "the new words would need a new clip"
    return run_engine("poster.py", "loop", pdir.name)


def new_take(pdir, refused):
    """another loop for the refused one → "" or why not. A bought clip is cut another way for nothing and never filmed again
    (engine/loop_cut.py, E-223); a free loop gives way to the first bought one, told what was wrong. poster.py's own checks judge it;
    the reviewer looks at it again"""
    p = read(pdir / "poster.json")
    m = {k: v for k, v in (p.get("motion") or {}).items() if k not in ("review", "model_used")}
    if not m.get("action") or m.get("engine", "seedance") != "seedance":
        return "this loop is not a Seedance take"
    cut = still_cover.next_cut(pdir)
    if still_cover.free_left(pdir) and (cut is None or still_cover.refusals(pdir, refused)):
        p["motion"] = {**{k: v for k, v in still_cover.note(m, refused).items() if k not in ("avoid", "cut")}, "free": True}
        paid_calls.write_json(pdir / "poster.json", p)
        return run_engine("poster.py", "loop", pdir.name)
    if still_cover.refusals(pdir, refused):
        return "two loops of this cover were refused"
    if still_cover.filmed(pdir):
        if cut is None:
            return "no other cut of the bought clip passes the checks, and it is not filmed again"
        p["motion"] = {**still_cover.note(m, refused), "cut": cut}
        paid_calls.write_json(pdir / "poster.json", p)
        return run_engine("poster.py", "loop", pdir.name)
    p["motion"] = {**still_cover.note(m, refused), "avoid": " ".join(refused.split())[:300]}
    if "too small" in refused and WIDER not in m["action"]:
        p["motion"]["action"] = f"{m['action'].strip().rstrip('.')}. {WIDER}"[:1500]
    if "dies out" in refused and STEADY not in p["motion"]["action"]:
        p["motion"]["action"] = f"{p['motion']['action'].strip().rstrip('.')}. {STEADY}"[:1500]
    paid_calls.write_json(pdir / "poster.json", p)
    (pdir / "loop.json").unlink(missing_ok=True)      # what is there afterwards is this take's own verdict, not the last one's
    return run_engine("poster.py", "loop", pdir.name)


# a take refused as too small, told only "too small", came back as small (test 20, 2026-12-23: the coral kite, 4.5 % then 5 % of the
# frame against 6 %): the next take is asked for a bigger action, everything attached to the subject moving with it (E-163)
WIDER = ("Make the motion big enough to see on a phone: the moving subject travels across a wide part of the frame, about a third "
         "of it, and everything attached to it moves with it: the arm, shoulder and body of a person holding or pulling it, cloth, "
         "hair, string, tail. It never rises into the empty area above it, where the words stand")


# a take refused because the motion died out (test 21, fifth try, 2026-12-24: light sweeping a chip wafer moved in 61 % of the frames
# against 80 %, the retry was told only to move wider): the next take is asked for motion in every frame (E-195)
STEADY = ("Keep it moving in every frame, from the first to the last: one continuous action that never pauses, settles or freezes, "
          "the end flowing back into the start")


TOLD_BEFORE = re.compile(r"(?i)\brepeat|\btold (?:again|twice|on slides)|\bonce more\b|\balready (?:told|said)")
REFUSED = " This replaces a picture that was refused: "
PAPER = re.compile(r"\b(?:documents?|sheets?|pages?|papers?|filings?|reports?|certificates?|agreements?|letters?)\b", re.I)
NOT_A_PAGE = re.compile(r"(?i)\b(?:blank|empty) (?:chair|seat|room|office|desk|hall|street|road|shop|store|space|field|floor|plate|box|wall)s?\b")
EMPTY = re.compile(r"\b(?:blank|empty|shows? nothing)\b", re.I)


def other_subject(s, refused):
    """a page without readable words is an empty page however often it is drawn (test 37, slide 7: a blank ruled sheet was refused, and the
    same request bought a second one, E-233): the next picture shows what the paper is about → the picture request, or "" to keep it"""
    pic = s.get("picture") or {}
    if isinstance(s.get("coverEcho"), dict) and s["coverEcho"].get("s3"):       # it shows the cover's character: "replace the empty chair picture"
        return ""                                                               # bought a sack for the pay panel (midday-2026-12-19-v3, E-455)
    brief = re.sub(r"(?i)\bno (?:readable |visible )?[^.;]*", "", str(s.get("art")).split(REFUSED)[0])         # "no readable papers" is no paper
    if not EMPTY.search(NOT_A_PAGE.sub("", refused)) or not (pic.get("kind") == "document" or PAPER.search(brief)):
        return ""
    about = str(s.get("heading") or "").strip().rstrip(".")
    return (f"The physical thing this news is about, large and whole in the frame: the product, machine, plant or workplace behind "
            f"“{about}”. Editorial photograph, natural light, one clear subject. No sheet of paper, page, screen or desk. "
            "No readable text, no numbers, no names, no logos.")


INSTEAD = re.compile(r"do not show (?P<old>.+?); show (?P<new>.+?)\.?(?=; (?:desk|reader|seen in recent posts)\b|$)", re.S)
NO_SCENE = re.compile(r"(?i)(?:none|n/?a|nothing|tbd|-+|(?:something|anything) (?:else|new|different|fresh)|(?:a |an )?(?:other|another|different|new|fresh)(?: (?:scene|picture|image|subject|one))?)?")
LOOK = re.compile(r"(?i)\b(?:photo(?:graph\w*|-illustration)?|illustration|editorial|documentary|natural light|daylight|film grain|palette)\b")


def other_scene(slug, s, refused):
    """what recent posts showed goes out of the order, and the scene the review names takes its place → (the new order or "", why nothing may be
    bought or ""). The old scene stood whole at the front of the order and the new one behind it, so the model drew both: two bells with a
    nameplate beside them, the same office with a slip box before it, and all four pictures were refused again (midday-2026-12-25-v2, E-589).
    How it is photographed, where it is set and what no picture may show are kept"""
    import sameness
    import slide_build
    named = list(INSTEAD.finditer(refused))
    if not named:
        return "", ""
    old, new = named[-1]["old"].strip(), " ".join(named[-1]["new"].split()).strip(" .")
    unnamed = NO_SCENE.fullmatch(new)
    if unnamed or isinstance(s.get("coverEcho"), dict) and s["coverEcho"].get("s3"):
        return "", "" if not unnamed else f"no other scene was named, and “{old}” is not bought again"
    gone = [*(s.get("refusedScenes") or []), *(m["old"].strip() for m in named)]
    ledger = sameness.ledger()
    seen = {sameness.match(ledger, x)[0] for x in gone} - {None} | set(sameness.resting(slug))
    if (is_ := sameness.match(ledger, new)[0]) in seen:
        return "", f"the scene named for it, “{new}”, is one recent posts show too ({sameness.name(ledger, is_)})"
    mine = sameness.concepts(new)
    if same := next((x for x in gone if (c := sameness.concepts(x)) and len(c & mine) >= sameness.MERGE_AT * min(len(c), len(mine))), ""):
        return "", f"the scene named for it, “{new}”, was refused on this post (“{same}”)"
    first = str(s.get("art") or "").split(REFUSED)[0]
    lines = [x.strip() for x in re.split(r"(?<=[.;])\s+", first) if x.strip()]
    never = [x.rstrip(".;") + "." for x in lines if re.match(r"No\b", x)]
    how = [y.strip(" .;") for x in lines if not re.match(r"No\b", x) for y in x.split(",") if LOOK.search(y) and len(y.split()) <= 5]
    india = [slide_build.SET_IN_INDIA] if re.search(r"\bIndian?\b|Mumbai|Delhi|Bengaluru|Chennai|Kolkata", first) else []
    if not any("text" in x for x in never):
        never.append("No readable text, no numbers, no names, no logos.")
    s["refusedScenes"] = list(dict.fromkeys(gone))
    s["picture"] = {**(s.get("picture") or {}), "subject": new, "why": f"The review named it in place of “{old}”, which recent posts show."}
    if s.get("artFact"):
        s["artFact"] = new
    return " ".join([f"{new[0].upper() + new[1:]}. It is the one clear subject, whole in the frame.",
                     (", ".join(dict.fromkeys(how)) or "editorial photograph, natural light").capitalize() + ".", *india, *never]), ""


CUT = r"\b(?:cuts?|cutting|cropp?s?|cropped|slic(?:es?|ed|ing)|chops?|chopped|trimm?ed)\b"
WHOLE = re.compile(rf"(?i)\b(?:whole|entire|full|complete|uncropped)\b.*{CUT}|{CUT}.*\b(?:whole|entire|full|complete|uncropped)\b|\b(?:reframe|recrop)\b")
UPWARD = re.compile(r"(?i)\btop edge\b|\babove\b|\bforehead\b|\bhair\b|\b(?:his|her|their|the|clerk['’]s|whole) (?:whole )?heads?\b")
DOWNWARD = re.compile(r"(?i)\b(?:bottom|lower) edge\b|\bfeet\b|\bwheels\b|\bat the foot\b")
OTHER_PICTURE = re.compile(r"(?i)\b(?:redraw|replace|remove|new pose|new picture|disappear|instead of|lettering)\b")


def cut_moves(found):
    """which way the cut has to go when the review only says that the picture's edge takes something off its subject: -1 up, 1 down, 0 not
    that. The bought picture has the clerk's whole head; the 480 px of it on the slide began at his eyebrows, and another picture would
    have been cut the same way (midday-2026-12-19-v3, E-486)"""
    said = [f["what"] for f in found]
    if not said or any(OTHER_PICTURE.search(x) or not (WHOLE.search(x) or re.search(rf"(?i){CUT}.{{0,12}}\boff\b", x)) for x in said):
        return 0
    up, down = (any(p.search(x) for x in said) for p in (UPWARD, DOWNWARD))
    return 0 if up == down else -1 if up else 1


def new_picture(slug, n, refused):
    """one new Seedream picture for slide n: its brief plus what was refused → "" or why not (the old picture is then kept)"""
    import slide_build
    spec = slide_build.load(slug)
    s = spec["slides"][n - 1]
    old = json.loads(json.dumps(s))
    if n == 3 and not s.get("artSize") and isinstance(s.get("coverEcho"), dict) and s["coverEcho"].get("element") and s["coverEcho"].get("s3"):
        import slide_fields
        s["art"] = slide_fields.echo_art(s["art"], s["coverEcho"])
    import art_direction
    art_direction.order_again(slug, spec, n)                # the creative answer as today's code reads it (E-657)
    scene, no = other_scene(slug, s, refused)
    if no:
        return no
    s["art"] = scene or other_subject(s, refused) or f"{s['art'].strip()[:5000]}{REFUSED}{' '.join(refused.split())[:600]}"
    s.pop("seedreamAssets", None)
    slide_build.save(slug, spec)
    why = "no new picture came"
    try:
        slide_build.art(slug, [n])
    except Exception as exc:  # noqa: BLE001 — the slide keeps the picture it had
        why = f"{type(exc).__name__} {str(exc)[:120]}"
    spec = slide_build.load(slug)
    got = spec["slides"][n - 1].get("seedreamAssets")
    if got and got != old.get("seedreamAssets"):
        import art_direction
        art_direction.remember(slug, n, old, refused)          # nothing while its switch is off
        return ""
    spec["slides"][n - 1] = old
    slide_build.save(slug, spec)
    return why


def keep_stages(d, path):
    """the repaired cover-spec.json is what the finished layout and options stages stand on: they are not run again for it"""
    import hashlib
    now = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for name in ("layout", "options"):
        f = Path(d) / f".produce-{name}.json"
        got = read(f)
        for k in got.get("inputs") or {}:
            if Path(k).resolve() == Path(path).resolve():
                got["inputs"][k] = now
                paid_calls.write_json(f, got)


class Saved:
    """the cover's own files and the words they are printed from, as they were before the round"""
    def __init__(self, d, pdir, files=None):
        self.files = files if files is not None else {p: p.read_bytes() for p in [*pdir.glob("*"), *pdir.glob("assets/seedance/loop.*"), Path(d) / "notes.md"]
                      if p.is_file()} if pdir.is_dir() else {}
        self.pdir = pdir

    def back(self):
        for p in self.pdir.glob("*") if self.pdir.is_dir() else ():
            if p.is_file() and p not in self.files:
                p.unlink()
        for p, data in self.files.items():
            p.write_bytes(data)


# ---- a round that died: the next run starts it again from the same files, so every request it makes is the one already answered

BEFORE = ("carousel.json", "notes.md", "audit.txt", "cold-read.json", "sameness.md", "desk.md", ".produce-layout.json", ".produce-options.json")


def start_dir(d):
    return Path(d) / ".repair-start"


def note_start(d, pdir, cover, stage, **facts):
    """the files the round may change and what it was asked to repair, on disk before it changes anything. The list is written last:
    without it the copies count for nothing"""
    d, at = Path(d), start_dir(d)
    shutil.rmtree(at, ignore_errors=True)
    at.mkdir()
    files = {*Saved(d, pdir).files, *(d / n for n in BEFORE if (d / n).is_file()), *([cover["path"]] if cover else [])}
    names = {}
    for i, f in enumerate(sorted(files)):
        shutil.copyfile(f, at / f"{i}{f.suffix}")
        names[os.path.relpath(f, d)] = f"{i}{f.suffix}"
    paid_calls.write_json(at / "start.json", {**paid_calls.stamp(), "stage": stage, "files": names, **facts})


def started(d):
    """({file: its bytes when the round began}, the note), or ({}, {})"""
    at = start_dir(d)
    note = read(at / "start.json")
    return {Path(os.path.normpath(Path(d) / f)): (at / n).read_bytes() for f, n in (note.get("files") or {}).items()}, note


def resume(d):
    """called before the controller's first stage. A round whose run is gone: its files go back to where it began. A clip that arrived
    keeps its receipt (assets/seedance), and answers and pictures are in their own ledgers, so nothing is paid for again"""
    d = Path(d)
    files, note = started(d)
    if not note or not paid_calls.dead(note):
        return False
    for f, data in files.items():
        if f.parent.name != "seedance":
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
    if note.get("req") != paid_calls.request_id():         # a new build request judges the post afresh: the slides are drawn again first
        shutil.rmtree(start_dir(d))
        (d / ".produce-render.json").unlink(missing_ok=True)
        return True
    got = read(state_file(d))
    stages = {**got.get("stages", {}), note["stage"]: {"status": "again", **({"second": True} if note.get("second") else {})}}
    paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": note["asked"], "stages": stages, "bought": note["bought"]})
    return True


def settled(d, stage):
    """the stage passed: an old start of its round must never put old files back"""
    if read(start_dir(d) / "start.json").get("stage") == stage:
        shutil.rmtree(start_dir(d))


def waiting(d, stage, state):
    """a stage this request already saw fail, whose round never ran or died: the round comes before any second look"""
    row = current(d).get("stages", {}).get(stage)
    return state.get("status") == "failed" and state.get("req", "") == paid_calls.request_id() and (not row or row.get("status") == "again")


def audit_findings(d, spec):
    """the ✗ rows of the audit this render wrote"""
    import autofix
    out = []
    for gate, line in autofix.failing(d).items():
        kind, text = repair.kind(gate), line[1:].strip()
        nums = repair.slides_for(gate, line, len(spec["slides"]))
        if kind == "copy" and nums:
            for n in nums:
                gate_, _, said = repair.about(text, n).partition(" · ")
                rows = [x.strip() for x in said.split("; ") if x.strip()]
                words = [x for x in rows if not NOT_WORDS.search(x)]
                if words:
                    out.append(finding(words_owner(d, spec, n), f"{gate_} · {'; '.join(words)}", n))
                if len(words) < len(rows):         # a missing source is no rewrite
                    out.append(finding("facts", f"{gate_} · {'; '.join(x for x in rows if x not in words)}", n))
        elif gate.startswith("Cover headline"):
            out.append(finding(words_owner(d, spec, 1), text, 1))
        elif kind == "mechanical":
            out.append(finding("layout", text.split(" · want ")[0]))
        else:
            out.append(finding("plan" if kind == "copy" else "art or engine", text.split(" · want ")[0]))
    return out


def loop_findings(pdir):
    """what poster.py loop measured on a take it refused, as instructions for the next one. [] when there is no refused take (a
    provider error, a crash: produce_end.loop removes the old loop.json first)"""
    import poster as P
    j = read(pdir / "loop.json")
    if not j or j.get("ok") is not False or j.get("engine") != "seedance":
        return []

    def n(k, default):
        return default if j.get(k) is None else j[k]
    slide = j.get("band_slide") or {}
    bad = [text for hit, text in (
        (n("clip_delta0", 0) > 9, "the picture was reframed or restyled"),
        (n("seam", 0) > P.SEAM_MAX, "the action did not come back to its opening pose at the end"),
        (n("alive", 1) < P.LOOP_ALIVE, "the action stopped for part of the clip"),
        (n("peak", 1) < P.LOOP_PEAK or n("mean", 1) < P.LOOP_MEAN, "the action was too small to see on a phone"),
        (n("rect_window", 0) >= 0.92, "a rectangle of the picture moved or darkened as a block"),
        (n("retrace_ratio", 1) < 0.16 and j.get("loop") != "pingpong", "the action ran backwards"),
        (n("band_slide", {}) and slide.get("score", 0) >= 0.35 and abs(slide.get("dx", 0)) + abs(slide.get("dy", 0)) >= 4,
         "a band of the picture slid as one piece"),
        (bool(j.get("crossed")), "the subject rose or drifted into the words above it: it stays where it stands and only its own "
                                 "surface moves")) if hit]
    if n("type_over_motion", 0) > P.TYPE_OVER_MOTION:      # another take moves there too: no cut is clear, so the still (E-223)
        bad.append("the words sit over the moving part")
    return [finding("animation", "; ".join(bad) or "the camera moved or the clip did not open on the cover", 1)]


def printed(s):
    return {k: s[k] for k in ("heading", "dek", BODY.get(s.get("block"), "copy")) if s.get(k)}


def editable(s, figure):
    """the figure sits in words a repair may change (never a table's value)"""
    text = printed(s)
    if isinstance(text.get("rows"), list):
        text["rows"] = [r.get("name") for r in text["rows"] if isinstance(r, dict)]
    return bool(figure) and figure <= repair.numbers(text)


DATE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:, 20\d\d)?(?!\d)"
                  r"|(?<!\d)\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December)(?: 20\d\d)?")


def figure_keys(told):
    """what a repeat names, each to be counted on its own: a date whole, never its "1" and its year → ["October 1, 2027"]"""
    dates = DATE.findall(told)
    return dates + [x for x in repair.NUM.findall(DATE.sub(" ", told))]


def times_told(s, key):
    """how often the slide prints it; a date with or without its year"""
    text = json.dumps(printed(s), ensure_ascii=False)
    if DATE.fullmatch(key):
        return len(re.findall(rf"(?<!\d){re.escape(re.sub(r',? 20[0-9][0-9]$', '', key))}(?!\d)", text))
    return len(re.findall(rf"(?<![\d.,]){re.escape(key)}(?!\d|[.,]\d)", text))


def told_once(s, patch, found):
    """the new words with the heading's date and count said once: "pauses start on October 1, 2027" under that date → "start on that date"; "the top
    1,000 listed companies" under "1,000 companies" → "the top listed companies\""""
    keys = [k for f in found for k in f.get("once") or []]
    head = str(patch.get("heading") or s.get("heading") or "")
    body = BODY.get(s.get("block"), "copy")

    def fix(x):
        if not isinstance(x, str):
            return x
        for k in keys:
            day = re.escape(re.sub(r",? 20\d\d$", "", k))
            if DATE.fullmatch(k) and re.search(rf"(?<!\d){day}(?!\d)", head):
                x = re.sub(rf"\b(on|from|by|after|until) {day}(?:,? 20\d\d)?(?!\d)", r"\1 that date", x)
        for m in re.finditer(r"(?<![\d.,₹$€£])(\d[\d,]*) ([a-z]{4,})\b", head):
            x = re.sub(rf"\b((?:the|these|those)(?: top)?) {re.escape(m[1])} (?=(?:[a-z]+ )?{m[2]}\b)", r"\1 ", x)
        return x
    return {k: ([fix(x) for x in v] if isinstance(v, list) else fix(v)) if k in ("dek", body) else v for k, v in patch.items()}


THRESHOLD = r"\b(below|above|under|over|beyond|past) "


def that_level(s, patch):
    """the review's body names again the level its own headline or dek prints: "That extra over today's rate fell below 4% Thursday" under
    "… cost under 4% extra" was refused whole for the figure, and the line its reader could not follow stayed (evening-2026-12-24-v4, E-582).
    Only a crossed level is told this way: "rose 4%" has no level to point at"""
    import editorial
    body = BODY.get(s.get("block"), "copy")
    if body != "copy" or not isinstance(patch.get(body), list):
        return patch
    top = {k for f in ("heading", "dek") for k in editorial.figures(str(patch.get(f) or s.get(f) or "").replace("*", ""))}

    if len({k for k in top if k[1] == "%"}) != 1:
        return patch                                      # two percentages above it: nobody could say which level is meant

    def fix(x):
        for m in reversed(list(re.finditer(THRESHOLD + r"(\d[\d,.]*\d|\d)(?:%| per cent\b)(?! (?:of|or|and|to|in)\b)", x))) if isinstance(x, str) else ():
            told = set(editorial.figures(m[0]))
            if told and told <= top and set(editorial.figures(x[:m.start()] + x[m.end():])).isdisjoint(told) and x[:m.start()].strip():
                x = f"{x[:m.start()]}{m[1]} that level{x[m.end():]}"
        return x
    return {**patch, body: [fix(x) for x in patch[body]]}


def leaves_out(s, patch, told):
    """the slide says this idea now and would not with the new words"""
    words = set(re.findall(r"[a-z]{2,}", told.lower())) - {"of", "the", "an", "and", "in", "to", "for", "is", "its", "by", "on", "at", "with"}
    has = lambda x: words <= set(re.findall(r"[a-z]{2,}", json.dumps(x, ensure_ascii=False).lower()))  # noqa: E731
    return bool(patch and words) and has(printed(s)) and not has({**printed(s), **patch})


def review_findings(d, spec, export=""):
    """the Sonnet review's findings on the slides as they are now; None when there is no verdict on them (the call failed).
    export: the exports the review saw, when a round has changed some of them since (carry_on)"""
    import cold_read
    import post_state
    import slide_build
    rec = read(Path(d) / "cold-read.json")
    if not export:
        rec = post_state.standing(d, rec)               # what it said about slides changed since is for the next look
    if not rec or export and rec.get("export") != export:
        return None
    partial = bool(rec.get("partial"))
    S, out = spec["slides"], []

    def slide(n):
        return S[n - 1] if isinstance(n, int) and 1 <= n <= len(S) else {}
    for c in [] if cold_read.minor_question(d, rec) else rec.get("confusions") or []:      # the one small question may stand (E-503)
        n, line, why = c.get("slide"), str(c.get("line", "")), str(c.get("why", ""))
        owner = words_owner(d, spec, n)
        seen = PICTURE.search(line) or re.match(r"the (picture|image|photo)", why, re.I) or NO_PICTURE.search(why)
        if n == 1 and owner == "copy":            # the cover is mostly picture: only a complaint about its printed words is a rewrite
            text = repair.flat(" ".join(said(v) for v in cover_lines(cover_of(d, spec)["option"]).values()))
            seen = seen or not any(p in text for p in repair.pieces(line) or [repair.flat(line)] if p)
        elif owner == "copy" and own_picture(d, spec, n) and PICTURE.search(why) and repair.flat(line) not in repair.flat(json.dumps(printed(slide(n)), ensure_ascii=False)):
            out.append(finding("picture", f"reader: “{line}” — {why}", n))      # lettering inside the picture: no words of ours to rewrite
            continue
        out.append(finding(art_owner(d, spec, n, f"{line} {why}") if owner == "copy" and seen else owner, f"reader: “{line}” — {why}", n))
    given = finished_words(d, spec)
    for r in cold_read.told_twice(rec, d):
        told = str(r.get("figure", ""))
        fig = repair.numbers(told) if len(re.findall(r"[A-Za-z]{2,}", told)) <= 3 else set()     # a repeated idea names dates too
        at = [n for n in sorted({x for x in r.get("slides") or [] if isinstance(x, int)}, reverse=True)
              if n > 1 and words_owner(d, spec, n) == "copy" and slide(n).get("type") != "end" and (not fig or editable(slide(n), fig))]
        # a slide whose drawing IS the figure keeps it: bars of 97 and 18 were told to drop the 18 their heading may not lose, so nothing on
        # that slide could be repaired (evening-2026-12-29-v3, E-623). The other telling goes
        if fig and len(at) > 1 and (rest_ := [n for n in at if not (slide(n).get("drawn") and fig & repair.numbers(slide(n).get("heading")))]):
            at = rest_
        ends = [n for n in r.get("slides") or [] if isinstance(n, int) and slide(n).get("type") == "end" and words_owner(d, spec, n) == "copy"]
        if ends and not fig and at:             # the closing promised "see where IPO money goes", and the slide that told it was asked to drop it (E-452)
            out.append(finding("copy", f"the closing promises what slide {at[0]} already told ({told}): promise what the reader can look out for next, "
                                       "from the slide's facts, and keep The Rupee Magazine in the heading", ends[0]))
            continue
        if not fig:                             # the review's own new line takes the idea off one of them: that slide is the one (E-235)
            at.sort(key=lambda n: not leaves_out(slide(n), given.get(n), told))
        here = {x for x in r.get("slides") or []}
        if len(here) == 1 and at and (twice := [k for k in figure_keys(told) if times_told(slide(at[0]), k) > 1]):
            # both tellings stand on this one slide: one of them stays. Ordered to take the date off altogether, code refused the desk's own finished
            # words on two slides, and the writer took the start date off a slide about a start date (midday-2026-12-25-v2)
            out.append({**finding("copy", f"{told} is told twice on this slide: say it once and use the other line for something new from the slide's facts", at[0]),
                        "once": twice})
            continue
        if fig and not at and len(here) == 1 and (n := next(iter(here))) and isinstance(n, int) and n > 1 and words_owner(d, spec, n) == "copy" \
                and slide(n).get("type") != "end":
            at = [n]                            # a table's figure is locked, but the words beside it that say it again are not (E-499)
        alone = at and fig and here == {at[0]} and all(len(re.findall(
            r"(?<![\d.,])" + re.escape(x) + r"(?![\d]|[.,]\d)", json.dumps(printed(slide(at[0])), ensure_ascii=False).replace(",", ""))) == 1
            for x in (fig if slide(at[0]).get("rows") else [max(fig, key=len)]))
        if alone and fig & repair.numbers(slide(at[0]).get("heading")):
            # the headline alone prints it: the body tells the same idea without it. Asked to remove it, the writer took the stake itself off
            # the slide, and the next look asked how large it is (midday-2026-12-19-v2, E-375)
            out.append(finding("copy", f"the body says the headline again ({told}): keep the headline as it is and let the body say something else", at[0]))
            continue
        if alone:
            # another line prints it once, and the rest tells it again in words. The desk's "0.51% fall from Thursday's ₹313 close" was
            # refused because ₹313 was still there (evening-2026-12-19-v2, E-399)
            out.append(finding("copy", f"{told} is told twice on this slide: say it once and use the other line for something new from the slide's facts", at[0]))
            continue
        out.append(finding("copy" if at else "plan", f"{r.get('figure')} is told twice (slides {r.get('slides')}): remove it here and "
                           "say something new from the slide's facts", at[0] if at else None, fig if at else ()))
    desk = cold_read.without_label(rec.get("desk"), Path(d).name) if isinstance(rec.get("desk"), dict) else {}
    for f in desk.get("fixes") or []:
        n, change = f.get("slide"), str(f.get("change", ""))
        # the desk's wording may print the very figure the reader wants told once: run 7 of premarket-2026-12-23 asked for "Brent
        # above $91 puts …" and for $91 to go, in one answer (E-162)
        twice = {x for g in out if g["slide"] == n and "is told twice" in g["what"] for x in g["drop"]} & repair.numbers(change)
        change = own_words(change, twice) if twice else change
        note = f" [say it without {', '.join(sorted(twice))}: another slide already prints it]" if twice else ""
        out += [finding(who, f"desk: {order}{note if who != 'picture' else ''}", n) for who, order in desk_orders(d, spec, n, change)]
    pack = slide_build.facts(Path(d).name) if desk.get("figures") else {}
    for f in desk.get("figures") or []:
        if isinstance(f, dict) and (not f.get("ok") or str(f.get("fact", "none")).strip().lower() in ("", "none")):
            fig, n = repair.numbers(str(f.get("figure", ""))), f.get("slide")
            fact = str((pack.get(str(f.get("fact"))) or {}).get("text") or "")
            if fig and fig <= repair.numbers(fact) and any(fig <= repair.numbers(x["set"]) for x in desk.get("fixes") or [] if x.get("slide") == n and x.get("set")):
                # the desk kept a confirmed figure in its own new line: it was the old line that told it wrongly. "are down 33%" in the desk's
                # words was refused for the 33% it had marked under them (test 55, E-308). Its fix above stands as this slide's finding
                continue
            if not fig and gone_with_its_fix(slide(n), n, str(f.get("figure") or ""), desk.get("fixes")):
                continue
            ok = n != 1 and words_owner(d, spec, n) == "copy" and editable(slide(n), fig)
            out.append(finding("copy" if ok else "facts", f"desk: {f.get('figure')} has no confirmed fact: remove it", n, fig if ok else ()))
    fresh = sameness.house_end(rec.get("freshness") if isinstance(rec.get("freshness"), dict) else {}, spec)
    for h in fresh.get("resting_hits") or []:
        out.append(finding(art_owner(d, spec, h.get("slide"), h.get("element")),
                           f"seen in recent posts: do not show {h.get('element')}; show {h.get('instead')}", h.get("slide")))
    if fresh and not partial and not str(fresh.get("verdict", "")).upper().startswith("PASS") and not fresh.get("resting_hits"):
        out.append(finding("art or engine", f"freshness: {fresh.get('why') or 'no PASS'}"))
    motion = str((rec.get("motion") or {}).get("review") or "") if isinstance(rec.get("motion"), dict) else ""
    if motion and not motion.lower().startswith("pass"):
        out.append(finding("animation", f"cover loop: {motion}", 1))
    if partial:                                         # on a slide the last round changed, only what that round could not settle stands
        out = [f for f in out if not post_state.settled(rec, f)]
        if not out:
            return None
    if not partial and not any(f["owner"] == "copy" for f in out):       # a low mark with nothing named to rewrite is the story, not a line
        out += [finding("plan", x) for x in cold_read.verdict(Path(d), {**rec, "confusions": [], "repeats": []})]
        if desk and not desk.get("fixes") and not (str(desk.get("verdict", "")).upper().startswith("PASS")
                                                   and str(desk.get("voice", "")).upper().startswith("PASS")):
            out.append(finding("plan", f"desk: no PASS and no fix named: {desk.get('why', '')}"))
    out += [finding("facts", g) for g in cold_read.money_gate(Path(d).name)]
    return replaced_not_explained(d, spec, out)


# ---- the fixes

def with_sign(s):
    """a figure printed without the currency sign its own fact gives it ("3,500 crore" for "₹3,500 crore") → the fact's form, when
    the fact has that number in one form only. → the figures changed"""
    fact = str(s.get("fact") or "").split(" · values ")[0]
    forms = {}
    for cur, num in re.findall(r"(₹|\$|Rs\.? ?)?(?<![\d.,])(\d[\d,]*(?:\.\d+)?)(?![\d]|[.,]\d)", fact):
        forms.setdefault(num, set()).add(cur)
    done = []

    def fix(text):
        for num, curs in forms.items():
            cur = next(iter(curs))
            if len(curs) == 1 and cur:
                if cur.startswith("Rs"):
                    text = re.sub(rf"₹\s?(?={re.escape(num)}(?![\d%]|[.,]\d))", "", text)
                new = re.sub(rf"(?<![\d.,₹$])(?<!Rs )(?<!Rs)(?<!Rs\. ){re.escape(num)}(?![\d%]|[.,]\d)", lambda m: cur + num, text)
                if new != text:
                    done.append(cur + num)
                    text = new
        return text
    for k in ("heading", "dek", "kicker"):
        if isinstance(s.get(k), str):
            s[k] = fix(s[k])
    for k in ("items", "bullets", "copy", "rows"):
        if isinstance(s.get(k), list):
            s[k] = [fix(x) if isinstance(x, str) else {a: fix(b) if a in ("name", "value", "text") and isinstance(b, str) else b
                                                       for a, b in x.items()} if isinstance(x, dict) else x for x in s[k]]
    for k in s.get("lockedCopy") or {}:
        s["lockedCopy"][k] = s.get(k)
    return done


def code_fixes(spec, found):
    """what code can settle in the words themselves → {slide: note}"""
    import compose
    import grammar
    import slide_build
    out, slug = {}, spec.get("slug")
    ours = sorted({f["slide"] for f in found if f["owner"] == "copy" and f["slide"] not in (None, 1)})
    if ours and event_words.on(slug):       # the first drafts had them already: an older slide kept "must hold the shares by 29 December"
        for x in event_words.apply(spec["slides"], slug, slide_build.facts(slug), ours):
            n, _, what = x.partition(": ")
            out[int(n.split()[1])] = what
    for x in next_day.apply(spec["slides"], slug, nums={f["slide"] for f in found}):      # saved slides from before the rule (E-218)
        n, _, what = x.partition(": ")
        out[int(n.split()[1])] = what
    for name in dict.fromkeys(m["name"] for f in found for m in [FULL_NAME.search(f["what"])] if m and f["what"].startswith("desk: ")):
        out.update({n: f"the full name {name}" for n in full_name(spec, name)})
    for f in found:
        if f["owner"] != "copy" or f["slide"] == 1:
            continue
        s = spec["slides"][f["slide"] - 1]
        if on_code_line(s, f):
            line, new = code_line(s), gift_nifty.whose_close(code_line(s))
            copy = [new if x == line else x for x in s["copy"]]
            if new != line and compose.para_lines(" ".join(copy)) <= grammar.PARA_LINES:
                s["copy"] = copy
                out[f["slide"]] = "the GIFT Nifty sentence says whose previous close it prints"
        if "numbers outside fact" in f["what"]:
            got = with_sign(s)
            if got:
                out[f["slide"]] = "currency sign from the fact: " + ", ".join(sorted(set(got)))
        if f["what"].startswith("Words per slide") and any(isinstance(r, dict) and r.get("note") for r in s.get("rows") or []):
            s["rows"] = [{k: v for k, v in r.items() if k != "note"} if isinstance(r, dict) else r for r in s["rows"]]
            out[f["slide"]] = "row notes dropped (never printed)"
    return out


FULL_NAME = re.compile(r"\bfull (?:listed |company )?name:? [\"“‘'](?P<name>[A-Z][\w&.-]*(?: [\w&.()-]+)+)[\"”’']")


def short_of(name):
    """the name without its last word, where it stands without it"""
    return re.compile(rf"\b{re.escape(name.rsplit(' ', 1)[0])}\b(?! {re.escape(name.rsplit(' ', 1)[1])}\b)")


def full_name(spec, name):
    """the full name the desk gave, on every inner slide that shortens it → the slides changed. Its finding names one slide: run 13 of
    premarket-2026-12-23 put slide 6 right and was refused on slide 5's headline (E-181). A slide it breaks a rule on stays as it was"""
    import slide_build
    pack = slide_build.facts(spec["slug"]) if spec.get("slug") else {}
    short, done = short_of(name), []

    def fix(v):
        if isinstance(v, str):
            return short.sub(name, v)
        if isinstance(v, list):
            return [fix(x) for x in v]
        return {k: fix(x) if k in ("name", "text", "note") else x for k, x in v.items()} if isinstance(v, dict) else v
    for n, s in enumerate(spec["slides"], 1):
        if n in (1, len(spec["slides"])) or not isinstance(s, dict) or not short.search(json.dumps(printed(s), ensure_ascii=False)):
            continue
        old, before = json.loads(json.dumps(s)), {**complaints(spec, n, pack), **writing(spec, n)}
        for k in ("who", *printed(s)):
            s[k] = fix(s.get(k))
        for k in s.get("lockedCopy") or {}:
            s["lockedCopy"][k] = s.get(k)
        if {**complaints(spec, n, pack), **writing(spec, n)}.keys() - before.keys():
            spec["slides"][n - 1] = old
        else:
            done.append(n)
    return done


def on_code_line(s, f):
    """a reader's finding on the sentence code writes. No model may reword it: asked to, one wrote "Nifty futures open higher" beside
    a reading of -0.04% (run 12 of premarket-2026-12-23, E-179)"""
    return bool(code_line(s)) and f["what"].startswith("reader: “GIFT Nifty")


def still_wrong(spec, n, f):
    """a copy finding code_fixes may have settled: judged again without a render"""
    import edition
    import slide_build
    s = spec["slides"][n - 1]
    if on_code_line(s, f):
        return False
    named = FULL_NAME.search(f["what"])
    if named and f["what"].startswith("desk: "):
        return bool(short_of(named["name"]).search(json.dumps(printed(s), ensure_ascii=False)))
    if "numbers outside fact" in f["what"]:
        return any("numbers outside fact" in x for x in edition.copy_errors(n, {**s, "fact": s.get("fact") or ""}))
    if f["what"].startswith("Words per slide"):
        return slide_build.visible_words(s) > slide_build.slide_word_limit(s)
    return True


def complaints(spec, n, pack):
    """every offline check on one slide, without its counts, so before and after can be compared"""
    import edition
    import slide_build
    S = spec["slides"]
    s = S[n - 1]
    got = slide_build.problems(n, s, S[n - 2], S[n] if n < len(S) else None, pack, slide_build.layouts())
    got = got + edition.copy_errors(n, {**s, "fact": s.get("fact") or ""})
    if event_words.on(spec.get("slug")):
        # the finding quotes the line: keyed without the quote, a line only reworded is the same finding
        got += [re.sub(r"^“.*?”: ", "", x) for x in event_words.read(S, spec["slug"], pack, [n]).get(n, [])]
    out = {re.sub(r"\d[\d,.]*", "#", x): x for x in got}
    # the rest of the first draft's rules, keyed without quotes: a repair read two thirds of them and the render found the others (E-214)
    import copy_contract
    import editorial
    known = {*got, *(x.removeprefix(f"slide {n}: ") for x in writing(spec, n).values())}
    rest = [x for x in copy_contract.slide_lines(spec, n, pack) if x not in known]
    rest += [x for x in editorial.writing_issues(spec) if f" already said on slide {n} " in x]          # this slide took another's figure
    return {**{"contract " + re.sub(r"\d[\d,.]*|[‘“][^’”]*[’”]|'[^']*'", "#", x): x for x in rest}, **out}


def writing(spec, n):
    """the post's writing rules on slide n's words (the audit's gate "Writing"), keyed as complaints() are. They were first looked at
    after the round's render: in run 8 of premarket-2026-12-23 one heading without a name ("Rising crude can lift company costs")
    took back the finished repairs of five other slides (E-164)"""
    import editorial
    import voice
    out = {re.sub(r"\d[\d,.]*|‘[^’]*’", "#", x): x for x in editorial.writing_issues(spec) if x.startswith(f"slide {n}: ")}
    lines = [x for v in printed(spec["slides"][n - 1]).values() for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)]
    # a figure told twice on one slide: read by the render's audit, or by the paid reader after it (slide 3, run 14 of premarket-2026-12-23)
    out.update({f"copy {x}": x for x in editorial.copy_issues([x for x in lines if not x.startswith("GIFT Nifty")])})
    out.update({f"cause {x}": x for x in editorial.cause_issues([(n, x) for x in lines])})
    import slide_build
    over = slide_build.long_paragraph(spec["slides"][n - 1])
    if over:
        out["paragraph"] = f"the paragraph runs to {over} lines, more than its three lines hold"
    return {**out, **{f"voice {p}": f"“{p}” stands in a newspaper page we keep: say it in other words" for _, p in voice.copied(" \n ".join(lines))}}


def opened(s, found):
    """locked fields this round may change: named or quoted by a finding, or holding a figure it asks to remove"""
    drop = {x for f in found for x in f["drop"]}
    out = repair.unlocked(s, [f["what"] for f in found]) | {k for k in s.get("lockedCopy") or {} if drop & repair.numbers(s.get(k) or "")}
    if any(times_told({"heading": s.get("heading"), "dek": s.get("dek")}, k) > 1 for f in found for k in f.get("once") or []):
        out |= {"dek"} & set(s.get("lockedCopy") or {})                       # headline and dek both tell it: the dek is the one to give way
    return out | ({"dek"} & set(s.get("lockedCopy") or {}) if asked_lines(s, found)[1] > 0 else set())


def asked_lines(s, found):
    """the lines the desk wrote for a list → (the words the list then has at least, how many words that puts the slide over its limit).
    Over it, the dek has to give way: run 12 of premarket-2026-12-23 was asked for two longer bullets beside a locked dek, 41 words
    where 38 fit, and no answer could pass (E-179)"""
    import slide_build
    body = BODY.get(s.get("block"))
    now = [x for x in s.get(body) or [] if isinstance(x, str)] if body in ("bullets", "items") else []
    lines = [m["line"] for f in found if f["what"].startswith("desk: ") for m in NEW_LINE.finditer(f["what"])
             for named in [FIELD.findall(f["what"][:m.start()])] if named and named[-1][2]]
    if not now or not lines or len(lines) > len(now):
        return 0, 0
    lines += sorted(now, key=slide_build.words)[:len(now) - len(lines)]
    return slide_build.words(lines), slide_build.visible_words({**s, body: lines}) - slide_build.slide_word_limit(s)



def fact_rows(s, pack):
    import slide_build
    ids = slide_build.cites(s) + re.findall(r"`(F\d+)`", s.get("fact") or "")
    # a second fact on the slide's record (`F90`, GIFT Nifty) is read there: it is never in the fact pack
    more = [m.group(2) for m in re.finditer(r"`(F\d+)` \| (.*?)(?= · |$)", s.get("fact") or "") if m.group(1) not in pack]
    return [pack[c].get("text") for c in dict.fromkeys(ids) if c in pack] + more or [s.get("fact")]


def code_line(s):
    """the sentence code writes again at every render (gift_nifty.apply): never the model's to reword or drop"""
    return next((x for x in s.get("copy") or [] if isinstance(x, str) and "GIFT Nifty" in x), None) \
        if isinstance(s.get("marketMoves"), dict) else None


def add_fact(s, fid, text):
    """another confirmed fact on the slide's record, before `F90`: gift_nifty.apply writes everything from there on again"""
    import editorial_coordinator
    base, cut, rest = (s.get("fact") or "").partition(" · `F90`")
    s["fact"] = f"{base} · `{fid}` | {editorial_coordinator.fact_with_values(text)}{cut}{rest}"


def named_facts(s, found, pack):
    """other confirmed facts whose figures the findings name and the slide does not have (test 18: the desk's own wording for slide 4
    used the record date of F02, and the rewrite was refused for it) → {id: text}, the best match first, two at most"""
    asked = repair.numbers(re.sub(r"\bslides? \[?[\d, and]+\]?", " ", " ".join(f["what"] for f in found), flags=re.I))
    asked -= repair.numbers(printed(s)) | repair.numbers(fact_rows(s, pack)) | repair.numbers(s.get("fact") or "")
    out, rest = {}, {k: r.get("text") or "" for k, r in pack.items() if r.get("status") == "OK"}
    while asked and rest and len(out) < 2:
        best = max(rest, key=lambda k: len(asked & repair.numbers(rest[k])))
        hit = asked & repair.numbers(rest[best])
        if not hit:
            break
        out[best] = rest.pop(best)
        asked -= hit
    return out


def word_limits(room, may, body, entries, asked=0):
    """the most words each field may have, so that together they fit. Told one total for the slide, DeepSeek went over it in 8 of 9
    answers for slide 7 of premarket-2026-12-23; the first draft's calls get a number a field too (slide_build.length_note, E-168)"""
    out, parts = {}, max(1, entries) if body in may else 0
    # a little less than fits: today's slide 7 came back one word over, and two more requests went to it (premarket-2026-12-24, E-214)
    room -= 3 if room > 15 and not asked else 0
    if "heading" in may:
        out["heading"] = min(12, room) if not parts and "dek" not in may else 8
        room -= out["heading"]
    if "dek" in may:
        out["dek"] = max(6, min(20, room - asked)) if asked else max(8, min(20, room - 6 * parts))
        room -= out["dek"]
    if parts:
        out[body] = f"{parts} entries, together at most {room} words" if asked and parts > 1 else f"{parts} entries, each at most {max(4, room // parts)} words" if parts > 1 else max(8, room)
    return out


def in_plain_words(what):
    """a term the reader did not know, with the house's plain words for it (studio/glossary.json): asked only to "explain Overweight", the
    writer moved the word about, and the next look asked again (midday-2026-12-17-v2, E-342)"""
    if not what.startswith("reader: "):
        return what
    known = [f"{term} = {plain}" for term, plain in clear_copy.explain(what).items()]
    return what + (f" [plain words: {'; '.join(known[:3])}. Say it with these instead of the term]" if known else "")


def request(spec, per_slide, pack, cover=None, again=None):
    """again: {slide: (its refused patch, why)} for the second try"""
    import slide_build
    rows = []
    for n, found in sorted(per_slide.items()):
        s = spec["slides"][n - 1]
        what = [f["what"] if f.get("worn") else in_plain_words(f["what"]) for f in found]
        if n > 1:
            what = desk_settled(what, s, found, pack)
        else:
            what = [w + LABEL if w.startswith("desk: ") and re.search(r"\blabel\b|\bdate line\b", w, re.I) else w for w in what]
        if n == 1:
            now = cover_lines(cover["option"])
            rows.append({"n": 1, "findings": what, "may_change": list(now), "slide": now, "facts": fact_rows(s, pack),
                         "line_max": {k: room(cover["option"][k]) for k in now}, "picture": cover["option"].get("alt") or ""})
            if again:
                rows[-1].update(your_answer=again[n][0], refused=again[n][1])
            continue
        body, kept, shown = BODY.get(s.get("block")), code_line(s), printed(s)
        if kept:
            shown["copy"] = [x for x in shown.get("copy") or [] if x != kept]
        may = [k for k in ("heading", "dek") if s.get(k) and (k not in (s.get("lockedCopy") or {}) or k in opened(s, found))]
        rows.append({"n": n, "findings": what, "may_change": may + ([body] if s.get(body) else []),
                     "word_limit": slide_build.slide_word_limit(s), "words_now": slide_build.visible_words(s), "who": None if s.get("whoTold") else s.get("who"),
                     "slide": shown, "facts": fact_rows(s, pack) + list(named_facts(s, found, pack).values())})
        fixed = {k: v for k, v in s.items() if k not in rows[-1]["may_change"]}
        rows[-1]["words_for_may_change"] = rows[-1]["word_limit"] - slide_build.visible_words({**fixed, "block": s.get("block")}) \
            - (slide_build.words(kept) if kept else 0)
        if s.get("block") != "rows":            # a table's names are one or two words as it is
            rows[-1]["word_limits"] = word_limits(rows[-1]["words_for_may_change"], rows[-1]["may_change"], body,
                                                  len([x for x in s.get(body) or [] if x != kept]),
                                                  asked_lines(s, found)[0] if asked_lines(s, found)[1] > 0 else 0)
        around = [v for c in slide_build.cites(s) if c in pack for v in clear_copy.context(pack[c]).values()] if clear_copy.on(spec.get("slug") or "") else []
        if around:                              # the desk reads them too (cold_read.desk_context)
            rows[-1]["verified_background"] = around
        gone = sorted({x for f in found for x in f["drop"]})
        if gone:
            rows[-1]["must_not_print"] = gone
        if kept:
            rows[-1]["stays_as_it_is"] = kept
        if again:
            rows[-1].update(your_answer=again[n][0], refused=again[n][1])
            if isinstance(again[n][0], dict):       # it counted 38 where 41 stood (E-179)
                rows[-1]["your_answer_words"] = {k: slide_build.words(v) for k, v in again[n][0].items() if isinstance(v, (str, list))}
    facts = [x for n in per_slide for x in event_words.facts_of(spec["slides"][n - 1], pack)]
    return (event_words.rules(spec.get("slug"), facts) if event_words.on(spec.get("slug")) else "") + "Slides to fix:\n" + json.dumps(rows, ensure_ascii=False, indent=1) + "\n\nReturn the JSON object now."


def send(message):
    """one tool-free DeepSeek call → [{slide: answer}, usage]"""
    import flash_agent
    r = flash_agent.call([{"role": "user", "content": message}], SYSTEM, max_tokens=4000, draft_only=True, think=False)
    text = "".join(b.get("text", "") for b in r.get("content") or [] if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    try:
        data = json.loads(m.group(0)) if m else {}
    except ValueError:
        data = {}
    return [data.get("slides") if isinstance(data.get("slides"), dict) else {}, r.get("usage") or {}]


def book(d, name, usage):
    """the call in the post's step ledger: test 18's was billed and in no stage record"""
    import step_result
    step_result.deepseek_call(Path(d).name, name, usage, purpose="repair")


TOO_LONG = re.compile(r"\d+ words (?:on the slide|exceed)|a dek sentence of \d+ words|the headline names nothing a reader can check")


def copy_fixes(d, spec, per_slide, cover=None):
    """the round's model call, and one more for the slides whose answer was refused → ({slide: note}, {slide: why it was refused})"""
    import slide_build
    pack = slide_build.facts(Path(d).name)
    done, again, all_again, left, parts = {}, {}, {}, {}, {}
    for name in ("repair-round", "repair-round-again", "repair-round-short"):
        todo = {n: f for n, f in per_slide.items() if n not in done}
        if name.endswith("short"):              # a third, small call only for a slide whose words were too many (E-162) or whose heading lost its name
            again = {n: a for n, a in again.items() if TOO_LONG.search(a[1]) or n in parts}
            left = {n: a for n, a in all_again.items() if n not in again}
            todo = {n: f for n, f in todo.items() if n in again}
            if not todo:
                again = left
                break
        message = request(spec, hinted(d, todo), pack, cover, again)
        try:
            (answer, usage), key, reused = paid_calls.ask(d, name, "deepseek", [SYSTEM, message], lambda: send(message))
        except Exception:  # noqa: BLE001 — a second try that never came leaves the first one's result
            if not again:
                raise
            break
        if not reused:
            book(d, name, usage)
        again_now, before, again, fixed = bool(again), again, {}, {}
        for n, found in sorted(todo.items()):
            got = answer.get(str(n))
            patch = got.get("set") if isinstance(got, dict) else None
            (first, no), was = before.get(n, (None, "")), json.loads(json.dumps(words_now(spec, n, cover)))
            note, why = "", "not tried"
            # the second answer often holds only the field it was told off for: the others of the first answer come along (E-183)
            if n > 1 and isinstance(first, dict) and isinstance(patch, dict) and set(first) - set(patch):
                note, why = one_answer(spec, n, found, {**first, **patch}, pack, cover)
            if why:
                note, why = one_answer(spec, n, found, patch, pack, cover)
            if why and why != "empty answer" and n > 1 and isinstance(first, dict) and isinstance(patch, dict):
                patch = {**first, **patch}              # by field, the body of the first answer may stand where the second's dek does not
            # too long goes to the short try whole: run 9 of premarket-2026-12-23 kept slide 5's new body, called it fixed, and the desk's
            # dek, three words over, was never set (E-166)
            if why and again_now and (name.endswith("short") or not TOO_LONG.search(why)) and n > 1 and isinstance(patch, dict) and len(patch) > 1:
                note, why, rest = by_field(spec, n, found, patch, pack, why)
                # a headline or dek a finding asked for is still the old one: run 12 of premarket-2026-12-23 kept slide 5's new body and
                # called it repaired, with "must hold the shares by 29 December" still in the dek (E-179)
                if note and set(rest) & asked_fields(spec["slides"][n - 1], found):
                    parts[n], patch, why = note, {k: patch[k] for k in rest}, "; ".join(rest.values())
            if why == "empty answer" and n in parts:
                why = no                        # nothing new came: what was still open stays open
            if not why and (same := untouched(was, words_now(spec, n, cover), found)):
                parts[n], why = "; ".join(x for x in (parts.get(n), note) if x), f"the {same} still has the old words, and the desk asked to replace them"
            if why:
                again[n] = (patch, why)
            else:
                fixed[n] = note
        done.update(fixed)
        paid_calls.settle(d, [key], True)       # kept although refused: the same request again gets the same answer, never a second bill (R13)
        slide_build.log_row(Path(d).name, name, 0 if reused else 1,
                            {} if reused else {"input": int(usage.get("input_tokens") or 0), "output": int(usage.get("output_tokens") or 0)},
                            "left" if again else "ok",
                            "; ".join(f"slide {n}: {w}" for n, w in {**fixed, **{n: w for n, (_, w) in again.items()}}.items()))
        again.update(left)
        all_again = dict(again)
        if not again:
            break
    done = {**parts, **{n: f"{parts[n]}; {w}" if n in parts else w for n, w in done.items()}}
    return done, {n: why for n, (_, why) in again.items()}


def hinted(d, per_slide):
    """the desk's own advice for a line the reader could not follow goes to the writer beside that line. "Introduce SMBC in the dek as a Japanese
    bank" was saved and never passed on, and the writer called it "A buyer, SMBC" (evening-2026-12-30-v2, E-658)"""
    desk = read(Path(d) / "cold-read.json").get("desk")
    said_ = {}
    for x in (desk.get("clearer") or [] if isinstance(desk, dict) else []):
        if isinstance(x, dict) and x.get("change") and not x.get("set"):
            said_[x.get("slide")] = " ".join(str(x["change"]).split())[:300]
    return {n: [*fs[:-1], {**fs[-1], "what": f"{fs[-1]['what']} [advice, only as far as the facts carry it: {said_[n]}]"}] if fs and n in said_ else fs for n, fs in per_slide.items()}


REPLACE = re.compile(r"\b(?:replace|rewrite|reword|change|shorten)\s+(?:slide \d+'s |the )?(headline|heading|dek|body)\b", re.I)


def replaced(s, what):
    """the fields a desk finding asks to replace"""
    return {{"headline": "heading", "body": BODY.get(s.get("block"), "copy")}.get(m[1].lower(), m[1].lower()): m[1].lower()
            for m in REPLACE.finditer(what)} if what.startswith("desk: ") else {}


def asked_fields(s, found):
    """the fields the findings want changed. "Replace the body, which repeats the dek" asks for the body alone"""
    return {k for f in found for k in replaced(s, f["what"]) or repair.unlocked(s, [f["what"]])}


def words_now(spec, n, cover):
    """what slide n prints. The cover's words stand in its option until it is drawn again: read off slide 1, the desk's own new line, set by
    all three answers, was refused three times as "still has the old words" (gold loans, 27 December, E-588)"""
    if n > 1 or not cover:
        return spec["slides"][n - 1]
    now = {k: said(v) for k, v in cover_lines(cover["option"]).items()}
    return {"heading": now.get("claim", ""), "dek": now.get("dek", "")}


def untouched(old, new, found):
    """a field the desk asked to replace that still has its old words. Run 14 of premarket-2026-12-23 was asked for a new body on slide 3,
    got a new dek, and called the slide repaired: the second review stopped on the old body (E-183)"""
    for f in found:
        for k, name in replaced(new, f["what"]).items():
            if new.get(k) and new.get(k) == old.get(k):
                return name
    return ""


def by_field(spec, n, found, patch, pack, why, theirs=False):
    """the second answer is refused as a whole: the fields that pass on their own are kept, body first. Run 2 of premarket-2026-12-23
    threw away a clear new paragraph because the dek beside it had lost a figure. A finding that names a figure to remove still needs
    the whole answer (one_answer refuses while the figure stands). → (what changed, why nothing did, {field still refused: why})"""
    notes, rest, todo = [], {}, sorted(patch, key=lambda k: k in ("heading", "dek"))
    for _ in range(2):                          # a shorter body makes room for the dek refused before it (slide 5, run 10, E-168)
        for k in list(todo):
            note, no = one_answer(spec, n, found, {k: patch[k]}, pack, None, theirs)
            if not no:
                notes.append(note)
                todo.remove(k)
                rest.pop(k, None)
            elif no != "empty answer":          # the field as it stands already
                rest[k] = no
    return ("; ".join(notes), "", rest) if notes else ("", why, rest)


def without_gift(lines):
    """code's GIFT Nifty line is printed below the copy: the sentences that say it again go, the rest of their paragraph stays (run 9 of
    premarket-2026-12-23 answered in one paragraph, and the Brent sentence would have gone with the GIFT one, E-166)"""
    if not any("GIFT Nifty" in str(x) for x in lines):
        return list(lines)
    kept = [" ".join(t for t in re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", str(x)) if "GIFT Nifty" not in t).strip() for x in lines]
    return [x for x in kept if x]


def own_words(change, figures):
    """the desk's quoted wording that prints a figure the reader wants gone → a gap to fill, so the two findings stop pulling against each
    other: told only "say it without 91" beside the quote, two answers in run 9 of premarket-2026-12-23 copied the quote (E-166)"""
    def gap(m):
        hit = sorted(figures & repair.numbers(m.group(0)))
        return f"[your own words, without {', '.join(hit)}]" if hit else m.group(0)
    return re.sub(r"(?<!\w)(['\"“‘]).+?['\"”’](?!\w)", gap, change)


LABEL = " [the date label is printed by code: leave it, change only `claim` and `dek`]"
# the new wording in a desk change ("… to '…'", "… with '…'"); "shareholders' eligibility" does not end the quote
NEW_LINE = re.compile(r"(?:\b(?:to|with|be|read|reads)|:)\s*:?\s*(['\"“‘])(?P<line>.+?)(?:(?<!s)['’]|['’](?!\s(?!(?:to|with|and|or|so|in|on|by)\b)[a-z])"
                      r"|[\"”])(?!\w)")
FIELD = re.compile(r"\b(?:(headline|heading|title)|(dek|sub-?line|subheading)|(body|bullets?|line|rows?|first|second|third))\b", re.I)


def desk_settled(what, s, found, pack):
    """the desk's proposed wording meets the slide's own rules before the request is paid for, and the rules win: a figure no fact on the
    slide holds leaves the quote, and a line that puts the slide over its words says so with the count. Run 9 of premarket-2026-12-23
    copied the desk's dek for slide 5 twice, 53 words on a slide of 50, and was refused twice (ChatGPT audit R04, E-174)"""
    import slide_build
    known = repair.numbers([*fact_rows(s, pack), *named_facts(s, found, pack).values(), *printed(s).values()])
    limit, out = slide_build.slide_word_limit(s), []
    for w in what:
        if not w.startswith("desk: "):
            out.append(w)
            continue
        loose, notes = set(), []
        for m in NEW_LINE.finditer(w):
            loose |= repair.numbers(m["line"]) - known
            named = FIELD.findall(w[:m.start()])
            key = ("heading" if named[-1][0] else "dek" if named[-1][1] else None) if named else None
            if not key or not s.get(key):                                       # a line of the body: which one it replaces is the writer's call
                continue
            over = slide_build.visible_words({**s, key: m["line"]}) - limit
            if over > 0:
                notes.append(f"this {key} makes {limit + over} words, the slide holds {limit}: say it shorter or shorten the other fields")
        if loose:
            w = own_words(w, loose)
            notes.append(f"no fact on this slide has {', '.join(sorted(loose))}: say it without")
        out.append(w + (f" [{'; '.join(notes)}]" if notes else ""))
    return out


WORN = 3                                     # versions of one slide's line the reader could not follow: after them it is replaced


def worn(d):
    """{slide: the lines of it the reader failed, each once}, from the post's own record. Vedanta's slide 5
    defined "small investor" in seven ways, each raising the next question, over eleven looks (midday-2026-12-19-v2, E-347)"""
    try:
        rows = [json.loads(x) for x in (Path(d) / "steps.jsonl").read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return {}
    seen, looks = {}, {}
    for i, r in enumerate(rows):
        for p in (r.get("problems") or []) if r.get("step") == "review" else []:
            if m := re.match(r"slide (\d+): ‘([^’]+)", str(p)):
                lines = seen.setdefault(int(m[1]), [])
                looks.setdefault(int(m[1]), set()).add(i)
                if m[2].strip() not in lines:
                    lines.append(m[2].strip())
    # three lines failed in two looks are no three versions: the review's own clear body was thrown away for it (midday-2026-12-30-v2, E-635)
    return {n: lines if len(looks[n]) >= WORN else lines[-(WORN - 1):] for n, lines in seen.items() if n > 1}


def versions(line, lines):
    """the failed lines that say what this one says: two words of substance or figures in common, this one among them"""
    of = lambda x: set(re.findall(r"[a-z]{4,}|\d[\d.,]*\d|\d", str(x).lower())) - {"that", "this", "with", "from", "their", "which", "have", "share", "shares"}  # noqa: E731
    return [x for x in lines if len(of(x) & of(line)) >= 2]


def asked_before(d, n, line):
    """an earlier look's desk refused this slide for want of this very point: taken off again, it would refuse again. The reader stopped at
    "Oil and US bond yields rebounded", code dropped it, the desk asked for it back, and so on (postmarket-2026-12-16-v2, E-402)"""
    try:
        rows = [json.loads(x) for x in (Path(d) / "steps.jsonl").read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return False
    said = {str(p) for r in rows if r.get("step") == "review" for p in r.get("problems") or []}
    return any(m and re.search(r"\b(?:add|say|state|name|give) that\b|\bomits?\b|\bmissing\b", p, re.I) and versions(line, [m[1]])
               for p in said for m in [re.match(rf"desk: slide {n}: (.+)", p, re.S)])


def desk_tells_it(d, s, n, line):
    """the desk refuses the slide and wrote its body out: the slide's own move with the fact's figure, without the words the reader stopped at.
    That is the story again and no next definition, and the desk's verdict cannot pass without it (postmarket-2026-12-16-v2, E-394)"""
    if asked_before(d, n, line):
        return True
    desk, body = read(Path(d) / "cold-read.json").get("desk"), BODY.get(s.get("block"), "copy")
    if body != "copy" or not isinstance(desk, dict) or desk.get("verdict") != "FIX":
        return False
    for f in desk.get("fixes") or []:
        given = (f.get("set") or {}).get("body") if isinstance(f, dict) and f.get("slide") == n and isinstance(f.get("set"), dict) else None
        text = " ".join(map(str, given)) if isinstance(given, list) else str(given or "")
        now = repair.numbers(" ".join(map(str, s.get("copy") or [])))
        if repair.numbers(text) & now & repair.numbers(str(s.get("fact") or "")) and repair.flat(line) not in repair.flat(text):
            return True
    return False


def half_of_comparison(s, line):
    """the line's figure and another one printed in the body are two halves of what the slide's own fact compares. "Its cash conversion cycle
    … was 33 days." was asked to give way for good, the desk's whole sentence (33 days against 60) was refused because 33 stood in it, and
    slide 5 was left with its peers' 60 days alone (midday-2026-12-25-v4, E-457)"""
    fact, here = repair.numbers(str(s.get("fact") or "")), repair.numbers(line)
    beside = repair.numbers(s.get(BODY.get(s.get("block"), "copy")) or "") - here
    return bool(here & fact and beside & fact)


def replaced_not_explained(d, spec, found):
    """a finding on a line that keeps failing asks for another point instead of another explanation, and its figure may go with it"""
    import meaning_words
    import slide_build
    old, written = worn(d), finished_words(d, spec)
    for f in found:
        n = f["slide"]
        if n not in old or f["owner"] != "copy" or not f["what"].startswith("reader: “"):
            continue
        s = spec["slides"][n - 1]
        line = f["what"][len("reader: “"):].split("”")[0]
        body = json.dumps(s.get(BODY.get(s.get("block"), "copy")) or "", ensure_ascii=False)
        if repair.flat(line) not in repair.flat(body):
            continue                                # the headline and the dek carry the slide: only a body line gives way
        # the line itself, or the explanation the review now proposes: after a broken sentence it wrote the eighth definition (E-349)
        again = [line, *(x for x in written.get(n, {}).get(BODY.get(s.get("block"), "copy")) or [] if isinstance(x, str))]
        failed = max((versions(x, old[n]) for x in again), key=len)
        rows = fact_rows(s, slide_build.facts(Path(d).name))
        # its fact never says what the share is a share of: no wording can answer that, so the first question is the last (E-459)
        guess = any(meaning_words.share_of_nothing(x) and repair.numbers(line) & repair.numbers(x) for x in rows)
        if not guess and (len(failed) < WORN or desk_tells_it(d, s, n, line) or half_of_comparison(s, line)):
            continue
        alone = len(rows) < 2
        f["what"] = (f"{f['what']} [{'its fact never says what the share is a share of' if guess else f'{len(failed)} versions of this line failed'}. Do not explain it again: leave out its term and its definition, "
                     + ("and say in one whole everyday sentence, with no figure, what the headline means for the reader" if alone else
                        "and give the body one other point of this slide's facts in everyday words") + "]")
        f["drop"] = sorted({*f["drop"], *(repair.numbers(line) - repair.numbers([s.get("heading"), s.get("dek")]))})
        f["worn"] = True
        # the review's other notes on the same body ask for the explanation again, or for a fact the slide does not have
        found = [x for x in found if x["slide"] != n or not (x["what"].startswith("desk: ") and set(written.get(n, {})) == {BODY.get(s.get("block"), "copy")})]
        for x in found if alone else []:
            if x["slide"] == n and "say something new from the slide's facts" in x["what"]:
                x["what"] = x["what"].split(": remove it here")[0] + ": remove it here"
    return found


def as_row(x):
    """a table row the review wrote out as text, {"name": …, "value": …}: two of its answers were refused with "a row lost its name", and
    the round stopped on the lines they had put right (midday-2026-12-26-v2, E-499)"""
    if isinstance(x, str) and x.strip().startswith("{"):
        try:
            got = json.loads(x)
        except ValueError:
            return x
        return got if isinstance(got, dict) else x
    return x


def finished_words(d, spec):
    """the finished words the review itself wrote → {slide: patch}: desk fixes first, then its help for the reader's confusions"""
    desk = read(Path(d) / "cold-read.json").get("desk")
    out = {}
    for f in [x for k in ("clearer", "fixes") for x in ((desk if isinstance(desk, dict) else {}).get(k) or []) if isinstance(x, dict)]:
        n = f.get("slide")
        if not isinstance(n, int) or not 1 < n <= len(spec["slides"]) or words_owner(d, spec, n) != "copy":
            continue
        s, change = spec["slides"][n - 1], str(f.get("change") or "")
        given = f.get("set") if isinstance(f.get("set"), dict) else {}
        if not given:                           # a review from before "set": one quoted headline or dek is as clear
            given = {("headline" if named[-1][0] else "dek"): m["line"] for m in NEW_LINE.finditer(change)
                     for named in [FIELD.findall(change[:m.start()])] if named and not named[-1][2]}
            whole = re.search(r"(?i)\breplace the body with:? (['\"“‘])(?P<line>.+)['\"’”]\.?\s*$", change)
            if whole and s.get("block") in (None, "", "para"):
                given["body"] = [whole["line"]]
        body = BODY.get(s.get("block"), "copy")
        patch = {{"headline": "heading", "body": body}.get(k, k): v for k, v in given.items() if k in ("headline", "heading", "dek", "body") and v}
        if body in patch and isinstance(patch[body], str):
            patch[body] = [patch[body]]
        if body == "rows" and isinstance(patch.get(body), list):
            patch[body] = [as_row(x) for x in patch[body]]
        if s.get("type") == "end" and "rupee magazine" not in str(patch.get("heading") or "").lower():
            patch.pop("heading", None)              # the follow slide's headline is the follow line: another headline would take it off (E-342)
        if patch:
            out[n] = {**out.get(n, {}), **patch}
    return out


# the follow slide is printed by carousel.py from `line` and `cta`, not from the fields a repair writes
FOLLOW = {"heading": "line", "dek": "cta"}


def follow_fields(s, changed):
    """a new heading or line on the follow slide goes to the field that is printed too"""
    if s.get("type") == "end":
        for k in changed:
            if s.get(FOLLOW.get(k)):
                s[FOLLOW[k]] = s[k]


def plain_follow(s, found, slug):
    """the reader could not follow slide 3's follow line ("… for how aircraft orders become sales", test 38): it prints the brand's bare
    call, which the follow gate accepts. The copy call can't reach that line: it was asked for other body words (E-235) → changed"""
    import follow
    line = str(s.get("follow") or "")
    mine = [f for f in found if line and f["what"].startswith("reader: ") and repair.flat(line) in repair.flat(f["what"])]
    if not mine or line == follow.follow_phrase(slug):
        return False
    s["follow"] = follow.follow_phrase(slug)
    for f in mine:
        f["follow"] = True
    return True


def without_worn(s, found):
    """the body without the one sentence that failed three times, when the rest still tells the slide's fact with a figure; [] otherwise.
    "Oil prices and US yields made bonds less attractive" stood beside a finished sentence, and each new wording of it raised the next
    question and the next paid look (postmarket-2026-12-16-v2, E-385)"""
    body = s.get("copy")
    if BODY.get(s.get("block"), "copy") != "copy" or not isinstance(body, list):
        return []
    gone = [repair.flat(f["what"].split("”")[0].removeprefix("reader: “")) for f in found if f.get("worn")]
    parts = [re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", str(x)) for x in body]
    left = [[y for y in p if repair.flat(y) not in gone] for p in parts]
    out = [" ".join(p) for p in left if p]
    if left == parts or not out or len(" ".join(out).split()) < 8 or not repair.numbers(" ".join(out)):
        return []
    # a figure told nowhere else on the slide stays: "Its cash conversion cycle … was 33 days." went, and slide 5 kept its peers' 60 days
    # alone under "recovers cash faster than peers" (midday-2026-12-25-v4, E-457)
    if repair.numbers(printed(s)) - repair.numbers({**printed(s), "copy": out}):
        return []
    return out


def explained(patch, found):
    """the review's own sentence for a term its reader did not know: "EBITDA is profit before interest, tax …" was asked for by the reader,
    written by the desk and then refused as a textbook line, so slide 5 of Straive could never pass (evening-2026-12-25-v2, E-433)"""
    import editorial
    if not any(re.search(r"(?i)\bexplain|never explained|not explained|does not say which|what .{0,30} means?\b", f["what"]) for f in found):
        return []
    terms = editorial.glossary_terms()
    lines = [x for v in patch.values() for x in ([v] if isinstance(v, str) else v if isinstance(v, list) else []) if isinstance(x, str)]
    return [x for t in lines for x in editorial._sentences(t.replace("*", "")) if editorial.definition_issues([(1, [x])], terms)]


def tidied(spec):
    """what code can say better on any slide without a question, once a look is bought anyway → {slide: note}: a plan told as a plan
    (E-406), who stands behind a company told once (E-408)"""
    import claims
    out = {}
    for n, s in enumerate(spec["slides"], 1):
        if n > 1 and s.get("type") != "end" and (done := claims.planned(s, str(s.get("fact") or ""))):
            out[n] = "; ".join(done)
    for x in claims.described_once(spec, range(2, len(spec["slides"]))):
        n = int(re.match(r"slide (\d+)", x)[1])
        out[n] = "; ".join(y for y in (out.get(n), "who backs the company is told once") if y)
    for n, x in claims.onlookers(spec).items():
        out[n] = "; ".join(y for y in (out.get(n), x) if y)
    return out


def told_as_sure(f, spec):
    """a "says more than its fact" finding that code settles by itself: "will favour" where the source plans to. It went to the facts, no
    one could repair it there, and with it banks' cash's next look was never taken up (evening-2026-12-21-v5, E-432)"""
    import claims
    m = re.match(r"slide (\d+): " + claims.NOT_AS_FACT + r": .*?“(?P<said>[^”]+)”.*?“[^”]*\b(?:plans?|proposes?|may|could|expects?)\b", f["what"])
    if f["owner"] != "facts" or not m or not 0 < int(m[1]) <= len(spec["slides"]):
        return False
    s = json.loads(json.dumps(spec["slides"][int(m[1]) - 1]))
    claims.planned(s, str(s.get("fact") or ""))
    return m["said"].lower() not in " ".join(json.dumps(s.get(k) or "", ensure_ascii=False) for k in ("heading", "dek", "copy", "bullets", "items")).lower()


def print_reviewer_words(d, spec, per_slide):
    """the review's finished words go on the slide by code, through every check a model's answer passes → ({slide: note}, slides all
    settled). Test 26 (midday-2026-12-21-v2) had them quoted in the request to DeepSeek, and got back "On 21 Dec 2026, stockholders can
    first sell." and "as the slide notes": two new faults the second review stopped on (E-195)"""
    import slide_build
    pack, notes, whole = slide_build.facts(Path(d).name), {}, set()
    for n, found in per_slide.items():
        if n > 1 and plain_follow(spec["slides"][n - 1], found, Path(d).name):
            notes[n] = "the follow line in its plain form"
            per_slide[n] = [f for f in found if not f.get("follow")]
            if not per_slide[n]:
                whole.add(n)
    given = finished_words(d, spec)
    short = {n: body for n, found in per_slide.items() if n > 1 for body in [without_worn(spec["slides"][n - 1], found)] if body}
    import art_direction
    for n in [n for n, patch in given.items() if n in short and art_direction.tells_limit(Path(d).name, patch.get(BODY.get(spec["slides"][n - 1].get("block"), "copy")))]:
        short.pop(n)                           # what the source says against its own figure is never worn away: the review's words for it are printed (E-636)
        for f in per_slide.get(n, []):
            f.pop("worn", None)
    for n, patch in sorted({**{n: {} for n in short}, **given}.items()):
        s = spec["slides"][n - 1]
        late = [k for k in FOLLOW if s.get("type") == "end" and s.get(FOLLOW[k]) and patch.get(k) == s.get(k) != s[FOLLOW[k]]]
        if late:                                                           # set before this fix, never printed
            follow_fields(s, late)
            notes[n] = "the follow slide prints the review's own line"
            whole.add(n)
        # the review's next explanation of a line that keeps failing would be the next question: the writer replaces it (E-347)
        given_up = any(f.get("worn") for f in per_slide.get(n, []))
        patch = {k: v for k, v in patch.items() if v != s.get(k) and not (given_up and k == BODY.get(s.get("block"), "copy"))}
        patch.update({BODY.get(s.get("block"), "copy"): short[n]} if n in short else {})
        if not patch:
            continue
        after = {**printed(s), **patch}
        # a figure these words leave out was left out by the desk, which had the facts beside it
        gone = repair.numbers(printed(s)) - repair.numbers(after)
        mine = per_slide.get(n, []) + [finding("copy", "desk: replace the " + " and the ".join({"heading": "headline", "dek": "dek"}.get(k, "body") for k in patch), n, gone)]
        if glosses := explained(patch, per_slide.get(n, [])):
            s["explains"] = glosses
        note, why = one_answer(spec, n, mine, patch, pack, None, True)
        rest = {}
        if why and len(patch) > 1:
            note, why, rest = by_field(spec, n, mine, patch, pack, why, True)
        if rest and not why and all(only_told_above(x, s) and not asked_about(s, k, per_slide.get(n, [])) for k, x in rest.items()):
            rest = {}                          # its headline says it now: the old line below stands beside it (E-405)
        print(f"slide {n}: the review's own words " + (f"refused ({why})" if why else f"printed{'; not ' + str(rest) if rest else ''}"))
        if not why:
            notes[n] = "; ".join(x for x in (notes.get(n), note + " in the review's own words") if x)
            whole |= set() if rest else {n}
    for n, s in enumerate(spec["slides"], 1) if notes else ():
        if n > 1 and s.get("type") != "end" and (done := claims.planned(s, str(s.get("fact") or ""))):
            notes[n] = "; ".join(x for x in (notes.get(n), *done) if x)
            whole |= {n} if n not in per_slide else set()
    asked = [n for n, fs in per_slide.items() if any(re.search(r"(?i)\b(?:can|could|may|will) (?:now )?see\b", f["what"]) for f in fs)]
    for n, x in claims.onlookers(spec, None if notes else asked).items() if notes or asked else ():
        if n in asked and n not in notes and len(per_slide[n]) == 1:
            whole |= {n}                       # the line is the finding: put right, nothing is left to ask
        notes[n] = "; ".join(y for y in (notes.get(n), x) if y)
        whole |= {n} if n not in per_slide else set()
    for n, s in enumerate(spec["slides"], 1) if notes else ():     # a look is bought anyway: code's old opening goes with it (E-404)
        m = re.match(r"What matters to ([^:]{3,60}): (?=\S)", str(s.get("dek") or ""))
        if m and (group_told(spec, n, m[1]) or group_named_here(s, s["dek"][m.end():], m[1])):
            same = (s.get("lockedCopy") or {}).get("dek") == s["dek"]
            s["dek"], s["whoTold"] = s["dek"][m.end():], True
            if same:
                s["lockedCopy"]["dek"] = s["dek"]
            notes[n] = "; ".join(x for x in (notes.get(n), "the dek's “What matters to …” opening goes") if x)
            whole |= {n} if n not in per_slide else set()
    return notes, whole


def asked_about(s, field, found):
    """the line that stands in this field is the very one the reader could not follow: it is not settled by leaving it there (E-582). The
    reader may quote a part of it: “but the market had its own price” stayed on slide 2 of evening-2026-12-30-v2 after the desk had replaced it (E-656)"""
    lines = [repair.flat(x) for x in (s.get(field) if isinstance(s.get(field), list) else [s.get(field)]) if isinstance(x, str) and x.strip()]
    said = [repair.flat(q) for f in found for q in re.findall(r"[“\"]([^”\"]+)[”\"]", f["what"]) if len(q.split()) >= 4]
    return any(x in repair.flat(f["what"]) for f in found for x in lines) or any(q.strip(" .") in x for q in said for x in lines)


def only_told_above(why, s):
    """a line of the review's own is left out only for the figure its headline or dek prints, also in the review's words"""
    import editorial
    top = {str(v) for k in ("heading", "dek") for v, _ in editorial.figures(str(s.get(k) or ""))}
    faults = [x for x in str(why).removeprefix("adds: ").split("; ") if x]
    got = [re.match(r"([\d.]+) \S* ?appears in both ", x) for x in faults]
    return bool(got) and all(m and m[1] in top for m in got)


def group_named_here(s, dek, who):
    import edition
    return edition.group_named(edition.norm(who), {**s, "dek": dek})


def gone_with_its_fix(s, n, figure, fixes):
    """the desk refuses "six to eight months" and gives, in the same answer, the slide's new lines without it. The refusal was sent to the
    facts, where nothing can be done about it, and the build stopped although the desk's own fix settles it (E-409)"""
    said = lambda v: " ".join(str(v).lower().split())  # noqa: E731
    figure = re.sub(r"\s*\([^()]*\)\s*$", "", figure)      # "next year (one year ahead)": what the review means by it is not on the slide (E-582)
    given = {}
    for x in fixes or []:
        if isinstance(x, dict) and x.get("slide") == n and isinstance(x.get("set"), dict):
            given.update({"heading" if k == "headline" else k: v for k, v in x["set"].items()})       # the review's name for it (E-582)
    if not given or not figure.strip() or not isinstance(s, dict):
        return False
    after = {**{k: s.get(k) for k in ("kicker", "heading", "title", "dek", "rows", "items", "bullets", "copy", "caption")}, **given}
    if "body" in given:                                              # the review calls a slide's body block "body", whatever its kind
        after.update({k: None for k in ("rows", "items", "bullets", "copy")})
    return said(figure) in said(s) and said(figure) not in said(after)


def group_told(spec, n, who):
    """another slide of the post names the group, so this one need not be bent to do it (E-404)"""
    import grammar
    others = [slide.get(f) for k, slide in enumerate(spec["slides"], 1) if k != n for f in ("title", "heading", "dek", "copy", "items", "bullets", "line")]
    return group_named_here({}, " · ".join(map(str, grammar.words_of(others))), who)


def without_note(dek, who, slug):
    """the review keeps the desk's own long note about the reader because it is asked to: "For Indian retail investors tracking aviation and
    infrastructure, a built airport may lack regular flights." is one word over and says the note again. Its own thought is the line (E-623) → "" when
    there is nothing to do, or the art direction is off"""
    import art_direction
    m = re.match(rf"For (?:the )?{re.escape(who)},\s+(?=\S)", dek, re.I) if len(who.split()) > 4 else None
    if not m or not art_direction.on(art_direction.APPROACHES, slug):
        return ""
    return dek[m.end()].upper() + dek[m.end() + 1:]


def without_label(lines_, who, slug):
    """"For digital payment users, these FY26 cases involved ₹29 crore." under a rule about frauds on banks: the reader could not tell whose money it was,
    and the review's next line put the same group in front as a label (evening-2026-12-29-v4, E-628). A list line never opens with the group: its own
    thought is the line → the lines, or [] when there is nothing to do"""
    import art_direction
    if not who or not isinstance(lines_, list) or not art_direction.on(art_direction.APPROACHES, slug):
        return []
    pat = re.compile(rf"(?:For (?:the )?{re.escape(who)}[,:]|{re.escape(who)}:)\s+(?=\S)", re.I)
    out = [x[m.end()].upper() + x[m.end() + 1:] if isinstance(x, str) and (m := pat.match(x)) else x for x in lines_]
    return out if out != lines_ and all(len(str(x).split()) > 3 for x in out) else []


def group_inside(dek, who, spec=None, n=0):
    """the review's own "For Indian pharma investors: Lupin Ltd keeps serving Brazil …" with the group inside the sentence, as the who
    rule wants it. The line was right and was refused for its opening alone, twice, so the reader's question stood through three looks
    and the post ended needs-repair (midday-2026-12-20-v2, E-319)"""
    import edition
    m = re.match(rf"(?:For (?:the )?)?({re.escape(who)})\s*[:,]\s+(?=\S)", dek, re.I) if who else None
    if m and not (dek.lower().startswith("for ") or ":" in m[0]):
        m = None
    if not m and (named := edition.FOR_GROUP.match(dek)):              # the group in the review's own words: "For gold borrowers, …" (E-342)
        m = re.match(r"For ([^,:]+)[,:]\s+(?=\S)", dek[:named.end() + 2])
    if not m:
        return dek
    rest = dek[m.end():]
    # "What matters to shareholders: Friday brought a 0.51% fall" says of a price what the review never said, and the reader stopped at it.
    # With the group named on the slide or on another one, the opening just goes (evening-2026-12-19-v2, E-404)
    if spec and (group_told(spec, n, who or m[1]) or group_named_here(spec["slides"][n - 1], rest, who or m[1])):
        return rest[0].upper() + rest[1:]
    return f"What matters to {who if m[1].lower() == who.lower() else m[1]}: {rest[0].upper() + rest[1:]}"


FOLLOW_WORDS = 24                                  # carousel.follow_problems: one line and the follow




def on_follow_slide(s, dek):
    """whole sentences only, as many as the follow slide holds beside its follow line: one word over cost the round its other repairs too
    (midday-2026-12-20-v2, E-341)"""
    from carousel import words
    # the follow slide prints no figure: "the 28 December meeting" cost midday-2026-12-26-v2 the whole round (E-499)
    dek = re.sub(rf"\b([Oo])n \d{{1,2}} ({MONTHS})\b(?: \d{{4}})?", lambda m: ("I" if m[1] == "O" else "i") + "n " + m[2], dek)
    dek = re.sub(rf"\b\d{{1,2}} ({MONTHS})\b(?: \d{{4}})?", r"\1", dek)
    parts = re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", dek.strip())
    while len(parts) > 1 and words(f"{s.get('line', '')} {' '.join(parts)}") > FOLLOW_WORDS:
        parts.pop()
    return " ".join(parts)


UNEXPLAINED = re.compile(r"[‘'](\w+)[’'] unexplained|explain (?:[\w-]+ )?(\w+) at first use")


def with_meaning(old, new, worse):
    """the review's new line with the clause that explained the word it still uses → versions to try. "A bond is a loan;
    this one is repaid in 2036. Yields rise when prices fall." answered the reader and lost "its yield is the return" on the way: it was
    refused, and so were two paid rewrites after it (postmarket-2026-12-16-v2, E-399)"""
    terms = {(a or b).lower().rstrip("s") for x in worse for a, b in UNEXPLAINED.findall(x)}
    if not terms or any(not UNEXPLAINED.search(x) for x in worse) or not isinstance(old, str):
        return []
    lines, out = re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", new.strip()), []
    for clause in re.split(r"[;.!?]\s*", old):
        if not (hit := [x for x in terms if re.search(rf"\b{x}s?\b", clause, re.I)]) or not re.search(r"\b(?:is|are|means?)\b", clause):
            continue
        clause = clause.strip()
        at = next((i for i, x in enumerate(lines) if re.search(rf"\b{hit[0]}s?\b", x, re.I)), len(lines))
        if at and re.match(r"(?i)(?:its|their)\b", clause):          # it points at what stands before it, so it stays in that sentence
            before = re.sub(r";\s+(\w)", lambda m: ". " + m[1].upper(), lines[at - 1].rstrip("."))
            head = [*lines[:at - 1], before + "; " + clause[:1].lower() + clause[1:] + "."]
        else:
            head = [*lines[:at], clause[:1].upper() + clause[1:] + "."]
        out.append(" ".join([*head, *lines[at:]]))       # never without a sentence the review wrote: "Higher yields mean lower prices" was cut, and it was the answer (E-406)
    return out


def rows_kept(s, patch):
    """the review moved a table's row of words into the line above and left the rows with figures: "EBITDA · Profit before interest …" went to
    the dek, and its two relabelled rows were refused for their count (evening-2026-12-25-v2 slide 5) → the slide's rows that stay, or []"""
    rows, new = s.get("rows") or [], patch.get("rows") or []
    if not (isinstance(new, list) and 2 <= len(new) < len(rows) and all(isinstance(r, dict) for r in [*rows, *new])):
        return []
    left = [r for r in rows if repair.numbers(r)]
    gone = [r for r in rows if not repair.numbers(r)]
    dek = str(patch.get("dek") or s.get("dek") or "").lower()
    same = len(left) == len(new) and all(repair.numbers(a.get("value")) == repair.numbers(b.get("value")) for a, b in zip(left, new))
    return left if same and all(str(r.get("name") or "?").lower() in dek for r in gone) else []


def cover_against(s, now, clean, pack, slug=None):
    """the render refuses a cover line its fact does not carry before anything is drawn: asked here, the writer is told why and answers again.
    "SMBC will pay ₹22.1 a share" came out only at the render, and slide 3's new picture and slide 5's line went back with it (E-658)"""
    import claims
    import slide_build
    rows = [pack[c] for c in slide_build.cites(s) if c in pack]
    dek = lambda x: claims.slide({**s, "dek": said(x.get("dek") or [])}, rows, pack)  # noqa: E731
    stood = dek(now)
    import deal_words
    deal = deal_words.stops(slug, {"slides": [{"dek": " ".join(str(x) for x in clean["dek"])}]}, pack) if "dek" in clean and slug and deal_words.on(slug) else []
    return "; ".join([x for x in dek({**now, **clean}) if x not in stood] + deal) if "dek" in clean else ""


def one_answer(spec, n, found, patch, pack, cover, theirs=False):
    """one slide's answer, checked and put on the slide → (what changed, why it was refused). theirs: the review's own words, written with
    every confirmed fact beside it. Its "closed at ₹349.80 on 18 December" was refused because slide 6 cites another fact, and the
    writer model asked instead got the slide refused again (test 52, E-305)"""
    import slide_build
    s, who = spec["slides"][n - 1], ""
    if theirs and n > 1 and s.get("fact"):          # "the 28 December meeting" stands in the verified background of the slide's own fact (E-499)
        slide_build.context_figures(s, pack)
    if n == 1:
        now = cover_lines(cover["option"])
        patch = {k: v for k, v in patch.items() if v != now.get(k)} if isinstance(patch, dict) else None
        clean, why = cover_patch(s, cover["option"], patch, [x for x in fact_rows(s, pack) + [s.get("fact")] if x],
                                 (spec.get("practical") or {}).get("companies") or [], spec["slides"][1:-1])
        if why:
            return "", why
        import deal_words
        told = {"id": "a", **{k: {"lines": list(v)} for k, v in clean.items() if isinstance(v, list)}}
        if deal_words.cover(spec.get("slug"), told, pack):
            clean = {k: told[k]["lines"] if k in told else v for k, v in clean.items()}
        if why := cover_against(s, now, clean, pack, spec.get("slug")):
            return "", why
        if dated := [x for x in periods(s, spec["slides"][1:-1]) if x in said(clean.get("dek") or [])]:
            s["fact"] = with_values(s.get("fact"), dated)
        for k, v in clean.items():
            block = cover["option"][k]
            block.update((seat(block, k, v) if line_max(v) > room(block) else None) or {"lines": v})
        return "cover " + "; ".join(f"{k}: “{said(now[k])}” → “{said(v)}”" for k, v in clean.items()), ""
    if isinstance(patch, dict):
        body, kept = BODY.get(s.get("block")), code_line(s)
        # one paragraph answered as plain text instead of a list of one: run 2 of premarket-2026-12-23 lost six rewrites to that
        if body == "copy" and isinstance(patch.get("copy"), str) and patch["copy"].strip():
            patch = {**patch, "copy": [patch["copy"].strip()]}
        if kept and isinstance(patch.get("copy"), list):
            patch = {**patch, "copy": without_gift(patch["copy"]) + [kept]}
        # "Vedanta Aluminium shareholders: Tuesday is …", the desk's own words, is refused as a label: the same line as a sentence (E-179)
        who = str(s.get("who") or "")
        if who and isinstance(patch.get("dek"), str) and patch["dek"].startswith(who + ": "):
            rest = patch["dek"][len(who) + 2:]
            small = re.match(r"(The|A|An|This|It|Its|Their|Your|Shares|New|Rising)\b", rest)
            patch = {**patch, "dek": f"For {who}, {rest[0].lower() + rest[1:] if small else rest}"}
        if theirs and isinstance(patch.get("dek"), str) and (rest := without_note(patch["dek"], who, spec.get("slug") or "")):
            patch, s["whoTold"] = {**patch, "dek": rest}, True
        if theirs and (rest := without_label(patch.get(body), who, spec.get("slug") or "")):
            patch, s["whoTold"] = {**patch, body: rest}, True
        if theirs and isinstance(patch.get("dek"), str):
            patch = {**patch, "dek": group_inside(patch["dek"], who, spec, n)}
            if s.get("type") == "end":
                patch["dek"] = on_follow_slide(s, patch["dek"])
        # "fell 8%" without "of what" is code's to finish, as in the first draft: slide 3 lost three answers to it (E-166)
        patch = {k: slide_build.of_what(v) if k == "dek" else [slide_build.of_what(x) for x in v] if k == body and isinstance(v, list) else v
                 for k, v in patch.items()}
        # the desk's "says it will prioritise these" was refused where the article says "plans to prioritise", and three paid answers after it were
        # two words too long: the article's own word goes in, as code already does in a first draft (evening-2026-12-21-v5 slide 7)
        own = [pack[c].get("text") or "" for c in slide_build.cites(s) if c in pack] + [s.get("fact") or ""]
        patch = {k: meaning_words.as_planned(v, own) if isinstance(v, str) else [meaning_words.as_planned(x, own) if isinstance(x, str) else x for x in v]
                 if isinstance(v, list) else v for k, v in patch.items()}
        # two of the three misleading sentences of premarket-2026-12-23 (a record date as a deadline to hold, "today's close") came from here
        patch = {k: event_words.fix_value(v, spec.get("slug"), event_words.facts_of(s, pack)) for k, v in patch.items()} \
            if event_words.on(spec.get("slug")) else patch
        if body in ("bullets", "items") and isinstance(patch.get(body), list):
            patch = {**patch, body: [settle_words.dated(x, patch.get("heading") or s.get("heading")) for x in patch[body]]}
        patch = told_once(s, patch, found) if theirs or any(f.get("once") for f in found) else patch
        patch = that_level(s, patch) if theirs else patch
        patch = {k: v for k, v in patch.items() if v != s.get(k)}
        if set(patch) - {"heading", "dek", body}:
            return "", "changed a field that is not printed"
        if theirs and body == "rows" and (left := rows_kept(s, patch)):
            spec["slides"][n - 1] = {**s, "rows": left}
            note, why = one_answer(spec, n, found, patch, pack, cover, True)
            if why:
                spec["slides"][n - 1] = s
            return note, why
        if body in patch:
            old, new = len(s.get(body) or []), len(patch[body]) if isinstance(patch[body], list) else 0
            if new != old and not (body == "copy" and 0 < new <= max(old, 2)):
                return "", f"{body} must be a list of {old} entries"
            # the review's two sentences for a slide of one paragraph are that paragraph: refused for their count, its finished words were
            # dropped and a paid rewrite broke the slide (midday-2026-12-19-v2, Account 2's finding, E-393)
            if theirs and body == "copy" and old == 1 and new == 2 and all(isinstance(x, str) and x.strip() for x in patch[body]):
                patch = {**patch, body: [" ".join(x.strip() for x in patch[body])]}
    drop = {x for f in found for x in f["drop"]}
    more = named_facts(s, found + ([{"what": json.dumps(patch, ensure_ascii=False)}] if theirs and patch else []), pack)
    sources = [pack[c].get("text") or "" for c in slide_build.cites(s) if c in pack] + [s.get("fact") or ""]
    # a locked headline the review tells another fact in: its old figure is not lost while the slide still prints it ("NSE adds 1 crore people
    # in eight months" → the regional split, with the 1 crore in the body, was refused, midday-2026-12-20-v3, E-405)
    stays = repair.numbers(printed({**s, **patch})) if theirs and isinstance(patch, dict) else set()
    if theirs and "heading" in (patch or {}) and any(TOLD_BEFORE.search(f["what"]) for f in found):      # the finding is that another slide has them
        drop = drop | repair.numbers(str(s.get("heading") or ""))
    clean, why = repair.check_patch(s, patch, sources + list(more.values()), opened(s, found), drop | stays, shorter=True)
    if why:
        return "", why
    before, old = {**complaints(spec, n, pack), **writing(spec, n)}, json.loads(json.dumps(s))
    new = repair.numbers(clean) - repair.numbers(printed(s)) - repair.numbers(sources)
    repair.apply(s, clean)
    import deal_words
    deal_words.mend(spec.get("slug"), spec, pack, [n])          # the review's own "will" of a pending deal is no reason to lose its line (E-662)
    if theirs and who and group_told(spec, n, who):
        s["whoTold"] = True                    # read by edition.copy_errors
    follow_fields(s, clean)
    for fid, text in more.items():             # the figure's own fact goes on the slide's record, as gift_nifty.py does with F90
        if new & repair.numbers(text):
            add_fact(s, fid, text)
    if "copy" in clean:
        slide_build.heading_echo(s)
    lost_now = lambda: repair.lost_figures(printed(old), printed(s)) - drop  # noqa: E731
    worse_now = lambda: [x for k, x in sorted({**complaints(spec, n, pack), **writing(spec, n)}.items()) if k not in before]  # noqa: E731
    worse = worse_now()
    # only too long: code cuts it, as in the first draft. "41 words on the slide (≤ 38)" bought two more requests (midday-2026-12-21-v2, E-214)
    if worse and all(slide_build.TOO_LONG.search(x) for x in worse) and slide_build.shorten(spec, n, lambda: worse_now() or lost_now()):
        worse = []
    if worse and theirs and "dek" in clean:           # the review's line is right and only took the meaning of a word off the slide
        for dek in with_meaning(old.get("dek"), clean["dek"], worse):
            s["dek"] = dek
            now = worse_now()
            if not now and not lost_now():
                worse = now
                break
            s["dek"] = clean["dek"]
    if not worse and printed(s) == printed(old):      # cut back to the very words that were there: nothing was repaired, and no look may be
        # paid on it. Vedanta's two unclear lines were "rewritten" like that and looked at twice (midday-2026-12-19-v2, E-346)
        spec["slides"][n - 1] = old
        return "", f"the new words do not fit: the slide holds {slide_build.slide_word_limit(old)} words in all, and cut to that it says what it said before"
    lost = lost_now()
    kept = [f for f in found if f["drop"] and set(f["drop"]) & repair.numbers(printed(s))]
    again = [k for f in found for k in f.get("once") or [] if times_told(s, k) > 1]
    # every fault at once: told only "40 words", the next answer still printed the figure that had to go (E-166)
    why = "; ".join([f"lost figure(s) {sorted(lost)[:3]}"] * bool(lost) + ["adds: " + "; ".join(worse)[:400]] * bool(worse)
                    + [f"the figure is still there: {', '.join(sorted({x for f in kept for x in f['drop']}))}"] * bool(kept)
                    + [f"still told twice on this slide: {', '.join(again)}"] * bool(again))
    if why:
        spec["slides"][n - 1] = old
        return "", why + (f" — the group is “{s.get('who')}”, in these words" if "affected group" in why else "")
    return f"{', '.join(clean)} rewritten", ""


# ---- the pieces that touch the build (replaced in the tests)

def compose_slides(slug, nums):
    import art_direction
    art_direction.pages_now(slug, set(nums))
    r = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug, "--slides", ",".join(map(str, sorted(nums)))],
                       cwd=ROOT, capture_output=True, text=True)
    return "" if r.returncode == 0 else ((r.stderr or r.stdout).strip().splitlines() or [f"exit {r.returncode}"])[-1][:200]


def mechanical(slug):
    """engine/autofix.py without its own render → what it did"""
    r = subprocess.run([sys.executable, str(ROOT / "engine/autofix.py"), slug, "--no-audit"], cwd=ROOT, capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("nothing mechanical")][:12] if r.returncode == 0 else []


def render(slug):
    """one render + audit → its open ✗ rows. The script map first: a repaired slide may have been the one that carried its rehook (E-399)"""
    import preflight
    import produce_end
    preflight.structure_lines(slug)
    rc, tail = produce_end.render(slug)
    rows = produce_end.failing(slug, since=produce_end.render.started)
    if rows == ["no audit.txt"]:                # refused before anything was drawn: its own reason, not the missing file (E-658)
        rows = [x for x in tail if x.startswith("✗ ")] or rows
    return rows + produce_end.crashed(slug, rc)


def retire_review(d):
    """a review speaks of the slides it saw. Left in place, a failed or older one turns "Sameness review" into a ✗ that stops the
    next render, and the new review is only paid for once no ✗ stands: the post could never pass again (premarket-2026-12-22)."""
    d = Path(d)
    old = d / "sameness.md"
    if not old.is_file():
        return False
    old.replace(d / "sameness.prev.md")
    import sameness
    L = sameness.ledger()
    if L["posts"].pop(d.name, None) is not None:
        sameness.save(L)
    return True


WORDS = {"heading", "dek", "copy", "bullets", "rows", "items", "hero", "fact", "lockedCopy"}


def looks_the_same(old, new):
    """only words differ between two versions of the slides: same pictures, layouts, colours and clip"""
    a, b = ([{k: v for k, v in s.items() if k not in WORDS} for s in x.get("slides") or []] for x in (old, new))
    return a == b


def give_back_review(slug, d):
    """the freshness PASS this round retired, put back: it judged pictures and layouts, and only words changed since. Without it both
    posts of 22 and 23 December ended with "no sameness.md" although nothing visual had been touched (ChatGPT audit R11, E-174)"""
    import produce_end
    import sameness
    d = Path(d)
    prev, now = d / "sameness.prev.md", d / "sameness.md"
    text = prev.read_text() if prev.is_file() else ""
    seen = re.findall(r"^- (.+)$", text.partition("Elements:")[2].partition("Resting hits:")[0], re.M)
    if now.exists() or not seen or not re.search(r"^Verdict: PASS\s*$", text, re.M):
        return False
    prev.replace(now)
    with contextlib.redirect_stdout(io.StringIO()):
        sameness.record(d.name, "; ".join(seen))
    produce_end.render(slug, "--audit")
    if any("Sameness review" in r for r in produce_end.failing(slug)):       # the engine's own measure disagrees now: a new look is due
        retire_review(d)
        produce_end.render(slug, "--audit")
        return False
    return True


# ---- the round

def loop_again(slug, d):
    """before the review of a new build request: the only ✗ is the loop an earlier request's review refused. It held every later review
    ("audit.txt is not PASS") and only a review starts a round, so the post could never move again (test 19's second try, 2026-12-23).
    One new take, told why the last was refused, and a render; the review then judges the new slides and has its round left.
    → what was done, or "" """
    import produce_end
    d = Path(d)
    if "review" in current(d).get("stages", {}) or not (d / "carousel.json").is_file():
        return ""                               # this request's own round has spoken: what it left waits for the next request
    if [x.lstrip("✗ ").strip() for x in produce_end.failing(slug)] != ["Cover motion reviewed"]:
        return ""
    pdir = poster_dir(d, read(d / "carousel.json"))
    said = str((read(pdir / "poster.json").get("motion") or {}).get("review") or "")
    if still_cover.spent(pdir):
        spec = read(d / "carousel.json")
        if still_cover.settle(spec, pdir):
            still_cover.save(d, spec)
            render(slug)
            return "a still cover: no loop of it passed"
        return ""
    if said.lower().startswith("fail"):
        if "clip" in current(d).get("bought", []):
            return ""
        got = current(d)                        # on record before it leaves; a run that dies after it finds the clip's receipt
        paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": got.get("asked", False), "stages": got.get("stages", {}),
                                              "bought": sorted({*got.get("bought", []), "clip"})})
        why = new_take(pdir, re.sub(r"^fail: ?", "", said, flags=re.I))
    else:                                       # the new take was asked for, then its run died: the same take again, from its receipt
        why = run_engine("poster.py", "loop", pdir.name)
    if why:
        return f"no new take of the refused loop: {why}"
    render(slug)
    return "a new take of the refused loop"


NOTED = re.compile(r"^(?:desk|reader|cover loop): (?:fail: )?")


def carry_on(slug, d):
    """a new build request on a post whose last round fixed some slides and left others: what is left is repaired first, then only the
    changed slides are looked at again. It started over instead: a clip, a whole new review and new findings on slides already settled.
    Only when every open finding has someone to repair it now (a fix to this file since, or what one build may buy), and once: the same
    leftovers are never tried a third time → what is taken up, or []"""
    import produce_end
    import recheck
    d = Path(d)
    row = (read(state_file(d)).get("stages") or {}).get("review") or {}
    if current(d).get("stages") or not (d / "carousel.json").is_file() or row.get("status") != "done" or row.get("retry") \
            or row.get("carried") or row.get("second") or not row.get("seen") or not row.get("fixed"):
        return []
    spec = read(d / "carousel.json")
    left = [f for f in row.get("left") or [] if f["slide"] is not None]
    found = [f for f in review_findings(d, spec, recheck.combined_hash(row["seen"])) or []
             if any(x["slide"] == f["slide"] and NOTED.sub("", f["what"])[:40] in x["what"] for x in left)]
    lost = [x for x in blocking(left) if not any(f["slide"] == x["slide"] for f in found)]
    if not blocking(found) or lost or any(f["owner"] not in ("copy", "picture", "animation") for f in blocking(found)):
        return []
    note_start(d, poster_dir(d, spec), cover_of(d, spec), "review", found=found, open_rows=produce_end.failing(slug), seen=row["seen"],
               asked=False, bought=[], carried=True)
    paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": False, "bought": [], "stages": {"review": {"status": "again"}}})
    return lines({"left": found})


def after_failure(slug, stage, d=None):
    """→ {"retry": run the failed stage again, "fixed": [...], "left": [{owner, slide, what}], "asked": a model was called}"""
    import slide_build
    d = Path(d or folder(slug))
    cj = d / "carousel.json"
    row = current(d).get("stages", {}).get(stage)
    if stage not in STAGES or not cj.is_file():
        return None
    again = bool(row) and row.get("status") == "again"
    # a second failed review that wrote the finished words itself: code prints them, no model and no purchase, and one last look follows
    second = bool(row) and (bool(row.get("second")) if again or row.get("status") == "running" else stage == "review" and second_due(d))
    if row and not again and not second and not (row.get("status") == "running" and paid_calls.dead(row)):
        return {"retry": False, "fixed": [], "left": row.get("left") or [finding("engine", f"{stage} failed again after its repair round")],
                "asked": False}
    before = cj.read_text()
    spec = json.loads(before)
    files, note = started(d) if again else ({}, {})
    if again:
        found, open_rows = note["found"], note["open_rows"]
    elif stage == "review":
        found = review_findings(d, spec)
        if found is None:
            return None                         # the reviewer never answered: nothing to repair, the stage reports why
        open_rows = []
    else:
        import produce_end
        open_rows = produce_end.failing(slug)
        found = audit_findings(d, spec) or (loop_findings(poster_dir(d, spec)) if stage == "loop" else [])
        if not found:
            return None                         # a crash or a provider that never delivered, not a defect of the slides
    seen = note["seen"] if again else exported(d)                          # what the failed review looked at (engine/recheck.py)
    fixed, asked = [], False
    cover, pdir = cover_of(d, spec), poster_dir(d, spec)
    saved = Saved(d, pdir, {f: b for f, b in files.items() if pdir in f.parents or f.name == "notes.md"} if again else None)
    if not again:
        got = current(d)
        note_start(d, pdir, cover, stage, found=found, open_rows=open_rows, seen=seen, asked=got.get("asked", False), bought=got.get("bought", []),
                   **({"second": True} if second else {}))
    else:
        paid_calls.write_json(start_dir(d) / "start.json", {**note, **paid_calls.stamp()})      # this run's round now
    mark = {"second": True, "open": len(found)} if second else {"carried": True} if note.get("carried") else {}
    mark["blocked"] = sorted({f["slide"] for f in found if f["slide"]} | set((row or {}).get("blocked") or []))        # by this build's looks so far
    save(d, stage, {"status": "running", **mark, **paid_calls.stamp()})
    if any(f["owner"] == "layout" for f in found):
        fixed += mechanical(slug)
        spec = json.loads(cj.read_text())
    notes = code_fixes(spec, found)
    changed = set(notes)
    fixed += [f"slide {n}: {w}" for n, w in notes.items()]
    per_slide, left = {}, [f for f in found if f["owner"] not in ("copy", "layout", "picture", "animation")]
    pictures, clip = {}, [f for f in found if f["owner"] == "animation"]
    for f in found:
        if f["owner"] == "picture":
            pictures.setdefault(f["slide"], []).append(f)
        if f["owner"] == "copy" and f["slide"] not in notes and on_code_line(spec["slides"][f["slide"] - 1], f):
            left.append(f)
        elif f["owner"] == "copy" and (f["slide"] not in notes or still_wrong(spec, f["slide"], f)):
            per_slide.setdefault(f["slide"], []).append(f)
    for n in [n for n, fs in pictures.items() if n != 1 and stage == "review" and cut_moves(fs) and not spec["slides"][n - 1].get("cutNudge")]:
        spec["slides"][n - 1]["cutNudge"] = 30 * cut_moves(pictures.pop(n))      # in % of the box's height, once: compose.aim
        changed.add(n)
        fixed.append(f"slide {n}: the picture's cut moved, nothing bought")
    cover_done = []                                # what code settled on the cover: open again if the cover has to go back
    if stage == "review" and reviewer_words.on(slug):
        notes, whole = print_reviewer_words(d, spec, per_slide)
        changed |= set(notes)
        fixed += [f"slide {n}: {w}" for n, w in notes.items()]
        per_slide = {n: f for n, f in per_slide.items() if n not in whole}
        if cover and 1 in per_slide and (own := cover_own_words(d, cover["option"])):
            note, why = one_answer(spec, 1, per_slide[1], own, slide_build.facts(slug), cover)
            print("slide 1: the review's own words " + (f"refused ({why})" if why else "printed"))
            if not why:
                changed.add(1)
                fixed.append(f"slide 1: {note}")
                cover_done = per_slide.pop(1)
        if cover and 1 in per_slide and (named := cover_full_name(cover["option"], per_slide[1], slide_build.facts(slug))):
            note, why = one_answer(spec, 1, per_slide[1], named, slide_build.facts(slug), cover)
            print("slide 1: the full company name " + (f"refused ({why})" if why else "written by code"))
            if not why:
                changed.add(1)
                fixed.append(f"slide 1: {note}")
                cover_done = [f for f in per_slide[1] if re.search(r"(?i)\b(?:in full|full (?:company )?name)\b", f["what"])]
                per_slide[1] = [f for f in per_slide[1] if f not in cover_done]
                if not per_slide[1]:
                    del per_slide[1]
    refused_clip = "; ".join(re.sub(r"^(cover loop|desk): (fail: ?)?", "", f["what"], flags=re.I) for f in clip[-1:])
    no_cut = stage == "review" and still_cover.filmed(pdir) and still_cover.next_cut(pdir) is None
    if clip and not (stage == "review" and still_cover.free_left(pdir)) and (no_cut or still_cover.refusals(pdir, refused_clip)) and still_cover.settle(spec, pdir, refused_clip):
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")          # this was the second clip: the still, no third
        fixed.append("slide 1: a still cover, no loop of it passed")
        clip = []
    cut = recut(d, slug, pictures)
    changed |= set(cut)
    fixed += [f"slide {n}: its picture is cut again, nothing is bought" for n in cut]
    pictures = {n: f for n, f in pictures.items() if n not in cut}
    if second:
        # nothing is bought here; what the review wrote no line for still gets the request's one words call, when it has not been used
        left += [f for fs in (*pictures.values(), clip) for f in fs]
        pictures, clip = {}, []
    if per_slide and current(d).get("asked"):
        left += [f for fs in per_slide.values() for f in fs]
    elif per_slide:
        save(d, stage, {"status": "running", **paid_calls.stamp()}, asked=True)      # before it leaves: at most one a request
        asked = True
        try:
            done, refused = copy_fixes(d, spec, per_slide, cover)
        except Exception as exc:  # noqa: BLE001 — no answer: the round ends with what code fixed
            done, refused = {}, {n: f"no answer ({type(exc).__name__})" for n in per_slide}
        changed |= set(done)
        fixed += [f"slide {n}: {w}" for n, w in done.items()]
        left += [{**f, "what": f"{f['what']} [repair refused: {refused[n]}]"} for n, fs in per_slide.items() if n in refused for f in fs]
    if stage == "review" and changed - {1} and reviewer_words.on(slug):           # a look is bought anyway
        told = tidied(spec)
        changed |= set(told)
        fixed += [f"slide {n}: {w}" for n, w in told.items()]
        left = [f for f in left if not told_as_sure(f, spec)]
    recover = 1 in changed
    changed.discard(1)
    if changed:
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    left, renewed = pictures_again(d, slug, stage, pictures, bool(clip) and "clip" in current(d).get("bought", []), left)
    changed |= set(renewed)
    fixed += [f"slide {n}: a new picture" for n in renewed]
    if clip and (blocking(left) or "clip" in current(d).get("bought", [])):
        left, clip = left + [{**f, "what": f["what"] + " [no new clip: " + ("one was made for this build" if not blocking(left) else
                                                                              "other findings are open") + "]"} for f in clip], []
    if clip:
        save(d, stage, {"status": "running", **paid_calls.stamp()}, bought=["clip"])
    if changed:
        spec = json.loads(cj.read_text())
        broke = compose_slides(slug, changed)
        if broke:
            cj.write_text(before)
            compose_slides(slug, changed)
            recover, clip, renewed = False, [], []
            fixed, left = [], [finding("engine", f"compose failed, the repair was taken back: {broke}")] + found
    clips_refused = ""                             # the new take was delivered, judged and refused too (engine/still_cover.py)
    if recover or clip:
        after_slides = cj.read_text()
        plays = spec["slides"][0].get("clip")
        looped = bool(clip) or isinstance(plays, dict) and str(plays.get("src", "")).endswith("/loop.mp4")
        try:
            if recover:
                cover["path"].write_text(json.dumps(cover["spec"], indent=2, ensure_ascii=False) + "\n")
                why = rebuild_cover(slug, pdir, cover["pick"], looped, refused_clip if clip else "")
            else:
                why = new_take(pdir, refused_clip)
        except Exception as exc:  # noqa: BLE001 — half a cover is never kept
            why = f"{type(exc).__name__} {str(exc)[:120]}"
        if why and clip and read(pdir / "loop.json").get("ok") is False:
            clips_refused = "; ".join(f["what"] for f in loop_findings(pdir)) or why
        if why:                                 # the other slides keep their repair, the cover goes back as it was
            saved.back()
            cj.write_text(after_slides)
            fixed = [x for x in fixed if not x.startswith("slide 1: ")]
            left += [{**f, "what": f"{f['what']} [cover put back: {why}]"} for f in (cover_done + per_slide.get(1, []) if recover else []) + clip]
        elif clip:
            fixed.append("slide 1: a new take of the loop")
    retired = False
    if fixed:
        if stage == "review":
            retired = retire_review(d)
        now = render(slug)
        name = [r.lstrip("✗ ").strip() for r in open_rows]
        if any(f["owner"] == "animation" for f in found):
            name.append("Cover motion reviewed")            # the review's own finding, not something the repair opened
        new = [r for r in now if r.lstrip("✗ ").strip() not in name]
        blamed = named_slides(d, new) & changed if not (recover or clip) else set()
        if new and blamed and blamed != changed:       # one slide's fault costs that slide's repair, not the other five (E-173)
            old, spec = json.loads(before), json.loads(cj.read_text())
            for n in blamed:
                spec["slides"][n - 1] = old["slides"][n - 1]
            cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
            if not compose_slides(slug, blamed):
                why = "; ".join(new)[:120]
                now = render(slug)
                new = [r for r in now if r.lstrip("✗ ").strip() not in name]
                if not new:
                    renewed = [n for n in renewed if n not in blamed]
                    fixed = [x for x in fixed if not any(x.startswith(f"slide {n}: ") for n in blamed)]
                    left += [{**f, "what": f"{f['what']} [repair taken back, it opened: {why}]"} for f in found if f["slide"] in blamed]
        if new and recover and not clip and changed:   # the cover alone goes back first: the other slides' repairs stand on their own (E-658)
            old, spec = json.loads(before), json.loads(cj.read_text())
            spec["slides"][0] = old["slides"][0]
            saved.back()
            cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
            why, now = "; ".join(new)[:200], render(slug)
            if not (again_new := [r for r in now if r.lstrip("✗ ").strip() not in name]):
                fixed = [x for x in fixed if not x.startswith("slide 1: ")]
                left += [{**f, "what": f"{f['what']} [cover put back, it opened: {why}]"} for f in found if f["slide"] == 1]
                recover = False
            new = again_new
        if new:                                 # worse than before: the saved words and layout come back
            cj.write_text(before)
            saved.back()
            compose_slides(slug, range(2, len(spec["slides"]) + 1))
            render(slug)
            renewed = []
            fixed, left = [], [finding("engine", f"the repair was taken back, it opened: {'; '.join(new)[:200]}")] + found
        elif stage == "review" and nothing_printed(d, seen):   # every export as it was: a second look would judge the same post again
            cj.write_text(before)                                  # (test 30, midday-2026-12-21-v2: 50k tokens for new findings, E-200)
            saved.back()
            renewed, fixed, left = [], [], [{**f, "what": f"{f['what']} [the new words did not reach the printed slide]"} for f in found]
        else:
            left += [finding("layout" if repair.kind(r.lstrip("✗ ").strip()) == "mechanical" else "engine", f"still open: {r}")
                     for r in now if not any(r.lstrip("✗ ").strip() in f["what"] for f in left)]
    elif not left:
        left = found or [finding("engine", f"{stage} failed and named nothing to repair")]
    if any(x.startswith("slide 1: cover ") for x in fixed):
        keep_stages(d, cover["path"])
    out = {"retry": bool(fixed) and not blocking(left), "fixed": fixed, "left": left, "asked": asked}
    if retired and not out["retry"] and not (recover or clip or renewed) and looks_the_same(json.loads(before), json.loads(cj.read_text())):
        give_back_review(slug, d)               # no second review follows to sign it off again
    save(d, stage, {"status": "done", **mark, **{k: out[k] for k in ("fixed", "left", "asked", "retry")}, "seen": seen, "pictures": renewed,
                    **({"clips_refused": clips_refused} if clips_refused else {})})
    import post_state
    post_state.repaired(d, stage, out)
    shutil.rmtree(start_dir(d), ignore_errors=True)
    return out


def passing(rec):
    import cold_read
    return int(rec.get("score") or 0) >= cold_read.PASS_SCORE


def points(found):
    """how many things are open: the reader's question and the desk's line for it are one"""
    asked = [f["slide"] for f in found if not f["what"].startswith("desk: ")]
    return len(asked) + len([f for f in found if f["what"].startswith("desk: ") and f["slide"] not in asked])


def second_due(d):
    """the review after the round failed too, and its own finished words settle all that still stops the post (the reader's lines stop
    nothing). Again only while each look leaves fewer findings than the one before: test 28 of midday-2026-12-21-v2 ended at score 5,
    desk PASS, with one repeated point open and its new sentence written (E-194). And a slide that two looks of this build have blocked gets a
    third only when a passing score left one point: of 14 saved builds with a third look, three of the five like that were finished by it, and one
    of the nine others; no fourth look finished any. The rupee story paid for four on slide 7, each with a new question (E-591)"""
    row = current(d).get("stages", {}).get("review") or {}
    if not reviewer_words.on(Path(d).name) or not (row.get("status") == "done" and row.get("retry")):
        return False
    spec = read(Path(d) / "carousel.json")                          # a copy: nothing is written here
    found, per_slide = review_findings(d, spec), {}
    if not found or any(f["owner"] != "copy" for f in found) or row.get("second") and len(found) >= row.get("open", len(found) + 1):
        return False
    if {f["slide"] for f in found} & set(row.get("blocked") or []) and (row.get("second") or points(found) > 1 or not passing(read(Path(d) / "cold-read.json"))):
        return False
    for f in found:
        per_slide.setdefault(f["slide"], []).append(f)
    with contextlib.redirect_stdout(io.StringIO()):
        notes, whole = print_reviewer_words(d, spec, per_slide)
    return bool(notes) and not blocking([f for n, fs in per_slide.items() if n not in whole for f in fs])


def same_exports(d, last):
    """the last answer read these very files, all of them"""
    import recheck
    now = exported(d)
    return bool(now) and recheck.combined_hash(now) == last.get("export")


REWRITES = ("repair_round.py", "cover_build.py", "slide_build.py", "clear_copy.py")      # what decides whether new words are written and stay


ASKED = ".open-lines-asked.json"


def take_up(d):
    """a new build request on a post whose last look at these very exports wrote out all that is still open: that answer is used, not a
    whole new review bought (50k tokens, with other findings and another round) → its findings, or []. Also after a first round only: gold
    loans (midday-2026-12-17-v2) had its last line written and refused by a rule fixed since, and no request would print it (E-340)"""
    d = Path(d)
    got = read(state_file(d))
    row = (got.get("stages") or {}).get("review") or {}
    last = read(d / "cold-read.json")
    if current(d).get("stages") or not (reviewer_words.on(d.name) and (row.get("second") or row.get("retry"))) or not (last.get("recheck") or same_exports(d, last)):
        return []
    paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": False, "bought": [],
                                          "stages": {"review": {k: v for k, v in row.items() if k not in ("open", "blocked")}}})        # its own first go
    if second_due(d):
        return [f["what"] for f in review_findings(d, read(d / "carousel.json"))]
    paid_calls.write_json(state_file(d), got)
    # no line written for it, but only words are open: the request's one words call may settle them, about 500 tokens. Once for the same
    # findings and the same engine: gold loans' clearer cover was written, taken back by a fault fixed since, and nothing asked again (E-344)
    found = review_findings(d, read(d / "carousel.json")) or [] if same_exports(d, last) else []
    found = [f for f in found if not told_as_sure(f, read(d / "carousel.json"))]
    import art_direction
    may = {"copy", "picture"} if art_direction.on(art_direction.APPROACHES, d.name) else {"copy"}      # a lost picture has its own limit (picture_limits.py)
    if not found or any(f["owner"] not in may for f in found):
        return []
    import hashlib
    basis = hashlib.sha256(json.dumps([sorted(f["what"] for f in found), *((ROOT / "engine" / n).read_text() for n in REWRITES)]).encode()).hexdigest()
    if read(d / ASKED).get("basis") == basis:
        print("review: the same open lines and the same engine as last time: no words call is asked again")
        return []
    paid_calls.write_json(d / ASKED, {**paid_calls.stamp(), "basis": basis})
    paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": False, "bought": [],
                                          "stages": {}})         # a round of its own
    return [f["what"] for f in found]


def named_slides(d, rows):
    """the slides the audit names under these open rows; empty when a row names none (then nobody knows whose fault it is)"""
    out = set()
    for r in rows:
        if r.lstrip("✗ ").startswith("Follow slide"):      # it names its line, not its number. The review's new last line broke it, nobody was blamed,
            out.add(len(read(Path(d) / "carousel.json").get("slides") or [0]))      # and two pictures just bought went back with it (E-589)
            continue
        line = next((x for x in (Path(d) / "audit.txt").read_text(errors="ignore").splitlines() if x.startswith(r)), "") \
            if (Path(d) / "audit.txt").is_file() else ""
        got = {int(x or y) for x, y in re.findall(r"\bslide (\d+)\b|(?:· |; )(\d+) “", line.split(" · want ")[0])}
        if not got:
            return set()
        out |= got
    return out


def exported(d):
    """{export: its hash}, or {} before the first render"""
    import hashlib
    import cold_read
    try:
        return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in cold_read.exports(Path(d))}
    except (OSError, ValueError):
        return {}


def nothing_printed(d, seen):
    """the round rendered the post and every export is the file the review saw"""
    return bool(seen) and exported(d) == seen


def blocking(left):
    """what is left and still stops the post. The fresh reader's own confusions do not (Archit 2026-12-23, engine/reader_accept.py):
    counted here, one refused rewrite stopped the new clip and the second look at everything that had been fixed (E-146)"""
    return [f for f in left if not str(f.get("what", "")).startswith("reader: ")]


def cut_of(d, n):
    """how far down (or along) slide n's picture is cut on the saved page, or None"""
    page = Path(d) / "build/slides.html"
    m = re.search(rf'id="s{n}"(?:(?!<section).)*?object-position: ?(\d+)% (\d+)%', page.read_text(), re.S) if page.is_file() else None
    return (int(m[1]), int(m[2])) if m else None


def recut(d, slug, pictures):
    """a picture that shows what was ordered and lost it to its cut is cut again before anything is bought: slide 3 of evening-2026-12-30-v2 held the bar and the
    gap, and its strip showed neither (E-659) → the slides whose cut moved. Only for measured orders: a page set again by the same code moves nothing"""
    out = []
    for n in pictures:
        s = (read(Path(d) / "carousel.json").get("slides") or [{}] * n)[n - 1]
        was = cut_of(d, n) if s.get("pictureOrder") else None
        if was and not compose_slides(slug, {n}) and (now := cut_of(d, n)) and max(abs(a - b) for a, b in zip(was, now)) >= 5:
            out.append(n)
    return out


def pictures_again(d, slug, stage, pictures, clip_spent, left):
    """the refused pictures, one new one each → (what is left, the slides that got one)"""
    done = []
    spent = current(d).get("bought", [])
    again = [n for n in pictures if f"picture-{n}" in spent]
    if not pictures or blocking(left) or again or clip_spent:
        note = "one was made for this build" if again and not blocking(left) else "other findings are open"
        return left + [{**f, "what": f"{f['what']} [no new picture: {note}]"} for fs in pictures.values() for f in fs], done
    left = list(left)
    for n, found in sorted(pictures.items()):
        save(d, stage, {"status": "running", **paid_calls.stamp()}, bought=[f"picture-{n}"])
        why = new_picture(slug, n, "; ".join(f["what"] for f in found))
        if why:
            left += [{**f, "what": f"{f['what']} [picture kept: {why}]"} for f in found]
        else:
            done.append(n)
    return left, done


def lines(result):
    return [f"{f['owner']}: " + (f"slide {f['slide']}: " if f.get("slide") else "") + f["what"] for f in result["left"]]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for name, r in read(state_file(folder(sys.argv[1]))).get("stages", {}).items():
        print(f"{name}: {r.get('status')}\n  fixed: " + ("; ".join(r.get("fixed") or []) or "—")
              + "\n  left: " + ("; ".join(lines({"left": r.get("left") or []})) or "—"))
