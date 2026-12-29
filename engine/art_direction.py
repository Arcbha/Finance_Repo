#!/usr/bin/env python3
"""engine/art_direction.py — three creative approaches inside the ONE existing creative call, and what code does with the answer.

Four switches in studio/model-routing.json economics.budget.phases, all off. Off, every caller below gets what it has today, byte for byte
(engine/test_art_direction.py, engine/test_art_direction_off.py). One post at a time: name it in phase_slugs.
  30_creative_approaches   the call sees six readable references instead of every saved picture, answers with an approach for each cover and
                           each inner picture, and gives its orders as data (picture_orders.py). picture_limits.py caps the purchases
  31_inner_settings        a scale, chart, list of steps or type-only slide is drawn by code (inner_slides.py)
                           BEFORE any picture is bought, and a full-page picture gets its page. Needs 30: it reads that answer's lines
  32_cover_placement       the words of the cover stand on calm ground, a box is the last resort (cover_place.py)
  33_attribution           prints where a line makes an authority do more than its fact says (attribution.py). Advisory

No switch adds a model call, a retry or a picture. An order that cannot be used falls back to the picture the plan already has.

    python3 engine/art_direction.py show <slug>            each picture order as it would be bought, the drawn slides, and the estimate
"""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import picture_orders as orders  # noqa: E402

APPROACHES, INNER, PLACE, ATTRIBUTION = "30_creative_approaches", "31_inner_settings", "32_cover_placement", "33_attribution"
WORDS = {"a": ("reference", "hybrid"), "c": ("direction", "hybrid")}          # option a is led by a saved picture, option c by the story

CHOICE = '''- First decide how this news should FEEL to the person it touches, before any object, and put one word in cover_spec "mood": triumph, gain, strain, alarm
  (people's money, jobs or access hurt), inquiry (something hidden or not proven), ruling, contest, accord, wait or explain. "Losses fell" is good news.
  Light, faces, weather, distance and energy of both options serve that feeling, and so does the personality of a reference you use: a festive or funny one
  never carries a loss, a probe or somebody's savings, and a grim one never a routine filing. None of the six fits: say none, and let the story lead.
- "approach" of each option, never the same for both. "reference": one of the six is sent and lends its arrangement, crop and way of making.
  "direction": nothing is sent, your words carry it all. "hybrid": one of the six is sent for materials, colours and light only; subject, view and
  arrangement are yours. Option a is reference or hybrid, option c direction or hybrid. Choose what tells this story best.
- A picture is ordered as data. "shows": the things and where each stands. "relations": 1 to 4 that a person can count or measure in the picture
  ("the ramp is four times as long as the stair is wide", "four cushions, only one of them wine"); an image model cannot follow steep, thin or huge.
  "visible": what must be whole and recognisable. "never": what the picture must not imply, with "so": what stands in the picture to rule it out
  ({"implies": "money already arriving", "so": "a wide band of dry floor lies between every closed door and its basin"}). An order about something
  only asked for, proposed or awaited has at least one. Code adds the space for the words, the colours and "no text".
'''
SHAPE = '''"approach": "reference|direction|hybrid", "art": {"order": {"medium": "…", "view": "…", "shows": "<≤ 60 words>", "relations": ["…"], "visible": ["…"],
        "never": [{"implies": "…", "so": "…"}]}, "ref": ["<one of the six paths, or empty for direction>"], "size": "1280x1600", "position": "50% 50%"},'''
SLIDES = ''' "orders": [{"slide": n, "approach": "…", "at": "upper|lower|full page", "medium": "…", "view": "…", "shows": "<≤ 50 words>", "relations": ["…"], "visible": ["…"],
   "never": [{"implies": "…", "so": "…"}], "teaches": "<what the reader learns that the words do not say>"}],
   one for each slide 2 to 7 that needs a new picture. Its approach: "reference" sends the finished cover for the same world and nearly the same view;
   "hybrid" sends it for materials and light only, from another view at eye level or close; "direction" sends nothing: name the subject, its materials and
   its setting in full. A new medium, or a view from above or far away, is always "direction".
'''


def on(name, slug):
    import post_budget
    return post_budget.phase_on(name, slug)


# ---------------------------------------------------------------- the creative call
def brief(slug, text, sheets, out=None):
    """today's brief and sheets → the brief with six references, three approaches and orders as data. Anything unexpected in today's brief
    keeps today's brief, and says so: a creative call is never lost to this"""
    import artwork_brief as ab
    try:
        got = ab.both(slug, *ab.shortlist.history(slug), out=out, today=(text, sheets))
        if not got["shortlist"]["pictures"]:
            return text, sheets
        new = got["new"][0]
        new = ab.swap(new, "- The two options differ in at ", "least two of", CHOICE + "- The two options differ in at ")
        new = ab.swap(new, '"art": {"prompt"', "\n", SHAPE)
        hint = got["shortlist"].get("mood") or {}
        if hint.get("mood"):
            new = new.replace("- First decide how", f"- The facts' words suggest {hint['mood']}; words are often wrong about this, so judge it yourself.\n- First decide how", 1)
        a, b = new.index("   `SLIDE n: PICTURE |"), new.index("   `SLIDE n: SCALE |")      # pictures are orders; PAGE, a crop of the cover, is refused by a gate
        new = new[:a] + new[b:]
        new = ab.swap(new, "Then one line for each slide 2 to 8, in one of these forms", ", each figure", "Then, only for a slide that needs NO new picture, one line in one of these forms")
        new = ab.swap(new, 'a line `CHECK slide n: …`>"', "}", 'a line `CHECK slide n: …`>",\n' + SLIDES)
        new = new.replace("keys exactly color,\ncover_spec and strategy at the top level", "keys exactly color,\ncover_spec, strategy and orders at the top level")
        # the trial allowed headlines from 80 px (the editor, 28 December, "subject to later validation"); today's "Type ladder" gate refuses them, so
        # until that gate is changed a size it refuses is not offered: the answer would be sent back and paid for twice
        for was, now in (("headline size (80 to 96, or a hero of 118 to 140 for few words)", "headline size (96, or a hero of 118 to 140 for few words)"),
                         ("claim 80 to 96 px (96 where there is room) or ONE hero", "claim 96 px or ONE hero"), ("<80 to 96, or 118 to 140>", "<96, or 118 to 140>")):
            if was not in new:
                raise ValueError(f"no ‘{was[:40]}’")
            new = new.replace(was, now)
        (Path(out or ROOT / "studio/carousels" / slug) / "artwork-shortlist.json").write_text(json.dumps(got["shortlist"], indent=1, ensure_ascii=False) + "\n")
        return new, got["new"][1]
    except (ValueError, OSError, KeyError) as e:
        print(f"art direction: today's brief is sent ({type(e).__name__}: {e})", file=sys.stderr)
        return text, sheets


def empty_side(o):
    """("top"|"bottom", %) of the cover its words need, from the boxes the answer itself placed; None when they stand on both sides"""
    import cover_build as cb
    rows = [cb.box(o[k], k) for k in ("label", "claim", "dek") if isinstance(o.get(k), dict) and (o[k].get("lines") or o[k].get("text"))]
    if not rows:
        return None
    low, high = max(y + h for _, y, _, h in rows), min(y for _, y, _, _ in rows)
    top, foot = round(100 * (low + 40) / cb.H), round(100 * (cb.H - high + 40) / cb.H)
    return ("top", top) if top <= 66 and top <= foot else ("bottom", foot) if foot <= 66 else None


def answer(reply, slug):
    """before the answer is checked: each cover order becomes the prompt the engine buys with. → [what was settled]; nothing here fails an answer
    that today's checks would take, except an order that says nothing"""
    color, done = reply.get("color") if isinstance(reply.get("color"), dict) else {}, []
    used = set()
    for opt in (reply.get("cover_spec") or {}).get("options") or []:
        if not isinstance(opt, dict) or not isinstance((opt.get("art") or {}).get("order"), dict):
            continue
        art, may = opt["art"], WORDS.get(opt.get("id"), orders.APPROACHES)
        wanted = opt.get("approach")
        approach = next((x for x in (wanted, *may) if x in may and x not in used), may[0])
        if not art.get("ref") and approach != "direction":
            approach = "direction"
        if approach == "direction":
            art["ref"] = []
        used.add(approach)
        if approach != wanted:
            done.append(f"{opt.get('id')}: approach {wanted} → {approach}")
        o, notes, lacks = orders.tidy({**art["order"], "approach": approach}, inner=False)
        opt["approach"], art["order"] = approach, o
        if isinstance(opt.get("coverTest"), dict):
            opt["coverTest"]["approach"] = approach        # a story-led cover may say that no saved picture helped (carousel.artwork_problems)
        done += [f"{opt.get('id')}: {x}" for x in notes]
        if "shows" in lacks:
            continue                                   # no prompt: cover_build.problems names it, as it does today
        if lacks:
            done.append(f"{opt.get('id')}: the order has no {', '.join(lacks)}")
        art["prompt"] = orders.text(o, color, ground(color, 1), empty_side(opt))
    return done


def ground(color, n):
    import compose
    try:
        return compose.tokens(color, {}, n)["ground"]
    except (KeyError, TypeError, ValueError, IndexError):
        return None


def keep(slug, reply):
    """after a sound answer is saved: the inner orders beside it, for the art stage"""
    d = ROOT / "studio/carousels" / slug
    got = [o for o in reply.get("orders") or [] if isinstance(o, dict)]
    (d / "picture-orders.json").write_text(json.dumps({"orders": got}, indent=1, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- the inner slides, before a picture is bought
KEPT = ("art", "artRefs", "artSize", "drawn", "pictureOrder", "chromeColors")


def chosen(slug):
    """the cover the slides belong to → (its option, its picture's path or None)"""
    pdir = ROOT / "studio/posters" / f"{slug}-cover"
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    spec, poster = rj(pdir / "cover-spec.json"), rj(pdir / "poster.json")
    pick = poster.get("chosenOption") or spec.get("chosen")
    o = next((x for x in spec.get("options") or [] if x.get("id") == pick), {})
    src = poster.get("seedreamAsset") or poster.get("artworkReference") or (o.get("art") or {}).get("src")
    return o, src if src and (ROOT / src).is_file() else None


def reference_copy(slug, src):
    """the cover's picture as a JPEG no wider than 1280 px: the bought PNG can pass the provider's limit for a reference"""
    from PIL import Image
    out = ROOT / "studio/carousels" / slug / "assets/cover-reference.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.is_file() or out.stat().st_mtime < (ROOT / src).stat().st_mtime:
        im = Image.open(ROOT / src).convert("RGB")
        im.thumbnail((1280, 1600))
        im.save(out, "JPEG", quality=92)
    return out.relative_to(ROOT).as_posix()


def prepare(slug, spec, nums=None):
    """called by slide_build.art before it buys: which slides code draws, and the order of each picture that is left. Runs again on a resumed
    post without changing what is settled: a slide that has its picture or its order keeps it. → [what was done]"""
    d, done = ROOT / "studio/carousels" / slug, []
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    color, slides = rj(d / "color.json"), spec["slides"]
    facts = rj(d / "facts.json").get("facts") or []
    _, cover = chosen(slug)
    drawn = settings(slug, spec, color, facts, cover) if on(INNER, slug) else {}
    for n, g in sorted(drawn.items()):
        s = slides[n - 1]
        if s.get("seedreamAssets") or nums and n not in nums:
            continue
        if g.get("html") and s.get("drawn") != g["job"]:
            s["drawn"] = g["job"]
            s["labels"] = drawn_words(g["html"])          # what the drawing prints is part of the slide's script (gate "Script words only")
            done.append(f"slide {n}: {g['job']} drawn by code, no picture is bought")
        elif g.get("why"):
            done.append(f"slide {n}: {g['job']} not drawn, the planned picture stays: {g['why']}")
    if not on(APPROACHES, slug):
        return done
    for o in rj(d / "picture-orders.json").get("orders") or []:
        n = o.get("slide")
        if not isinstance(n, int) or not 2 <= n < len(slides) or nums and n not in nums:
            continue
        s = slides[n - 1]
        if s.get("drawn") or s.get("seedreamAssets") or s.get("pictureOrder"):
            continue
        o, notes, lacks = orders.tidy(o)
        done += [f"slide {n}: {x}" for x in notes]
        if lacks:
            done.append(f"slide {n}: its order has no {', '.join(lacks)}: the planned picture is bought instead")
            continue
        if o["at"] == "full page" and not on(INNER, slug):
            o["at"] = "upper"
        full = o["at"] == "full page"
        refs = [reference_copy(slug, cover)] if cover and o["approach"] != "direction" else []
        if not refs:
            o["approach"] = "direction"
        s["art"] = orders.text(o, color, ground(color, n), ("top", words_need(s)) if full else None, wide=not full)
        s["artRefs"], s["artSize"], s["pictureOrder"] = refs, orders.PLACES[o["at"]], o
        s["composition"] = {"upper": "top", "lower": "bottom"}.get(o["at"], "top")
        done.append(f"slide {n}: {o['approach']}, {o['at']}")
    waits = open_facts(slides, facts)
    done += [f"slide {n}: its fact is only asked for, proposed or awaited, and its order does not say what the picture must not imply"
             for n in waits if slides[n - 1].get("pictureOrder") and not slides[n - 1]["pictureOrder"]["never"]]
    return done


def words_need(s):
    """% of a full page its words need: heading, dek and body, set by the page builder's own sizes"""
    import slide_build
    n = sum(slide_build.words(s.get(k)) for k in ("heading", "dek", "copy", "bullets", "items", "rows") if s.get(k))
    return min(62, max(44, 30 + round(n * .62)))


def open_facts(slides, facts):
    import attribution
    held = {f.get("id"): f.get("text") or "" for f in facts}
    cites = lambda s: re.findall(r"F\d+", json.dumps(s.get("cite") or ""))  # noqa: E731
    return [n for n, s in enumerate(slides, 1) if any(attribution.undecided(held.get(c, "")) for c in cites(s))]


def settings(slug, spec, color, facts, cover):
    """what inner_slides.py draws for this post's strategy lines → {n: {"job", "html"?, "why"?}}. A page made here before is not a page of its own"""
    import inner_slides
    d = ROOT / "studio/carousels" / slug
    said = d / "cover-strategy.md"
    if not said.is_file():
        return {}
    ours = [n for n, s in enumerate(spec["slides"], 1) if s.get("drawn")]
    # never the cover's own picture: the gate "One picture, one slide" refuses a crop of it (the editor, 14 December), found by the rehearsal of 29 December
    got = inner_slides.plan(said.read_text(), {**spec, "slug": slug}, color, facts, None, d, ours=ours)
    return {n: g for n, g in got.items() if g["job"] not in ("PICTURE", "CLOSE")}


def drawn_words(html):
    """the words a scale, a chart or steps print beside the slide's own, one entry for each block"""
    import html as h
    part = re.search(r"<div data-inner=.*?(?=<div class=\"cz-text\")", html, re.S)
    return [" ".join(h.unescape(x).split()) for x in re.findall(r">([^<>]+)<", part[0]) if x.strip()] if part else []


def pages(slug, spec):
    """the pages code owns, written where compose.py takes a slide's own page from (build/custom-<n>.html). Called whenever carousel.json is
    saved, so a repaired word reaches them. → the slides written"""
    slides = spec.get("slides") or []
    ours = [n for n, s in enumerate(slides, 1) if s.get("drawn") or (s.get("pictureOrder") or {}).get("at") == "full page" and s.get("seedreamAssets")]
    if not ours or not on(INNER, slug):
        return []
    import compose
    import inner_slides
    d = ROOT / "studio/carousels" / slug
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    color, facts = rj(d / "color.json"), rj(d / "facts.json").get("facts") or []
    _, cover = chosen(slug)
    drawn = settings(slug, spec, color, facts, cover) if any(slides[n - 1].get("drawn") for n in ours) else {}
    (d / "build").mkdir(exist_ok=True)
    out = []
    for n in ours:
        s, at = slides[n - 1], d / "build" / f"custom-{n}.html"
        html = (drawn.get(n) or {}).get("html") if s.get("drawn") else inner_slides.full_page(n, slides, color, s["seedreamAssets"][0], d)
        if html:
            at.write_text(html)
            s["chromeColors"] = compose.chrome_colors(s, n, color)
            out.append(n)
        elif not s.get("drawn"):                          # the words do not read on it: the same picture in a band, which every slide has
            at.unlink(missing_ok=True)
            s["pictureOrder"]["at"] = "lower"
            s["composition"] = "bottom"
            print(f"· slide {n}: the words would stand on busy ground: the picture goes in a band under them")
    return out


def settle(o, picture, color, where="50% 50%"):
    """cover_place.settled, written into the option as cover_build.settle does. Its odd sizes (80 to 92 px) are left out: today's "Type ladder"
    gate refuses them, and a gate is not this switch's to move → notes"""
    import cover_place
    got, notes = cover_place.settled(o, picture, color, where, between_sizes=False)
    o.clear()
    o.update(got)
    return notes


def main(argv):
    if len(argv) != 2 or argv[0] != "show":
        print(__doc__); return 2
    slug = argv[1]
    d = ROOT / "studio/carousels" / slug
    spec = copy.deepcopy(json.loads((d / "carousel.json").read_text()))
    for s in spec["slides"][1:]:
        s.pop("seedreamAssets", None)
    import seedream
    print("\n".join(prepare(slug, spec)))
    usd = 0
    for n, s in enumerate(spec["slides"], 1):
        if s.get("pictureOrder"):
            w, h = map(int, s["artSize"].split("x"))
            usd += seedream.estimate(w * h, len(s["artRefs"]), seedream.slide_route({"target": "slide", "name": "x", "slide_number": n})[0])
            print(f"\nslide {n} · {s['artSize']} · {len(s['artRefs'])} reference(s)\n{s['art']}\n" + "\n".join("  check: " + x for x in orders.reviewer(s["pictureOrder"])))
    print(f"\ninner pictures: an estimated ${usd:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
