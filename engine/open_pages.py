#!/usr/bin/env python3
"""engine/open_pages.py — more ways to set an inner slide than a picture above or below its words.

OFF BY DEFAULT: engine/art_direction.py asks for it behind switch 37_open_direction. No model is called and nothing is bought here.
19 of the 24 inner slides of the four trial posts of 29 and 30 December 2026 were one picture band and one block of words, and three were the same two
bars, whatever they had to say (E-639). The creative call names a page for each slide because of what the slide has to do; code sets it:

  bleed      the picture is the page; the words stand in its calm part, at the head or the foot, in the ink that reads there
  rail       a tall, tightly cropped picture beside a narrow column of words: a person, a tower, one detail
  between    heading, picture, then the explanation: the picture is the pause between the claim and its reason
  document   the slide's lines as the clauses of a sheet of paper that runs off the page: rules, terms, what a filing says. No picture
  numeral    the heading's own figure as large as the page allows. No picture
  data       the figures ARE the page: a part inside its whole, or columns that stand on the page's edge. From a SCALE line, checked against the facts

A page prints the slide's own words, once each, in their own order. What does not fit is refused with a reason, and the slide keeps the band every slide
has. Nothing here counts or rotates pages: two slides may use the same one when both need it."""
import html
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import compose  # noqa: E402
import word_parity  # noqa: E402

PICTURE = {"bleed": "1280x1600", "rail": "1152x2048", "between": "2048x1152"}          # the pages that need a picture, and its size
NONE = ("document", "numeral")
PAGES = (*PICTURE, *NONE, "data")
AS = {"document": ("lines", "slips"), "numeral": ("field",), "columns": ("laid",)}                 # another setting of the same page, for one that would stand as a recent post's does (art_direction.turn_scales)
COLUMN = 540                                                                           # px of words beside a rail
FIGURE = re.compile(r"(?:about |nearly |over )?(?:[₹$€£]\s?)?\d[\d,]*(?:\.\d+)?(?:\s?(?:%|per cent|percent|trillion|billion|million|lakh crore|crore|lakh))?(?!\w)")
wide = lambda text, px, weight: compose.text_px(text, px, weight) or len(text) * px * .56  # noqa: E731


def lines(text, px, width, weight=400):
    out = [""]
    for w in str(text).replace("*", "").split():
        joined = f"{out[-1]} {w}".strip()
        out = out[:-1] + [joined] if not out[-1] or wide(joined, px, weight) <= width else out + [w]
    return out


def body_words(s):
    kind = s.get("block")
    got = s.get({"para": "copy", "bullets": "bullets", "numbered": "items", "rows": "rows"}.get(kind, "")) or []
    if kind == "para":
        return [" ".join(str(x) for x in got if x not in (s.get("heading"), s.get("dek")))]
    return [str(x.get("text") or "") if isinstance(x, dict) else str(x) for x in got]


def frame(n, N, T, cls, inner, s, under="", bottom=None):
    """the page every form shares: header band, column, slide 3's follow line, footer"""
    follow = (s.get("follow3") or (s.get("follow") if isinstance(s.get("follow"), str) else None)) if n == 3 else None
    style = f"--g-ground:{T['ground']};--g-ink:{T['ink']};--g-soft:{T['soft']};--g-accent:{T['accent']};--g-rule:{T['rule']}"
    fl = f'<div class="cz-follow" style="color:{T["follow"]}">{compose.mk(follow)}</div>' if follow else ""
    bottom = compose.FOOT + (150 if follow else 0) if bottom is None else bottom
    return (f'<section class="g page cz {cls}" id="s{n}" data-page="{cls}" style="{style}">{under}<div class="cz-col" style="bottom:{bottom}px">{inner}</div>{fl}'
            f'<div class="g-foot" style="background:none"><span>{n:02d} / {N:02d}</span><span class="swipe">Swipe →</span></div></section>')


def image(src, d, style):
    at = html.escape(os.path.relpath(ROOT / src if not Path(src).is_absolute() else src, Path(d) / "build"), quote=True)
    return f'<img class="cz-pic" src="{at}" alt="" style="{style}">'


# ---------------------------------------------------------------- pages with a picture
def inks(color, T, field):
    """the slide's colours on a picture's own ground: approved inks only, the slide's own first"""
    pool = compose.approved(color)
    ink = compose.ink_for(field, [T["ink"], "#FFFFFF", "#000000"], pool, 7)
    r, g, b = compose.rgb(ink)
    accent = compose.ink_for(field, [T["accent"], ink], pool, 4.5)
    return {**T, "ink": ink, "soft": ink, "accent": accent, "follow": compose.ink_for(field, [T["follow"], accent, ink], pool, 4.5), "rule": f"rgba({r},{g},{b},0.32)"}


def tall_of(s):
    """px from the first line of a slide's words to the last, at the sizes compose.py and grammar.css print them. A guess of 60 px a line laid a veil
    184 px too deep and washed out the two colours of chairs the picture was about (evening-2026-12-30-v2, slide 6: E-652)"""
    head, kind = s.get("heading") or s.get("line") or "", s.get("block")
    size = 72 if len(head) > 34 else 88
    out = 36 + len(lines(head, size, 936, 700)) * size * 1.02
    if s.get("dek"):
        out += 22 + len(lines(s["dek"], 30, 880, 450)) * 30 * 1.36
    got = [x for x in body_words(s) if x]
    if got:
        out += 36 + sum(len(lines(x, 30, 880 if kind == "para" else 850, 450)) * 42 + (0 if kind == "para" else 48) for x in got)
    return round(out)


HEAD_INK = 1.5                                                                         # % of edges in the header band; the audit's own gate stops at 1.8


def head_ink(im):
    """what is drawn in the top band of a picture as the page shows it, measured as the audit does (carousel.header_band_ink)"""
    import numpy as np
    from PIL import ImageFilter
    band = im.convert("L").crop((0, 0, im.width, round(compose.BAND * im.height / compose.H)))
    return float((np.asarray(band.filter(ImageFilter.FIND_EDGES))[1:-1, 1:-1] > 60).mean() * 100)          # the filter leaves the outermost row as it was


def erased(im, tone, share, where, end):
    """how much of what is drawn in the picture a gradient takes away: 0 nothing, 1 all of it. Drawn is what leaves the picture's own even ground"""
    import numpy as np
    small = lambda x: np.asarray(x.convert("RGB").resize((216, 270)), dtype=float)  # noqa: E731
    a, b = small(im), small(veiled(im, tone, share, where, end))
    ground = np.median(a.reshape(-1, 3), axis=0)
    drawn = np.abs(a - ground).sum(axis=2) > 90
    if drawn.mean() < .01:
        return 0.
    edge = lambda x: np.hypot(*np.gradient(x.mean(axis=2))) + sum(np.hypot(*np.gradient(x[..., c])) for c in range(3)) / 3  # noqa: E731
    was, now = edge(a), edge(b)
    return float(1 - np.minimum(now, was)[drawn].sum() / max(was[drawn].sum(), 1e-6))


def bleed(n, s, slides, T, color, src, d):
    """the words at the head or the foot, whichever is calm on the picture as the page shows it. ValueError when neither is"""
    import cover_build as cb
    import cover_place
    import inner_slides
    from PIL import Image
    if s.get("block") == "rows":
        raise ValueError("a table needs an even ground")
    im = cb.placed(ROOT / src if not Path(src).is_absolute() else Path(src))
    place, band = WHOLE, ""
    if head_ink(im) > HEAD_INK:                                 # the magazine's name stands on what is drawn there: the picture starts under it, its calm foot goes (E-710)
        tone = min(compose.approved(color), key=lambda c: compose.delta_e(c, "#%02X%02X%02X" % im.crop((0, 0, compose.W, compose.BAND)).convert("RGB").resize((1, 1)).getpixel((0, 0))))
        low = Image.new("RGB", im.size, tone)
        low.paste(im.convert("RGB"), (0, compose.BAND))
        im, place = low, WHOLE.replace("inset:0", f"left:0;top:{compose.BAND}px")
        band = f'<div data-head style="position:absolute;left:0;right:0;top:0;height:{compose.BAND}px;background:{tone}"></div>'
    ground, rows = cover_place.Ground(im), inner_slides.slide_words(s)
    tall = tall_of(s) - 20                                     # counted from the header band; its first 36 px are empty
    rows = (rows * 3)[:max(1, round(tall / 53))]                 # as many lines of the measuring size as the words are deep
    head, foot = compose.BAND + 20, compose.H - compose.FOOT - (150 if n == 3 else 0) - tall - 20
    for where, y in (("head", head), ("foot", max(head, foot))):
        part = im.crop((60, y, 1020, min(compose.H - 20, y + tall))).convert("RGB").resize((1, 1))
        field = "#%02X%02X%02X" % part.getpixel((0, 0))
        t = inks(color, T, field)
        if n == 3 and where == "head":                        # slide 3's follow line stands at the foot, over the picture: only the veil below serves it
            break
        if cover_place.reads(ground, {"lines": rows, "x": 72, "y": y, "size": 44}, "dek", t["ink"], calm=True):
            words = f'<div class="cz-text"{" style=margin-top:auto" if where == "foot" else ""}><div class="g-plate" style="background:none">{compose.text_zone(s, t)}</div></div>'
            return frame(n, len(slides), {**t, "ground": field}, "bleed", words, s, image(src, d, place) + band), t
    # no calm part: a soft gradient of an approved colour over the words' end (the editor's order of repairs: place, crop, colour, gradient, and a box last)
    for share in (.7, .85, .94):
        for where, y in (("head", head), ("foot", max(head, foot))):
            part = "#%02X%02X%02X" % im.crop((60, y, 1020, min(compose.H - 20, y + tall))).convert("RGB").resize((1, 1)).getpixel((0, 0))
            tone = min((c for c in compose.approved(color) if compose.contrast(c, "#FFFFFF") >= 7 or compose.contrast(c, "#000000") >= 12), key=lambda c: compose.delta_e(c, part))
            t = inks(color, T, tone)
            end = y + tall + 40 if where == "head" else y - 40
            if where == "head" and end > compose.H * .72 or where == "foot" and end < compose.H * .28:
                continue
            if erased(im, tone, share, where, end) > LOST:      # the words would read, over a picture that no longer shows what it was ordered for
                continue
            if cover_place.reads(cover_place.Ground(veiled(im, tone, share, where, end)), {"lines": rows, "x": 72, "y": y, "size": 44}, "dek", t["ink"], calm=True):
                r, g, b = compose.rgb(tone)
                fade = f"linear-gradient({180 if where == 'head' else 0}deg,rgba({r},{g},{b},{share}) 0,rgba({r},{g},{b},{share}) {end if where == 'head' else compose.H - end}px,rgba({r},{g},{b},0) {(end if where == 'head' else compose.H - end) + FADE}px)"
                if n == 3 and where == "head":
                    fade += f",linear-gradient(0deg,rgba({r},{g},{b},.9) 0,rgba({r},{g},{b},.9) 250px,rgba({r},{g},{b},0) 420px)"
                words = f'<div class="cz-text"{" style=margin-top:auto" if where == "foot" else ""}><div class="g-plate" style="background:none">{compose.text_zone(s, t)}</div></div>'
                under = image(src, d, place) + band + f'<div data-veil style="position:absolute;inset:0;background:{fade}"></div>'
                return frame(n, len(slides), {**t, "ground": tone}, "bleed", words, s, under), t
    raise ValueError("no part of the picture is calm enough for its words")


WHOLE, FADE = "position:absolute;inset:0;width:100%;height:100%;object-fit:cover", 260
LOST = .3                                                                              # the most a gradient may take of what is drawn


def veiled(im, tone, share, where, end):
    """the picture as the page shows it under that gradient, for measuring"""
    import numpy as np
    from PIL import Image
    y = np.arange(compose.H)
    k = np.clip((end + FADE - y) / FADE, 0, 1) if where == "head" else np.clip((y - end + FADE) / FADE, 0, 1)
    a = np.asarray(im.convert("RGB"), dtype=float)
    k = (k * share)[:, None, None]
    return Image.fromarray((a * (1 - k) + np.array(compose.rgb(tone), dtype=float) * k).round().astype("uint8"))


def standing(im):
    """where something stands on the ground of its picture: 160 by 200 yes or no"""
    import numpy as np
    from PIL import ImageFilter
    soft = np.asarray(im.convert("RGB").resize((160, 200)).filter(ImageFilter.GaussianBlur(1.2)), dtype=float)
    off = np.abs(soft - np.median(soft, axis=1, keepdims=True)).sum(axis=2)
    if (off > 200).mean() >= .003:
        return off > 200
    hue = soft - soft.mean(axis=2, keepdims=True)                                        # small things on open ground: by their colour, for the ground's own shadows are as dark
    return np.abs(hue - np.median(hue, axis=1, keepdims=True)).sum(axis=2) > 60


def band_is_kinder(src):
    """a wide thing in a tall picture: a cut to the rail loses more than a third of it, and a band across the page a good deal less (E-711)"""
    import numpy as np
    from PIL import Image
    at = ROOT / src if not Path(src).is_absolute() else Path(src)
    if not at.is_file():
        return False
    im = Image.open(at)
    a = standing(im)
    if a.sum() < .003 * a.size:
        return False
    keep = lambda sums, box: max(sums[x:x + box].sum() for x in range(len(sums) - box + 1)) / sums.sum()  # noqa: E731
    wide_box = round(160 * min(1, (compose.W - 72 - COLUMN - 44) / (compose.H - compose.BAND - compose.FOOT) * im.height / im.width))
    tall_box = round(200 * min(1, 560 / compose.W * im.width / im.height))                 # the least a band gets under words of ordinary length
    rail_keeps, band_keeps = keep(a.sum(axis=0), wide_box), keep(a.sum(axis=1), tall_box)
    return bool(rail_keeps < .65 and band_keeps > rail_keeps + .2)


def down(at, ratio):
    """where a tall picture is cut to a band, in % from the top: round what stands on its ground"""
    import numpy as np
    from PIL import Image
    im = Image.open(at)
    rows, box = standing(im).sum(axis=1), round(200 * min(1, im.width / ratio / im.height))
    room = 200 - box
    if room < 2 or not rows.sum():
        return 50
    sums = [rows[y:y + box].sum() for y in range(room + 1)]
    best = [y for y, v in enumerate(sums) if v >= .98 * max(sums)]
    return round(100 * int(np.mean(best)) / room)                                              # as much above it as below it


def across(src, ratio):
    """where a picture wider than the rail is cut, in % from the left: the part with the most drawn in it stays"""
    import numpy as np
    from PIL import Image
    at = ROOT / src if not Path(src).is_absolute() else Path(src)
    if not at.is_file():
        return 50
    im = Image.open(at)
    box = 160 * ratio * im.height / im.width
    if box >= 158:
        return 50
    a = np.asarray(im.convert("L").resize((160, 200)), dtype=float)
    cols = (np.abs(np.diff(a, axis=0)) > 14).sum(axis=0).astype(float)
    # a thing stands out from what lies left and right of it; grass, water and brushwork are drawn all over and are no reason to cut two lorries off (E-709)
    things = standing(im).sum(axis=0).astype(float)
    if things.sum() >= .01 * 160 * 200 and (cols > .1 * 200).mean() > .8:
        cols = things
    room, box = 160 - round(box), round(box)
    cut = lambda x: (cols[max(0, x - 1):x + 2].mean() * (x > 0) + cols[x + box - 2:x + box + 1].mean() * (x < room)) * box  # noqa: E731 — an edge through a thing costs more than a little of the ground
    score = [cols[x:x + box].sum() - cut(x) - .001 * abs(x - room / 2) for x in range(room + 1)]
    return round(100 * int(np.argmax(score)) / room)


def keep_frame(src, order, ratio):
    """When a crop would remove a participant or reference detail, keep the entire image.
    A foreground mask estimates loss but cannot verify meaning or identify the subject.
    """
    from PIL import Image
    path = ROOT / src
    if not path.is_file():
        return False
    with Image.open(path) as im:
        scale = ratio * im.height / im.width
        fraction = min(scale, 1 / scale)
        if fraction >= .95:
            return False
        if order.get("borrow") or order.get("relations") or len(order.get("visible") or []) > 1:
            return True
        mask = standing(im)
        cols = mask.sum(axis=0 if scale < 1 else 1)
        width = max(1,round(len(cols)*fraction))
        total = cols.sum()
        if total < .003 * mask.size:
            return False
        # Evaluate the crop that will actually be applied, including a vertical crop.
        position = across(src, ratio) if scale < 1 else 50
        start = round((len(cols) - width) * position / 100)
        return bool(cols[start:start + width].sum() < total * .85)


def facing(n, s, slides, T, src, d, room):
    """Portrait print and reading column. Keep the reference edge intact.
    Lower plates sit below the headline. Upper plates lead with the image.
    """
    from PIL import Image
    if s.get("block") != "para" or s.get("hero") or not s.get("heading") or not s.get("copy"):
        return None
    with Image.open(ROOT / src) as im:
        ratio = im.width / im.height
    if not .53 <= ratio <= 1.05:
        return None
    order = s.get("pictureOrder") or {}
    lead = order.get("at") == "upper"
    side = s.get("railAt")
    if side not in ("left", "right"):
        # Keep an edge-lit detail at the outside, away from the type gutter.
        detail = str((order.get("borrow") or {}).get("seen", "")).lower()
        match = re.search(r"\b(left|right)(?:-hand)? (?:edge|margin|rim)\b", detail)
        side = match[1] if match else ("left" if lead else "right")
    width = 426 if lead else 362
    head = s["heading"]
    title_px = 62 if lead else (72 if len(head) > 34 else 88)
    title_width = width if lead else 936
    if any(wide(w, title_px, 700) > title_width for w in head.split()):
        return None
    title_h = len(lines(head, title_px, title_width, 700)) * title_px * 1.06 + 64
    body = [s.get("dek") or "", *body_words(s)]
    if any(wide(w, 32, 450) > width for x in body for w in x.split()):
        return None
    body_h = sum(len(lines(x, 32, width - 12, 450)) * 45 for x in body if x) + 120
    if title_h + body_h > room or (not lead and room - title_h < 560):
        return None
    words = compose.text_zone(s, T)
    title, end, rest = words.partition("</h1>")
    if not end:
        return None
    title += end
    if lead:
        rest = title.replace("<h1 ", '<h1 style="font-size:62px" ', 1) + rest
        title = ""
    else:
        title = f'<div class="cz-text" style="padding:24px 72px 36px">{title}</div>'
    edge = "left" if side == "right" else "right"
    align = "0%" if side == "left" else "100%"
    flow = "row" if side == "left" else "row-reverse"
    pic = image(src, d, f"object-fit:contain;object-position:{align} 50%")
    inner = (title + f'<div data-print="{side}" style="display:flex;flex-direction:{flow};flex:1;min-height:0;gap:44px;padding:0 0 24px">'
             f'<div class="cz-picbox" data-frame="whole">{pic}</div>'
             f'<div class="cz-text" style="padding:0;padding-{edge}:72px;width:{width+72}px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center">'
             f'<div>{rest}</div></div></div>')
    return frame(n, len(slides), T, "facing", inner, s), T


def mounted(n, s, slides, T, src, d):
    """Let the art keep its edges. Type and art never overlap or obscure a datum."""
    order = s.get("pictureOrder") or {}
    room = compose.H - compose.BAND - compose.FOOT
    if n == 3 and (s.get("follow3") or isinstance(s.get("follow"), str)):
        room -= 150
    if pair := facing(n, s, slides, T, src, d, room):
        return pair
    rows = s.get("rows") or []
    if s.get("block") == "rows":
        # body_words only returns free text, so budget for wrapped cells too.
        room -= sum(max(len(lines(row.get("name"), 32, 460)), len(lines(row.get("value"), 40, 340, 700))) * 48 for row in rows)
    if tall_of(s) + 240 + 74 > room:
        raise ValueError("the complete picture and text cannot share this page")
    top = order.get("at") == "upper"
    panel = ('<div class="cz-picbox" data-frame="whole" style="min-height:240px;margin:16px 0">'
             + image(src,d,"object-fit:contain;object-position:50% 50%") + '</div>')
    text = f'<div class="cz-text" style="padding-top:24px;padding-bottom:18px">{compose.text_zone(s,T)}</div>'
    return frame(n,len(slides),T,"mounted",panel+text if top else text+panel,s), T


def rail(n, s, slides, T, color, src, d):
    ratio = (compose.W - 72 - COLUMN - 44) / (compose.H - compose.BAND - compose.FOOT)
    # Table height depends on real cells. Preserve the existing row checks
    # before allowing a table to use a full-width mount.
    if s.get("block") == "rows":
        rows = s.get("rows") or []
        if len(rows) > 3 or any(not isinstance(r, dict) or str(r.get("change") or "").strip() for r in rows):
            raise ValueError("a table needs the page's width")
    if src and keep_frame(src, s.get("pictureOrder") or {}, ratio):
        return mounted(n,s,slides,T,src,d)
    head = s.get("heading") or ""
    px = next((p for p in (76, 68, 62) if len(lines(head, p, COLUMN, 700)) <= 6 and max(wide(w, p, 700) for w in head.split()) <= COLUMN), 0)
    if not px:
        raise ValueError("its heading does not fit a narrow column")
    if s.get("block") == "rows":                               # two or three short rows stand in the column, name and figure; more, or a third cell, needs the page (E-691)
        rows = [r for r in s.get("rows") or [] if isinstance(r, dict)]
        if len(rows) > 3 or any(str(r.get("change") or "").strip() for r in rows) or any(
                len(lines(str(r.get("name") or ""), 28, COLUMN - 32 - compose.text_px(str(r.get("value") or ""), 40, 700))) > 3 for r in rows):
            raise ValueError("a table needs the page's width")
    elif any(len(lines(x, 28, COLUMN - 34)) > 3 for x in body_words(s)):
        raise ValueError("a line of its words would take four lines in a narrow column")
    side = "left" if s.get("railAt") == "left" else "right"
    words = compose.text_zone(s, T).replace('<h1 class="g-title', f'<h1 style="font-size:{px}px;line-height:1.04;text-wrap:wrap" class="g-title', 1)
    words = re.sub(r"<p>", '<p style="font-size:28px">', words)
    pad = "padding:0 0 0 72px" if side == "right" else f"padding:0 72px 0 {compose.W - 72 - COLUMN}px"
    at = across(src, (compose.W - 72 - COLUMN - 44) / (compose.H - compose.BAND - compose.FOOT)) if src else 50
    pic = f"object-position:{at}% 50%;position:absolute;inset:auto;{side}:0;top:{compose.BAND}px;width:{compose.W - 72 - COLUMN - 44}px;height:{compose.H - compose.BAND - compose.FOOT}px;object-fit:cover"
    inner = f'<div class="cz-text" style="flex:1 1 auto;display:flex;flex-direction:column;justify-content:center;{pad};width:{COLUMN}px"><div>{words}</div></div>'
    page = frame(n, len(slides), T, "rail", inner, s, image(src, d, pic).replace("<img ", "<img data-cut ", 1))
    # slide 3's follow line stays in the words' column: it ran on over the picture (E-709)
    return page.replace('<div class="cz-follow" style="', f'<div class="cz-follow" style="max-width:{COLUMN}px;' + ("" if side == "right" else f"left:{compose.W - 72 - COLUMN}px;"), 1), T


def between(n, s, slides, T, color, src, d):
    if not body_words(s)[0:1] or not (s.get("dek") or "").strip():
        raise ValueError("it has no explanation to stand under the picture")
    order = s.get("pictureOrder") or {}
    fit = "object-fit:contain" if order.get("relations") or order.get("borrow") or len(order.get("visible") or []) > 1 else ""
    rest = compose.text_zone({**s, "heading": "", "line": ""}, T)
    title = compose.text_zone({**s, "dek": "", "block": None}, T)
    inner = (f'<div class="cz-text"><div style="padding:28px 0 36px">{title}</div></div><div class="cz-picbox">{image(src, d, fit)}</div>'
             f'<div class="cz-text"><div style="padding:14px 0 30px">{rest}</div></div>')
    return frame(n, len(slides), T, "between", inner, s), T


# ---------------------------------------------------------------- pages without one
def document(n, s, slides, T, color, src, d):
    """a sheet on the slide's ground, its clauses numbered by position, never by a printed word the script does not have"""
    said = [x for x in ([s.get("dek")] + body_words(s)) if x]
    if s.get("block") == "rows" or len(said) < 2:
        raise ValueError("a sheet needs two lines or more, and no table")
    if any(len(lines(x, 34, 760, 450)) > 4 for x in said):
        raise ValueError("a clause is too long for the sheet")
    px = next(p for p in (44, 40, 34) if p == 34 or sum(len(lines(x, p, 760, 450)) for x in said) * p * 1.34 <= (300 if n == 3 else 430) and all(len(lines(x, p, 760, 450)) <= 3 for x in said))
    pool = compose.approved(color)
    light = [c for c in [T["ground"], compose.first(color.get("base")), "#FFFFFF"] if c and compose.contrast(c, T["ground"]) >= 1.25]
    paper = light[0] if light else compose.ink_for(T["ground"], [T["ink"]], pool, 3)
    ink = compose.ink_for(paper, [compose.first(color.get("type")), "#111111"], pool, 7)
    mark = compose.ink_for(paper, [T["accent"], compose.first(color.get("accent_text")), ink], pool, 3)
    r, g, b = compose.rgb(ink)
    rows = "".join(f'<div style="position:relative;padding:30px 0 30px 34px;border-top:2px solid rgba({r},{g},{b},.28)"><i style="position:absolute;left:0;top:30px;bottom:30px;width:8px;background:{mark}"></i>'
                   f'<p class="{"g-dek" if x == s.get("dek") else "g-line"}" style="margin:0;max-width:none;font-size:{px}px;line-height:1.34;font-weight:{500 if x == s.get("dek") else 450};color:{ink}">{compose.mk(x)}</p></div>'
                   for x in said)
    title = compose.text_zone({**s, "dek": "", "block": None}, T)
    follow = n == 3 and isinstance(s.get("follow"), str)
    inner = (f'<div class="cz-text"><div style="padding:36px 0 44px">{title}</div></div>'
             f'<div data-sheet style="flex:1 1 auto;margin-left:150px;background:{paper};padding:44px 72px 60px 56px;display:flex;flex-direction:column;justify-content:space-evenly">{rows}</div>')
    if s.get("setAs") == "lines":                            # no sheet: the answer large on the slide's own ground, its reason under a rule (Codex on revision 25)
        big = next((p for p in (84, 72) if len(lines(said[0], p, 936, 700)) <= 3), 0)
        if len(said) != 2 or not big or len(lines(said[1], 44, 936, 450)) > 4:
            raise ValueError("two lines, the first a short one")
        c = compose.ink_for(T["ground"], [T["accent"], T["ink"]], pool, 4.5)
        r, g, b = compose.rgb(T["ink"])
        say = (f'<p class="g-dek" style="margin:0;max-width:none;font-size:{big}px;line-height:1.06;letter-spacing:-.03em;font-weight:700;color:{c}">{compose.mk(said[0])}</p>'
               f'<p class="g-line" style="margin:44px 0 0;padding-top:40px;border-top:3px solid rgba({r},{g},{b},.4);max-width:none;font-size:44px;line-height:1.34;font-weight:450;color:{T["ink"]}">{compose.mk(said[1])}</p>')
        return frame(n, len(slides), T, "document", f'<div class="cz-text"><div style="padding:36px 0 44px">{title}</div></div><div data-lines style="margin:auto 72px 56px">{say}</div>', s), T
    if s.get("setAs") == "slips":                            # each line on a slip of its own, pulled in from the two sides in turn
        room = compose.H - compose.BAND - compose.FOOT - (150 if n == 3 else 0) - 80 - 74 * len(lines(s.get("heading") or "", 74, 936, 700))
        lie = 34 if len(said) > 3 else px
        if sum(len(lines(x, lie, 744, 450)) * lie * 1.34 + 48 + 22 for x in said) > room:
            raise ValueError("its lines do not fit as slips")
        slips = "".join(f'<div style="width:{72 + 744 + 48}px;box-sizing:border-box;background:{paper};{"padding:24px 48px 24px 72px" if not k % 2 else "padding:24px 72px 24px 48px;margin-left:auto"};border-{"right" if not k % 2 else "left"}:10px solid {mark}">'
                        f'<p class="{"g-dek" if x == s.get("dek") else "g-line"}" style="margin:0;max-width:none;font-size:{lie}px;line-height:1.34;font-weight:{500 if x == s.get("dek") else 450};color:{ink}">{compose.mk(x)}</p></div>' for k, x in enumerate(said))
        return frame(n, len(slides), T, "document", f'<div class="cz-text"><div style="padding:36px 0 44px">{title}</div></div><div data-sheet style="flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-evenly">{slips}</div>', s), T
    page = frame(n, len(slides), T, "document", inner, s, bottom=None if follow else 0)
    if not follow:                                            # the sheet runs off the foot of the page: its footer stands on it, in its ink
        page = page.replace('class="g-foot" style="background:none"', f'class="g-foot" style="background:none;left:206px;--g-soft:{ink};color:{ink}"')
    return page, T


def numeral(n, s, slides, T, color, src, d):
    """the heading in its own order, its figure as wide as the page. The words before and after it keep one size"""
    head = (s.get("heading") or "").replace("*", "")
    found = [m for m in FIGURE.finditer(head) if not re.fullmatch(r"(?:19|20)\d\d|\d\.0", m[0].strip()) and not re.search(r"(?i)\b(?:FY|fiscal |in |by )$", head[:m.start()] if re.fullmatch(r"\d{2,4}", m[0]) else "")]
    if len(found) != 1:
        raise ValueError("its heading does not turn on one figure")
    m = found[0]
    before, figure, after = head[:m.start()].strip(), m[0].strip(), head[m.end():].strip()
    parts = re.match(r"^(.*?\d[\d,.]*\s?%?)\s*(\D*)$", figure)
    number, unit = parts[1].strip(), parts[2].strip()
    if about := re.match(r"^(about|nearly|over)\s+(.*)$", number):
        before, number = f"{before} {about[1]}".strip(), about[2]
    size = next((p for p in range(360, 178, -6) if wide(number, p, 800) <= 940), 0)
    if not size:
        raise ValueError("its figure is too long to stand alone")
    small = lambda t: f'<span style="display:block;font-size:62px;line-height:1.08;font-weight:700;max-width:900px">{html.escape(t)}</span>' if t else ""  # noqa: E731
    field = s.get("setAs") == "field"
    if field:                                                 # the claim on a field of the accent, its explanation on the slide's own ground
        T = {**T, "accent": compose.ink_for(T["accent"], [T["ground"], "#FFFFFF", "#000000"], compose.approved(color), 4.5), "was": T["accent"]}
    title = (f'<h1 class="g-title" style="font-size:62px;text-wrap:wrap{";color:" + T["accent"] if field else ""}">{small(before)}'
             f'<span style="display:block;font-size:{size}px;line-height:.98;font-weight:800;margin:34px 0 {26 if unit else 34}px;color:{T["accent"]};white-space:nowrap">{html.escape(number)}</span>'
             + (f'<span style="display:block;font-size:{min(150, size // 2)}px;line-height:1;font-weight:800;margin:0 0 34px;color:{T["accent"]}">{html.escape(unit)}</span>' if unit else "") + f'{small(after)}</h1>')
    if field:
        T = {k: v for k, v in {**T, "accent": T["was"]}.items() if k != "was"}
    rest = compose.text_zone({**s, "heading": "", "line": ""}, T)
    if field:
        inner = (f'<div style="flex:1 1 auto;background:{T["accent"]};display:flex;flex-direction:column;justify-content:center"><div class="cz-text"><div style="padding:36px 0">{title}</div></div></div>'
                 f'<div class="cz-text"><div style="padding:44px 0 36px">{rest}</div></div>')
        return frame(n, len(slides), T, "numeral", inner, s), T
    inner = (f'<div class="cz-text" style="flex:1 1 auto;display:flex;flex-direction:column"><div style="padding:40px 0 0">{title}</div>'
             f'<div style="margin-top:auto;padding:24px 0 36px">{rest}</div></div>')
    return frame(n, len(slides), T, "numeral", inner, s), T


# ---------------------------------------------------------------- the figures as the page
def data(rest, facts, n, s, slides, T, color):
    """from “label = figure; label = figure”, the same line and the same proof as a scale (inner_slides.stands). One thing inside the other when the
    facts say it is a part of it; else columns from zero that stand on the page's edge. Areas and heights are exact"""
    import inner_slides as inner
    got = inner.pairs(rest)
    for label, _, number, unit in got:
        inner.stands(facts, label, number, unit)
    got = earliest_first(one_measure(got))
    if not 2 <= len(got) <= 4 or len({g[3] for g in got}) != 1 or not max(g[2] for g in got):
        raise ValueError("a data page compares 2 to 4 figures of one unit")
    if any(len(g[0]) > 60 for g in got):
        raise ValueError("a label is too long to stand in the figures")
    top, approved = max(g[2] for g in got), s
    told = [str(x.get("value") or "") for x in s.get("rows") or [] if isinstance(x, dict)]
    if s.get("block") == "rows" and told and all(any(t == g[1] for g in got) for t in told):
        s = {k: v for k, v in s.items() if k not in ("block", "rows")}
    ink, words = T["ink"], compose.text_zone(s, T)
    on = compose.ink_for(T["accent"], [T["ground"], "#FFFFFF", "#000000"], compose.approved(color), 4.5)
    cap = lambda t: html.escape(t[:1].upper() + t[1:])  # noqa: E731
    high = 470 if n == 3 else 520 if len(inner.slide_words(s)) > 9 else 600
    whole = part_whole(got, facts)
    if whole:
        big, small = whole
        share = small[2] / big[2]
        block = (f'<div data-inner="part" style="flex:0 0 {high}px;position:relative;margin:28px 0 0;background:{mix(T["ground"], ink, .14)}">'
                 f'<div style="position:absolute;left:0;bottom:0;height:100%;width:{share * 1080:.1f}px;background:{T["accent"]}"></div>'
                 f'<div style="position:absolute;right:72px;top:36px;text-align:right;color:{ink}"><b style="display:block;font-size:112px;line-height:1;font-weight:800">{html.escape(big[1])}</b><span style="display:block;margin-top:14px;font-size:30px;line-height:1.3;max-width:620px">{cap(big[0])}</span></div>'
                 + (f'<div style="position:absolute;left:72px;bottom:36px;width:{share * 1080 - 96:.0f}px;color:{on}">' if share > .42 else f'<div style="position:absolute;left:{share * 1080 + 28:.0f}px;bottom:36px;width:{min(770, 980 - share * 1080):.0f}px;color:{ink}">')
                 + f'<b style="display:block;font-size:112px;line-height:1;font-weight:800">{html.escape(small[1])}</b><span style="display:block;margin-top:14px;font-size:30px;line-height:1.3">{cap(small[0])}</span></div></div>')
    elif s.get("setAs") == "laid":                            # the same lengths lying down, from the page's left edge to its right
        tall = (high - 60) / len(got)
        band = ""
        for label, f, number, _ in got:
            long = number / top * 1080
            sits, room = ("in", long - 120) if long > 560 else ("by", 980 - long)
            if wide(f, 72, 800) > room or len(lines(label, 28, room)) > 1:
                raise ValueError("its figures or labels do not fit bars")
            say = (f'<b style="display:block;font-size:72px;line-height:1.04;font-weight:800;white-space:nowrap">{html.escape(f)}</b><span style="display:block;margin-top:14px;font-size:28px;line-height:1.28">{cap(label)}</span>')
            full = number == top
            fill = T["accent"] if full else solid(T["ground"], T["accent"], .5)
            tint = compose.ink_for(fill, [T["ground"], ink, "#FFFFFF", "#000000"], compose.approved(color), 4.5) if sits == "in" else ink
            band += (f'<div style="height:{tall:.0f}px;position:relative;margin:0 0 {12 if number is not got[-1][2] else 0}px"><div data-bar="{number:g}" style="position:absolute;left:0;top:0;bottom:0;width:{long:.1f}px;min-width:4px;background:{T["accent"] if full else step(T)}"></div>'
                     f'<div style="position:absolute;top:50%;transform:translateY(-50%);{"left:72px" if sits == "in" else f"left:{long + 28:.0f}px"};width:{room:.0f}px;color:{tint}">{say}</div></div>')
        block = f'<div data-inner="laid" style="flex:0 0 auto;margin:0 0 40px">{band}</div>'
    else:
        k, gap = len(got), 0
        col = (1080 - gap * (k - 1)) / k
        px = next((p for p in (72, 64, 56, 48, 40, 34) if all(wide(g[1], p, 800) <= col - 96 for g in got)), 0)
        if not px or any(len(lines(g[0], 28, col - 96)) > 2 for g in got):
            raise ValueError("its figures or labels do not fit columns")
        head = px + (26 if px > 60 else 32) + 2 * 36 + 30
        cols = "".join(f'<div style="flex:1 1 0;display:flex;flex-direction:column;justify-content:flex-end;box-sizing:border-box;height:100%">'
                       f'<div style="flex:none;padding:0 {24 if i < k - 1 else 72}px 20px {72 if not i else 24}px;color:{ink}"><b style="display:block;font-size:{px}px;line-height:1.04;font-weight:800;white-space:nowrap">{html.escape(f)}</b>'
                       f'<span style="display:block;margin-top:{26 if px > 60 else 32}px;font-size:28px;line-height:1.28">{cap(label)}</span></div>'
                       f'<div data-bar="{number:g}" style="height:calc((100% - {head}px) * {number / top:.5f});min-height:4px;background:{T["accent"] if number == top else step(T)}"></div></div>' for i, (label, f, number, _) in enumerate(got))
        block = f'<div data-inner="columns" style="flex:1 0 {high - 120}px;display:flex;margin:0">{cols}</div>'
    text = f'<div class="cz-text"><div style="padding:32px 0 28px">{words}</div></div>'
    page, labels = frame(n, len(slides), T, "data", text + block if not whole else block + text, s), [str(x) for g in got for x in (g[0], g[1])]
    if wrong := word_parity.page(approved, page, labels + [cap(g[0]) for g in got]):            # “FY21” for “FY21 long-term gains tax collections” is a loss, not a layout
        raise ValueError("; ".join(wrong))
    return page, T, labels


CRORE = {"₹ crore": 1, "₹ lakh crore": 100_000, "₹ trillion": 100_000, "₹ billion": 100, "₹ million": .1, "₹ lakh": .01}


def one_measure(got):
    """rupees in crore, trillion or billion are one unit: the figure prints as its fact says it, and is drawn at its true size. ₹1.81 trillion beside
    ₹18,561 crore hid a tenfold rise from the reader and from the bars (midday-2026-12-30-v2)"""
    if len({g[3] for g in got}) > 1 and all(g[3] in CRORE for g in got):
        return [(label, figure, number * CRORE[unit], "₹ crore") for label, figure, number, unit in got]
    return got


BEFORE = re.compile(r"(?i)\b(?:earlier|previous|last (?:year|fiscal)|year ago|before)\b")


def earliest_first(got):
    """time runs left to right: 10,085 standing left of the year before it, 23,707, looked like a rise on a slide that says "fell". Only where the labels
    themselves say the order: every one a year, or two of which one is the earlier"""
    years = [re.search(r"(?i)\b(?:FY\s?|fiscal )?((?:19|20)?\d\d)\b", g[0]) for g in got]
    if all(years):
        key = [int(y[1]) % 2000 if len(y[1]) == 4 else int(y[1]) for y in years]
        return [g for _, g in sorted(zip(key, got), key=lambda x: x[0])]
    # "previous fiscal" beside "FY25" can be the later of the two, counted from today (basmati: FY26): the order the line gives stays
    if any(years) and any(re.search(r"(?i)\b(?:previous|last)\b", g[0]) for g in got):
        return got
    past = [bool(BEFORE.search(g[0])) for g in got]
    return got[::-1] if len(got) == 2 and past == [False, True] else got


def part_whole(got, facts):
    """(whole, part) when one confirmed fact says “18 of the 97”: two unrelated figures are never drawn one inside the other"""
    if len(got) != 2:
        return None
    big, small = sorted(got, key=lambda g: -g[2])
    say = lambda g: re.escape(g[1].split()[0])  # noqa: E731
    ok = any(f.get("status") == "OK" and re.search(rf"{say(small)}(?:\s\w+)? (?:out )?of (?:the |all |its )?(?:\w+ )?{say(big)}\b", f.get("text") or "") for f in facts)
    return (big, small) if ok and small[2] < big[2] else None


def mix(a, b, k):
    """k of the approved colour b laid over the ground a: a lighter step of it, and no new colour"""
    return "rgba(%d,%d,%d,%.2f)" % (*compose.rgb(b), k)


def step(T):
    """the quieter bar's tone: half the accent over the ground, or, where those two make a brown (marigold on violet did), the ink over it: the
    editor took earthy grounds out on 1 December, and a mixed one is still one (E-654)"""
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in compose.rgb(solid(T["ground"], T["accent"], .5))))
    return mix(T["ground"], T["ink"], .38) if 8 <= h * 360 <= 50 and s > .15 and v < .75 else mix(T["ground"], T["accent"], .5)


def solid(a, b, k):
    """what mix() looks like once it lies on a, for measuring an ink over it"""
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * k) for x, y in zip(compose.rgb(a), compose.rgb(b)))


MAKE = {"bleed": bleed, "rail": rail, "between": between, "document": document, "numeral": numeral}


def make(kind, n, slides, color, d, src=None):
    """→ (the slide's section, None) or (None, why it stays a band)"""
    s = slides[n - 1]
    try:
        if kind not in MAKE:
            raise ValueError(f"no page {kind!r}")
        if kind in PICTURE and not src:
            raise ValueError("its picture is missing")
        page, T = MAKE[kind](n, s, slides, compose.tokens(color, s, n), color, src, d)
        if wrong := word_parity.page(s, page):              # a form is another setting of the same words, never an edit (E-646)
            raise ValueError("; ".join(wrong))
        return page, None
    except ValueError as e:
        return None, str(e)


def chrome(kind, s, n, color, src):
    """the wordmark over a page whose picture runs under it: the approved ink that reads on that strip. None where the header stands on the slide's ground"""
    if kind != "bleed":
        return None
    import cover_build as cb
    im = cb.placed(ROOT / src if not Path(src).is_absolute() else Path(src))
    at = lambda box: "#%02X%02X%02X" % im.crop(box).convert("RGB").resize((1, 1)).getpixel((0, 0))  # noqa: E731
    head, foot = at((60, 50, 460, 110)), at((820, compose.H - 90, 1020, compose.H - 40))
    T = compose.tokens(color, s, n)
    top, low = inks(color, T, head), inks(color, T, foot)
    near = lambda c: min(compose.approved(color), key=lambda k: compose.delta_e(k, c))  # noqa: E731 — only a label: the audit measures the pixels themselves
    return {"wm": top["ink"], "brand": top["accent"], "swipe": low["ink"], "wmBg": near(head), "swipeBg": near(foot)}
