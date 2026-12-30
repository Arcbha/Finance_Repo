#!/usr/bin/env python3
"""engine/cover_place.py — where the words of a cover stand, so that a solid box behind them is the last resort (offline; nothing calls it).

cover_build.settle() lays a flat plate behind a text box as soon as the picture has any detail in that box, also where every word
reads and also where only the empty end of the box touches the picture. This looks for the least change that keeps the words on calm
ground, in this order of preference:

    1  the place the artist planned                       4  another approved ink
    2  the words moved, or their lines broken elsewhere   5  a soft wash in the palette colour nearest to the picture there
    3  the picture lowered, or cropped a little closer    6  today's box, in the palette colour nearest to the picture

Every line is measured where its letters really stand, in the page's own font, against the render gate's own contrast (3:1 from 72 px,
4.5:1 below; editorial.contrast in small neighbourhoods) with a margin. No model, no request, no random choice: the same spec and picture
always give the same page. A `plate` the artist asked for is a design, not a repair: it stays, and its words are not moved.

A cover that today's settle() leaves without a box and with its coloured word keeps exactly the page it has now.

    from cover_place import settled, page
    option, notes = settled(option, picture_path, color)   # a changed copy; the spec stays the artist's
    html = page(option, color, picture_path, title)
"""
import copy
import html
import json
import math
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

import cover_build as cb

W, H, SIDE = cb.W, cb.H, cb.SIDE
TOP, BOTTOM = cb.BAND + 8, H - cb.FOOT
KINDS = ("label", "claim", "dek")
STEP = 6                       # px: the grid the words move on
RIGHT = 132                    # px: the furthest the words step in from the planned edge
CLEAR = {"label": (14, 20), "claim": (6, 20), "dek": (12, 20)}      # px of calm ground around the letters, above and below, left and right
UNDER = 26                     # px of calm ground under the last line: a subject that sways in the cover's clip must not reach it
GAP = 32                       # px: the least space between two blocks (spacing.py asks 28)
FAINT = 0.10                   # share of a neighbourhood that may miss the contrast; the render gate refuses at 0.25
STEP_SEEN = 20                 # of 255: how much a colour changes over 10 px where an object ends
CALM, SOFT = 0.012, 0.05       # share of edge pixels in a neighbourhood: calm ground; and what a line may still stand on, at a cost, if it
                               # reads with half as much contrast again
LOWER, RAISE, CLOSER = 300, 120, (1.06, 1.12)   # the picture goes down or up at most this far (cover_build.SHIFT), or this much closer
KEEP = 0.985                   # share of the picture's detail that must stay in the frame when it is cropped
WASH = (0.3, 0.45, 0.6)        # how strong the soft wash may be, weakest first
WEAK = {"a", "an", "the", "of", "to", "for", "in", "on", "at", "by", "its", "their", "and", "or", "as", "with", "from", "is", "are", "after", "over"}
COST = {"move": .3, "gap": .25, "break": .35, "ragged": .5, "size": 6, "lower": .55, "closer": .8, "ink": .6, "soft": 14, "across": 1.5}


def light(rgb):
    a = np.asarray(rgb, dtype=np.float32) / 255
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def size_of(b, kind):
    return int(b.get("size") or (28 if kind == "label" else 44))


def said(b):
    return [str(x) for x in b.get("lines") or ([b["text"]] if b.get("text") else [])]


@lru_cache(4096)
def wide(text, size, kind):
    return cb.set_width({"lines": [text], "size": size}, kind)[0]


def summed(m):
    return np.pad(m.astype(np.float32).cumsum(0, dtype=np.float64).cumsum(1), ((1, 0), (1, 0)))


class Ground:
    """one way the picture can stand, with what is needed to ask fast how any line would read on it"""

    def __init__(self, im, cost=0, how=None):
        from PIL import ImageFilter
        self.im, self.cost, self.how = im, cost, how or {}
        self.light = light(im)
        g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.FIND_EDGES)) >= cb.EDGE
        # the soft edge of ice, glass or a shadowed frame: a step in any colour over 10 px that the thin-edge filter misses
        soft = np.asarray(im.filter(ImageFilter.GaussianBlur(2.5))).astype(np.int16)
        step = np.zeros((H, W), np.int16)
        step[5:-5] = np.abs(soft[10:] - soft[:-10]).max(2)
        step[:, 5:-5] = np.maximum(step[:, 5:-5], np.abs(soft[:, 10:] - soft[:, :-10]).max(2))
        g = g | (step >= STEP_SEEN)
        g[:3], g[-3:], g[:, :3], g[:, -3:] = 0, 0, 0, 0
        self.edge = g
        self.edges = summed(g)
        self.faint = {}

    def misses(self, ink_light, least):
        key = (round(ink_light, 5), least)
        if key not in self.faint:
            hi, lo = np.maximum(self.light, ink_light) + .05, np.minimum(self.light, ink_light) + .05
            self.faint[key] = summed(hi / lo < least)
        return self.faint[key]


def share(table, y0, x0, h, w, ys, xs):
    """the mean of a map in a box of h × w at every (ys, xs)"""
    a, b = np.clip(ys + y0, 0, H)[:, None], np.clip(ys + y0 + h, 0, H)[:, None]
    c, d = np.clip(xs + x0, 0, W)[None], np.clip(xs + x0 + w, 0, W)[None]
    return (table[b, d] - table[a, d] - table[b, c] + table[a, c]) / max(1, h * w)


def standing(ground, lines, size, kind, ink_light, ys, xs, last=False):
    """for every place: what this block costs there; inf where a word would not read or would stand on the subject"""
    lh = size if kind == "claim" else round(size * 1.2)
    least, tile = (3.1 if size >= 72 else 4.7), max(48, round(size * 1.5))      # a hair over the gate's 3 and 4.5: another machine rounds differently
    out = np.zeros((len(ys), len(xs)))
    miss, near = ground.misses(ink_light, least), ground.misses(ink_light, least * 1.5)
    for i, text in enumerate(lines):
        w = wide(text.replace("*", ""), size, kind)
        n = max(1, round(w / tile))
        up, side = CLEAR[kind]
        m = max(1, round((w + 2 * side) / tile))
        busy = np.max([share(ground.edges, i * lh - up, round(j * (w + 2 * side) / m) - side, lh + 2 * up, round((w + 2 * side) / m), ys, xs) for j in range(m)], axis=0)
        worst = np.zeros_like(busy)
        thin = np.zeros_like(busy)
        for j in range(n):
            a = round(j * w / n)
            part = (i * lh, a, lh, round((j + 1) * w / n) - a, ys, xs)
            worst = np.maximum(worst, share(miss, *part))
            thin = np.maximum(thin, share(near, *part))
        if last and i == len(lines) - 1:
            busy = np.maximum(busy, share(ground.edges, (i + 1) * lh, 0, UNDER, w, ys, xs))
        bad = (worst > FAINT) | (busy > SOFT) | ((busy > CALM) & (thin > FAINT))
        out += np.where(bad, np.inf, np.maximum(0, busy - CALM) * COST["soft"])
    return out


def breaks(lines, size, kind, most, few=1, many=5):
    """other ways to break the same words, best first: [(cost, lines)]. A name keeps its words together and no line ends on a small word"""
    text = " ".join(lines)
    words = text.split()
    plain = [w.replace("*", "") for w in words]
    if any("*" in w for w in words) and text.count("*") != 2:
        return [(0, lines)]
    found = {tuple(lines): 0}
    n = len(words)
    spans = {(a, b): wide(" ".join(plain[a:b]), size, kind) for a in range(n) for b in range(a + 1, n + 1)}

    def glued(i):          # no break between word i-1 and i
        a, b = plain[i - 1], plain[i]
        name = i > 1 and a[:1].isupper() and b[:1].isupper() and a[-1] not in ".,;:?!"
        return name or bool(re.match(r"[₹$]?\d", a) and re.match(r"(?:crore|lakh|billion|million|trillion|per|%)", b))
    if n > 26:
        return [(0, lines)]
    cap = most
    for target in {cap, *(round(cap * k) for k in (.92, .84, .76, .68, .6, .52, .44))}:
        rows, a = [], 0
        while a < n:
            b = next((b for b in range(n, a, -1) if spans[a, b] <= target), a + 1)
            c = b
            while c > a + 1 and c < n and (plain[c - 1].lower() in WEAK or glued(c)):
                c -= 1
            b = c if c > a + 1 or not (c < n and plain[c - 1].lower() in WEAK) else b
            rows.append((a, b))
            a = b
        if not few <= len(rows) <= many or max(spans[r] for r in rows) > cap:
            continue
        ws = [spans[r] for r in rows]
        short = sum(1 for r in rows if r[1] - r[0] == 1) if kind == "claim" else int(ws[-1] < .3 * max(ws))
        torn = sum(bool(glued(b)) for a, b in rows[:-1])
        weak = sum(plain[b - 1].lower() in WEAK for a, b in rows[:-1])
        rag = 1 - sum(ws) / len(ws) / max(ws)
        out = tuple(" ".join(words[a:b]) for a, b in rows)
        if any(x.count("*") % 2 for x in out):
            continue                                     # an emphasis that would run over two lines
        found.setdefault(out, COST["break"] + COST["ragged"] * (rag + short * .4 + weak * .5 + torn * 3))
    return sorted(((c, list(x)) for x, c in found.items()), key=lambda r: (r[0], r[1]))[:6]


def ways(im, whole):
    """the picture as planned, lowered, and a little closer: [Ground], the cheapest change first"""
    from slide_fields import REGIONS
    out = [Ground(im)]
    detail = out[0].edge
    all_ = max(1, detail.sum())
    whole_at = lambda row: detail[max(0, row - 4):row + 4].mean()  # noqa: E731 — how much of something this cut would go through
    for k in (*range(12, 61, 12), *range(84, LOWER + 1, 24)):
        if cb.goes_on(im, k, 0) and detail[H - k:].sum() / all_ <= 1 - KEEP + .03:
            out.append((COST["lower"] * (.4 + k / 100 * .5), "lower", k))
    turned = im.transpose(1)                              # upside down: is the bottom plain enough to go on?
    for k in range(12, RAISE + 1, 12):
        if cb.goes_on(turned, k, 0) and detail[:k + 8].sum() / all_ <= (1 - KEEP) / 3 and whole_at(k) < .02:
            out.append((COST["lower"] * (.4 + k / 100 * .5), "higher", k))
    for z in CLOSER:
        w, h = W / z, H / z
        for px in (0, .5, 1):
            for py in (0, .5, 1):
                x, y = (W - w) * px, (H - h) * py
                if whole_at(round(y)) < .04 and detail[round(y):round(y + h), round(x):round(x + w)].sum() / all_ >= KEEP:
                    out.append((COST["closer"] * (z - 1) * 10, "closer", (z, px, py)))
    x0, y0, x1, y1 = REGIONS["wm"]
    return out[0], sorted(out[1:], key=lambda r: r[0]), (x0, y0, x1, y1)


def closer(whole, z, px, py):
    from PIL import Image
    w, h = whole.width / z, whole.height / z
    x, y = (whole.width - w) * px, (whole.height - h) * py
    return whole.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))


def raised(page, k):
    """the picture k px higher, the strip below it filled with its own foot mirrored"""
    return cb.lowered(page.transpose(1), k).transpose(1)


def pool(color):
    return [n for n in ("type", "type_soft", "accent_text", "loss", "gain", "counter_text", "counter_hi", "accent_hi", "accent", "base", "white", "black") if cb.ink(color, n)]


def arrange(o, ground, inks, ys, claims, deks, xs):
    """the cheapest places for the three blocks on this ground → (cost, {kind: {...}}) or None"""
    have = [k for k in KINDS if said(o.get(k) or {})]
    order = sorted(have, key=lambda k: o[k].get("y", 0))
    x_cost = COST["move"] * (xs - xs[0]) / 100
    plan = {k: o[k].get("y", 0) for k in have}
    tall = {}

    def maps(k, options):
        rows = []
        for extra, lines, size in options:
            lh = size if k == "claim" else round(size * 1.2)
            m = standing(ground, lines, size, k, inks[k], ys, xs, k == order[-1]) + extra
            end = ys + lh * len(lines)
            right = xs + max(wide(t.replace("*", ""), size, k) for t in lines)
            m[end > BOTTOM] = np.inf
            m[:, right > W - SIDE] = np.inf
            tall[k, len(rows)] = lh * len(lines)
            rows.append(m)
        return rows
    opts = {"claim": claims, "dek": deks, "label": [(0, said(o["label"]), size_of(o["label"], "label"))] if "label" in have else []}
    grid = {k: maps(k, opts[k]) for k in order}
    best = None
    # one block after another, downwards: the running best of "everything above, ending before y"
    height = {k: cb.box(o[k], k)[3] for k in have}
    # how many edges of the picture a reader's eye crosses between one block and the next: words of one story stand on one ground
    down = np.stack([(ground.edges[:, min(W, x + 420)] - ground.edges[:, x]) / 420 for x in xs], 1)
    states = [(0, None, None, {})]                                        # per choice of lines: (cost map, block above, its height, picks)
    for n, k in enumerate(order):
        new = []
        for cost, above, high, picks in states:
            for i, m in enumerate(grid[k]):
                total = m + COST["move"] * (np.abs(ys - plan[k]) / 100)[:, None] / len(order)
                if above is None:
                    new.append((total + x_cost, k, tall[k, i], {**picks, k: (i, None)}))
                    continue
                was = plan[k] - plan[above] - height[above]
                back = np.full(total.shape, -1)
                low = np.full(total.shape, np.inf)
                for r, y in enumerate(ys):
                    room = y - high - ys
                    ok = room >= (GAP if k == "dek" else GAP - 2)              # the carousel's spacing gate asks 32 under a headline: 30 stopped evening-2026-12-29-v3
                    if not ok.any() or not np.isfinite(total[r]).any():
                        continue
                    apart = np.minimum(np.abs(room[ok] - GAP), np.abs(room[ok] - max(GAP, was)))       # together, or as far apart as planned
                    c = cost[ok] + COST["gap"] * apart[:, None] / 100 + COST["across"] * (down[y] - down[ys[ok] + high] > 1.5)
                    a = c.argmin(0)
                    low[r], back[r] = c[a, np.arange(len(xs))], np.flatnonzero(ok)[a]
                new.append((total + low, k, tall[k, i], {**picks, k: (i, back)}))
        states = new
    for cost, _, _, picks in states:
        at = np.unravel_index(np.argmin(cost), cost.shape)
        if np.isfinite(cost[at]) and (best is None or cost[at] < best[0] - 1e-9):
            r, c, put = at[0], at[1], {}
            for k in reversed(order):
                i, back = picks[k]
                put[k] = {"x": int(xs[c]), "y": int(ys[r]), "lines": opts[k][i][1], "size": opts[k][i][2]}
                r = back[r, c] if back is not None else r
            best = (float(cost[at]), put)
    return best


def reads(ground, b, kind, hexed, calm=False):
    """does this block read where it stands? calm: and is there nothing of the picture under it at all"""
    ys, xs = np.array([b["y"]]), np.array([b["x"]])
    return bool(standing(ground, said(b), size_of(b, kind), kind, float(light(rgb(hexed))), ys, xs)[0, 0] <= (0 if calm else 1e9))


def emphasis(o, ground, color, strongest=1):
    """the coloured word keeps a colour: the planned one, else the approved colour that reads there and is nearest to it; else it is only bold"""
    import colorsys
    notes = []
    for k in ("claim", "dek"):
        b = o.get(k) or {}
        e = b.get("emph")
        row = next(((i, t) for i, t in enumerate(said(b)) if "*" in t), None)
        if not row or not cb.ink(color, e or ""):         # nothing coloured, or a colour the colorist never wrote
            continue
        i, t = row
        size = size_of(b, k)
        lh = size if k == "claim" else round(size * 1.2)
        before, word = t.split("*")[0], t.split("*")[1]
        least = 3 if size >= 72 else 4.5
        x = b["x"] + (wide(before, size, k) if before else 0)
        spot = ground.light[b["y"] + i * lh:b["y"] + (i + 1) * lh, x:min(W, x + wide(word, size, k))]
        if not spot.size:
            continue

        def worst(name):
            ink = float(light(rgb(cb.ink(color, name))))
            r = (np.maximum(spot, ink) + .05) / (np.minimum(spot, ink) + .05)
            return float((r < least * 1.03).mean())
        if worst(e) <= FAINT:
            continue
        hls = lambda n: colorsys.rgb_to_hls(*(v / 255 for v in rgb(cb.ink(color, n))))  # noqa: E731
        main = cb.ink(color, b.get("ink") or "type")
        # red and green mean loss and gain to a reader, so neither replaces a colour that had no such meaning
        named = [n for n in pool(color) if n not in ("type", "type_soft", "base", "white", "black", "loss", "gain") and cb.ink(color, n) != main and hls(n)[2] > .3 and worst(n) <= FAINT]
        far = lambda n: min(abs(hls(n)[0] - hls(e)[0]), 1 - abs(hls(n)[0] - hls(e)[0]))  # noqa: E731
        new = min(named, key=lambda n: (round(far(n), 3), n)) if named else None
        if not new and not o.get("wash"):
            token = near_token(ground, o, color, [k], least=cb.ink(color, e), soft=True)
            where = [(x - SPREAD, b["y"] + i * lh - 20, wide(word, size, k) + 2 * SPREAD, lh + 40)]
            for strength in [w for w in WASH if w <= strongest] if token else ():
                lit = light(washed(ground.im, where, token, strength))[b["y"] + i * lh:b["y"] + (i + 1) * lh, x:min(W, x + wide(word, size, k))]
                ink = float(light(rgb(cb.ink(color, e))))
                if ((np.maximum(lit, ink) + .05) / (np.minimum(lit, ink) + .05) < least * 1.03).mean() <= FAINT:
                    o["wash"] = {"color": token, "strength": strength, "boxes": where}
                    notes.append(f"a soft light ({strength:.0%}) behind the coloured word keeps its colour")
                    break
            if o.get("wash"):
                continue
        b["emph"] = new
        notes.append(f"the coloured word: {e} does not read here → {new or 'bold only'}")
    return notes


def near_token(ground, o, color, kinds, least=None, soft=False):
    """the approved flat colour closest to the picture around these words: what a wash or a panel is made of.
    soft: a wash may also be black or white, a panel never (the editor wants no white boxes)"""
    from PIL import Image
    rows = [cb.box(o[k], k) for k in kinds]
    x0, y0 = max(0, min(r[0] for r in rows) - 30), max(0, min(r[1] for r in rows) - 30)
    x1, y1 = min(W, max(r[0] + r[2] for r in rows) + 30), min(H, max(r[1] + r[3] for r in rows) + 30)
    lab = lambda im: np.asarray(im.convert("LAB")).astype(np.int16)  # noqa: E731
    mid = np.median(lab(ground.im.crop((x0, y0, x1, y1))).reshape(-1, 3), axis=0)
    names = {h.upper() for h in color.get("approved") or [] if isinstance(h, str) and cb.HEX.fullmatch(h)}
    names |= {cb.ink(color, n) for n in ("base", "plate", "ground") if cb.ink(color, n)} | ({"#000000", "#FFFFFF"} if soft else set())
    inks = [float(light(rgb(least)))] if least else [float(light(rgb(cb.ink(color, o[k].get("ink") or ("type_soft" if k == "label" else "type"))))) for k in kinds]

    def ok(h):
        v = float(light(rgb(h)))
        return all((max(v, i) + .05) / (min(v, i) + .05) >= 5 for i in inks)
    fit = [h for h in sorted(names) if ok(h) and not .25 < sum(rgb(h)) / 765 < .8]          # a strong colour would be an object of its own

    def dist(h):
        """a wash of another hue is a stain (grey-green on a rose shirt, E-640); black or white only deepens or pales the picture's own colour"""
        L, a, b = lab(Image.new("RGB", (1, 1), rgb(h)))[0, 0].astype(float) - (0, 128, 128)
        A, B, own, theirs = mid[1] - 128, mid[2] - 128, float(np.hypot(mid[1] - 128, mid[2] - 128)), float(np.hypot(a, b))
        stain = theirs if own < 6 or theirs < 6 else theirs * (1 - (a * A + b * B) / (own * theirs))
        return stain + .3 * abs(L - mid[0]) + (4 if h in ("#000000", "#FFFFFF") else 0)
    return min(fit, key=dist) if fit else None


def washed(im, boxes, hexed, strength, blur=None):
    """the picture under a soft wash: the words' own shape, spread wide, so no edge shows. The page draws the same with a CSS blur"""
    from PIL import Image, ImageDraw, ImageFilter
    m = Image.new("L", (W // 2, H // 2), 0)
    d = ImageDraw.Draw(m)
    for x, y, w, h in boxes:
        d.rectangle((x // 2, y // 2, (x + w) // 2, (y + h) // 2), fill=round(255 * strength))
    m = m.filter(ImageFilter.GaussianBlur((blur or BLUR) / 2)).resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), rgb(hexed)), im, m)


BLUR, SPREAD = 26, 40
DUSK, FALL = 0.72, 80          # the last step before a panel: the picture itself darkens or pales towards the edge the words stand at, over its whole width


def dusk(boxes):
    """a strong wash in the shape of the words is a box with soft edges. Where they stand at the head or the foot it is drawn as light falling off to that edge (E-648)
    → the one box, or [] for words in the middle of the page"""
    top, foot = min(b[1] for b in boxes), max(b[1] + b[3] for b in boxes)
    if foot < H * .52:
        return [(-3 * FALL, -3 * FALL, W + 6 * FALL, foot + 4 * FALL)]
    return [(-3 * FALL, top - FALL, W + 6 * FALL, H - top + 4 * FALL)] if top > H * .48 else []


def wash_boxes(o, kinds):
    out = []
    for k in kinds:
        size, x, y = size_of(o[k], k), o[k]["x"], o[k]["y"]
        lh = size if k == "claim" else round(size * 1.2)
        ws = [wide(t.replace("*", ""), size, k) for t in said(o[k])]
        out.append((x - SPREAD, y - SPREAD, max(ws) + 2 * SPREAD, lh * len(ws) + 2 * SPREAD))
    return out


def place(option, picture, color, position=None, between_sizes=False):
    """→ (the option with its words, inks, picture and, if need be, a wash settled; what was done, in plain words), or (None, []) when
    nothing without a box reads"""
    from PIL import Image
    o = copy.deepcopy(option)
    art = o.setdefault("art", {})
    have = [k for k in KINDS if said(o.get(k) or {})]
    whole = Image.open(picture).convert("RGB")
    im = cb.placed(picture, position or art.get("position", "50% 50%"))
    for k in have:
        o[k].update(x=max(SIDE, int(o[k].get("x", 60))), y=int(o[k].get("y", TOP)), size=size_of(o[k], k))
    base, others, wm = ways(im, whole)
    if art.get("stays") or art.get("shift"):              # filmed as it stands: nothing moves
        return None, []
    hexed = {k: cb.ink(color, o[k].get("ink") or ("type_soft" if k == "label" else "type")) for k in have}
    asked = {k: float(light(rgb(hexed[k]))) for k in have}
    if all(reads(base, o[k], k, hexed[k], calm=True) for k in have):
        return o, emphasis(o, base, color)
    x0 = min(o[k]["x"] for k in have)
    xs = np.array([x0 + d for d in range(0, RIGHT + 1, STEP * 2)])
    ys = np.arange(TOP, BOTTOM - 20, STEP)
    ys = np.unique(np.concatenate([ys, [o[k]["y"] for k in have]]))
    size = o["claim"]["size"]

    def headlines(sizes):
        out = []
        for s in sorted(sizes, reverse=True):
            for c, lines in breaks(said(o["claim"]), s, "claim", W - SIDE - x0):
                if cb.set_height(len(lines), s) <= H * cb.CLAIM_SHARE:
                    out.append((c + COST["size"] * max(0, 1 - s / size), lines, s))
        return sorted(out, key=lambda c: (c[0], c[1]))[:16]
    # the house's sizes first (carousel.ladder_problems: 96 ± 3, or one hero from 118 px)
    ladder = {size, 96, 93} | ({118} if size > 118 else set())
    ladder_claims = headlines({s for s in ladder if s <= size})
    between = headlines({round(96 * f) for f in (.95, .9, .85)} | {cb.CLAIM_MIN_PX}) if size >= 96 and between_sizes else []
    deks = []
    if "dek" in have:
        for s in dict.fromkeys((o["dek"]["size"], 42)):
            deks += [(c * .7 + COST["size"] * max(0, 1 - s / o["dek"]["size"]), lines, s) for c, lines in breaks(said(o["dek"]), s, "dek", W - SIDE - x0)]
    dark = max((n for n in ("type", "black") if cb.ink(color, n)), key=lambda n: n == "type")
    pale = next((n for n in ("base", "white") if cb.ink(color, n)), "white")
    sets = [(0, {})] + ([(COST["ink"] * .3, {"label": dark})] if "label" in have else []) + [(COST["ink"] * 2, {k: pale for k in have})]

    def mark(g):                          # does the wordmark still find an ink here?
        t = g.light[wm[1]:wm[3], wm[0]:wm[2]]
        lo, hi = np.percentile(t, 5), np.percentile(t, 95)
        if (g.edge[wm[1]:wm[3], wm[0]:wm[2]]).mean() > max(CALM, base.edge[wm[1]:wm[3], wm[0]:wm[2]].mean()) * 1.5:
            return 0                     # the subject has come under it
        return max(min(cb.contrast_l(v, lo), cb.contrast_l(v, hi)) for v in [float(light(rgb(cb.ink(color, n)))) for n in pool(color)])
    first = mark(base)

    def search(grounds):
        best, claims = None, between or ladder_claims
        for g in grounds:
            for extra, change in sets:
                if best and g.cost + extra >= best[0]:
                    continue
                got = arrange(o, g, {**asked, **{k: float(light(rgb(cb.ink(color, n)))) for k, n in change.items()}}, ys, claims, deks, xs)
                if got and (best is None or got[0] + g.cost + extra < best[0] - 1e-9):
                    best = (got[0] + g.cost + extra, got[1], g, change)
        return best
    best = search([base])
    for cost, how, v in others:
        if best and cost >= best[0]:
            break
        g = Ground(cb.lowered(im, v) if how == "lower" else raised(im, v) if how == "higher" else closer(whole if position is None and "position" not in art else im, *v), cost, {how: v})
        if mark(g) < min(3, first) - .01:
            continue
        got = search([g])
        if got and (best is None or got[0] < best[0]):
            best = got
    notes = []
    if best:
        _, put, g, change = best
        settle_into(o, put, change, notes)
        if "lower" in g.how:
            art["shift"] = g.how["lower"]
            notes.append(f"the picture {g.how['lower']} px lower")
        if "higher" in g.how:
            art["raise"] = g.how["higher"]
            notes.append(f"the picture {g.how['higher']} px higher")
        if "closer" in g.how:
            art["zoom"] = list(g.how["closer"])
            notes.append(f"the picture {round((g.how['closer'][0] - 1) * 100)} % closer")
        return o, notes + emphasis(o, g, color)
    # no calm place anywhere: a wash as weak as will do, from the planned place; then one panel
    lost = [k for k in have if not reads(base, o[k], k, hexed[k])]
    token = near_token(base, o, color, lost, soft=True)
    if token:
        for strength, shape, blur in [(s, list, None) for s in WASH] + [(DUSK, dusk, FALL)]:
            if not (under := shape(wash_boxes(o, lost))):
                continue
            g = Ground(washed(im, under, token, strength, blur))
            got = search([g])
            if got:
                trial = copy.deepcopy(o)
                settle_into(trial, got[1], got[3], note := [])
                if not (boxes := shape(wash_boxes(trial, lost))):
                    continue
                g2 = Ground(washed(im, boxes, token, strength, blur))
                inks = {k: cb.ink(color, trial[k].get("ink") or ("type_soft" if k == "label" else "type")) for k in have}
                if all(reads(g2, trial[k], k, inks[k]) for k in have):
                    trial["wash"] = {"color": token, "strength": strength, "boxes": boxes, **({"blur": blur} if blur else {})}
                    return trial, note + [f"the picture falls off ({strength:.0%}) towards the edge where the words stand" if blur else f"a soft wash ({strength:.0%}) behind the {' and the '.join(lost)}"] + emphasis(trial, g2, color)
    return None, []


COLOURLESS = (None, "type", "type_soft", "black", "white", "base")


def settled(option, picture, color, position=None, between_sizes=True):
    """what cover_build.settle() should give → (option, notes). Its own answer where that needs no box and keeps the coloured word;
    else the least change that does; else its boxes, in the palette's nearest colour instead of white"""
    was = copy.deepcopy(option)
    if any((was.get(k) or {}).get("plate") for k in KINDS):
        return was, ["the artist's own panel stays"]
    where = position or (was.get("art") or {}).get("position", "50% 50%")
    im = cb.placed(picture, where)
    notes = cb.settle(was, im, color)
    boxed = [k for k in KINDS if (was.get(k) or {}).get("plate")]
    lost = [k for k in KINDS if (option.get(k) or {}).get("emph") not in COLOURLESS and (was[k] or {}).get("emph") in COLOURLESS]
    if not boxed and not lost:
        return was, notes
    if boxed:
        # a size between the house's steps is refused by today's "Type ladder" gate: only where nothing else saves the picture, and it says so
        for between in (False, True)[:1 + between_sizes]:
            o, new = place(option, picture, color, position, between)
            if o:
                return o, new + ([f"{o['claim']['size']} px is between the house's headline sizes: allowed on a cover from 80 px, only where a full-size headline would hide the picture"] if between else [])
    shift = int((was.get("art") or {}).get("shift") or 0)
    g = Ground(cb.lowered(im, shift) if shift else im)
    for k in lost:                                    # the words read where they are: only the colour comes back, or nothing changes
        if was[k].get("plate"):
            continue
        only = {k: {**was[k], "emph": option[k]["emph"], "size": size_of(was[k], k)}}
        said_ = emphasis(only, g, color, strongest=WASH[0])
        if only[k]["emph"]:
            was[k]["emph"], notes = only[k]["emph"], notes + said_
            if only.get("wash"):
                was["wash"] = only["wash"]
    if boxed:
        if h := near_token(g, was, color, boxed):
            was["near"] = h
            for k in boxed:
                was[k]["plate"] = "near"
                was[k]["w"] = min(cb.box(was[k], k)[2], max(cb.set_width(was[k], k)) + 8)       # as wide as its words, not as its column
                # the coloured word was settled on the pale box; "lack" came out black on navy (E-640)
                ratio = lambda n: (max(x := float(light(rgb(cb.ink(color, n)))), y := float(light(rgb(h)))) + .05) / (min(x, y) + .05)  # noqa: E731
                asked_ = (option[k] or {}).get("emph")
                was[k]["emph"] = next((e for e in (asked_, was[k].get("emph")) if e and cb.ink(color, e) and ratio(e) >= (3.1 if size_of(was[k], k) >= 72 else 4.6)), None)
        notes = notes + ["no calmer place found: the box stays, in the palette's nearest pale or dark colour"]
    return was, notes


def settle_into(o, put, change, notes):
    for k, new in put.items():
        b = o[k]
        if (dx := new["x"] - b["x"]) or new["y"] != b["y"]:
            notes.append(f"the {k} moved {new['y'] - b['y']:+d} px" + (f", {dx:+d} px across" if dx else ""))
        if new["lines"] != said(b):
            notes.append(f"the {k} breaks as " + " / ".join(x.replace("*", "") for x in new["lines"]))
        if new["size"] != b["size"]:
            notes.append(f"the {k} {b['size']} → {new['size']} px")
        b.update(x=new["x"], y=new["y"], size=new["size"])
        if b.get("lines"):
            b["lines"] = new["lines"]
        b["w"] = min(W - SIDE - b["x"], max(wide(t.replace("*", ""), b["size"], k) for t in new["lines"]) + 8)
    for k, name in change.items():
        if (o[k].get("ink") or ("type_soft" if k == "label" else "type")) != name:
            notes.append(f"the {k} in {name}")
            o[k]["ink"] = name


def page(o, color, art_src, title):
    """cover_build.page with the closer or higher picture and the wash drawn between the picture and the words"""
    t = cb.page(o, {**color, "near": o["near"]} if o.get("near") else color, art_src, title)
    if z := (o.get("art") or {}).get("zoom"):
        k, px, py = z
        t = t.replace('id="art"', f'id="art" style="inset:auto;width:{W * k:.1f}px;height:{H * k:.1f}px;left:{-(k - 1) * W * px:.1f}px;top:{-(k - 1) * H * py:.1f}px"', 1)
    if k := (o.get("art") or {}).get("raise"):
        i = t.index('<img class="art" id="art"')
        t = t[:i] + f'<img class="art" src="/{art_src}" alt="" aria-hidden="true" style="top:{H - k}px;bottom:auto;transform:scaleY(-1)">\n  ' \
            + t[i:].replace('id="art"', f'id="art" style="top:{-k}px;bottom:auto"', 1)
    under = ""
    if w := o.get("wash"):
        rows = "".join(f'<i style="position:absolute;left:{x}px;top:{y}px;width:{a}px;height:{b}px;background:{w["color"]}"></i>' for x, y, a, b in w["boxes"])
        # the boxes are opaque inside one layer, so where two overlap the wash is not stronger
        under = f'<div data-static style="position:absolute;inset:0;opacity:{w["strength"]};filter:blur({w.get("blur") or BLUR}px)">{rows}</div>'
    if under:
        i = t.index('<div class="', t.index("<main>"))
        t = t[:i] + under + "\n  " + t[i:]
    return t
