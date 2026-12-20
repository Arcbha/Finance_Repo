#!/usr/bin/env python3
"""slide_fields.py — the engine fills each slide's builder fields, so no model stage plans them (GPT plan P1, O25:
evening-2026-12-19 spent 76 Flash calls on a "plan-fields" stage for layout, medium, palette and chrome colours).

Only EMPTY fields are filled; a field the planner or a builder already set is kept.
  layout        rotation that passes gate "Layout rotation" (≤ 2 slides each, neighbours differ, cover ≠ the last post's),
                chosen from the slide's body block and picture kind
  medium        from the picture plan (`picture.medium` text, else its kind); the whole post is "editor-art" when the cover
                keeps or reimagines the editor's picture (gate "Same artist"); otherwise rebalanced to pass "Medium mix"
  palette       the colorist's per-slide plan (color.json "slides") — copied, never invented (iron gate)
  chromeColors  the colorist's chrome (color.json "chromeColors"), only hexes color.json approves

  python3 engine/slide_fields.py <slug> [--dry]       fill and print what changed + the two gates' verdicts
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))

BY_BLOCK = {
    "numbered": ["stack-top-left", "magazine-columns", "cards-grid", "split-horizontal"],
    "rows": ["stack-top-left", "cards-grid", "magazine-columns", "split-vertical"],
    "bullets": ["split-horizontal", "corner-stack", "stack-top-left", "split-vertical"],
    "para": ["stack-bottom", "corner-stack", "split-vertical", "full-bleed-caption"],
}
BY_KIND = {
    "leader": ["quote-portrait", "split-vertical", "corner-stack"],
    "place": ["full-bleed-caption", "stack-bottom", "corner-stack", "map-callouts"],
    "market": ["split-horizontal", "diagonal", "stack-top-left"],
    "document": ["frame-in-frame", "inset-zoom", "split-vertical"],
    "product": ["annotated-object", "centered-poster", "inset-zoom"],
    "literal": ["stack-bottom", "split-vertical", "inset-zoom"],
    "metaphor": ["stack-bottom", "centered-poster", "corner-stack"],
}
BY_KIND["person"], BY_KIND["object"] = BY_KIND["leader"], BY_KIND["product"]     # the coordinator's picture kinds
COVER = ["centered-poster", "full-bleed-caption", "stack-bottom", "corner-stack", "split-horizontal"]
END = ["centered-poster", "stack-bottom", "corner-stack"]
FALLBACK = ["stack-bottom", "split-vertical", "split-horizontal", "corner-stack", "full-bleed-caption", "stack-top-left",
            "magazine-columns", "inset-zoom", "frame-in-frame", "diagonal", "cards-grid", "annotated-object", "centered-poster",
            "numeral-bleed", "timeline-rail"]          # "statement" (type only) never: every slide carries its own picture
KIND_MEDIUM = {"leader": "photo", "place": "photo", "literal": "photo", "product": "photo", "document": "document",
               "market": "chart", "metaphor": "3d", "person": "photo", "object": "photo"}
REBALANCE = ["collage", "engraving", "3d", "archive", "riso", "texture", "photo"]
NEUTRAL = {"#000000", "#FFFFFF"}


def folder(slug):
    return ROOT / "studio/carousels" / slug


def cover_test(spec):
    s0 = (spec.get("slides") or [{}])[0]
    ct = dict(s0.get("coverTest") or {})
    if s0.get("poster"):
        pj = ROOT / "studio/posters" / s0["poster"] / "poster.json"
        if pj.is_file():
            try:
                ct = {**(json.loads(pj.read_text()).get("coverTest") or {}), **ct}
            except ValueError:
                pass
    cs = ROOT / "studio/posters" / f"{spec.get('slug', '')}-cover" / "cover-spec.json"
    if not ct.get("mode") and cs.is_file():          # the creative director's plan, before the cover is finished
        try:
            opts = json.loads(cs.read_text()).get("options") or []
            ct["mode"] = next((o.get("mode") for o in opts if o.get("id") in ("a", None) and o.get("mode")), None)
        except (ValueError, AttributeError):
            pass
    return ct


def series(spec):
    return cover_test(spec).get("mode") in ("keep", "reimagine")


def block_of(s):
    b = s.get("block")
    if isinstance(b, dict):
        b = b.get("type") or b.get("kind")
    if b in BY_BLOCK:
        return b
    for k in ("items", "rows", "bullets"):
        if s.get(k):
            return {"items": "numbered"}.get(k, k)
    return "para"


def kind_of(s):
    p = s.get("picture")
    return (p.get("kind") if isinstance(p, dict) else None) or ""


def medium_of(s):
    import carousel
    p = s.get("picture") if isinstance(s.get("picture"), dict) else {}
    text = str(p.get("medium") or "").lower().replace("editor art", "editor-art").replace("3-d", "3d")
    hits = sorted((m.start(), name) for name in carousel.MEDIA
                  for m in [re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text)] if m)
    if hits:
        return hits[0][1]
    return KIND_MEDIUM.get(kind_of(s), "photo")


def prev_cover_layout(slug):
    import carousel
    reg = json.loads(carousel.PALETTE_REG.read_text()) if carousel.PALETTE_REG.exists() else {}
    prev = [k for k in reg if not carousel.same_post(k, slug)][-1:]
    if prev:
        pj = ROOT / "studio/carousels" / prev[0] / "carousel.json"
        if pj.is_file():
            return ((json.loads(pj.read_text()).get("slides") or [{}])[0]).get("layout")
    return None


def fill_layouts(slug, slides):
    changed = []
    count = Counter(s["layout"] for s in slides if s.get("layout"))
    banned_cover = prev_cover_layout(slug)
    for i, s in enumerate(slides):
        if s.get("layout"):
            continue
        if i == 0:
            prefs = COVER
        elif s.get("type") == "end" or i == len(slides) - 1:
            prefs = END
        else:
            prefs = BY_KIND.get(kind_of(s), []) + BY_BLOCK[block_of(s)]
        near = {x.get("layout") for x in (slides[i - 1] if i else {}, slides[i + 1] if i + 1 < len(slides) else {})}
        for lay in prefs + FALLBACK:
            if count[lay] >= 2 or lay in near or (i == 0 and lay == banned_cover):
                continue
            if lay == "map-callouts" and kind_of(s) != "place":
                continue
            s["layout"] = lay
            count[lay] += 1
            changed.append((i + 1, "layout", lay))
            break
    return changed


def fill_media(slides, is_series):
    changed, filled = [], []
    for i, s in enumerate(slides):
        if s.get("medium"):
            continue
        s["medium"] = "editor-art" if is_series else medium_of(s)
        filled.append(i)
        changed.append((i + 1, "medium", s["medium"]))
    if is_series or not filled:
        return changed
    import carousel
    for _ in range(len(slides) * 2):            # rebalance only the slides the engine filled, never a leader's photo
        c = Counter(s["medium"] for s in slides)
        over = next((m for m, v in c.items() if v > 4), None)
        if len(c) >= 3 and not over:
            break
        movable = [i for i in filled if kind_of(slides[i]) != "leader" and i != 0 and (over is None or slides[i]["medium"] == over)]
        if not movable:
            break
        i = movable[-1]
        new = next((m for m in REBALANCE if m not in c), None) or next(m for m in REBALANCE if c[m] < 4 and m != slides[i]["medium"])
        slides[i]["medium"] = new
        changed = [x for x in changed if x[0] != i + 1] + [(i + 1, "medium", new)]
        filled.remove(i)
    return changed


def fill_colours(d, slides):
    cj = d / "color.json"
    if not cj.is_file():
        return []
    c = json.loads(cj.read_text())
    plan = c.get("slides") or {}
    approved = {h.upper() for h in c.get("approved") or []}
    cc = c.get("chromeColors") or {}
    changed = []
    for i, s in enumerate(slides, 1):
        if i == 1 and s.get("poster"):
            continue                                  # the cover's colours are its poster's
        pal = (plan.get(str(i)) or {}).get("palette")
        if not s.get("palette") and isinstance(pal, dict) and pal.get("ground"):
            s["palette"] = {k: pal[k] for k in ("ground", "accent") if pal.get(k)}
            changed.append((i, "palette", s["palette"]))
        if not s.get("chromeColors") and cc and approved:
            want = {"wm": cc.get("wm") or cc.get("wordmark"), "swipe": cc.get("swipe"),
                    "brand": cc.get("brand") or (s.get("palette") or {}).get("accent")}
            got = {k: v for k, v in want.items() if isinstance(v, str) and v.upper() in approved | NEUTRAL}
            if got:
                s["chromeColors"] = got
                changed.append((i, "chromeColors", got))
    return changed


def fill(slug, write=True, d=None):
    """fill the empty builder fields of studio/carousels/<slug>/carousel.json → (changes, layout problems, medium problems)"""
    import carousel
    d = Path(d) if d else folder(slug)
    cj = d / "carousel.json"
    if not cj.is_file():
        return [], ["no carousel.json"], []
    spec = json.loads(cj.read_text())
    spec.setdefault("slug", slug)
    slides = spec.get("slides") or []
    ser = series(spec)
    changes = fill_layouts(slug, slides) + fill_media(slides, ser) + fill_colours(d, slides)
    if write and changes:
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    lp, _ = carousel.layout_problems(slug, slides)
    mp, _ = carousel.medium_problems(slides, ser, True)
    return changes, lp, mp


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--dry", action="store_true", help="print, write nothing")
    a = ap.parse_args()
    changes, lp, mp = fill(a.slug, write=not a.dry)
    for n, k, v in changes:
        print(f"slide {n}: {k} = {json.dumps(v, ensure_ascii=False)}")
    print(f"{len(changes)} field(s) filled{' (dry)' if a.dry else ''} · Layout rotation {'PASS' if not lp else 'FAIL: ' + '; '.join(lp)}"
          f" · Medium mix {'PASS' if not mp else 'FAIL: ' + '; '.join(mp)}")
    sys.exit(1 if lp or mp else 0)


if __name__ == "__main__":
    main()
