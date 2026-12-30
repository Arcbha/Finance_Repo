#!/usr/bin/env python3
"""engine/inner_slides.py — an inner slide's scale, chart, page or type-only setting from one line of the cover strategy.

OFF BY DEFAULT: engine/art_direction.py asks for it behind switch 31_inner_settings.
No model is called and no picture is bought. The creative call writes the strategy today; these are its lines, one a slide:

  SLIDE 2: CHART | Nifty | 5 January 2026 = 26,373; 8 October 2026 = 22,180; 23 December 2026 = 25,526
  SLIDE 3: SCALE | Track added in Uttar Pradesh = 5,700 km; Switzerland's entire network = 5,500 km
  SLIDE 4: PAGE | 60% 20% x1.6            a part of the cover's own picture: the place, and how close, at most x2 (once a post)
  SLIDE 5: TYPE ONLY                      no picture, the heading as large as the page allows (up to three a post)
  SLIDE 6: STEPS | Company files a draft; Sebi reviews it        2 to 4 steps, each in the words of one confirmed fact
  SLIDE 7: PICTURE | what it shows        the planned picture, changed. This is the only line that still buys one
  SLIDE 8: CLOSE | how the feature ends   a note for the last page; it draws and buys nothing

A figure is drawn only when one confirmed fact holds it together with its own label or date. A line that fails any check changes nothing:
the slide keeps what the planner gave it, and the reason is printed. The words of a slide are never touched.

    python3 engine/inner_slides.py <post folder>          what each line would do, and how many pictures need not be bought
    python3 engine/inner_slides.py <post folder> --out D  and the sections, as D/custom-<n>.html (compose.py's own hook, build/custom-<n>.html)
"""
import html, json, os, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import compose  # noqa: E402

JOBS = ("SCALE", "CHART", "STEPS", "PAGE", "TYPE ONLY", "PICTURE", "CLOSE")
MOST = {"PAGE": 1, "TYPE ONLY": 3}
MONTHS = "January February March April May June July August September October November December".split()
DATED = re.compile(rf"\b\d{{1,2}} (?:{'|'.join(MONTHS)})\b")
LINE = re.compile(r"^[-*\s]*SLIDE (\d+):\s*(.+?)\s*$", re.M)
VALUE = re.compile(r"^(?:(?:around|about|nearly|over) )?([₹$€£]?)\s?(\d[\d,]*(?:\.\d+)?)\s?(%|[A-Za-z][A-Za-z ]*)?$")
SMALL = set("the and for its with from has have had was were are over about around only this that their there where".split())


# ---------------------------------------------------------------- reading
def read(strategy):
    """→ [(n, job, rest)]; a line whose job is not one of ours is left alone"""
    out = []
    for n, text in LINE.findall(strategy or ""):
        job = next((j for j in JOBS if re.match(rf"{j}(?=\s*(?:\||$|[.:]))", text)), None)
        if job:
            out.append((int(n), job, text[len(job):].strip(" |.:")))
    return out


def value(text):
    """"₹20,000 crore" → (20000.0, "₹ crore"); None when it is not one figure and its unit"""
    m = VALUE.match(text.strip())
    return (float(m[2].replace(",", "")), f"{m[1]} {(m[3] or '').strip()}".strip()) if m else None


def pairs(text):
    out = []
    for part in filter(None, (p.strip() for p in text.split(";"))):
        label, eq, figure = part.rpartition("=")
        if not eq or not label.strip() or not value(figure):
            raise ValueError(f"{part!r} is not “label = figure”")
        out.append((label.strip(), figure.strip(), *value(figure)))
    return out


def day(text):
    m = re.fullmatch(rf"(\d{{1,2}}) ({'|'.join(MONTHS)}) (\d{{4}})", text.strip())
    try:
        return m and date(int(m[3]), MONTHS.index(m[2]) + 1, int(m[1]))
    except ValueError:
        return None


# ---------------------------------------------------------------- figures against the facts
def figures(text, unit):
    """every figure of this unit in a text, with where it stands. No unit: a plain number, so no year, day, percentage or amount"""
    sign, _, word = unit.partition(" ") if unit[:1] in "₹$€£" and unit else ("", "", unit)
    after = r"\s?(?:%|per ?cent)" if word == "%" else rf"\s?{re.escape(word)}\b" if word else r"(?![\d%]|[.,]\d|\s?(?:%|per ?cent|crore|lakh|million|billion|trillion|km))"
    before = re.escape(sign) + r"\s?" if sign else r"(?<![\d.,₹$€£])"
    clean = re.sub(rf"\b\d{{1,2}} (?:{'|'.join(MONTHS)})(?: \d{{4}})?|\b(?:in|of|by|since|until) \d{{4}}\b", lambda m: "·" * len(m[0]), text)
    return [(m.start(1), m.end(1), float(m[1].replace(",", ""))) for m in re.finditer(before + r"(\d[\d,]*(?:\.\d+)?)(?<!,)" + after, clean)]


def stems(text):
    return {w[:-1] if w.endswith("s") else w for w in re.findall(r"[a-z]{3,}", text.lower().replace("'s", "").replace("’s", "")) if w not in SMALL}


def part_of(text, label, number, found):
    """ "18 of the 97 aerodromes built under the scheme do not have flights": the 18, never the 97, is what the end of the sentence tells of. The bar of
    evening-2026-12-29-v3's whole story was refused for it"""
    if len(found) != 2 or found[0][2] != number:
        return False
    between = text[found[0][1]:found[1][0]]
    rest = re.split(r"(?<=[a-z0-9])[.;](?:\s|$)", text[found[1][1]:])[0]
    return bool(re.fullmatch(r"\s*(?:out )?of (?:the )?(?:[a-z]+ )?", between)) and label.lower() in rest.lower() and rest.lower().index(label.lower()) > 1


LATER = re.compile(r"(?i)\b(?:proposed|proposal|planned?|after(?:wards)?|new|now|target(?:ed)?|would|will|later|next|once|if approved|to come|latest|then)\b")
SAME = re.compile(r"(?i)\bfrom (?:about |nearly |over )?$")


def moved(text, label, number, found):
    """"raise its stake from 24.9% to 62%": one thing at two times, the most common sentence of a deal. The first figure stands for the label that
    names the thing as it is, the second for the one that says it is proposed, new or later; a label on the wrong end is refused (E-651)"""
    if len(found) != 2 or found[0][2] == found[1][2] or not SAME.search(text[:found[0][0]].rstrip("₹$€£ ") + " "):
        return False
    if not re.fullmatch(r"(?:\s?%| per ?cent| crore| lakh crore| lakh| million| billion| trillion| [a-z]{3,12})?\s+to\s+(?:about |nearly |over )?[₹$€£]?\s?", text[found[0][1]:found[1][0]]):
        return False
    thing = stems(re.split(r"[.;]", text[:found[0][0]])[-1][-60:])                # what moved stands just before "from"
    if not stems(LATER.sub(" ", label)) & thing:
        return False
    return number == found[1 if LATER.search(label) else 0][2]


def stands(facts, label, number, unit, when=None):
    """the id of the confirmed fact that ties this figure to this label (or, on a chart, subject and date). ValueError says why not"""
    why = "no confirmed fact holds it"
    for f in facts:
        text = f.get("text") or ""
        found = figures(text, unit)
        if f.get("status") != "OK" or number not in [x[2] for x in found]:
            continue
        two_times = not when and moved(text, label, number, found)
        if (lost := stems(LATER.sub(" ", label) if two_times else label) - {"under"} - stems(text)):
            why = f"the fact that holds it does not say {label!r}"
            continue
        if when and when not in text:
            why = f"the fact that holds it does not say {when}"
            continue
        # two figures, or two dates, in one sentence: only "26,373 on 5 January 2026" says which belongs to which
        if (len({x[2] for x in found}) > 1 or when and len(DATED.findall(text)) > 1) and not any(
                x[2] == number and re.match(rf"(?:\s?{re.escape(unit.split(' ', 1)[-1] if unit[:1] in '₹$€£' else unit)})?" + r"(?:[a-z ]{0,24}\b(?:on|in|by|at|is) (?:the )?| )" + re.escape(when or label) + r"(?!\w)", text[x[1]:], 0 if when else re.I) for x in found) and not (not when and (two_times or part_of(text, label, number, found))):
            why = "its fact holds several figures or dates and does not tie this one to it"
            continue
        return f.get("id") or text[:30]
    raise ValueError(f"{label} {when or ''} {number:g} {unit}: {why}".replace("  ", " "))


# ---------------------------------------------------------------- drawings
def art_url(path):
    """the cover's picture as build/slides.html reaches it"""
    return html.escape("../../../../" + path if path else "", quote=True)


def scale(rest, facts, T, art):
    got = pairs(rest)
    if not 2 <= len(got) <= 4:
        raise ValueError("a scale compares 2 to 4 things")
    if len({g[3] for g in got}) != 1:
        raise ValueError("its figures have different units")
    for label, _, number, unit in got:
        stands(facts, label, number, unit)
    top, high = max(g[2] for g in got), ({2: 172, 3: 98, 4: 62} if T.get("tight") else {2: 250, 3: 156, 4: 100})[len(got)]
    if not top:
        raise ValueError("nothing to compare")
    if T.get("as") == "columns" and len(got) == 2 and all(len(g[0]) <= 24 and len(g[1]) <= 15 for g in got):
        return columns(got, top, (high + 73) * 2, T)
    # the bars are windows on ONE picture, so it is seen once and each bar uncovers its own part; the line at a bar's end is its measure
    step = high + 73
    whole = step * len(got)
    if art:
        from PIL import Image, ImageStat
        with Image.open(ROOT / art) as im:
            wide = max(936, round(whole * im.width / im.height)); tall = round(wide * im.height / im.width)
            seen = im.convert("L").resize((wide, tall))
            left, down = (wide - 936) // 2, (tall - whole) // 2
            # a bar over an empty part of the picture is a blank box beside a busy one: then every bar is plain colour
            if any(ImageStat.Stat(seen.crop((left, down + i * step, left + max(8, round(936 * g[2] / top)), down + i * step + high))).stddev[0] < 12 for i, g in enumerate(got)):
                art = None
    fill = lambda i: f"url('{art_url(art)}') {(936 - wide) // 2}px {(whole - tall) // 2 - i * step}px/{wide}px {tall}px" if art else T["accent"]  # noqa: E731
    rows = "".join(f'<div style="height:{step}px"><div style="display:flex;justify-content:space-between;align-items:center;height:60px;font-size:30px;color:{T["ink"]}">'
                   f'<span>{html.escape(label[:1].upper() + label[1:])}</span><b style="font-size:46px;font-weight:800">{html.escape(figure)}</b></div>'
                   f'<div style="height:{high}px;box-sizing:border-box;border-right:8px solid {T["ink"]};width:{max(8, 936 * number / top):.0f}px;background:{fill(i)}"></div></div>'
                   for i, (label, figure, number, _) in enumerate(got))
    return f'<div data-inner="scale" style="flex:0 0 auto;padding:28px 72px 0">{rows}</div>'


AS = ("columns", "under")          # other arrangements of a scale, for a post whose bars would stand as a recent post's do (art_direction.turn_scales)


def columns(got, top, whole, T):
    """two things upright on one base line; their heights are the measure, from zero"""
    most = whole - 60 - 56
    rows = "".join(f'<div style="flex:0 0 420px;display:flex;flex-direction:column;justify-content:flex-end;height:{whole}px;color:{T["ink"]}">'
                   f'<b style="height:60px;line-height:60px;font-size:46px;font-weight:800;white-space:nowrap">{html.escape(figure)}</b>'
                   f'<div style="height:{max(8, most * number / top):.0f}px;box-sizing:border-box;border-top:8px solid {T["ink"]};background:{T["accent"]}"></div>'
                   f'<span style="height:56px;line-height:56px;font-size:30px;white-space:nowrap">{html.escape(label[:1].upper() + label[1:])}</span></div>' for label, figure, number, _ in got)
    return f'<div data-inner="scale" style="flex:0 0 auto;padding:28px 72px 0;display:flex;justify-content:space-between">{rows}</div>'


def nice_floor(low, high):
    """the round number the vertical scale starts at, and it is printed"""
    span = (high - low) or high or 1
    step = 10 ** (len(str(int(span))) - 1)
    return max(0, (int((low - span * .25) // step)) * step)


def chart(rest, facts, T, art=None):
    subject, bar, body = rest.partition("|")
    if not bar:
        raise ValueError("a chart names its subject first")
    subject, got = subject.strip(), pairs(body)
    days = [day(g[0]) for g in got]
    if not 3 <= len(got) <= 6 or None in days or days != sorted(set(days)):
        raise ValueError("a chart wants 3 to 6 full dates in order")
    if len({g[3] for g in got}) != 1:
        raise ValueError("its figures have different units")
    for when, _, number, unit in got:
        stands(facts, subject, number, unit, when)
    low, high = min(g[2] for g in got), max(g[2] for g in got)
    if low == high:
        raise ValueError("nothing moved")
    floor = nice_floor(low, high)
    X, Y = (lambda d: 160 + 760 * (d - days[0]).days / (days[-1] - days[0]).days), (lambda v: 640 - 500 * (v - floor) / (high - floor))
    pts = [(X(d), Y(g[2])) for d, g in zip(days, got)]
    if min(b[0] - a[0] for a, b in zip(pts, pts[1:])) < 100:
        raise ValueError("two dates stand too close to be labelled")
    text = lambda x, y, t, px, w, c: f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle" font-size="{px}" font-weight="{w}" fill="{c}">{html.escape(t)}</text>'  # noqa: E731
    marks = "".join(f'<line x1="{x:.0f}" x2="{x:.0f}" y1="{y:.0f}" y2="640" stroke="{T["ink"]}" stroke-opacity=".25" stroke-width="2"/>'
                    f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="{T["accent"]}"/>' + text(x, y + 66 if low == g[2] and Y(low) < 560 else y - 32, g[1], 46, 800, T["ink"])
                    + text(x, 686, f"{d.day} {MONTHS[d.month - 1][:3]}" + (f" {d.year}" if len({x.year for x in days}) > 1 else ""), 28, 500, T["ink"]) for (x, y), d, g in zip(pts, days, got))
    unit = got[0][3]
    note = f"{subject}{', ' + str(days[0].year) if days[0].year == days[-1].year else ''}. The scale starts at {floor:,.0f}{' ' + unit if unit else ''}. Straight lines join the dates shown."
    alt = f"{subject}: " + ", ".join(f"{g[1]} on {g[0]}" for g in got)
    return (f'<div data-inner="chart" style="flex:0 0 auto;padding:24px 0 0"><svg viewBox="0 0 1080 760" width="1080" height="{620 if T.get("tight") else 760}" role="img" aria-label="{html.escape(alt)}" '
            f'style="display:block;font-family:Inter,sans-serif"><polyline fill="none" stroke="{T["accent"]}" stroke-width="7" stroke-linejoin="round" points="'
            + " ".join(f"{x:.0f},{y:.0f}" for x, y in pts) + f'"/><line x1="72" x2="1008" y1="640" y2="640" stroke="{T["ink"]}" stroke-width="2"/>{marks}'
            f'<text x="72" y="744" font-size="24" fill="{T["soft"]}">{html.escape(note)}</text></svg></div>')


def roots(text):
    """the words of a step without their endings, so "files" is said by "filing"; a "not" needs a "not" or "without" in the fact"""
    odd = {"made": "mak", "without": "not", "sought": "seek", "sold": "sell"}
    return {odd.get(w) or re.sub(r"(?:ing|ly|ed|es|e|s)$", "", w) for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in SMALL}


def steps(rest, facts, T, art=None):
    said = [x.strip(" .") for x in rest.split(";") if x.strip(" .")]
    if not 2 <= len(said) <= 4:
        raise ValueError("steps are 2 to 4")
    held = [roots(f.get("text") or "") for f in facts if f.get("status") == "OK"]
    for x in said:
        if len(x) > 70:
            raise ValueError(f"{x[:40]!r} is too long for a step")
        if not any(roots(x) <= h for h in held):
            raise ValueError(f"no confirmed fact says {x!r}")
    high = ({2: 200, 3: 150, 4: 116} if T.get("tight") else {2: 300, 3: 214, 4: 164})[len(said)]
    rows = "".join(f'<div style="display:flex;align-items:center;gap:36px;height:{high}px;border-bottom:3px solid {T["ink"]}">'
                   f'<b style="flex:0 0 132px;font-size:{min(170, high - 40)}px;line-height:1;font-weight:900;color:{T["accent"]}">{i}</b>'
                   f'<span style="font-size:46px;line-height:1.16;font-weight:700;color:{T["ink"]}">{html.escape(x[:1].upper() + x[1:])}</span></div>' for i, x in enumerate(said, 1))
    return f'<div data-inner="steps" style="flex:0 0 auto;padding:20px 72px 0">{rows}</div>'


# ---------------------------------------------------------------- one slide
def big(heading):
    """the heading as large as the page allows: (px, its lines), at most 936 px wide and 700 px high"""
    said = heading.replace("*", "").split()
    if not said:
        raise ValueError("no heading to set")
    for px in range(220, 94, -4):
        rows, wide = [""], lambda x: compose.text_px(x, px, 900) or len(x) * px * .62  # noqa: E731, B023
        for w in said:
            joined = f"{rows[-1]} {w}".strip()
            rows = rows[:-1] + [joined] if wide(joined) <= 936 else rows + [w]
        if max(map(wide, rows)) <= 936 and len(rows) * px <= 700:
            return px, rows
    raise ValueError("the heading is too long for type only")


DROP = ("seedreamAssets", "picture", "photo", "image", "numeral", "composition", "layout")


def setting(n, job, rest, slides, color, facts, art, d):
    """→ the slide's section. The words, the follow line, the footer and the colours are compose.py's own"""
    s = {k: v for k, v in slides[n - 1].items() if k not in DROP}
    T = compose.tokens(color, s, n)
    if job == "TYPE ONLY":
        px, rows = big(s.get("heading") or "")
        whole = compose.section({**s, "composition": "statement"}, n, len(slides), color, d)
        lines = "<br>".join(compose.mk(x, T) for x in rows)
        return re.sub(r'<h1 class="g-title[^>]*>.*?</h1>', lambda m: f'<h1 class="g-title" style="font-size:{px}px;font-weight:900;line-height:1;margin-bottom:44px;white-space:nowrap;max-width:none">{lines}</h1>', whole, count=1)
    if job == "PAGE":
        if not art:
            raise ValueError("the cover has no picture to use")
        at = re.fullmatch(r"(\d{1,2}|100)% (\d{1,2}|100)%(?: x(1(?:\.\d)?|2))?", rest or "50% 50%")
        if not at:
            raise ValueError("PAGE takes a place, such as 60% 20%, and at most x2 to go closer")
        whole = compose.section({**s, "composition": "top", "image": str(ROOT / art)}, n, len(slides), color, d)
        if 'class="cz-pic"' not in whole:
            raise ValueError("the cover's picture is missing")
        return whole.replace('class="cz-pic"', f'class="cz-pic" style="object-position:{at[1]}% {at[2]}%;transform-origin:{at[1]}% {at[2]}%;transform:scale({at[3] or 1})"', 1)
    # slide 3 carries the follow line under its words, and long words need their room: 250 px bars there ran into them (evening-2026-12-29-v3)
    T["tight"] = n == 3 or len(slide_words(s)) > 9
    T["as"] = s.get("scaleAs") if job == "SCALE" else None
    drawing = {"SCALE": scale, "CHART": chart, "STEPS": steps}[job](rest, facts, T, art)
    # what the drawing already says is not listed again under it
    told = [str(x.get("value") or "") for x in s.get("rows") or [] if isinstance(x, dict)]
    if job == "STEPS" and s.get("block") == "numbered" or s.get("block") == "rows" and told and all(x and html.escape(x) in drawing for x in told):
        s = {k: v for k, v in s.items() if k not in ("block", "rows", "items")}
    whole = compose.section({**s, "composition": "top"}, n, len(slides), color, d)
    if T["as"] == "under" and n != 3:                     # slide 3's follow line belongs to its words, at the foot
        return whole.replace('</div><div class="g-foot">', drawing.replace("padding:28px 72px 0", "padding:0 72px 20px;margin-top:auto", 1) + '</div><div class="g-foot">', 1)
    return whole.replace('<div class="cz-text">', drawing + '<div class="cz-text" style="margin-top:auto">', 1)


def full_page(n, slides, color, picture, d):
    """a bought picture over the whole page, the words on its empty part. None when they would not read there: every place under the words has to be
    calm and give the slide's ink 4.5:1, measured on the picture as the page shows it"""
    import cover_build as cb
    import cover_place
    s = {k: v for k, v in slides[n - 1].items() if k not in DROP}
    T = compose.tokens(color, s, n)
    im = cb.placed(ROOT / picture)
    ground, rows = cover_place.Ground(im), slide_words(s)
    box = {"lines": rows, "x": 72, "y": compose.BAND + 20, "size": 44}
    if not cover_place.reads(ground, box, "dek", T["ink"], calm=True):
        return None
    whole = compose.section({**s, "composition": "statement"}, n, len(slides), color, d)
    whole = whole.replace('class="cz-text statement"', 'class="cz-text"').replace('class="g-plate"', 'class="g-plate" style="background:none"').replace(
        'class="g-foot"', 'class="g-foot" style="background:none"')
    src = html.escape(os.path.relpath(ROOT / picture, Path(d) / "build"), quote=True)
    return re.sub(r"(<section[^>]*>)", lambda m: m[1] + f'<img class="cz-pic" data-inner="full" src="{src}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">', whole, count=1)


def slide_words(s, px=44, wide=936):
    """the slide's words as lines of `px` across the page, for measuring the ground they will stand on: the heading is larger, so it counts twice"""
    said = " ".join([str(s.get("heading") or "")] * 2 + [str(s.get("dek") or "")] + [x if isinstance(x, str) else str((x or {}).get("text") or "") for k in ("copy", "bullets", "items") for x in s.get(k) or []])
    rows = [""]
    for w in said.replace("*", "").split():
        joined = f"{rows[-1]} {w}".strip()
        rows = rows[:-1] + [joined] if (compose.text_px(joined, px, 700) or len(joined) * px * .52) <= wide else rows + [w]
    table = [x for k in ("copy", "rows", "items") for x in s.get(k) or [] if isinstance(x, dict) and x.get("name")]
    return rows + ["m" * (wide // px)] * (2 * len(table))              # a row runs from edge to edge, with the space of two lines


def plan(strategy, spec, color, facts, art=None, d=None, ours=()):
    """→ {n: {"job", "html"?, "why"?, "buys": bool}} for the slides the strategy names. ours: slides whose own page this file wrote before"""
    slides, out, used = spec["slides"], {}, {}
    d = Path(d or ROOT / "studio/carousels" / spec.get("slug", "none"))
    for n, job, rest in read(strategy):
        if n in out:                                        # the first line for a slide counts
            continue
        got = out[n] = {"job": job, "buys": True}
        if job == "CLOSE":
            got["buys"] = False
            continue
        try:
            if not 2 <= n < len(slides) or slides[n - 1].get("type") == "end":
                raise ValueError("not an inner slide")
            if n not in ours and (d / "build" / f"custom-{n}.html").exists():
                raise ValueError("the slide has a page of its own already")
            if used.get(job, 0) >= MOST.get(job, 9):
                raise ValueError(f"at most {MOST[job]} a post")
            if job == "PICTURE":
                continue
            got["html"], got["buys"] = setting(n, job, rest, slides, color, facts, art, d), False
            used[job] = used.get(job, 0) + 1
        except ValueError as e:
            got["why"] = str(e)
    return out


def main(argv):
    if not argv:
        print(__doc__); return 2
    d = Path(argv[0]).resolve()
    rj = lambda p: json.loads(p.read_text()) if p.exists() else {}  # noqa: E731
    cover = rj(d / "cover-spec.json")
    chosen = next((o for o in cover.get("options") or [] if (o.get("art") or {}).get("src")), {})
    said = d / "cover-strategy.md"
    got = plan(said.read_text() if said.exists() else "", rj(d / "carousel.json"), rj(d / "color.json"), rj(d / "facts.json").get("facts", []), (chosen.get("art") or {}).get("src"), d)
    for n, g in sorted(got.items()):
        print(f"slide {n}: {g['job']} · " + (f"kept as planned: {g['why']}" if g.get("why") else "the planned picture is bought" if g["buys"] else "no picture to buy"))
    print(f"{sum(not g['buys'] for g in got.values())} pictures need not be bought")
    if "--out" in argv:
        out = Path(argv[argv.index("--out") + 1])
        out.mkdir(parents=True, exist_ok=True)
        [(out / f"custom-{n}.html").write_text(g["html"]) for n, g in got.items() if g.get("html")]
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
