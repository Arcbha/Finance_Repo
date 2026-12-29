#!/usr/bin/env python3
"""engine/cover_layouts.py — three cover layouts that cover_build.py, one picture under three text boxes, cannot set.

OFF BY DEFAULT: nothing in the engine calls this file. A later caller asks on() first, which needs RM_COVER_LAYOUTS=1.
No model is called and no picture is bought here. An option of cover-spec.json keeps every field it has and adds `layout`:

  "type-only"     the words are the picture. No art. "grounds": 1 or 2 color.json tokens, "split": the claim line the second ground starts at,
                  "inks" and "notes": one for each ground
  "word-picture"  one word of at most 7 letters, filled with the option's picture. "word": "GOLD", "fall": true lets the letters sink
  "scene-labels"  the option's picture with 1 to 6 labels set on points of it. "labels": [{"text": "$5,100", "who": "Standard Chartered", "at": [815, 545], "size": "l"}],
                  "shape": "disc" or "tag", "label_ground" and "label_ink": tokens, "turn": up to 6 degrees for a tag

    python3 engine/cover_layouts.py <spec.json> <color.json> <facts.json> <out dir>     checks, then a page and a picture for each option

Colours are color.json token names (iron gate), the type is Inter, and every figure must stand in a fact marked OK.
"""
import html, json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import compose  # noqa: E402
import cover_build as cb  # noqa: E402
import inner_slides  # noqa: E402

LAYOUTS = ("type-only", "word-picture", "scene-labels")
LEFT, WIDE = 72, 936
DISC = {"s": 130, "m": 180, "l": 240}
TAG = {"s": 30, "m": 44, "l": 64}
FIGURE = re.compile(r"\d(?:[\d,]*\d)?(?:\.\d+)?\s?%?")


def on():
    return os.environ.get("RM_COVER_LAYOUTS") == "1"


# ---------------------------------------------------------------- figures
def confirmed(facts):
    return [f["text"] for f in facts if f.get("status") == "OK" and f.get("text")]


def has_figure(text, figure):
    """the same digits, and a percentage only for a percentage"""
    core = figure.rstrip("% ")
    return re.search(rf"(?<![\d.,]){re.escape(core)}" + (r"\s?(?:%|per ?cent)" if "%" in figure else r"(?![\d]|[.,]\d|\s?%)"), text) is not None


def untold(text, facts):
    """figures of a text that no confirmed fact holds"""
    return [f.strip() for f in FIGURE.findall(str(text)) if not any(has_figure(t, f.strip()) for t in confirmed(facts))]


UP = re.compile(r"\b(?:rise|rose|risen|rising|gain|climb|jump|increas|grow|grew|spring|surg|soar|profit|higher)\w*|\bup\b(?! to)", re.I)
DOWN = re.compile(r"\b(?:fall|fell|lose|lost|loss|losing|drop|declin|sink|sank|sunk|dip|slid|slip|slump|plung|shed|crash|sag|lower)\w*|\bdown\b|[-−]\d", re.I)
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
bare = lambda w: re.sub(r"['’]s$", "", w)  # noqa: E731


def names(texts):
    """the words the facts write with a capital inside a sentence: companies, people, places"""
    return {w for t in texts for w in re.findall(r"(?<=[a-z,] )[A-Z][A-Za-z]+", t)} - set(inner_slides.MONTHS)


def misread(text, facts):
    """why a line with a figure tells it differently from every confirmed fact that holds the figure: another owner or the opposite
    direction. "" when one fact agrees or nothing can be compared. Read clause by clause: "Nifty slips, Belrise jumps 15.6%" is two"""
    texts, why = confirmed(facts), ""
    known = names(texts)
    for part in re.split(r"[.;!?]\s|,\s(?!\d{3})|\s(?:and|but|while)\s", text):
        mine = {bare(w) for w in WORD.findall(part)} & known
        up, down = bool(UP.search(part)), bool(DOWN.search(part))
        for figure in (f.strip() for f in FIGURE.findall(part)):
            reasons = []
            for t in (t for t in texts if has_figure(t, figure)):
                if re.fullmatch(r"(?:19|20)\d\d", figure):
                    reasons = []
                    break
                there = {bare(w) for w in WORD.findall(t)}
                if mine and not mine & there:
                    reasons.append(f"its fact does not name {' or '.join(sorted(mine))}")
                elif up != down and (DOWN if up else UP).search(t) and not (UP if up else DOWN).search(t):
                    reasons.append("its fact says the opposite direction")
                else:
                    reasons = []
                    break
            if reasons:
                why = why or f"{figure}: {reasons[0]}"
    return why


def joined(o, *keys):
    return " ".join(str(x) for k in keys for x in ((o.get(k) or {}).get("lines") or [(o.get(k) or {}).get("text") or ""]))


# ---------------------------------------------------------------- sizes
def set_size(lines, wide, high, most, weight=900, gap=.95):
    """the largest size at which every line fits the width and all of them the height"""
    size = most
    while size > 60 and (max(compose.text_px(x.replace("*", ""), size, weight, -.04) or len(x) * size * .6 for x in lines) > wide or len(lines) * size * gap > high):
        size -= 2
    return size


def hexes(o, color, key, default):
    return [cb.ink(color, t) for t in (o.get(key) or default)]


def disc_px(l):
    return max(DISC[l.get("size", "m")], round((compose.text_px(l.get("who") or "", 24, 600) or len(l.get("who") or "") * 14) + 36) if l.get("who") else 0, round((compose.text_px(l["text"], 100, 800, -.04) or len(l["text"]) * 60) / 100 * DISC[l.get("size", "m")] * .235 + 40))


def label_box(o, l):
    """x, y, width and height of one label, its point at the middle"""
    if o.get("shape") == "tag":
        px = TAG[l.get("size", "m")]
        w = round(max(compose.text_px(l["text"], px, 800, -.03) or len(l["text"]) * px * .6, compose.text_px(l.get("who") or "", 24, 600) or 0) + px * 1.1)
        h = round(px * 1.75) + (30 if l.get("who") else 0)
    else:
        w = h = disc_px(l)
    return round(l["at"][0] - w / 2), round(l["at"][1] - h / 2), w, h


def apart(a, b):
    """two discs that do not touch, though the squares round them do"""
    return ((a[0] + a[2] / 2 - b[0] - b[2] / 2) ** 2 + (a[1] + a[3] / 2 - b[1] - b[3] / 2) ** 2) ** .5 > (a[2] + b[2]) / 2


# ---------------------------------------------------------------- checks
def problems(o, color, facts):
    """what stops this option before a page is made. An option without `layout` is cover_build.py's"""
    out, kind = [], o.get("layout")
    if kind not in LAYOUTS:
        return [f"layout {kind!r} is not one of {', '.join(LAYOUTS)}"]
    claim = (o.get("claim") or {}).get("lines") or []
    if not claim:
        return ["no claim lines"]
    if cb.words(claim) > cb.CLAIM_WORDS:
        out.append(f"claim of {cb.words(claim)} words, at most {cb.CLAIM_WORDS}")
    said = " ".join([joined(o, "claim", "dek"), *(o.get("notes") or []), o.get("word") or "", *(str(l.get("text")) for l in o.get("labels") or [])])
    if (lost := untold(said, facts)):
        out.append(f"no confirmed fact holds {', '.join(lost)}")

    for part in (joined(o, "claim"), joined(o, "dek"), *(o.get("notes") or [])):
        if (why := misread(part.replace("*", ""), facts)):
            out.append(f"{part!r} · {why}")

    def reads(ink, ground, need, what):
        if not ink or not ground:
            out.append(f"{what}: a colour is not a color.json token")
        elif compose.contrast(ink, ground) < need:
            out.append(f"{what}: {compose.contrast(ink, ground):.1f}:1, needs {need}:1")
    if kind == "type-only":
        n = 2 if o.get("split") else 1
        grounds, inks = hexes(o, color, "grounds", ["base"]), hexes(o, color, "inks", ["type"] * n)
        if len(grounds) != n or len(inks) != n or len(o.get("notes") or []) > n:
            return out + [f"{n} ground(s) want as many grounds and inks, and no more notes"]
        if o.get("split") and not 0 < o["split"] < len(claim):
            return out + ["split must leave a claim line on both grounds"]
        for i in range(n):
            reads(inks[i], grounds[i], 4.5, f"ground {i + 1}")
        if min(sizes(o)) < 118:
            out.append(f"the claim sets at {min(sizes(o))} px: too long for type only")
    if kind != "type-only" and not (o.get("art") or {}).get("src"):
        out.append("needs a picture")
    if kind == "word-picture":
        w = str(o.get("word") or "")
        if not 2 <= len(w) <= 7 or " " in w or w.lower() not in joined(o, "claim", "dek").lower():
            out.append("word: one word of 2 to 7 letters that the claim or the dek says")
    if kind == "scene-labels":
        labels = o.get("labels") or []
        if not 1 <= len(labels) <= 6:
            return out + ["1 to 6 labels"]
        reads(cb.ink(color, o.get("label_ink") or "type"), cb.ink(color, o.get("label_ground") or "base"), 4.5, "labels")
        if abs(o.get("turn") or 0) > 6:
            out.append("turn is at most 6 degrees")
        seen = [(k, cb.box(o[k], k)) for k in ("label", "claim", "dek") if (o.get(k) or {}).get("lines") or (o.get(k) or {}).get("text")]
        round_ = o.get("shape") != "tag"
        for l in labels:
            x, y, w, h = b = label_box(o, l)
            if x < 24 or x + w > cb.W - 24 or y < cb.BAND or y + h > cb.H - 24:
                out.append(f"label {l['text']!r} leaves the frame")
            out += [f"label {l['text']!r} covers {name}" for name, other in seen if cb.overlap(b, other) and not (round_ and name[0] == "'" and apart(b, other))]
            seen.append((repr(l["text"]), b))
            if FIGURE.search(l["text"]):                             # a figure standing alone on a picture says whose it is
                try:
                    if not l.get("who") or not inner_slides.value(l["text"]):
                        raise ValueError("a figure needs `who`: whose it is, in its fact's words")
                    inner_slides.stands(facts, l["who"], *inner_slides.value(l["text"]))
                except ValueError as e:
                    out.append(f"label {l['text']!r}: {e}")
    return out


# ---------------------------------------------------------------- pages
def sizes(o):
    """the claim's size on each ground of a type-only cover: one size for both, so the halves weigh the same"""
    lines, cut = o["claim"]["lines"], o.get("split")
    halves = [lines[:cut], lines[cut:]] if cut else [lines]
    foot = 45 * len((o.get("dek") or {}).get("lines") or [])
    high = (min(430, 526 - foot - 70 * bool(foot)) if cut else 1000 - foot)      # a note under each half, the dek under the last
    return [min(set_size(h, WIDE, high, 330) for h in halves)] * len(halves)


def text_div(text, x, y, w, px, weight, colour, more=""):
    return f'<div data-t="copy" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{px}px;line-height:1.25;font-weight:{weight};color:{colour};{more}">{text}</div>'


def type_only(o, color):
    lines, cut = o["claim"]["lines"], o.get("split")
    halves = [lines[:cut], lines[cut:]] if cut else [lines]
    grounds, inks, size = hexes(o, color, "grounds", ["base"]), hexes(o, color, "inks", ["type"] * len(halves)), sizes(o)[0]
    emph, out, step = cb.ink(color, o["claim"].get("emph")) if o["claim"].get("emph") else None, [], round(size * .95)
    for i, half in enumerate(halves):
        top, high = (0, cb.H) if not cut else (i * cb.H // 2, cb.H // 2)
        y = top + (150 if i == 0 else 44)
        set_ = "".join(f'<div data-t="headline" style="font-size:{size}px;line-height:{step}px;font-weight:900;letter-spacing:-.04em;white-space:nowrap">'
                       + (re.sub(r"\*([^*]+)\*", rf'<span style="color:{emph or inks[i]}">\1</span>', html.escape(x))) + "</div>" for x in half)
        out.append(f'<div style="position:absolute;left:0;top:{top}px;width:{cb.W}px;height:{high}px;background:{grounds[i]}"></div>'
                   f'<div class="hl" style="left:{LEFT - min(8, round(size * .04))}px;top:{y}px;color:{inks[i]}">{set_}</div>')
        note = (o.get("notes") or [])[i:i + 1]
        if note and note[0]:
            out.append(text_div(cb.md(note[0], color, None), LEFT, y + step * len(half) + 32, WIDE, 34, 500, inks[i]))
    if (o.get("dek") or {}).get("lines"):
        out.append(text_div(" ".join(cb.md(x, color, None) for x in o["dek"]["lines"]), LEFT, cb.H - 84 - 45 * len(o["dek"]["lines"]), WIDE, 36, 600, inks[-1]))
    return "".join(out)


def word_picture(o, color, art):
    word, n = o["word"], len(o["word"])
    size = set_size([word], 940 if o.get("fall") else 980, 640, 460)
    drop = round(size * .3) if o.get("fall") else 0
    y, x, out = (cb.H - 90 - size - drop * (n - 1) // 2 if drop else cb.H - 150 - size), LEFT - 18, []
    for i, c in enumerate(word):
        wide = compose.text_px(c, size, 900, 0) or size * .7
        turn = i * 4 if drop else 0
        out.append(f'<div style="position:absolute;left:{x:.0f}px;top:{y + i * drop // 2}px;font-size:{size}px;line-height:1;font-weight:900;transform:rotate({turn}deg);'
                   f'background:url(/{art}) {-i * 180 - 60}px {-120 - i * 40}px/1700px;-webkit-background-clip:text;background-clip:text;color:transparent">{html.escape(c)}</div>')
        x += wide * .955
    return f'<div data-t="object" role="img" aria-label="{html.escape(o.get("alt") or word)}">{"".join(out)}</div>'


def scene_labels(o, color):
    ground, ink, out = cb.ink(color, o.get("label_ground") or "base"), cb.ink(color, o.get("label_ink") or "type"), []
    for l in o["labels"]:
        x, y, w, h = label_box(o, l)
        tag = o.get("shape") == "tag"
        px = TAG[l.get("size", "m")] if tag else round(DISC[l.get("size", "m")] * .235)
        out.append(f'<div data-t="object" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.12;text-align:center;white-space:nowrap;font-size:{px}px;'
                   f'font-weight:800;letter-spacing:-.03em;color:{ink};background:{ground};border-radius:{"6px" if tag else "50%"};transform:rotate({o.get("turn") or 0}deg)">{html.escape(l["text"])}'
                   + (f'<span style="font-size:24px;line-height:1.2;font-weight:600;letter-spacing:0">{html.escape(l["who"])}</span>' if l.get("who") else "") + "</div>")
    return "".join(out)


def page(o, color, title=""):
    """the option's page, in cover_build.page's own frame, fonts and text boxes"""
    kind, art = o["layout"], (o.get("art") or {}).get("src") or ""
    if kind == "scene-labels":
        return cb.page(o, color, art, title).replace("</main>", scene_labels(o, color) + "</main>")
    plain = {**o, **({"claim": {}, "dek": {}, "label": {}} if kind == "type-only" else {})}
    whole = cb.page(plain, color, "", title)
    body = type_only(o, color) if kind == "type-only" else word_picture(o, color, art)
    ground = cb.ink(color, (o.get("grounds") or ["base"])[0])
    whole = re.sub(r'<img class="art"[^>]*>', lambda m: f'<div style="position:absolute;inset:0;background:{ground}"></div>' + body, whole)
    label = o.get("label") or {}
    if kind == "type-only" and label.get("text"):
        whole = whole.replace("</main>", text_div(html.escape(label["text"]), 640, 62, 368, 24, 700, hexes(o, color, "inks", ["type"])[0], "text-align:right") + "</main>")
    return whole


def main(argv):
    if len(argv) != 4:
        print(__doc__); return 2
    spec, color, facts = (json.loads(Path(p).read_text()) for p in argv[:3])
    out, bad = Path(argv[3]), 0
    out.mkdir(parents=True, exist_ok=True)
    for o in spec["options"]:
        if (p := problems(o, color, facts.get("facts", []))):
            bad += 1; print(f"✗ {o.get('id')}: " + "; ".join(p)); continue
        (out / f"{o['id']}.html").write_text(page(o, color, o.get("title") or "")); print(f"✓ {o['id']} · {o['layout']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
