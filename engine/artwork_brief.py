#!/usr/bin/env python3
"""engine/artwork_brief.py — what the creative call would receive with the six-picture shortlist, beside what it receives today.

OFF BY DEFAULT: engine/art_direction.py asks for it behind switch 30_creative_approaches, and this file calls no model. It takes today's brief from
creative_director.brief and changes four things, so everything else (rules, checks, answer shape, one repair) stays as it is:
  1. six pictures at a readable size take the place of the sheet of every saved picture, and each comes with the reason it was picked
  2. the list of offered paths goes: the six carry their own
  3. option a is led by one of the six, option c by the story; three layouts unused for longest are offered
  4. the strategy, which today is up to 40 lines of notes, becomes one line a slide: what its picture does and teaches

    python3 engine/artwork_brief.py show <slug> [--out DIR]        the new brief and its sheet, for a post folder that has a plan
    python3 engine/artwork_brief.py compare <slug> …               sizes of both, old and new
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import artwork_shortlist as shortlist  # noqa: E402
import artwork_tone  # noqa: E402
import looks  # noqa: E402

SHEET = "artwork-shortlist.jpg"
PRINCIPLE = "The artwork decides HOW this story is shown; the news decides WHAT is shown. Never add a fact, a cause or a subject because a picture suggests it."
OPTIONS = '''- Two options, exactly. Id "a" kind "same-art" is led by ONE of the six: take how it is made (arrangement, crop, light, medium), name what you
  took, and show this story's own subject with it: its concept, composition or technique, never only a colour or a small detail. Id "c" kind "wild" is led by the story: the one thing that changed, in any PIXEL medium
  (photo, archive print, 3D, collage, engraving). Pictures are pixels: never an SVG or code-drawn figure, face, prop or scene.
- The six are for learning: coverTest.artwork.chose is null, the picture may sit in a Seedream art.ref, mode "own", and taste says what it lent.
  Never its subject, its words or its person. If none of the six helps, say so in why and make your own.
- The two options differ in at least two of: where the words stand, headline size (80 to 96, or a hero of 118 to 140 for few words), view (from above, inside,
  very close, far away), medium. A headline above one object on a plain ground is allowed once, never twice.
- A picture claims things too. Show as done only what a fact above says is done: a proposal stays open, a deal awaiting consent stays unfinished, and a
  service is shown working again only when a fact says so. A real, named place is drawn, engraved or built, never given a photographic look.
- Pictures lead: illustration, collage, photograph, archive print, engraving, 3D or a craft, and the two options never share a medium. Large type
  is the exception, for ONE option at most, and only when no picture tells this story as well. An option without "layout" is a picture under its words.
- "layout" may be "scene-labels" (the art, with 1 to 6 "labels": [{"text", "who", "at": [x, y], "size": "s|m|l"}] on points of it, "shape": "disc|tag";
  `who` says whose figure it is, in its fact's words), "word-picture" ("word" of 2 to 7 letters that the claim or dek says, filled with the art) or
  "type-only" (no art; "grounds" and "inks" as color.json tokens, two of each with "split": the claim line the second starts at; "notes": a line each).
- A figure keeps its owner, its direction and its period: rose, fell or this year only when its fact says so.
- "form" of each option, never the same for both: "headline" (no dek, claim 118 to 140; only if no reader is misled without a line, so never for news
  that is not final unless the claim says so) · "context" (a dek of at most 8 words: when, how sure, what next) · "explain" (a dek that says why or what
  it means). A dek never says the claim again in other words. Keep the ground calm where the words stand, 40 px past them on every side.'''
MOVES = ''' Choose the
  picture for the story first, then one simple movement its largest thing really makes; if nothing in it would move, light travelling over it.'''
AGAIN = '''- Inside, slides 2 to 8 are ONE magazine feature. Each visual teaches what its words and the slides before do not (what it is, who it touches, how it works,
  how much, what next) and could belong to no other story: no trading screens, office workers, unrelated buildings or decoration. One artistic identity;
  medium, composition, view, distance and scale are free to change. An object may return to develop the story, never by habit. `echo` names it, or none.'''
SIZES = '''- Type ladder (the audit's gate): label 28 px, dek 44 px, claim 80 to 96 px (96 where there is room) or ONE hero ≥ 118 px, no other. Stacked'''
INNER = ''' "strategy": "<first line: why this picture tells the news. Second line `SERIES: …`: what makes slides 2 to 8 one feature and how they vary. Then one line for each slide 2 to 8, in one of these forms, each figure and its label or date in the words of ONE fact:
   `SLIDE n: PICTURE | full page, upper, lower, left, right or strip | medium, view and distance, what it shows | what the reader learns from it` ·
   `SLIDE n: PAGE | 60% 20% x1.6` (closer on a part of the cover's picture, once) ·
   `SLIDE n: SCALE | label = figure; label = figure` (2 to 4 in one unit: bars cut from the cover's picture) ·
   `SLIDE n: CHART | subject | 5 January 2026 = 26,373; …` (3 to 6 full dates) ·
   `SLIDE n: STEPS | first step; second step; …` (2 to 4: how it works, each in one fact's words) ·
   `SLIDE n: TYPE ONLY` (where a picture would add nothing; most posts need none, never over three) ·
   `SLIDE 8: CLOSE | how the feature ends` (no new picture). Drawn ones only where that IS the point.
   Then, only when a slide says more than its fact, a line `CHECK slide n: …`>"}'''


def swap(text, start, end, new):
    """replace from start up to end, both of which stand exactly once in today's brief. A changed brief is an error here, never a guess"""
    if text.count(start) != 1:
        raise ValueError(f"today's brief has {text.count(start)} × ‘{start[:50]}’: artwork_brief.py needs an update")
    a = text.index(start)
    b = text.find(end, a + len(start))
    if b < 0:
        raise ValueError(f"today's brief has no ‘{end[:50]}’ after ‘{start[:50]}’")
    return text[:a] + new + text[b:]


def six_lines(got, cards=None):
    src, cards = {}, cards or {}
    for p in got["pictures"]:
        img = shortlist.rj(shortlist.BOOKMARKS / p["id"] / "bookmark.json").get("images", ["01.jpg"])[0]
        src[p["id"]] = f"studio/artwork/bm-{p['id']}/{img}"
    return [f"- {k}. {src[p['id']]} · {p['why']}: {p['match']}" + (f" · how it is arranged: {p['how']}" if p.get("how") else "")
            + (f" · feels {' and '.join(cards[p['id']]['tone'])}" if p["id"] in cards else "")
            + (f" · {p['again']}" if p.get("again") else "") for k, p in enumerate(got["pictures"], 1)]


def rewrite(text, got, cards=None):
    """today's brief → the new one"""
    text = swap(text, "taste-sheet.jpg, recent.jpg", ", palette-seeds.jpg", f"{SHEET}, recent.jpg")
    text = swap(text, "  taste-sheet.jpg = ", "\n", f"  {SHEET} = six of the editor's saved pictures, picked for this story; whole pictures, numbered as in the list below,")
    text = swap(text, "EDITOR ARTWORK OFFERED", "\nPALETTE SEEDS",
                "\n".join([PRINCIPLE, "", "SIX REFERENCES (why each was picked; a picture's id is its folder name without bm-):", *six_lines(got, cards), "",
                           "LAYOUTS UNUSED FOR LONGEST (a suggestion for either option): " + " · ".join(got["compositions"]), ""]))
    text = swap(text, "- Two options, exactly", "\n- The cover drives the story", OPTIONS)
    text = swap(text, '     "art": {"src"', '\n     "label"', '     "art": {"prompt": "…", "ref": ["<one of the six paths>"], "size": "1280x1600", "position": "50% 50%"},')
    text = swap(text, '{"mode": "keep|reimagine|own"', ', "language"', '{"mode": "own"')
    text = swap(text, '"chose": "<art.src path or null>"', ', "why"', '"chose": null')
    text = swap(text, '"offered": [<offered ids>], ', '"chose"', "") if '"offered": [<offered ids>], ' in text else text     # the engine fills it (offered_ids)
    # every size and place in the example came back as it stood: 66 of the last 80 saved covers, and all six of the trial, are set at 96
    text = swap(text, '"claim": {"lines": ["…"], "x": 60, "y": 222, "w": 600, "size": 96', ', "ink"', '"claim": {"lines": ["…"], "x": <n>, "y": <n>, "w": <n>, "size": <80 to 96, or 118 to 140>')
    text = swap(text, '"coverTest": {"mode": "own", "language": {"medium": "…"', ', "kept"', '"coverTest": {"mode": "own", "language": {"medium": "…", "view": "…"')
    text = swap(text, '"dek": {"lines": ["…"], "x": 60, "y": 980, "w": 520, "size": 44', ', "ink"', '"form": "headline|context|explain", "dek": {"lines": ["…"], "x": <n>, "y": <n>, "w": <n>, "size": 44')
    text = swap(text, "<taste-sheet picture id>", '"', f"<{SHEET} picture id>")
    text = swap(text, '"took": "<what you took from it>"', "}", '"how": ["concept|composition|technique|detail"], "took": "<what you took from it>"')
    # thirty covers swayed, swelled or tilted, because this advice names cloth and hands and shows back the movements that passed
    text = swap(text, " One simple movement of one\n", " Never things that knock", MOVES)
    text = swap(text, "- The cover's main character or object comes back once, on slide 3,", "\n\n", AGAIN)
    text = swap(text, "- Type ladder (the audit's gate)", "\n  blocks keep", SIZES)
    if "\nCOVER MOVEMENTS THAT PASSED" in text:
        text = swap(text, "\nCOVER MOVEMENTS THAT PASSED", "\nANSWER SHAPE:", "")
    return swap(text, ' "strategy": "', "\n\nEXAMPLE color.json", INNER)


def words_out(x):
    """an example's shape without another post's pictures: hexes, sizes and filter settings stay, sentences go"""
    if isinstance(x, dict):
        return {k: v if k in ("chosen_by", "from", "grade_vf") else words_out(v) for k, v in x.items()}
    if isinstance(x, list):
        return [words_out(v) for v in x]
    return x if not isinstance(x, str) or re.fullmatch(r"#[0-9A-Fa-f]{6}|p\d{4}|rgba\([^)]*\)", x) else "…"


def unaided(text):
    """for a trial: the brief without what earlier posts looked like (Archit, 28 December 2026: "without access to the existing posts'
    picture descriptions or previous visual solutions"). Production keeps these parts; a trial's answer is checked against them afterwards"""
    text = swap(text, ", recent.jpg", ", palette-seeds.jpg", "")
    text = swap(text, "  recent.jpg = ", "palette-seeds.jpg = ", "  ")
    text = swap(text, "FRESHNESS BRIEF:", "House rules", "")
    text = swap(text, "; the\n  last posts' grounds", " Neutrals are free", ".")
    text = swap(text, "- Freshness: nothing", "\n- The cover is a short loop", "- Freshness: nothing a finance page always shows.")
    text = swap(text, " Two paid clips of a kite", " Choose the", "")
    text = swap(text, " (chips against a shutter", ". If the news", "")
    a = text.index("{", text.index("EXAMPLE color.json"))
    return text[:a] + json.dumps(words_out(json.loads(text[a:])), ensure_ascii=False)


def both(slug, history=(), resting=(), out=None, alone=False, today=None, span=False):
    """→ {"old": (text, sheets), "new": (text, sheets), "shortlist": …}. Writes the sheet to out; without one, into the post.
    today: the brief when the caller already has it · span: the six as six ways of showing, each cut to its artwork (switch 37)"""
    import creative_director as cd
    d = ROOT / "studio/carousels" / slug
    text, sheets = today or cd.brief(slug)
    mood, cards = artwork_tone.known(slug), artwork_tone.cards()
    steer = mood if mood["from"] == "plan" else {"mood": ""}      # words alone read an unseen story right about half the time: a hint, never a filter
    got = shortlist.pick(shortlist.catalogue(), slug, shortlist.rj(d / "facts.json").get("facts", []), history, resting, mood=steer, cards=cards,
                         seen=shortlist.planned(shortlist.rj(d / "carousel.json")), span=span)
    if not got["pictures"]:                                  # nothing confirmed to match: the call keeps what it has today
        return {"old": (text, sheets), "new": (text, sheets), "shortlist": got}
    look = looks.offer(shortlist.confirmed(shortlist.rj(d / "facts.json").get("facts", [])))
    sheet = Path(out or d) / SHEET
    sheet.parent.mkdir(parents=True, exist_ok=True)
    shortlist.sheet(got, sheet, whole=not span)
    got["mood"] = mood
    new = rewrite(text, got, cards)
    if look:
        new = swap(new, "LAYOUTS UNUSED FOR LONGEST", "\nPALETTE SEEDS", looks.line(look) + "\n" + new[new.index("LAYOUTS UNUSED FOR LONGEST"):new.index("\nPALETTE SEEDS")])
    seen = [str(sheet) if s.endswith("taste-sheet.jpg") else s for s in sheets if not (alone and s.endswith("recent.jpg"))]
    return {"old": (text, sheets), "new": (unaided(new) if alone else new, seen), "shortlist": got}


def pixels(path, most):
    """width, height and image tokens as sent: creative_director.small_sheets makes a sheet above `most` pixels smaller; a token is about 750 pixels"""
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    k = min(1, (most / (w * h)) ** .5)
    return int(w * k), int(h * k), round(int(w * k) * int(h * k) / 750)


def sizes(pair):
    import creative_director as cd
    out = {}
    for side in ("old", "new"):
        text, sheets = pair[side]
        out[side] = {"characters": len(text), "sheets": {Path(s).name: pixels(s, cd.LEAN_PIXELS) for s in sheets}}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["show", "compare"]); ap.add_argument("slugs", nargs="+"); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    for slug in a.slugs:
        past, resting = shortlist.history(slug)
        pair = both(slug, past, resting, Path(a.out) / slug)
        for side in ("old", "new"):
            (Path(a.out) / slug / f"brief-{side}.txt").write_text(pair[side][0])
        print(pair["new"][0] if a.cmd == "show" else f"{slug}: {json.dumps(sizes(pair))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
