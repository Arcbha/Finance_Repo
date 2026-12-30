#!/usr/bin/env python3
"""slide_fields.py — the engine fills each slide's builder fields, so no model stage plans them (GPT plan P1, O25:
evening-2026-12-19 spent 76 Flash calls on a "plan-fields" stage for layout, medium, palette and chrome colours).

Only EMPTY fields are filled; a field the planner or a builder already set is kept.
  layout        rotation that passes gate "Layout rotation" (≤ 2 slides each, neighbours differ, cover ≠ the last post's),
                chosen from the slide's body block and picture kind
  medium        from the picture plan (`picture.medium` text, else its kind); the whole post is "editor-art" when the cover
                keeps or reimagines the editor's picture (gate "Same artist"); otherwise rebalanced to pass "Medium mix"
  palette       the colorist's per-slide plan (color.json "slides") — copied, never invented (iron gate)
  slot, textOn  slide 3 is always `signature-follow`, its words on compose.py's own plate (gate "Follow on slide 3")
  cta           the end slide's second line, from the plan's dek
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


def named_medium(s):
    """the medium the picture plan names in words ("editor-art series (Seedream…)", "real photo"), else None"""
    import carousel
    p = s.get("picture") if isinstance(s.get("picture"), dict) else {}
    text = str(p.get("medium") or "").lower().replace("editor art", "editor-art").replace("3-d", "3d")
    hits = sorted((m.start(), name) for name in carousel.MEDIA
                  for m in [re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text)] if m)
    return hits[0][1] if hits else None


def medium_of(s):
    return named_medium(s) or KIND_MEDIUM.get(kind_of(s), "photo")


def prev_cover_layout(slug):
    import carousel
    reg = json.loads(carousel.PALETTE_REG.read_text()) if carousel.PALETTE_REG.exists() else {}
    prev = carousel.before(slug, reg)[-1:]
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
            # the cover's object comes back whole on slide 3, never in this layout's 300 px strip: PhonePe's filled phone, right in the
            # picture, showed as a red pane with fingers behind it, and the reader and the desk both stopped there (E-480)
            if lay == "statement" and i == 2:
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
        named = named_medium(s)
        if is_series:      # a real leader's face is a photograph (E-097): labelled so, never relabelled to pass "Same artist"
            s["medium"] = named or ("photo" if kind_of(s) in ("leader", "person") else "editor-art")
        else:
            s["medium"] = medium_of(s)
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


def plan_palette(c, i):
    """the colorist's plan for slide i in either shape ({"palette": {ground, accent}} or {ground, type, accent}) → (palette, ink)"""
    p = (c.get("slides") or {}).get(str(i)) or {}
    pal = p.get("palette") if isinstance(p.get("palette"), dict) else {}
    g = pal.get("ground") or p.get("ground")
    g = g[0] if isinstance(g, list) and g else g
    if not isinstance(g, str) or not g.startswith("#"):
        return None, None
    acc = pal.get("accent") or p.get("accent") or c.get("accent_text") or c.get("accent")
    acc = acc if isinstance(acc, str) and acc.startswith("#") else None
    ink = p.get("type") if isinstance(p.get("type"), str) else None
    return {"ground": g, **({"accent": acc} if acc else {})}, ink


def light_grounds(c):
    g = c.get("ground")
    return [x for x in (g if isinstance(g, list) else [g]) if isinstance(x, str) and x.startswith("#")]


def safe_ground(slug, c, g):
    """a planned ground the earth/noir gate refuses (the colorist's plan said paper F5F1E4; builders swapped it by hand) →
    the nearest of the colorist's own approved grounds that passes; else the plan's"""
    import carousel
    try:
        if carousel.created_of(slug, carousel._preview_idx(), None) < carousel.NO_EARTH_NOIR_SINCE:
            return g
    except Exception:
        pass
    fam = carousel.ground_family(g)
    if not (fam["earth"] or fam["noir"]):
        return g
    fine = [x for x in light_grounds(c) + sorted(c.get("approved") or []) if isinstance(x, str) and x.startswith("#")
            and not (carousel.ground_family(x)["earth"] or carousel.ground_family(x)["noir"])]
    ok = [x for x in fine if carousel.ground_family(x)["dark"] == fam["dark"]]
    import art_direction
    if not ok and art_direction.is_open(slug):        # no approved ground as deep passes: the nearest that does, before the pictures are bought; the slide's inks are chosen for it (E-643)
        ok = fine
    return min(ok, key=lambda x: carousel.delta_e(x, g)) if ok else g


def drop_old_colours(c, slides):
    """a slide colour today's palette never approved belongs to an earlier palette: it goes, so the new one fills the slide. A new
    creative call on a saved post left all eight slides in the old colours and the colour gate stopped the render, after the
    pictures were bought (rehearsal 2026-12-23)"""
    import color_gate
    ok = color_gate.colours(json.dumps({k: v for k, v in c.items() if k not in color_gate.PROSE}))
    changed = []
    for i, s in enumerate(slides, 1):
        for k in ("palette", "chromeColors", "ink"):
            old = [h for h in color_gate.colours(json.dumps(s.get(k))) if h not in ok and not color_gate.neutral(h)] if s.get(k) else []
            if old:
                s.pop(k)
                if k == "chromeColors":
                    s.pop("chromeBy", None)
                changed.append((i, k, f"dropped: {', '.join(sorted(old))} is not in color.json"))
    return changed


def fill_colours(d, slides, slug=""):
    cj = d / "color.json"
    if not cj.is_file():
        return []
    c = json.loads(cj.read_text())
    changed = drop_old_colours(c, slides)
    for i, s in enumerate(slides, 1):
        if i == 1 and s.get("poster"):
            continue                                  # the cover's colours are its poster's
        pal, ink = plan_palette(c, i)
        if not s.get("palette") and pal:
            pal["ground"] = safe_ground(slug, c, pal["ground"])
            s["palette"] = pal
            changed.append((i, "palette", s["palette"]))
        if ink and not s.get("ink"):
            s["_ink"] = ink                            # the plan's type colour: chrome tries it first (not saved)
    return changed


REGIONS = {"wm": (58, 46, 380, 110), "swipe": (860, 1242, 1036, 1310)}   # x0, y0, x1, y1 at 1080×1350: the chrome boxes (.wm 28 px at the top-left, the .foot row at y 1256) + the gate's 14 px ring

CENTRE = (379, 46, 701, 110)        # the wordmark in the middle of the header band, its ring with it (E-609)


def chrome_boxes(s):
    """where this slide's wordmark and Swipe stand"""
    return {**REGIONS, "wm": CENTRE} if s.get("wmAt") == "centre" else REGIONS


def centre_wordmark(s, im, pool):
    """art at the cover's upper left leaves no ink that reads under the wordmark: a palm trunk ran through it at 1.8:1, and no picture could go
    down (evening-2026-12-27-v2, E-609). It stands in the middle of the band when an ink reads well there → True"""
    best = lambda box: max(p10(h, im[box[1]:box[3], box[0]:box[2]].reshape(-1, 3)) for h in pool)  # noqa: E731
    if best(REGIONS["wm"]) >= 3.2 or best(CENTRE) < 4.5:
        return False
    s["wmAt"] = "centre"
    return True


def _lum(rgb):
    import numpy as np
    a = np.asarray(rgb, dtype=float) / 255.0
    a = np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def _hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[k:k + 2], 16) for k in (0, 2, 4)]


def p10(ink, px):
    """10th-percentile contrast of an ink against the pixels (as the "Header contrast (pixels)" gate measures it)"""
    import numpy as np
    lt, bg = float(_lum(_hex_rgb(ink))), _lum(px)
    return float(np.percentile((np.maximum(lt, bg) + 0.05) / (np.minimum(lt, bg) + 0.05), 10))


def picture_of(s):
    """the slide's own finished picture, when it exists (a built clip slide, the cover's poster), else None"""
    if s.get("poster"):
        f = ROOT / "studio/posters" / s["poster"] / "poster.png"
        return f if f.is_file() else None
    src = s.get("src")
    f = ROOT / src if isinstance(src, str) else None
    return f if f and f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") else None


def fill_chrome(d, slides, slug=""):
    """chromeColors {wm, brand, swipe, wmBg, swipeBg} for every slide without them, chosen on the pixels the wordmark and Swipe
    sit on (the slide's picture, else its planned ground): the plan's ink first, then the colorist's other approved hexes,
    then black/white — the first that reads ≥ 4.5:1 at the 10th percentile, else the best. Backgrounds snap to the nearest
    approved colour (the text-contrast gate reads them). Never a hex color.json does not approve."""
    import numpy as np
    from PIL import Image
    import carousel
    cj = d / "color.json"
    c = json.loads(cj.read_text()) if cj.is_file() else {}
    hexes = lambda xs: [h.upper() for h in xs or [] if isinstance(h, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", h)]
    approved = hexes(c.get("approved"))
    for s in slides[:1]:
        if s.get("poster"):
            pc = ROOT / "studio/posters" / s["poster"] / "color.json"
            if pc.is_file():
                approved += hexes(json.loads(pc.read_text()).get("approved"))
    approved = list(dict.fromkeys(approved))
    if not approved:
        return []
    cc = c.get("chromeColors") or {}
    pref = hexes([cc.get("wordmark"), cc.get("wm"), c.get("type"), cc.get("swipe")])
    changed = []
    for i, s in enumerate(slides, 1):
        ink0 = s.pop("_ink", None)
        if s.get("chromeColors"):
            continue
        pic = picture_of(s)
        g = (s.get("palette") or {}).get("ground")
        if pic is not None:
            im = np.asarray(Image.open(pic).convert("RGB").resize((1080, 1350)), dtype=float)
        elif isinstance(g, str) and g.startswith("#"):
            im = np.ones((1350, 1080, 3)) * np.array(_hex_rgb(g), dtype=float)
        else:
            continue
        out = {}
        s.pop("wmAt", None)
        if i == 1 and pic is not None:
            centre_wordmark(s, im, approved + ["#000000", "#FFFFFF"])
        boxes = chrome_boxes(s)
        for part, (x0, y0, x1, y1) in boxes.items():
            px = im[y0:y1, x0:x1].reshape(-1, 3)
            cands = list(dict.fromkeys(hexes([ink0]) + pref + approved + ["#000000", "#FFFFFF"]))
            med = "#%02X%02X%02X" % tuple(int(v) for v in np.median(px, axis=0))
            near = sorted(approved + ["#000000", "#FFFFFF"], key=lambda h: carousel.delta_e(h, med))
            bgs = [near[0]] + [h for h in near[1:] if carousel.delta_e(h, med) <= 30]   # colours that honestly describe the pixels (gold leaf ≈ the gold token at ΔE 25)
            # both gates: "Header contrast (pixels)" ≥ 3:1 at p10 and "Text contrast" ≥ 4.5:1 on the declared background
            score = lambda h, b: min(p10(h, px) / 3.0, carousel.contrast(carousel.hex_rgb(h), carousel.hex_rgb(b)) / 4.5)
            pairs = [(h, b) for h in cands for b in bgs]
            best = next((x for x in pairs if score(*x) >= 1.5), None) or next((x for x in pairs if score(*x) >= 1), None) \
                or max(pairs, key=lambda x: score(*x))
            out[part], out[part + "Bg"] = best
        acc = (s.get("palette") or {}).get("accent")
        px = im[boxes["wm"][1]:boxes["wm"][3], boxes["wm"][0]:boxes["wm"][2]].reshape(-1, 3)
        brand = acc if isinstance(acc, str) and acc.upper() in approved and p10(acc, px) >= 4.5 else out["wm"]
        s["chromeColors"] = {"wm": out["wm"], "brand": brand.upper(), "swipe": out["swipe"],
                             "wmBg": out["wmBg"], "swipeBg": out["swipeBg"]}
        if i == 1 and pic is not None and p10(out["swipe"], im[REGIONS["swipe"][1]:REGIONS["swipe"][3], REGIONS["swipe"][0]:REGIONS["swipe"][2]].reshape(-1, 3)) < 3:
            s["swipe"] = False                                    # no ink reads on a crowded foot and a box is refused there (E-399)
        s["chromeBy"] = "engine" + ("-pixels" if pic is not None else "-ground")
        changed.append((i, "chromeColors", s["chromeColors"]))
    return changed


def refresh_chrome(d, slides, slug=""):
    """before a render: chrome the engine chose on the planned ground is measured again on the slide's finished picture"""
    redo = [s for s in slides if s.get("chromeBy") == "engine-ground" and picture_of(s) is not None]
    for s in redo:
        s.pop("chromeColors", None)
        s.pop("chromeBy", None)
    return fill_chrome(d, slides, slug) if redo else []


def fill_follow3(slides):
    """what gate "Follow on slide 3" reads and no controller stage wrote (rehearsal 2026-12-23, a brand-new post): the slot, and
    how its words stay readable — compose.py sets every slide's words on a plate of the slide's own ground, beside the picture"""
    changed = []
    if len(slides) >= 5 and slides[2].get("type") != "end":
        for k, v in (("slot", "signature-follow"), ("textOn", "plate")):
            if not slides[2].get(k):
                slides[2][k] = v
                changed.append((3, k, v))
    return changed


def fill_end(spec):
    """the solo follow slide's second line is `cta` (compose.py prints it, gate "Follow slide" reads it), but the plan writes a
    `dek`: a brand-new post printed one line only, and the test post kept a gold-loan story's (rehearsal 2026-12-23)"""
    last = (spec.get("slides") or [{}])[-1]
    dek = str(last.get("dek") or "").strip()
    if spec.get("plannedBy") != "editorial-coordinator" or last.get("type") != "end" or not dek or last.get("cta") == dek:
        return []
    last["cta"] = dek
    return [(len(spec["slides"]), "cta", dek)]


ECHO = " The picture's main subject is "              # briefs written before E-201 ended with it
BEHIND = " Behind it, small and out of focus: "


def echo_art(art, echo):
    """slide 3's brief with the cover's object first. "Tall view of a grand bank building … The picture's main subject is the mitt" got the
    building, and a sliver of the mitt at the cut edge (premarket-2026-12-24, E-201)"""
    scene = str(art).split(ECHO)[0].split(BEHIND)[-1].split(" No text, no letters")[0].strip().rstrip(".")
    return (f"Close view of {echo['element']}: {echo['s3'].rstrip('.')}. It is the one large subject, whole and in the middle of the frame, with empty "
            f"space on every side and nothing cut off.{BEHIND}{scene}. No text, no letters, no logos.")


def cover_echo(spec, option, picture=""):
    """slide 3 brings the cover's character back in a new pose (COVER-PLAYBOOK §9): `coverEcho`, the follow line's carrier and
    slide 3's art brief, from the chosen cover option. The creative call answers `echo` {element, s3}; without it the option's own
    title stands in. Written new for every pick, so an older story's echo never stays (the test post kept a gold bar). picture: the
    cover's picture, a reference for slide 3's so the character is the same one. → True when slide 3 changed"""
    slides = spec.get("slides") or []
    if len(slides) < 5 or slides[2].get("type") == "end":
        return False
    s3, e = slides[2], option.get("echo") if isinstance(option.get("echo"), dict) else {}
    before = json.dumps(s3, sort_keys=True)
    say = lambda x: " ".join(str(x or "").split()).rstrip(" .;,")  # noqa: E731
    shown = say(option.get("alt") or option.get("idea") or option.get("title"))
    element = say(e.get("element")) or say(option.get("title")) or shown[:60]
    point = say(s3.get("heading") or s3.get("title"))
    new = say(e.get("s3")) or f"seen close up from a low side angle, still and alone, for the slide's point: {point}"
    last = str((s3.get("coverEcho") or {}).get("element") or "")
    if last and last != element:                     # another cover: the old one's object went on to the review and came back as a finding (E-455)
        s3.pop("seedreamAssets", None)
    s3["coverEcho"] = {"element": element, "cover": shown, "s3": new, "context": point}
    s3["followCarrier"] = f"{element}: {new}"       # this post's own words: one fixed sentence "echoed" the last post's at the render
    for k in ("followStyle", "followPointer", "followArrow", "followArrowTip"):   # an older story's follow form
        s3.pop(k, None)
    if s3.get("art"):
        s3["art"] = echo_art(s3["art"], s3["coverEcho"])
        s3["artRefs"] = [picture] if picture else []
    return json.dumps(s3, sort_keys=True) != before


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
    changes = fill_follow3(slides) + fill_end(spec) + fill_layouts(slug, slides) + fill_media(slides, ser) + fill_colours(d, slides, slug) + fill_chrome(d, slides, slug)
    spec["engineFields"] = True             # carousel.py measures chrome again on the built slides (fill_chrome) before it renders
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
