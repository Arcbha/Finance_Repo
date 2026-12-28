#!/usr/bin/env python3
"""engine/artwork_brief.py — what the creative call would receive with the six-picture shortlist, beside what it receives today.

OFF BY DEFAULT AND NEVER SENT: nothing in the engine calls this file and this file calls no model. It takes today's brief from
creative_director.brief and changes four things, so everything else (rules, checks, answer shape, one repair) stays as it is:
  1. six pictures at a readable size take the place of the sheet of every saved picture, and each comes with the reason it was picked
  2. the list of offered paths goes: the six carry their own
  3. option a is led by one of the six, option c by the story; three layouts unused for longest are offered
  4. the strategy, which today is up to 40 lines of notes, becomes one line a slide: what its picture does

    python3 engine/artwork_brief.py show <slug> [--out DIR]        the new brief and its sheet, for a post folder that has a plan
    python3 engine/artwork_brief.py compare <slug> …               sizes of both, old and new
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import artwork_shortlist as shortlist  # noqa: E402

SHEET = "artwork-shortlist.jpg"
PRINCIPLE = "The artwork decides HOW this story is shown; the news decides WHAT is shown. Never add a fact, a cause or a subject because a picture suggests it."
OPTIONS = '''- Two options, exactly. Id "a" kind "same-art" is led by ONE of the six: take how it is made (arrangement, crop, light, medium), name what you
  took, and show this story's own subject with it. Id "c" kind "wild" is led by the story: the one thing that changed, in any PIXEL medium
  (photo, archive print, 3D, collage, engraving). Pictures are pixels: never an SVG or code-drawn figure, face, prop or scene.
- The six are for learning: coverTest.artwork.chose is null, the picture may sit in a Seedream art.ref, mode "own", and taste says what it lent.
  Never its subject, its words or its person. If none of the six helps, say so in why and make your own.
- The two options differ in arrangement, not only in subject. A headline above one object on a plain ground is allowed once, never twice.
- Pictures lead: illustration, collage, photograph, archive print, engraving, 3D or a craft, and the two options never share a medium. Large type
  is the exception, for ONE option at most, and only when no picture tells this story as well. An option without "layout" is a picture under its words.
- "layout" may be "scene-labels" (the art, with 1 to 6 "labels": [{"text", "who", "at": [x, y], "size": "s|m|l"}] on points of it, "shape": "disc|tag";
  `who` says whose figure it is, in its fact's words), "word-picture" ("word" of 2 to 7 letters that the claim or dek says, filled with the art) or
  "type-only" (no art; "grounds" and "inks" as color.json tokens, two of each with "split": the claim line the second starts at; "notes": a line each).
- A figure keeps its owner, its direction and its period: rose, fell or this year only when its fact says so.'''
MOVES = ''' Choose the
  picture for the story first, then one simple movement its largest thing really makes; if nothing in it would move, light travelling over it.'''
AGAIN = '''- The cover's object may act again inside, in another pose, angle or job. No slide shows the cover's picture as it was. `echo` is what it does on
  the slide where it matters most.'''
INNER = ''' "strategy": "<first line: why this picture tells the news. Then one line for each slide 2 to 7, in one of these forms, each figure
   and its label or date in the words of ONE fact:
   `SLIDE n: PICTURE | the medium, what it shows and its job` (the usual form; vary the medium, let the cover's object act again where it helps, never only
   a building, an office or a screen) · `SLIDE n: PAGE | 60% 20% x1.6` (closer on a part of the cover's picture, once) ·
   `SLIDE n: SCALE | label = figure; label = figure` (2 to 4 in one unit: bars cut from the cover's picture) ·
   `SLIDE n: CHART | subject | 5 January 2026 = 26,373; …` (3 to 6 full dates) · `SLIDE n: TYPE ONLY` (only where a picture would add nothing;
   most posts need none or one, never more than three). SCALE or CHART only where the comparison IS the point.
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


def six_lines(got, rows=None):
    src = {}
    for p in got["pictures"]:
        img = shortlist.rj(shortlist.BOOKMARKS / p["id"] / "bookmark.json").get("images", ["01.jpg"])[0]
        src[p["id"]] = f"studio/artwork/bm-{p['id']}/{img}"
    return [f"- {k}. {src[p['id']]} · {p['why']}: {p['match']}" + (f" · how it is arranged: {p['how']}" if p.get("how") else "")
            + (f" · {p['again']}" if p.get("again") else "") for k, p in enumerate(got["pictures"], 1)]


def planned(slides):
    """the planner's pictures for the inner slides, which today's brief leaves out"""
    return [f"{i}. {p['subject']}" for i, s in enumerate(slides, 1) if 1 < i < len(slides) and (p := s.get("picture") or {}).get("subject")]


def rewrite(text, got, slides):
    """today's brief → the new one"""
    text = swap(text, "taste-sheet.jpg, recent.jpg", ", palette-seeds.jpg", f"{SHEET}, recent.jpg")
    text = swap(text, "  taste-sheet.jpg = ", "\n", f"  {SHEET} = six of the editor's saved pictures, picked for this story; whole pictures, numbered as in the list below,")
    text = swap(text, "EDITOR ARTWORK OFFERED", "\nPALETTE SEEDS",
                "\n".join([PRINCIPLE, "", "SIX REFERENCES (why each was picked; a picture's id is its folder name without bm-):", *six_lines(got), "",
                           "LAYOUTS UNUSED FOR LONGEST (a suggestion for either option): " + " · ".join(got["compositions"]),
                           *(["", "PICTURES PLANNED FOR THE INNER SLIDES:", *p] if (p := planned(slides)) else []), ""]))
    text = swap(text, "- Two options, exactly", "\n- The cover drives the story", OPTIONS)
    text = swap(text, '     "art": {"src"', '\n     "label"', '     "art": {"prompt": "…", "ref": ["<one of the six paths>"], "size": "1280x1600", "position": "50% 50%"},')
    text = swap(text, '{"mode": "keep|reimagine|own"', ', "language"', '{"mode": "own"')
    text = swap(text, '"chose": "<art.src path or null>"', ', "why"', '"chose": null')
    text = swap(text, '"offered": [<offered ids>], ', '"chose"', "") if '"offered": [<offered ids>], ' in text else text     # the engine fills it (offered_ids)
    text = swap(text, "<taste-sheet picture id>", '"', f"<{SHEET} picture id>")
    # thirty covers swayed, swelled or tilted, because this advice names cloth and hands and shows back the movements that passed
    text = swap(text, " One simple movement of one\n", " Never things that knock", MOVES)
    text = swap(text, "- The cover's main character or object comes back once, on slide 3,", "\n\n", AGAIN)
    if "\nCOVER MOVEMENTS THAT PASSED" in text:
        text = swap(text, "\nCOVER MOVEMENTS THAT PASSED", "\nANSWER SHAPE:", "")
    return swap(text, ' "strategy": "', "\n\nEXAMPLE color.json", INNER)


def both(slug, history=(), resting=(), out=None):
    """→ {"old": (text, sheets), "new": (text, sheets), "shortlist": …}. Writes the sheet to out, never into the post"""
    import creative_director as cd
    d = ROOT / "studio/carousels" / slug
    text, sheets = cd.brief(slug)
    got = shortlist.pick(shortlist.catalogue(), slug, shortlist.rj(d / "facts.json").get("facts", []), history, resting)
    if not got["pictures"]:                                  # nothing confirmed to match: the call keeps what it has today
        return {"old": (text, sheets), "new": (text, sheets), "shortlist": got}
    sheet = Path(out or d) / SHEET
    sheet.parent.mkdir(parents=True, exist_ok=True)
    shortlist.sheet(got, sheet)
    new = rewrite(text, got, shortlist.rj(d / "carousel.json").get("slides") or [])
    return {"old": (text, sheets), "new": (new, [str(sheet) if s.endswith("taste-sheet.jpg") else s for s in sheets]), "shortlist": got}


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
