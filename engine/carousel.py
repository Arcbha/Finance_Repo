#!/usr/bin/env python3
"""engine/carousel.py — Instagram carousels (4:5, 1080×1350): still slides and video slides, in the house look.

    python3 engine/carousel.py <slug>             render + audit → studio/carousels/<slug>/out/ (01.png, 02.mp4 …),
                                                   contact.jpg, audit.txt, caption.txt, and the RM Inbox preview
    python3 engine/carousel.py <slug> --audit     audit only (re-measures the last render's text)
    python3 engine/carousel.py <slug> --no-preview

Spec: studio/carousels/<slug>/carousel.json — the full format and the copy rules are in engine/CAROUSEL.md.
Slide types: cover · figure · chart · steps · compare · statement · photo · clip · end. A cover can be a poster-artist
poster: {"type": "cover", "poster": "<studio/posters slug>", "title": …} (engine/poster.py, carousel-cover mode).
Every slide shares a top bar (wordmark + n/N), a spine line that runs off the right edge into the next slide (swipe
continuity) and the reel themes (engine/themes.json). Video slides (clip) cut a window out of a studio reel or a video
asset, cropped to 4:5, with the same chrome burnt in.
Figures are data: every value on a figure/compare/steps slide carries a `cite` (notes.md row); chart % is computed
from the plotted points, never typed. The source the story came from never appears (engine/source_guard.py).
"""
import argparse, asyncio, glob, html, json, math, os, re, shutil, subprocess, sys
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import story  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
W, H = 1080, 1350
SCALE = [1]                      # carousel.json "supersample": 2 → everything is drawn at 2× (overlays at device scale 2, a scale-2 companion
                                 # reel) and scaled down with Lanczos to 1080×1350: same Instagram size, ultra-detailed (editor 2026-11-18)
MARGIN = 72                      # safe side margin (Instagram's 3:4 profile-grid crop takes 34 px a side)
TYPES = {"cover", "figure", "chart", "steps", "compare", "statement", "photo", "clip", "end", "meme", "news"}
THEMES = json.loads((ROOT / "engine/themes.json").read_text())
BRAND = json.loads((ROOT / "engine/brand.json").read_text())
FONTS = ROOT / "engine/runtime/fonts"
WILD_REG = ROOT / "studio/carousels/wild-looks.json"      # look → the carousel that owns it (a wild look is used once, ever)
LIMITS = {"slides": (3, 10), "cover_words": 9, "heading_words": 12, "slide_words": 38, "explain_words": 50, "label_words": 30, "label_words_data": 45, "label_lines": 12, "label_lines_data": 24}
DATA_KINDS = ("chart", "data-art", "versus", "map")   # slide kinds whose labels are table cells / chart marks   # explain_words: full sentences need room (editor 2026-11-18); 60 → 50 (editor 2026-11-28: "we have filled the slide with too much text")
SHOT_TXT = {}


class SpecError(Exception):
    pass


# ---------------------------------------------------------------- text helpers
def emph(s):
    """*accent*  *^gain*  *_loss*  (the reel scripts' emphasis marks) → spans; everything else escaped"""
    out = html.escape(str(s or ""))
    return re.sub(r"\*(\^|_)?([^*]+?)\*", lambda m: f'<span class="{ {"^": "pos", "_": "neg"}.get(m.group(1), "acc") }">{m.group(2)}</span>', out)


def plain(s):
    return re.sub(r"\*(\^|_)?([^*]+?)\*", r"\2", str(s or ""))


BODY_WORDS = 25            # under the heading of a deep dive's slide (SHAPES §6); slide_build.py checks it before any picture is bought


def slide_word_limit(s):
    return LIMITS["explain_words"] if s.get("slot") in ("explainer", "proof", "signature-return", "data", "signature-follow") or str(s.get("component", "")).startswith("BODY") else LIMITS["slide_words"]


LEGAL = re.compile(r"\s+(?:Ltd\.?|Limited|Pvt\.?|Private|\(India\)|India Ltd\.?)$", re.I)


SPLIT = re.compile(r"(?i)\b(?:demerg\w+|split\w*|spin-?offs?|spun|carved|hived|separated|break-?up|restructuring|parent)\b")
MOVES = re.compile(r"[₹$€£%]|\bper ?cent\b", re.I)
SENTENCE_END = re.compile(r"(?<=[.!?;])\s+|\n")


# a first word that is nobody's short name: "Indian investors" and "Indian Oil Corporation" are not Indian Railway cut short
PLAIN_FIRST = frozenset("Indian India National State Bank General United New First Central Union Life Power Oil Coal Steel Container Small Export".split())


class alone:
    """the first word of a company name of ≥ 2 words standing without the second ("Belrise manufacturing margin"), used like a compiled
    pattern. A parent is a company of its own: "the demerger split Vedanta into four companies" is not Vedanta Aluminium cut short, and
    code that filled it up told something false (E-267, E-297). It is meant beside a word for the split when the sentence prints no price
    or percentage; "after the split Vedanta fell 4%" is still asked whose 4% it is"""

    def __init__(self, brand, tail=""):
        first, rest = brand.split()[:2]
        # as the name is written, or in capitals: "drivers rent the battery" is a battery, not Battery Smart (E-168)
        # "Belrise UK Holdings" is another company with its own full name, not Belrise Industries cut short (test 34, E-225)
        other = r"(?!(?:\s+[A-Z][\w&]*){0,3}\s+(?:Holdings?|Group|Ltd|Limited|Inc|LLC|LLP|Plc|PLC|GmbH|Pvt|Private)\b)"
        # "Tata Steel rose" in a post on Tata Motors is another company, listed or not: filled up, it named the wrong one (E-494)
        import fig_meaning
        other += rf"(?!\s+(?!(?:{'|'.join(sorted(map(re.escape, fig_meaning.NOT_NAME - {'Consumer', 'Retail', 'Core'})))}|Shareholders?|Investors?|Board|Results?|Sales|Revenue|Profits?|Margins?)\b)[A-Z][a-z]+)"
        self.name = re.compile(r"(?!)" if first in PLAIN_FIRST else rf"\b(?:{re.escape(first)}|{re.escape(first.upper())})\b(?!['’]?s?\s+(?i:{re.escape(rest)})\b){other}{tail}")

    def finditer(self, text):
        for m in self.name.finditer(text):
            start = max((x.end() for x in SENTENCE_END.finditer(text, 0, m.start() + 1) if x.end() <= m.start()), default=0)
            sent = text[start:min((x.start() for x in SENTENCE_END.finditer(text, m.end())), default=len(text))]
            if not SPLIT.search(sent) or MOVES.search(sent):
                yield m

    def sub(self, new, text):
        out, at = "", 0
        for m in self.finditer(text):
            out, at = out + text[at:m.start()] + new(m), m.end()
        return out + text[at:]


def short_names(companies, copy_by, caption):
    """the editor's rule is "Kalyan Jewellers, never Kalyan": a name of ≥ 2 words, not the legal name on every line. "Rico Auto
    Industries Ltd" everywhere read like a filing (editor 2026-12-16); the legal suffix may appear once. copy_by: (slide, line).
    One rule for the plan (edition_plan.py, before anything is bought) and the audit's "Full company names".
    The cover's ticker tag ("NSE: BELRISE") is a symbol, not a short name, and a name broken over two set lines ("Belrise" /
    "Industries fell") is whole."""
    bad, copy_by = [], [(i, re.sub(r"\b(?:NSE|BSE):\s?[A-Z0-9&-]+", "", str(t))) for i, t in copy_by]
    for c in companies:
        brand = LEGAL.sub("", c).strip()
        if len(brand.split()) < 2:
            continue
        first, rest = brand.split()[:2]
        # two companies of one post may share their first word: "Bajaj Finserv" is not Bajaj Finance cut short
        kin = {LEGAL.sub("", x).strip().split()[1] for x in companies if x != c and len(LEGAL.sub("", x).strip().split()) > 1 and x.split()[0] == first} - {rest}
        pat, legal = alone(brand, "".join(rf"(?!\s+{re.escape(k)}\b)" for k in sorted(kin))), 0
        for i, t in [*copy_by, ("caption", caption)]:
            whole = any(j == i and re.match(rf"\s*{re.escape(rest)}\b", str(x), re.I) for j, x in copy_by)
            if any(not (whole and not t[m.end():].strip()) for m in pat.finditer(t)):
                bad.append(f"slide {i}: '{first}' alone — write '{first} {rest}' ('{t[:40]}')")
            legal += len(re.findall(rf"\b{re.escape(brand)}\s+(?:Ltd\.?|Limited)\b", t, re.I)) if brand != c else 0
        if legal > 1:
            bad.append(f"'{c}' {legal}× — the legal name once at most, then '{first} {rest}'")
    return bad


def words(s):
    return len(re.findall(r"[\w₹$%.,'’+−-]+", plain(s)))


def indian(x, dp=2):
    neg, x = x < 0, abs(x)
    whole, frac = f"{x:.{dp}f}".split(".") if dp else (f"{x:.0f}", "")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        head = ",".join(re.findall(r"\d{1,2}", head[::-1]))[::-1] if head else ""
        whole = head + "," + tail
    return ("−" if neg else "") + whole + (("." + frac) if dp else "")


def pct(a, b):
    v = (b / a - 1) * 100
    return v, ("+" if v >= 0 else "−") + f"{abs(v):.1f}%"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contrast(a, b):
    def lum(c):
        r = [v / 255 for v in c]
        r = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in r]
        return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------------------------------------------------------------- 2026-11-30 rules (editor: "we decided to get away with this
# noir earthy tags … also that round round design coming in slides we keep repeating") — E-076. Posts made before are exempt.
GRANDFATHERED_1130 = {"apl-apollo-tata-steel", "balrampur-chini-pla-plant", "evening-2026-11-27", "evening-2026-11-28", "evening-2026-11-29",
                      "evening-2026-11-29-2", "gold-rebound", "market-rally-nov25", "market-top5-nov26", "midday-2026-11-29", "midday-2026-11-29-v2",
                      "news-20261126-1717", "pharma-us-pricing-edge", "postmarket-2026-11-27", "premarket-2026-11-27", "premarket-2026-11-30",
                      "trump-tariff-exporters", "us-stocks-3-risks"}


def end_theme(d, s, n):
    """switch 37: the closing slide in the colours its own plan gives it. It took the cover's ground and the post's ink, which read on each other only as long as
    every cover was pale: on a deep one the follow line was 1.0:1 (rehearsal of evening-2026-12-29-v4, E-643)"""
    import compose
    cj = d / "color.json"
    color = json.loads(cj.read_text()) if cj.exists() else {}
    t = compose.tokens(color, s, n)
    whole = {**color, "ground": t["ground"], "type": t["ink"], "type_soft": t["soft"], "accent": t["accent"], "plate": t["ground"], "tint": t["ground"]}
    return post_theme(d, color=whole)


def post_theme(d, slide_number=None, color=None):
    """the engine-drawn parts of a post (chrome, engine slides, end card) take the colorist's own tokens from color.json — no theme
    name. A neutral structure fills only non-colour switches; every colour comes from color.json (iron gate)."""
    cj = d / "color.json"
    c = color or (json.loads(cj.read_text()) if cj.exists() else {})
    plan = (c.get("slides") or {}).get(str(slide_number), {})
    if plan.get("palette"):
        c = {**c, **plan["palette"], "type": plan.get("ink") or c.get("type")}
    g = c.get("ground") or c.get("base") or "#F4F4F2"
    g = [g] if isinstance(g, str) else list(g)
    ink = c.get("type") or ("#111111" if contrast(hex_rgb(g[0]), (255, 255, 255)) < 4.5 else "#FFFFFF")
    dark = contrast(hex_rgb(g[0]), (0, 0, 0)) < contrast(hex_rgb(g[0]), (255, 255, 255))
    acc = c.get("accent") or ink
    sub = c.get("type_soft") or ink
    on_acc = max((g[0], ink), key=lambda x: contrast(hex_rgb(x), hex_rgb(acc)))
    rgb = lambda h: ",".join(str(v) for v in hex_rgb(h))
    T = dict(THEMES["noir" if dark else "launch"])            # structure only (flags, caption modes) — colours replaced below
    T.update({"label": f"post · {c.get('theme', 'colorist tokens')}", "dark": dark,
              "canvas": [g[0], g[-1], g[-1]], "ink": ink, "inkRGB": rgb(ink), "sub": sub, "shadowRGB": "0,0,0",
              "accent": acc, "accentRGB": rgb(acc), "accentHi": acc, "accentText": acc, "onAccent": on_acc,
              "surf0": c.get("plate") or g[-1], "surf1": c.get("tint") or g[-1], "track": c.get("tint") or g[-1], "chip": c.get("plate") or g[-1],
              "line": c.get("tint") or sub, "gain": c.get("gain") or acc, "gainRGB": rgb(c.get("gain") or acc), "gainHi": c.get("gain") or acc,
              "loss": c.get("loss") or c.get("counter") or ink, "lossRGB": rgb(c.get("loss") or c.get("counter") or ink),
              "lossHi": c.get("loss") or c.get("counter") or ink, "field": [acc, acc, acc], "fieldGlow": acc, "fieldDeep": acc,
              "onField": on_acc, "onFieldRGB": rgb(on_acc)})
    return T


def ground_family(h):
    """'earth' = the warm-black / espresso / brown / umber / tan / stone-beige family the editor retired as a default (2026-11-30);
    'dark' = any ground at L* < 25. Measured in CIE L*a*b*."""
    L, a, b = _lab(h)
    C, hu = math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
    earth = ((L < 30 and 10 <= hu <= 110 and C >= 1.5) or (30 <= L < 70 and 15 <= hu <= 100 and 6 <= C <= 40)
             or (L >= 70 and 50 <= hu <= 100 and 5 <= C <= 26))
    noir = L < 22 and C < 10              # graphite / near-black / charcoal grounds — the "noir" look (editor 2026-12-01: banned)
    return {"earth": earth, "noir": noir, "dark": L < 25, "L": L}


EARTH_MAX, DARK_MAX = 2, 4                       # posts before 2026-12-01 only; from then: none at all
NO_EARTH_NOIR_SINCE = "2026-12-01T11:00:00Z"


def _preview_idx():
    try:
        return json.loads((ROOT / "studio/previews/index.json").read_text())
    except (OSError, ValueError):
        return {}
MOTIF_MEAS = {}                  # slug → engine/motif.py probe result, written into studio/carousels/motifs.json when the post passes


def ground_budget_problems(slug, slides):
    """(earth/noir problems, cover problems) for the 'Earth / noir budget' gate"""
    pal = [(i, (s.get("palette") or {}).get("ground")) for i, s in enumerate(slides, 1)]
    pal = [(i, g) for i, g in pal if isinstance(g, str) and g.startswith("#")]
    fam = {i: ground_family(g) for i, g in pal}
    earth = [i for i in fam if fam[i]["earth"]]
    dark = [i for i in fam if fam[i]["dark"]]
    probs = []
    if created_of(slug, _preview_idx(), None) >= NO_EARTH_NOIR_SINCE:
        # editor 2026-12-01: "remove Earthy Noir bullshit from everywhere": zero earth, zero noir grounds on any slide
        noir = [i for i in fam if fam[i]["noir"]]
        if earth: probs.append(f"earth grounds (warm black/espresso/brown/umber/tan/stone) on slides {earth}")
        if noir: probs.append(f"noir grounds (black/graphite/charcoal) on slides {noir}")
        return probs, earth, noir
    if len(earth) > EARTH_MAX:
        probs.append(f"{len(earth)} earth grounds (warm black/espresso/brown/tan/stone) on slides {earth}")
    if len(dark) > DARK_MAX:
        probs.append(f"{len(dark)} dark grounds on slides {dark}")
    reg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    prev = before(slug, reg)[-1:]
    if prev and 1 in fam and fam[1]["dark"]:
        pc = next((e["ground"] for e in reg[prev[0]] if e["slide"] == 1), None)
        if pc and ground_family(pc)["dark"]:
            probs.append(f"dark cover after a dark cover ({prev[0]} {pc})")
    return probs, earth, dark


def plan_problems(d, slides):
    """the colorist's per-slide plan (color.json "slides": {"2": {"palette": {ground, accent}}, …}) must be what was built —
    premarket-2026-11-30 planned dark 2/4/6 + paper 3/5/7 and shipped the opposite, unnoticed (E-076)"""
    cj = d / "color.json"
    c = json.loads(cj.read_text()) if cj.exists() else {}
    plan = c.get("slides") or {}
    if not plan:
        return ["color.json has no per-slide plan (\"slides\": {\"2\": {\"palette\": {\"ground\", \"accent\"}}, …}) — colorist `choose` writes it"]
    probs = []
    for i, s in enumerate(slides, 1):
        if i == 1 and s.get("poster"):
            continue                                  # the cover's colours live in its poster's color.json
        p = (plan.get(str(i)) or {})
        pp = p.get("palette") or {"ground": (p.get("ground") or [None])[0] if isinstance(p.get("ground"), list) else p.get("ground"), "accent": p.get("accent")}
        sp = s.get("palette") or {}
        if not pp.get("ground"):
            probs.append(f"slide {i}: not in the colorist's plan"); continue
        import slide_fields                           # a planned ground the earth/noir gate refuses was built as the nearest approved
        pp = {**pp, "ground": slide_fields.safe_ground(d.name, c, pp["ground"])} if delta_e(pp["ground"], sp.get("ground") or pp["ground"]) > 10 else pp
        for k in ("ground", "accent"):
            if pp.get(k) and sp.get(k) and delta_e(pp[k], sp[k]) > 10:
                probs.append(f"slide {i} {k} {sp[k]} ≠ plan {pp[k]}")
            elif pp.get(k) and not sp.get(k):
                probs.append(f"slide {i}: no palette.{k}")
    return probs


ARTWORK_KINDS = re.compile(r"^(premarket|postmarket|midday|evening)-(\d{4}-\d{2}-\d{2})")
ART_SHARE, ART_WINDOW = 0.6, 10
MEDIA = {"code-illustration", "isometric", "photo", "archive", "editor-art", "type", "document", "chart", "3d", "shader", "engraving",
         "riso", "collage", "texture", "map", "video"}
SVG_MEDIA = {"code-illustration", "isometric"}                 # hand-written SVG drawing (editor 2026-11-30: "more ways than more SVG")
RASTER_MEDIA = {"photo", "archive", "editor-art", "3d", "shader", "engraving", "riso", "collage", "texture", "video"}
SVG_MAX, RASTER_MIN = 3, 2
# editor 2026-12-01 (E-086): "Can we stop svg illustration totally. Upscale images and use." — posts made from this time
# have NO hand-drawn SVG/canvas slide (code-illustration, isometric); charts stay charts; pictures are pixels.
NO_SVG_SINCE = "2026-12-01T00:00:00Z"
SERIES_SINCE = "2026-12-01T00:00:00Z"   # "Same artist" for every post of the day (the 09:57Z post slipped under a 10:00Z cutoff)
SVG_FURNITURE = 24


def svg_sections(slug, slides):
    """per slide, hand-drawn figure primitives in its source HTML: inline SVG shapes inside the slide's <section id="sN">
    and 2D <canvas> elements (3D/shader canvases excepted) — the declared `medium` is not trusted alone (E-086)"""
    out = {}
    d = ROOT / "studio/carousels" / slug / "build"
    pages = [f.read_text(errors="ignore") for f in sorted(d.glob("*.html"))] if d.exists() else []
    for i, s in enumerate(slides, 1):
        chunks = []
        for pg in pages:
            mm = re.search(rf'<section[^>]*\bid="s{i}"[^>]*>(.*?)(?=<section\b|</body>|$)', pg, re.S)
            if mm:
                chunks.append(mm.group(1))
        own = []                                  # poster pages that paint this slide: slide 1's poster, <slug>-s<n>, a clip cut from a poster
        if s.get("poster"):
            own.append(s["poster"])
        own.append(f"{slug}-s{i}")
        own += re.findall(r"studio/posters/([\w.-]+)/", str(s.get("src", "")) + str((s.get("clip") or {}).get("src", "") if isinstance(s.get("clip"), dict) else ""))
        own += re.findall(r"poster-artist art ([\w.-]+)", str(s.get("source", "")))
        poster_page = False
        for name in dict.fromkeys(own):
            q = ROOT / "studio/posters" / name / "poster.html"
            if q.exists():
                chunks.append(q.read_text(errors="ignore"))
                poster_page = True
        blob = "\n".join(chunks)
        if not blob:
            continue
        shapes = len(re.findall(r"<(path|circle|ellipse|polygon|polyline|line|rect)\b", blob, re.I))
        gl = bool(re.search(r"stage3d|shader\.js|three(\.module)?(\.min)?\.js|webgl", blob))
        canv = 0
        if not gl and "<canvas" in blob:
            ids = re.findall(r'<canvas[^>]*\bid="([^"]+)"', blob)
            canv = max([canvas_calls(pg, i, ids) for pg in pages] + [0])
            if poster_page:              # a poster page draws for one slide only: every drawing call counts
                canv = max(canv, len(DRAW_CALL.findall(chunks[-1])))
        out[i] = (shapes, canv)
    return out


DRAW_CALL = re.compile(r"\.(beginPath|arc|arcTo|bezierCurveTo|quadraticCurveTo|lineTo|ellipse|moveTo|roundRect)\(")
CANVAS_DRAWN = 40       # static 2D drawing calls one slide's code may run (hatching, a gradient, grain) before it is a drawn figure


def canvas_calls(page, n, ids):
    """static count of 2D-canvas drawing calls reachable from slide n's draw code: function d<n>() or any function naming its
    canvas id, plus every page function they call (transitively)"""
    funcs, k = {}, 0
    for mm in re.finditer(r"function\s+(\w+)\s*\([^)]*\)\s*\{", page):
        a, depth, j = mm.end(), 1, mm.end()
        while j < len(page) and depth:
            depth += {"{": 1, "}": -1}.get(page[j], 0)
            j += 1
        funcs.setdefault(mm.group(1), page[a:j])
    seeds = [f for f, b in funcs.items() if f == f"d{n}" or any(f"'{c}'" in b or f'"{c}"' in b for c in ids)]
    seen, todo = set(), list(seeds)
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        todo += [g for g in re.findall(r"\b(\w+)\s*\(", funcs[f]) if g in funcs and g not in seen]
    return sum(len(DRAW_CALL.findall(funcs[f])) for f in seen) if seeds else 0


def _post_blob(slug, slides):
    texts = [(ROOT / "studio/carousels" / slug / "carousel.json").read_text(errors="ignore")] if (ROOT / "studio/carousels" / slug / "carousel.json").exists() else []
    for s in slides:
        if s.get("poster"):
            for f in ("poster.json", "poster.html"):
                q = ROOT / "studio/posters" / s["poster"] / f
                if q.exists():
                    texts.append(q.read_text(errors="ignore"))
    return "\n".join(texts)


def art_used_by():
    """post slug → the bookmark/editor art ids it shows (studio/artwork/*/art.json, status used or picked)"""
    out = {}
    for f in (ROOT / "studio/artwork").glob("*/art.json"):
        try:
            a = json.loads(f.read_text())
        except ValueError:
            continue
        if a.get("used_by") and a.get("status") in ("used", "picked"):
            out.setdefault(a["used_by"], []).append(a["id"])
    return out


TESTS_READ = {}


def unpublished_tests():
    """the posts whose build requests are marked as tests: nobody publishes them"""
    import validation_gate
    at = ROOT / "studio/schedule/build"
    key = (str(at), at.stat().st_mtime_ns) if at.is_dir() else None
    if key in TESTS_READ:                             # the likeness gate asks a dozen times a render
        return TESTS_READ[key]
    out = set()
    for f in at.glob("*.json"):
        try:
            r = json.loads(f.read_text())
        except ValueError:
            continue
        if isinstance(r, dict) and r.get("slug") and validation_gate.is_test(r):
            out.add(r["slug"])
    TESTS_READ.clear()
    TESTS_READ[key] = out
    return out


def before(slug, reg):
    """the posts of a rotation list that `slug` must differ from, oldest first. A post for the feed is held against the feed: five
    unpublished tests had filled the likeness window, so the next live post would have been compared with tests alone (E-415). The feed is
    every post not marked as a test: one built for its live date and then held back still counts, since nothing records what was
    published and the stricter reading costs nothing. A test is held against every post, as before"""
    tests = unpublished_tests()
    return [k for k in reg if not same_post(k, slug) and (slug in tests or k not in tests)]


def artwork_share(slug, slides):
    """(share incl. this post, uses_now, window posts) — editor 2026-11-30: 60 % of posts use the editor's artwork, 40 % our own.
    The share is of the editor's feed: seven unpublished test posts in the window took it from 90 % to 20 %, and every next post, its cover
    long bought, would have been refused for it (evening-2026-12-19-v2, E-401)"""
    used = art_used_by()
    blob = _post_blob(slug, slides)
    now = any(i in blob for i in used.get(slug, []))
    reg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    keep, tests = {}, unpublished_tests()
    import marks
    for k in reg:
        b = story.story(k, ROOT)
        if k not in tests and not same_post(k, slug) and not marks.stands(k):      # a cover on the company's own mark had no picture to choose: the next post doesn't pay for it
            keep.pop(b, None); keep[b] = k
    prev = list(keep.values())[-(ART_WINDOW - 1):]
    n_used = sum(1 for p in prev if used.get(p)) + (1 if now else 0)
    return n_used / (len(prev) + 1), now, prev


def artwork_problems(slug, slides):
    """editor 2026-11-30: "the idea of artwork is also to give you reference of the design taste I have … when you are doing your
    own you should inspire from the design taste you have, both used and unused. Make rule that 60% you will use artworks and 40%
    only yourself". Every new post records coverTest.artwork {offered, chose, why, taste}; a post that takes no picture names the
    taste it drew on; and while fewer than 60 % of the last 10 posts used artwork, this one must (when unused pictures remain)."""
    if not slides:
        return []
    ct = dict(slides[0].get("coverTest") or {})
    if slides[0].get("poster"):
        pj = ROOT / "studio/posters" / slides[0]["poster"] / "poster.json"
        if pj.exists():
            ct = {**(json.loads(pj.read_text()).get("coverTest") or {}), **ct}
    aw = ct.get("artwork") or {}
    probs = []
    share, now, prev = artwork_share(slug, slides)
    st = ROOT / "studio/artwork/status.json"
    unused = (json.loads(st.read_text()).get("unused", 0) if st.exists() else 0)
    import marks
    if not now and share < ART_SHARE and unused and not marks.stands(slug):        # E-722: real subjects first (editor 29 Dec 2026, 1 Jan 2027); the reason and the record are still asked for
        probs.append(f"artwork share {share:.0%} of the last {len(prev) + 1} posts (want ≥ {ART_SHARE:.0%}): this post takes a bookmark picture "
                     f"({unused} unused; schedule.py art taste/auto/choose → art use)")
    if not aw:
        probs.append("no coverTest.artwork {offered, chose, why, taste} on the cover")
    else:
        if "chose" not in aw:
            probs.append("coverTest.artwork.chose missing (the art id, or null)")
        if not aw.get("chose"):
            if len(str(aw.get("why", "")).split()) < 8:
                probs.append("chose none without a reason (coverTest.artwork.why, ≥ 8 words)")
            tz = aw.get("taste") or {}
            import art_direction
            led = ct.get("approach") == "direction" and art_direction.on(art_direction.APPROACHES, slug)       # off: every cover names one, as before
            if not led and not tz.get("from") or tz.get("from") and len(str(tz.get("took", "")).split()) < 5:
                probs.append("our own cover must still draw on the editor's taste: coverTest.artwork.taste {from: [1–3 bookmark ids], took: what you took}")
    return probs


# editor 2026-11-30: "Rotate the layout too, keep only the type fixed" — every slide declares its composition; the type system
# (faces, ladder, weights) stays the house's. E-078.
LAYOUTS = {
    "stack-top-left",     # kicker → heading → hero → body from the top-left (the pre-2026-11-30 house layout)
    "stack-bottom",       # the text block sits at the foot, the picture owns the upper two thirds
    "centered-poster",    # one centred axis: a poster headline over / under a central picture
    "statement",          # type only, huge, the words are the picture
    "split-vertical",     # picture | text, a hard vertical edge
    "split-horizontal",   # picture over text (or text over picture), a hard horizontal edge
    "numeral-bleed",      # a giant cropped number bleeds off the frame; text tucked in the open corner
    "full-bleed-caption", # a full-bleed picture with one caption line on a plate
    "magazine-columns",   # two text columns + an inset picture, editorial
    "cards-grid",         # 2–4 cards / tiles in a grid
    "frame-in-frame",     # the picture inside an object or window (a phone, a ticket, a frame), text around it
    "diagonal",           # the composition runs on a diagonal (a rising/falling axis)
    "timeline-rail",      # dates / steps along a rail (vertical or horizontal)
    "quote-portrait",     # a quote with its speaker's portrait
    "annotated-object",   # an object in the centre with callout labels around it
    "inset-zoom",         # a big picture with a magnified inset of one detail
    "corner-stack",       # the text block tucked into one corner, the picture fills the rest
    "map-callouts",       # a map with labelled points
}


def layout_problems(slug, slides):
    from collections import Counter
    probs = []
    bad = [f"{i}:{s.get('layout') or '—'}" for i, s in enumerate(slides, 1) if s.get("layout") not in LAYOUTS]
    if bad:
        probs.append("missing/unknown layout " + ", ".join(bad))
    c = Counter(s.get("layout") for s in slides if s.get("layout") in LAYOUTS)
    over = [f"{k}×{v}" for k, v in c.items() if v > 2]
    if over:
        probs.append("one layout on > 2 slides: " + ", ".join(over))
    nb = [f"{i}–{i + 1}" for i in range(1, len(slides)) if slides[i - 1].get("layout") and slides[i - 1].get("layout") == slides[i].get("layout")]
    if nb:
        probs.append("neighbours share a layout: slides " + ", ".join(nb))
    reg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    prev = before(slug, reg)[-1:]
    if prev and slides and slides[0].get("layout"):
        pj = ROOT / "studio/carousels" / prev[0] / "carousel.json"
        if pj.exists():
            pc = (json.loads(pj.read_text()).get("slides") or [{}])[0].get("layout")
            if pc and pc == slides[0]["layout"]:
                probs.append(f"cover layout {pc} = the last post's ({prev[0]})")
    return probs, c


def medium_problems(slides, series=False, no_svg=False):
    """ONE MEDIUM was a root cause of repetition (E-077): every slide hand-drawn SVG → circles, arcs, bars, glows.
    series=True (the cover is built on the editor's artwork, editor 2026-12-01): the post is ONE artist's series in that art's
    medium — the mix rules don't apply (they pushed the origami post off the paper); gate "Same artist" judges it instead."""
    from collections import Counter
    bad = [f"{i}:{s.get('medium') or '—'}" for i, s in enumerate(slides, 1) if s.get("medium") not in MEDIA]
    c = Counter(s.get("medium") for s in slides if s.get("medium") in MEDIA)
    probs = []
    if bad:
        probs.append("missing/unknown medium " + ", ".join(bad))
    if no_svg:
        drawn = [f"{i}:{s.get('medium')}" for i, s in enumerate(slides, 1) if s.get("medium") in SVG_MEDIA]
        if drawn:
            probs.append("SVG illustration is stopped (editor 2026-12-01): slide(s) " + ", ".join(drawn) + " — use the editor's art upscaled, a photo, archive print, 3D or shader")
    if series:
        return probs, c
    if len(c) < 3:
        probs.append(f"{len(c)} media ({', '.join(c) or '—'}), want ≥ 3")
    over = [f"{k}×{v}" for k, v in c.items() if v > 4]
    if over:
        probs.append("one medium on > 4 slides: " + ", ".join(over))
    n_svg = sum(v for k, v in c.items() if k in SVG_MEDIA)
    if n_svg > SVG_MAX:
        probs.append(f"{n_svg} hand-drawn SVG slides (code-illustration/isometric), want ≤ {SVG_MAX}")
    n_ras = sum(v for k, v in c.items() if k in RASTER_MEDIA)
    if n_ras < RASTER_MIN:
        probs.append(f"{n_ras} slides in a picture medium (photo, archive, editor art, 3d, shader, engraving, riso, collage, texture), want ≥ {RASTER_MIN}")
    return probs, c


def css_rgb(s):
    m = re.findall(r"[\d.]+", s)
    return tuple(int(float(v)) for v in m[:3]) if len(m) >= 3 else (0, 0, 0)


# ---------------------------------------------------------------- spec
def news_items(slug):
    meta = ROOT / "news/inbox" / slug / "meta.json"
    items = json.loads(meta.read_text()).get("newsSlides") if meta.is_file() else None
    if items is None:
        return None
    if not isinstance(items, list) or not 1 <= len(items) <= 7:
        raise SpecError("Daily News requires 1–7 stories.")
    for n, item in enumerate(items, 2):
        if not isinstance(item, dict) or any(
            not isinstance(item.get(field), str) or not item[field].strip()
            for field in ("headline", "content")
        ):
            raise SpecError(f"slide {n}: enter a headline and content.")
        if item.get("visual") not in ("infographic", "background"):
            raise SpecError(f"slide {n}: choose infographic or background.")
    return items


def load_news_slides(d, slides, items):
    from PIL import Image

    if len(slides) != len(items) + 1 or slides[0].get("type") != "cover":
        raise SpecError("Daily News requires a cover followed by one slide per submitted story.")
    asset_dir = (d / "assets").resolve()
    fingerprints = set()
    for n, (slide, item) in enumerate(zip(slides[1:], items), 2):
        if slide.get("type") != "news" or slide.get("visual") != item["visual"]:
            raise SpecError(f"slide {n}: use type 'news' and the submitted visual type {item['visual']!r}.")
        path = (ROOT / slide.get("image", "")).resolve()
        if not path.is_relative_to(asset_dir) or not path.is_file():
            raise SpecError(f"slide {n}: provide a fresh raster visual in this carousel's assets directory.")
        try:
            with Image.open(path) as image:
                pixels = image.convert("RGBA")
                fingerprint = (pixels.size, sha256(pixels.tobytes()).digest())
        except OSError as exc:
            raise SpecError(f"slide {n}: the visual is not a readable raster image.") from exc
        if fingerprint in fingerprints:
            raise SpecError(f"slide {n}: its visual repeats an earlier slide.")
        fingerprints.add(fingerprint)
        slide.update(title=item["headline"].strip(), note=item["content"].strip())
        slide["copy"] = [slide["title"], slide["note"]]
        slide["_news_theme"] = post_theme(d, n)


def check_artwork(path, number):
    from PIL import Image
    try:
        with Image.open(path) as image:
            rgba = image.convert("RGBA")
            if not rgba.getbbox() or all(lo == hi for lo, hi in rgba.getextrema()):
                raise SpecError(f"slide {number}: blank artwork {path.name}")
    except OSError as exc:
        raise SpecError(f"slide {number}: unreadable artwork {path.name}") from exc


def load(slug):
    d = ROOT / "studio/carousels" / slug
    p = d / "carousel.json"
    if not p.exists():
        raise SpecError(f"{p.relative_to(ROOT)} not found — write it first (engine/CAROUSEL.md)")
    spec = json.loads(p.read_text())
    slides = spec.get("slides") or []
    items = news_items(slug)
    if items is not None:
        load_news_slides(d, slides, items)
    elif any(s.get("type") == "news" for s in slides):
        raise SpecError("News slides require newsSlides in the inbox story metadata.")
    if slug in GRANDFATHERED_1130 and spec.get("theme"):      # posts made with an engine theme tag render as they were
        theme = spec["theme"]
        if theme not in THEMES or theme.startswith("_"):
            raise SpecError(f"theme '{theme}' — use {', '.join(k for k in THEMES if not k.startswith('_'))}")
    else:                                                     # editor 2026-11-30: no more noir/ember/paper tags — the colorist's tokens are the theme
        THEMES["post"] = post_theme(d)
        theme = "post"
        import art_direction
        if art_direction.is_open(slug) and slides and slides[-1].get("type") == "end":
            slides[-1]["_news_theme"] = end_theme(d, slides[-1], len(slides))
    for i, s in enumerate(slides, 1):
        t = s.get("type")
        if t not in TYPES:
            raise SpecError(f"slide {i}: type '{t}' — use {', '.join(sorted(TYPES))}")
        need = {"cover": ["title"], "figure": ["value", "label"], "chart": ["series"], "steps": ["items"], "compare": ["left", "right"],
                "statement": ["text"], "photo": ["image"], "news": ["image"], "clip": ["src"], "end": ["line"], "meme": ["format", "captions"]}[t]
        for k in need:
            if k not in s:
                raise SpecError(f"slide {i} {t}: '{k}' is required")
        for img in [s.get("image")] if s.get("image") else []:
            if not (ROOT / img).exists():
                raise SpecError(f"slide {i}: image {img} not found (paths are repo-relative)")
            if t in ("photo", "news"):
                check_artwork(ROOT / img, i)
        if t == "steps" and not 2 <= len(s["items"]) <= 4:
            raise SpecError(f"slide {i} steps: 2–4 items, got {len(s['items'])}")
    return d, spec, slides, theme


def series_points(s):
    sr = s["series"]
    if isinstance(sr, dict) and "file" in sr:
        data = json.loads((ROOT / sr["file"]).read_text())
        ser = data["series"][sr["key"]]
        pts, label = ser["points"], sr.get("label") or ser.get("display", sr["key"])
    else:
        pts, label = sr["points"], sr.get("label", "")
    pts = [p for p in pts if (not s.get("from") or p["date"] >= s["from"]) and (not s.get("to") or p["date"] <= s["to"])]
    if len(pts) < 2:
        raise SpecError("chart: needs at least 2 points in the window")
    return pts, label


# ---------------------------------------------------------------- html
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fmt_date(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y[2:]}"


def chart_svg(pts, T, tone):
    x0, x1, y0, y1 = 0, W - 2 * MARGIN, 40, 520
    vals = [p["close"] for p in pts]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.12 or 1
    lo, hi = lo - pad, hi + pad
    X = lambda i: 20 + (x1 - 40) * i / (len(pts) - 1)          # 20 px inset: the end dots stay whole
    Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)
    line = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    area = line + f" L{X(len(pts) - 1):.1f},{y1} L{X(0):.1f},{y1} Z"
    col = {"pos": T["gain"], "neg": T["loss"]}.get(tone, T["accent"])
    base = Y(vals[0])
    return f'''<svg width="{x1}" height="{y1 + 10}" viewBox="0 0 {x1} {y1 + 10}">
  <defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity=".22"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>
  <line x1="0" y1="{base:.1f}" x2="{x1}" y2="{base:.1f}" stroke="{T['sub']}" stroke-opacity=".45" stroke-width="2" stroke-dasharray="6 10"/>
  <path d="{area}" fill="url(#ga)"/>
  <path d="{line}" fill="none" stroke="{col}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="{X(0):.1f}" cy="{Y(vals[0]):.1f}" r="11" fill="{T['surf0']}" stroke="{T['ink']}" stroke-width="5"/>
  <circle cx="{X(len(pts) - 1):.1f}" cy="{Y(vals[-1]):.1f}" r="15" fill="{col}" stroke="{T['surf0']}" stroke-width="6"/>
</svg>'''


def readable(fg, bg, toward, need=4.6):
    """nudge fg toward `toward` until it reads at `need`:1 on bg (theme greys sit just under AA on the canvas)"""
    a, b, c = hex_rgb(fg), hex_rgb(bg), hex_rgb(toward)
    for k in range(21):
        m = tuple(round(a[i] + (c[i] - a[i]) * k / 20) for i in range(3))
        if contrast(m, b) >= need:
            return "#%02x%02x%02x" % m
    return toward


POST_FONTS = {}                 # carousel.json "fonts": {"head": "Clash Display", "body": "Satoshi"} — the post's type pairing


def font_override():
    b, h = POST_FONTS.get("body"), POST_FONTS.get("head")
    out = f"#s,.body,.kick,.tag,.foot,.ct,.wm{{{{font-family:'{b}',Inter,sans-serif}}}}" if b else ""
    out += f".h1,.h2,.hero,.num,.vs{{{{font-family:'{h}',Inter,sans-serif;font-weight:600}}}}" if h else ""
    return out.replace("{{", "{").replace("}}", "}")


def css(T, transparent=False):
    f = FONTS.as_uri()
    T = {**T, "sub": readable(T["sub"], T["canvas"][1], T["ink"])}
    dark = T.get("dark")
    canvas = "transparent" if transparent else f"radial-gradient(120% 85% at 30% 0%, {T['canvas'][0]} 0%, {T['canvas'][1]} 55%, {T['canvas'][2]} 100%)"
    return f"""
@import url('{f}/library.css');
@font-face{{font-family:Inter;src:url({f}/Inter-Variable.woff2) format('woff2');font-weight:100 900}}
@font-face{{font-family:'RM Logo';src:url({f}/DMSerifDisplay.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{'transparent' if transparent else T['canvas'][1]}}}
#s{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Inter,sans-serif;color:{T['ink']};background:{canvas};
  font-feature-settings:'tnum' 1,'ss01' 1;-webkit-font-smoothing:antialiased}}
.abs{{position:absolute}}
{font_override()}
.bar{{left:{MARGIN}px;right:{MARGIN}px;top:58px;height:40px;display:flex;justify-content:space-between;align-items:center}}
.wm{{font-weight:650;font-size:28px}} .wm b{{font-weight:650;color:{T['accentText'] if 'accentText' in T else T['accent']}}}
.ct{{font-weight:600;font-size:24px;color:{T['sub']}}}
.spine{{left:0;width:{W}px;top:1218px;height:4px;background:{T['track']};border-radius:2px}}
.spine i{{position:absolute;left:0;top:0;height:4px;background:{T['accent']}}}
.spine u{{position:absolute;top:-9px;width:22px;height:22px;margin-left:-11px;border-radius:50%;background:{T['accent']};box-shadow:0 0 0 7px {T['canvas'][1] if not transparent else 'rgba(0,0,0,.25)'}}}
.foot{{left:{MARGIN}px;right:{MARGIN}px;top:1256px;height:40px;display:flex;justify-content:space-between;align-items:center;font-size:25px;font-weight:600;color:{T['sub']}}}
.box{{left:{MARGIN}px;right:{MARGIN}px;top:150px;height:1030px;display:flex;flex-direction:column;justify-content:center}}
.kick{{font-size:27px;font-weight:650;color:{T['accent']};margin-bottom:30px}}
.h1,.h2{{text-wrap:balance}} .body{{text-wrap:pretty}}
.h1{{font-size:104px;line-height:1.0;font-weight:700}}
.h2{{font-size:76px;line-height:1.05;font-weight:680}}
.body{{font-size:42px;line-height:1.28;font-weight:450;color:{T['ink']}}}
.sub{{color:{T['sub']}}}
.hero{{font-size:250px;line-height:.92;font-weight:720;white-space:nowrap}}
.hero.m{{font-size:180px}}
.tag{{font-size:26px;font-weight:650;color:{T['sub']}}}
.acc{{color:{T['accent']}}} .pos{{color:{T['gain']}}} .neg{{color:{T['loss']}}}
.card{{background:{T['surf0']};border-radius:34px;padding:40px 44px;box-shadow:0 0 0 1px rgba({T['inkRGB']},.06),0 2px 4px rgba({T['inkRGB']},.05),0 24px 50px rgba({T['inkRGB']},.09)}}
.step{{display:flex;gap:34px;align-items:flex-start;padding:30px 0;border-top:2px solid {T['line']}}}
.step:first-child{{border-top:0}}
.num{{flex:none;width:78px;height:78px;border-radius:50%;background:{T['accent']};color:{T['onAccent']};font-size:36px;font-weight:700;display:flex;align-items:center;justify-content:center}}
.cols{{display:flex;gap:24px}} .cols>.card{{flex:1;min-width:0;padding:36px 34px}}
.vs{{align-self:center;font-size:30px;font-weight:700;color:{T['sub']}}}
.photo{{left:0;top:0;width:{W}px;height:{H}px;background:#111 center/cover no-repeat;filter:grayscale(1) contrast(1.15) brightness(1.03)}}
.duo{{left:0;top:0;width:{W}px;height:{H}px;background:{T['accent']};mix-blend-mode:multiply;opacity:.5}}
.scrim{{left:0;right:0;bottom:0;height:820px;background:linear-gradient(180deg,rgba({T['inkRGB']},0) 0%,rgba({T['inkRGB']},.86) 62%,rgba({T['inkRGB']},.94) 100%)}}
.onp{{color:#fff}}
.swipe{{color:{T['accent']}}}
.dark .wm,.dark .ct,.dark .foot{{color:#fff}}
.inkdark .wm,.inkdark .ct,.inkdark .foot{{color:#1B1640}} .inkdark .wm b{{color:#4A3BE0}} .inkdark .swipe{{color:#4A3BE0}}
"""


POST_CHROME = {"count": False, "spine": False}   # editor 2026-11-18: no slide counter, no progress line (carousel.json "chrome" turns them back on)


def chrome(n, N, T, foot_left="", foot_right="", on_photo=False):
    prog = (n - 0.5) / N
    count = f'''<div class="ct" data-t data-bg="{'#000000' if on_photo else T['canvas'][1]}">{n:02d} / {N:02d}</div>''' if POST_CHROME.get("count") else ""
    spine = f'''<div class="abs spine"><i style="width:{prog * 100:.2f}%"></i><u style="left:{prog * 100:.2f}%"></u></div>''' if POST_CHROME.get("spine") else ""
    return f'''<div class="abs bar{' dark' if on_photo else ''}"><div class="wm" data-t data-bg="{'#000000' if on_photo else T['canvas'][1]}">{html.escape(BRAND['wordmark'][0])} <b>{html.escape(BRAND['wordmark'][1])}</b></div>
  {count}</div>
{spine}
<div class="abs foot{' dark' if on_photo else ''}"><span data-t data-bg="{'#000000' if on_photo else T['canvas'][1]}">{foot_left}</span><span data-t data-bg="{'#000000' if on_photo else T['canvas'][1]}">{foot_right}</span></div>'''


def meme_format(fid):
    p = ROOT / "studio/memes" / fid / "format.json"
    if not p.exists():
        raise SpecError(f"meme: no format '{fid}' (studio/memes/<id>/format.json — python3 engine/meme.py list)")
    f = json.loads(p.read_text())
    f["_template"] = next((q for q in p.parent.glob("template.*") if q.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")), None)
    return f


def meme_html(s, tx, bg):
    """the meme in its native format (studio/memes/README.md): template + captions in the meme's own font, a MEME chip, then
    our house lines under it (`under`, and `next` = the rehook)."""
    f = meme_format(s["format"]); caps = s["captions"]; ft = f.get("font", {})
    up = (lambda v: v.upper()) if ft.get("case") == "upper" else (lambda v: v)
    imp = (f"font-family:'{ft.get('family', 'Anton')}',Impact,sans-serif;font-size:{ft.get('size', 84)}px;line-height:1.02;color:{ft.get('fill', '#fff')};"
           f"-webkit-text-stroke:{ft.get('stroke_px', 10)}px {ft.get('stroke', '#000')};paint-order:stroke fill;text-align:center;text-wrap:balance")
    img = (f'<div style="position:absolute;inset:0;background:url({f["_template"].as_uri()}) {f.get("focus", "center")}/cover"></div>' if f["_template"] else
           '<div style="position:absolute;inset:0;background:repeating-linear-gradient(45deg,#2a2a2a 0 22px,#333 22px 44px);display:flex;align-items:center;justify-content:center;font:700 40px Inter;color:#bbb">TEMPLATE NEEDED</div>')
    lay, inner, bar = f.get("layout", "top-bottom"), "", ""
    if lay == "top-bottom":
        inner = (f'<div data-t data-bg="#000000" style="position:absolute;left:24px;right:24px;top:20px;{imp}">{html.escape(up(caps.get("top", "")))}</div>'
                 f'<div data-t data-bg="#000000" style="position:absolute;left:24px;right:24px;bottom:22px;{imp}">{html.escape(up(caps.get("bottom", "")))}</div>')
    elif lay == "labels":
        for L in f.get("labels", []):
            v = caps.get(L["key"], "")
            if v:
                inner += (f'<div data-t data-bg="#000000" style="position:absolute;left:{L["x"] * 100:.1f}%;top:{L["y"] * 100:.1f}%;transform:translate(-50%,-50%);'
                          f'{imp};font-size:{int(ft.get("size", 84) * .62)}px;white-space:nowrap">{html.escape(up(v))}</div>')
    else:                                                    # caption-bar: a white bar above the picture
        bar = (f'<div data-t data-bg="#FFFFFF" style="background:#fff;color:{ft.get("fill", "#111")};padding:26px 30px;font-family:\'{ft.get("family", "Inter")}\',Impact,sans-serif;'
               f'font-weight:{ft.get("weight", 600)};font-size:{ft.get("size", 44)}px;line-height:1.08;text-wrap:balance">{html.escape(up(caps.get("bar", "")))}</div>')   # meme text: always capitals (editor 2026-11-18)
    chip = ""                                            # the MEME tag sits in the kicker slot above the card (layout grid), not on the picture
    card = (f'<div style="border-radius:26px;overflow:hidden;background:#000;box-shadow:0 24px 50px rgba(0,0,0,.28)">{bar}'
            f'<div style="position:relative;height:{640 if bar else 760}px">{img}{inner}{chip}</div></div>')
    return tx("kick", s.get("kicker"), st("margin-bottom:24px;color:#4A3F35")) + card + tx("body", s.get("under"), st("margin-top:30px;font-weight:600")) + tx("body", s.get("next"), st("margin-top:14px;font-weight:700"))


def st(v):
    return f'style="{v}"'


def slide_colours(color):
    """every colour the colorist gave a slide: its ground and accent, and the type colours beside them. Only the first two were read, so a page
    set again in its own soft type stopped a finished post (E-653)"""
    return {x[k].upper() for s in (color.get("slides") or {}).values() if isinstance(s, dict) for x in (s, s.get("palette") or {}) for k in x
            if k in ("ground", "accent", "accent_text", "type", "type_soft", "counter") and isinstance(x[k], str) and x[k].startswith("#")}


POST_APPROVED = set()   # every hex the colorist approved for this post (color.json + its poster cover), for chromeColors


def brand_logo(r=48):
    """the editor's logo (engine/brand.json `logo`: red disc, ₹, a white rule, two lines of serif caps), never an "RM" monogram
    (editor 2026-12-14: "The rupee magazine logo is not this so dont use that"). Its colours are the editor's own palette,
    injected here at render like the flow-chart footer (E-100), never written into a post's sources."""
    L = BRAND.get("logo") or {}
    lines = "<br>".join(html.escape(x) for x in (L.get("lines") or ["THE RUPEE", "MAGAZINE"]))
    return (f'<div class="logo" style="flex:none;width:{2 * r}px;height:{2 * r}px;border-radius:50%;background:{L.get("bg", "#000000")};'
            f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{r * 0.07:.1f}px">'
            f'<span style="font-family:\'RM Logo\',serif;font-size:{r * 0.5:.1f}px;line-height:1;color:{L.get("ink", "#ffffff")}">{html.escape(L.get("symbol", "₹"))}</span>'
            f'<span style="display:block;width:{r * 1.3:.1f}px;height:{max(1.0, r * 0.035):.1f}px;background:{L.get("ink", "#ffffff")}"></span>'
            f'<span style="font-family:\'RM Logo\',serif;font-size:{r * 0.235:.1f}px;line-height:.98;text-align:center;color:{L.get("ink", "#ffffff")}">{lines}</span></div>')


def slide_html(s, n, N, T, transparent=False):
    T = s.get("_news_theme", T)
    t, bg, surf = s["type"], T["canvas"][1], T["surf0"]
    tx = lambda cls, v, extra="", b=None, hero=False: f'<div class="{cls}" data-t data-bg="{b or bg}"{" data-hero" if hero else ""} {extra}>{emph(v)}</div>' if v else ""
    kick = tx("kick", s.get("kicker"))
    foot_l, foot_r, on_photo, body = "", "", False, ""
    if t == "cover" and (s.get("clip") or s.get("poster")):   # clip/poster cover: the copy is burnt into the shot; the overlay is chrome + Swipe →
        on_photo = True
        foot_r = '' if s.get("swipe") is False else '<span class="swipe">Swipe →</span>'   # "swipe": false when the poster carries its own action pill
    elif t == "cover":
        fig = f'<div style="margin-top:56px">{tx("hero m", s["figure"], hero=True)}{tx("tag", s.get("figureLabel"), st("margin-top:18px"))}</div>' if s.get("figure") else ""
        body = f'{kick}{tx("h1", s["title"])}{tx("body sub", s.get("sub"), st("margin-top:34px"))}{fig}'
        foot_r = '<span class="swipe">Swipe →</span>'
    elif t == "figure":
        tone = {"pos": "pos", "neg": "neg"}.get(s.get("tone"), "")
        body = f'{kick}<div class="hero {tone}" data-t data-bg="{bg}" data-hero>{html.escape(s["value"])}</div>{tx("h2", s["label"], st("margin-top:40px"))}{tx("body sub", s.get("note"), st("margin-top:26px"))}'
    elif t == "chart":
        pts, label = series_points(s)
        v, txt = pct(pts[0]["close"], pts[-1]["close"])
        tone = "pos" if v >= 0 else "neg"
        s["_computed"] = txt
        body = f'''{kick}<div style="display:flex;align-items:baseline;gap:30px">
  <div class="hero m {tone}" data-t data-bg="{bg}" data-hero>{txt}</div>{tx("tag", label)}</div>
  {tx("h2", s.get("title"), st("margin-top:22px;font-size:96px"))}
  <div style="margin-top:40px">{chart_svg(pts, T, tone)}</div>
  <div style="display:flex;justify-content:space-between;margin-top:8px">
    <div class="tag" data-t data-bg="{bg}">{fmt_date(pts[0]['date'])} · {indian(pts[0]['close'])}</div>
    <div class="tag" data-t data-bg="{bg}">{fmt_date(pts[-1]['date'])} · {indian(pts[-1]['close'])}</div></div>'''
    elif t == "steps":
        items = "".join(f'''<div class="step"><div class="num">{it.get("n", k + 1)}</div><div style="flex:1;min-width:0">
          {tx("body", it["text"], b=surf)}{tx("h2", it.get("value"), st("margin-top:8px;font-size:56px"), b=surf)}</div></div>''' for k, it in enumerate(s["items"]))
        body = f'{kick}{tx("h2", s.get("title"), st("margin-bottom:34px"))}<div class="card" style="padding:14px 44px">{items}</div>'
    elif t == "compare":
        col = lambda c: f'''<div class="card">{tx("tag", c.get("label"), b=surf)}<div class="hero {c.get("tone", "")}" style="font-size:104px;margin:22px 0 14px" data-t data-bg="{surf}">{html.escape(c["value"])}</div>
          {tx("body sub", c.get("note"), st("font-size:34px"), b=surf)}</div>'''
        body = f'{kick}{tx("h2", s.get("title"), st("margin-bottom:44px"))}<div class="cols">{col(s["left"])}<div class="vs" data-t data-bg="{bg}">{html.escape(s.get("vs", "vs"))}</div>{col(s["right"])}</div>'
    elif t == "statement":
        body = f'{kick}{tx("h1", s["text"], st("font-size:96px;line-height:1.04"))}{tx("body sub", s.get("note"), st("margin-top:40px"))}'
    elif t == "news":
        visual = (ROOT / s["image"]).resolve().as_uri()
        headline = tx("h2", s["title"], st("font-size:64px"))
        content = tx("body", s["note"], st("margin-top:28px;font-size:38px;white-space:pre-line"))
        if s["visual"] == "infographic":
            img = f'<img alt="" src="{visual}" style="display:block;width:100%;height:520px;object-fit:contain;margin:28px 0">'
            body = f'{headline}{content}{img}' if s.get("layout") == "stack-top-left" else f'{img}{headline}{content}'
        else:
            # An opaque palette ground behind the copy keeps its contrast measurable over any artwork.
            body = f'<div style="margin-top:auto;background:{bg};padding:34px">{headline}{content}</div>'
    elif t == "photo":
        on_photo = True
        ink = T["ink"]
        body = f'''{tx("kick", s.get("kicker"), st("color:#fff;opacity:.9"), b=ink)}{tx("h2 onp", s.get("title"), "", b=ink)}{tx("body onp", s.get("note"), st("margin-top:24px;opacity:.92"), b=ink)}'''
        foot_l = html.escape(s.get("credit", ""))
    elif t == "clip":
        on_photo = True
        body = f'{tx("h2 onp", s.get("title"), st("text-shadow:0 2px 24px rgba(0,0,0,.5)"), b="#000000")}' if s.get("title") else ""
    elif t == "meme":
        body = meme_html(s, tx, bg)
    elif t == "end" and s.get("clip"):              # a moving end card: closing line + CTA are burnt into our own footage; chrome only
        on_photo = True
    elif t == "end":
        body = f'''{tx("h1", s["line"], st("font-size:96px"))}
  <div style="margin-top:70px;display:flex;align-items:center;gap:26px">{brand_logo(48)}
  <div><div class="wm" style="font-size:44px" data-t data-bg="{bg}">{html.escape(BRAND['wordmark'][0])} <b>{html.escape(BRAND['wordmark'][1])}</b></div>
  <div class="body sub" style="font-size:28px" data-t data-bg="{bg}">{html.escape(BRAND['tagline'])}</div></div></div>
  {tx("body", s.get("cta"), st("margin-top:64px;font-weight:600"))}'''
    if s.get("chromeInk") == "dark":                 # a light video slide: dark wordmark/footer (editor 2026-11-18, slide 2-3 contrast)
        on_photo = False
    box_style = ' style="justify-content:flex-end;padding-bottom:40px"' if t in ("photo", "clip") else ' style="justify-content:flex-start"' if t == "meme" else ""
    layers = ""
    if t == "news" and s["visual"] == "background":
        visual = (ROOT / s["image"]).resolve().as_uri()
        layers = (f'<img alt="" class="abs" src="{visual}" style="top:120px;width:100%;height:1080px;object-fit:cover">'
                  f'<div class="abs" style="top:120px;width:100%;height:180px;background:linear-gradient({bg},transparent)"></div>')
    if t == "photo":
        layers = f'<div class="abs photo" style="background-image:url({(ROOT / s["image"]).as_uri()})"></div><div class="abs duo"></div><div class="abs scrim"></div>'
    if t == "clip" and s.get("title"):
        layers = '<div class="abs scrim" style="height:560px"></div>'
    # per-slide chrome colours from the colorist (iron gate): {"wm", "brand", "swipe"} hexes, each must be in the post's
    # color.json "approved" list (e.g. a poster cover whose Swipe → sits over the creature's ink)
    cc = s.get("chromeColors") or {}
    if cc:
        okc = POST_APPROVED
        bad = [h for h in cc.values() if h.upper() not in okc and h.upper() not in ("#000000", "#FFFFFF")]
        if bad:
            raise SystemExit(f"chromeColors {bad} not approved in color.json (run the colorist: approve)")
        layers += ("<style>" + (f"#s .wm{{color:{cc['wm']}!important}}" if cc.get("wm") else "")
                   + (f"#s .wm b{{color:{cc['brand']}!important}}" if cc.get("brand") else "")
                   + (f"#s .swipe,#s .foot span:has(> .swipe){{color:{cc['swipe']}!important}}" if cc.get("swipe") else "")
                   # a slide drawn by the engine (meme frame, end card) on the post's own ground + ink instead of the theme canvas (E-051)
                   + (f"#s{{background:{cc['ground']}!important}}" if cc.get("ground") else "")
                   + (f"#s .box > [data-t],#s .box .body{{color:{cc['ink']}!important}}" if cc.get("ink") else "") + "</style>")
    if s.get("wmAt") == "centre":                    # art under its usual place: slide_fields.centre_wordmark (E-609)
        layers += "<style>#s .bar{justify-content:center}</style>"
    ch = chrome(n, N, T, foot_l, foot_r, on_photo).replace(f'data-bg="{T["canvas"][1]}"', f'data-bg="{(s.get("palette") or {}).get("ground", "#F4F2FB")}"') if s.get('chromeInk') == 'dark' else chrome(n, N, T, foot_l, foot_r, on_photo)
    if cc.get("ground"):                             # the contrast audit reads data-bg: point it at the real ground
        body = body.replace(f'data-bg="{bg}"', f'data-bg="{cc["ground"]}"')
        ch = ch.replace(f'data-bg="{bg}"', f'data-bg="{cc["ground"]}"')
    if cc.get("wmBg"):                               # what the wordmark really sits on (the contrast audit reads data-bg)
        ch = re.sub(r'(<div class="wm" data-t data-bg=")[^"]*', lambda m: m.group(1) + cc["wmBg"], ch)
    if cc.get("swipeBg"):
        ch = re.sub(r'data-bg="[^"]*"(><span class="swipe">)', lambda m: f'data-bg="{cc["swipeBg"]}"' + m.group(1), ch)
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{css(T, transparent)}</style></head>
<body><div id="s" class="{'dark' if on_photo else ''}{' inkdark' if s.get('chromeInk') == 'dark' else ''}">{layers}
{ch}
<div class="abs box"{box_style}>{body}</div></div></body></html>'''


# ---------------------------------------------------------------- render
MEASURE_JS = """() => [...document.querySelectorAll('[data-t]')].filter(e => e.textContent.trim()).map(e => {
  const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
  const kids = [...e.querySelectorAll('span,b,strong')].map(k => getComputedStyle(k).color);
  return {text: e.textContent.trim(), x: r.left, y: r.top, w: r.width, h: r.height, size: parseFloat(cs.fontSize),
          weight: parseInt(cs.fontWeight), color: cs.color, kids,
          ls: [e, ...e.querySelectorAll('*')].map(k => getComputedStyle(k)).filter(c => c.letterSpacing !== 'normal' && parseFloat(c.letterSpacing) !== 0).length,
          caps: [e, ...e.querySelectorAll('*')].some(k => getComputedStyle(k).textTransform === 'uppercase'), bg: e.dataset.bg, hero: e.hasAttribute('data-hero'),
          over: e.scrollWidth > e.clientWidth + 2 || (e.closest('.box') && e.closest('.box').scrollHeight > e.closest('.box').clientHeight + 2)}
})"""

FIT_JS = """() => document.querySelectorAll('.hero').forEach(e => {      // a hero figure always sits on one line: shrink to fit
  const p = e.parentElement, ps = getComputedStyle(p);
  const room = () => p.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight)
    - [...p.children].filter(c => c !== e && getComputedStyle(p).display === 'flex' && getComputedStyle(p).flexDirection !== 'column').reduce((n, c) => n + c.offsetWidth + 30, 0);
  let f = parseFloat(getComputedStyle(e).fontSize);
  while (e.scrollWidth > room() && f > 56) { f -= 4; e.style.fontSize = f + 'px' }
})"""


async def launch(p):
    try:
        return await p.chromium.launch()
    except Exception:  # noqa: BLE001 — a machine whose Playwright browser revision differs (cloud sessions)
        for exe in sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")) + [os.environ.get("CAROUSEL_CHROME", "")]:
            if exe and Path(exe).exists():
                return await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        raise


async def render_html(pages, measure=True):
    """pages: [(html, png_path, transparent)] → [measurements]"""
    from playwright.async_api import async_playwright
    out = []
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE[0])
        for doc, png, transparent in pages:
            tmp = png.with_suffix(".html")
            tmp.write_text(doc)
            await pg.goto(tmp.as_uri())
            await pg.evaluate("document.fonts.ready")
            # CSS photos and inline infographic images must both decode before capture.
            broken = await pg.evaluate(r"""async () => {
              const images = [...document.images];
              for (const node of document.querySelectorAll('*')) {
                for (const match of getComputedStyle(node).backgroundImage.matchAll(/url\("([^"]+)"\)/g)) {
                  const image = new Image();
                  image.src = match[1];
                  images.push(image);
                }
              }
              for (const image of images) {
                try { await image.decode(); } catch { return image.src.slice(0, 180); }
              }
              return null;
            }""")
            if broken is not None:
                raise SpecError(f"{png.name}: blank or undecodable artwork {broken}")
            await pg.evaluate(FIT_JS)
            await pg.wait_for_timeout(60)
            await pg.screenshot(path=str(png), omit_background=transparent)
            out.append(await pg.evaluate(MEASURE_JS) if measure else [])
            tmp.unlink()
        await b.close()
    return out


def clip_source(src):
    """a studio reel slug → its render (or, if that is an LFS pointer, the RM Inbox preview copy); else a repo path"""
    p = ROOT / src
    if p.suffix == ".mp4" and p.exists() and p.stat().st_size > 2048:
        return p
    for c in (ROOT / "studio/reels" / src / "renders" / f"{src}.mp4", ROOT / "studio/previews" / f"{src}.mp4"):
        if c.exists() and c.stat().st_size > 2048:
            return c
    raise SpecError(f"clip: no video for '{src}' (a studio reel slug with a render, or a repo-relative .mp4)")


GRID_CROP, GRID_EDGE, GRID_AIM = 34, 54, 72   # the profile grid crops 4:5 → 3:4 (34 px a side); cover text closer than 54 px to an edge
                                              # (< 20 px of air after the crop) fails, 54–72 px passes with a warning, ≥ 72 is the aim


def is_frame(s):
    """a `clip` slide with "frame": t → a STILL slide: that one frame of the companion reel (its lossless render.py still when
    one exists at build/stills/s_<t>.png, else the frame from the MP4), chrome laid over it. A bespoke designed still."""
    if s["type"] == "cover" and s.get("poster"):
        # a poster-artist cover: studio/posters/<slug>/poster.png (engine/poster.py) — a still, unless it carries a cover loop
        # clip {src: studio/posters/<slug>/loop.mp4, from, to} (engine/poster.py loop; studio/SHAPES.md §5)
        return not (isinstance(s.get("clip"), dict) and s["clip"].get("src") and s["clip"].get("frame") is None)
    if s["type"] in ("cover", "end") and isinstance(s.get("clip"), dict) and s["clip"].get("frame") is not None:
        return True                                   # a cover/end card shown as its finished frame (the Instagram grid thumbnail)
    return s["type"] == "clip" and s.get("frame") is not None


def is_video(s):
    """a `clip` slide, or a `cover` with a `clip` {src, from, to, y} (a moving cover whose copy is burnt into the shot)"""
    return (s["type"] == "clip" and not is_frame(s)) or (s["type"] in ("cover", "end") and isinstance(s.get("clip"), dict) and not is_frame(s))


def poster_dir(s):
    """slide 1 {"type": "cover", "poster": "<slug>"} → studio/posters/<slug> (a poster that passed engine/poster.py in carousel-cover mode)"""
    slug = s["poster"] if isinstance(s["poster"], str) else s["poster"].get("slug")
    d = ROOT / "studio/posters" / slug
    if not (d / "poster.png").exists():
        raise SpecError(f"cover.poster: no studio/posters/{slug}/poster.png (python3 engine/poster.py render {slug})")
    return d


def make_frame(s, overlay_png, out_png):
    from PIL import Image
    if s["type"] == "cover" and s.get("poster"):
        im = Image.open(poster_dir(s) / "poster.png").convert("RGB")
        if abs(im.width / im.height - W / H) > 0.01:
            raise SpecError(f"cover.poster is {im.width}×{im.height}: a carousel cover is 4:5")
        im = im.resize((W, H), Image.LANCZOS)
        ov = Image.open(overlay_png).convert("RGBA").resize((W, H), Image.LANCZOS)
        im.paste(ov, (0, 0), ov)
        im.save(out_png, optimize=True)
        return
    src = s["clip"] if s["type"] in ("cover", "end") else s
    t, y = float(src["frame"]), float(src.get("y", 0.5))
    still = ROOT / "studio/reels" / src["src"] / "build/stills" / f"s_{t:05.2f}.png"
    if (ROOT / src["src"]).suffix.lower() in (".png", ".jpg", ".jpeg"):   # a designed still (e.g. a bespoke slide page rendered at 2×)
        still = ROOT / src["src"]
        if not still.exists():
            raise SpecError(f"clip: no still at {src['src']}")
    if still.exists():
        im = Image.open(still).convert("RGB")
    else:
        tmp = out_png.with_suffix(".frame.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", str(clip_source(src["src"])), "-frames:v", "1", str(tmp)], check=True)
        im = Image.open(tmp).convert("RGB"); tmp.unlink()
    w, h = W, H                  # supersampled source → Lanczos down to the post size
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    top = round((im.height - h) * y)
    im = im.crop((0, top, w, top + h))
    ov = Image.open(overlay_png).convert("RGBA").resize((w, h), Image.LANCZOS)
    im.paste(ov, (0, 0), ov)
    im.save(out_png, optimize=True)


HOLD_DEFAULT = 3.0   # editor 2026-11-18: Instagram loops video slides and the most information is at the end, so every video slide
                     # ends on its last frame held still for a few seconds before the loop restarts (slide "hold": seconds, 0 = none)


MUSIC_OK = ("cc0", "pdm", "by", "by-sa")   # boostable: commercial use + edits allowed (studio/music/README.md)


def music_track(spec):
    """No sound in carousels (editor 2026-11-29: "dont put sound in carousals we will do manually from insta"): the editor adds
    music in Instagram, so a carousel never embeds a track — `music` in carousel.json fails gate "No sound" and is ignored here."""
    return None
    m = spec.get("music")
    if not m:
        return None
    d = ROOT / "studio/music" / m["track"]
    if not (d / "meta.json").exists():
        raise SpecError(f"music: no track '{m['track']}' (studio/music/<id>/meta.json — python3 engine/music.py list)")
    path = next((p for p in d.glob("track.*")), None)
    if not path:
        raise SpecError(f"music: {m['track']} has no track.* file")
    return json.loads((d / "meta.json").read_text()), path, m


def make_clip(s, overlay_png, out_mp4, hold=HOLD_DEFAULT, music=None):
    """music = (path, start_in_track, cfg): this slide's stretch of the post's track, so the song runs on across the swipes"""
    src = clip_source(s["src"])
    loops = int(s.get("_loops", 1))              # a seamless cover unit played back to back (cover_loop_clip, E-091)
    a, z = float(s.get("from", 0)), float(s.get("to", float(s.get("from", 0)) + 8))
    if not 2 <= z - a <= 60:
        raise SpecError(f"clip: window {a}–{z}s — 2 to 60 s")
    y = s.get("y", 0.5)          # where the 4:5 window sits on a 9:16 source (0 = top, 1 = bottom)
    pad = f",tpad=stop_mode=clone:stop_duration={hold:.2f}" if hold > 0 else ""
    w, h = W, H                  # the 2× source and overlay are scaled DOWN here (supersampling), never shipped at 2×
    vf = (f"[0:v]scale={w}:-2:flags=lanczos,crop={w}:{h}:0:'(ih-{h})*{y}',setsar=1[v];[1:v]scale={w}:{h}:flags=lanczos[ov];[v][ov]overlay=0:0:format=auto{pad},format=yuv420p[o]")
    dur = (z - a) + max(0.0, hold)
    # no sound (editor 2026-11-29): drop the source's audio and lay a SILENT stereo track — Instagram's Android share importer
    # still rejects soundless video (2026-11-19), and the editor adds the music in Instagram
    ins = ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
    amap = ["-map", "2:a", "-shortest"]
    music = None
    if music:
        mpath, mstart, cfg = music
        ins = ["-ss", f"{mstart:.3f}", "-t", f"{dur:.3f}", "-i", str(mpath)]
        lufs, gain = float(cfg.get("lufs", -14)), float(cfg.get("gain_db", 0))
        vf += (f";[2:a]afade=t=in:d=0.25,afade=t=out:st={max(0, dur - .45):.3f}:d=0.45,"
               f"loudnorm=I={lufs}:TP=-1:LRA=11,volume={gain}dB,aresample=44100[a]")
        amap = ["-map", "[a]"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-stream_loop", str(loops - 1)] if loops > 1 else []), "-ss", f"{a}", "-t", f"{z - a}", "-i", str(src), "-i", str(overlay_png), *ins,
                        "-filter_complex", vf, "-map", "[o]", *amap, "-c:v", "libx264", *(["-crf", "18"] if SCALE[0] == 1 else ["-crf", "16", "-maxrate", "6M", "-bufsize", "12M"]), "-preset", "medium" if SCALE[0] == 1 else "slow", "-tune", "film",   # ≤ 6 Mbps: Instagram re-encodes anyway; big files stall the phone share sheet (2026-11-19)
                        "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(out_mp4)], capture_output=True, text=True)
    if r.returncode:
        raise SpecError("clip: ffmpeg failed — " + r.stderr.strip()[-300:])


def clip_inputs(s, overlay_png, hold, music):
    """everything a video slide is made of, as one hash"""
    import hashlib
    h = hashlib.sha256(json.dumps([{k: s.get(k) for k in ("_loops", "from", "to", "y")}, hold, music, W, H, SCALE[0]], default=str).encode())
    for p in (clip_source(s["src"]), overlay_png):
        h.update(hashlib.sha256(Path(p).read_bytes()).digest())
    return h.hexdigest()


def keep_clip(d, f, key, old):
    """the last render's file again when nothing it is made of changed. Encoded anew, the same loop came out with other bytes on
    another GitHub machine; the review then counted the cover as a changed slide, and with four reworded slides that was enough for a
    whole second review instead of a short one (premarket-2026-12-23, E-174)"""
    import hashlib
    try:
        row = json.loads((d / "build/clips.json").read_text()).get(f.name) or {}
    except (OSError, ValueError):
        return False
    if not old or row.get("inputs") != key or row.get("sha256") != hashlib.sha256(old).hexdigest():
        return False
    f.write_bytes(old)
    return True


def note_clips(d, out, made):
    import hashlib
    p = d / "build/clips.json"
    if made or p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({n: {"inputs": k, "sha256": hashlib.sha256((out / n).read_bytes()).hexdigest()} for n, k in made.items()},
                                indent=1) + "\n")


def contact(out_dir, files, dest):
    from PIL import Image, ImageDraw
    tw, th, g = 324, 405, 10
    sheet = Image.new("RGB", (g + len(files) * (tw + g), th + 2 * g), (13, 18, 34))
    for k, f in enumerate(files):
        if f.suffix == ".png":
            im = Image.open(f).convert("RGB")
        else:
            frame = f.with_suffix(".jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(f), "-frames:v", "1", str(frame)], check=True)
            im = Image.open(frame).convert("RGB"); frame.unlink()
            ImageDraw.Draw(im).rounded_rectangle((W - 230, H - 120, W - 60, H - 60), 14, fill=(10, 92, 255))
            ImageDraw.Draw(im).text((W - 205, H - 108), "VIDEO", fill="white", font_size=34)
        sheet.paste(im.resize((tw, th)), (g + k * (tw + g), g))
    sheet.save(dest, quality=88)



# ---------------------------------------------------------------- rotation memory: palettes + fonts (editor 2026-11-18)
# "In the 3rd slide same repeat palette is used … also the same font is being used like last time." Reels had palette
# novelty (color_check.py, T17 "a new ground every reel") but carousels had no palette check and fonts had no ledger.
PALETTE_REG = ROOT / "studio/carousels/palettes.json"     # slug → [{"slide": n, "look", "ground", "accent"}]


def remember(slug, spec, slides):
    """rotation memory (palettes, motifs, fonts) for a post that passes its gates. E-336: it was written only by a full render that
    passed, and a controller post passes later, at certify (`--audit`), so the list stopped at evening-2026-12-16 and no newer post
    was ever compared with another."""
    preg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    preg.pop(slug, None)
    preg[slug] = [{"slide": n, "look": s.get("look"), **{k: s["palette"][k] for k in ("ground", "accent") if k in s["palette"]}}
                  for n, s in enumerate(slides, 1) if isinstance(s.get("palette"), dict)]
    PALETTE_REG.write_text(json.dumps(preg, indent=1, ensure_ascii=False) + "\n")
    if slug not in GRANDFATHERED_1130:      # the motif ledger: next posts' round-design budget reads it (E-076)
        import motif
        motif.record(slug, slides, MOTIF_MEAS.get(slug))
    freg = json.loads(FONT_REG.read_text()) if FONT_REG.exists() else {}
    freg.pop(slug, None)
    freg[slug] = {**(spec.get("fonts") or {}), "at": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    FONT_REG.write_text(json.dumps(freg, indent=1, ensure_ascii=False) + "\n")
FONT_REG = ROOT / "studio/type/used.json"                 # slug → {"head", "body", "at"}


def _lab(h):
    r, g, b = [c / 255 for c in hex_rgb(h)]
    lin = [((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in (r, g, b)]
    x = (lin[0] * .4124 + lin[1] * .3576 + lin[2] * .1805) / .95047
    y = lin[0] * .2126 + lin[1] * .7152 + lin[2] * .0722
    z = (lin[0] * .0193 + lin[1] * .1192 + lin[2] * .9505) / 1.08883
    f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def delta_e(a, b):
    return sum((p - q) ** 2 for p, q in zip(_lab(a), _lab(b))) ** .5


def same_post(a, b):
    """a rebuild, or a renamed redo with "replaces", replaces its earlier versions, which never publish: rotation gates compare a post
    with OTHER posts, never with its own drafts (2026-11-29: midday-2026-11-29-v2 failed font/follow rotation against v1, the draft it
    replaces). Two stories of one day are two posts, whatever their numbers (engine/story.py)"""
    return story.same(a, b, ROOT)


def palette_history(slug, n_posts=5, n_reels=5):
    """the slides of the last n carousels (palettes.json) + the last n reels' color.json (ground, accent)"""
    reg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    hist = [(f"{k} slide {e['slide']}", e["ground"], e.get("accent") or e["ground"]) for k in before(slug, reg)[-n_posts:] for e in reg[k]]
    reels = sorted((ROOT / "studio/reels").glob("*/color.json"), key=lambda q: q.stat().st_mtime)[-n_reels:]
    for c in reels:
        try:
            j = json.loads(c.read_text()); g = j.get("ground"); g = g[0] if isinstance(g, list) else g
            if g and j.get("accent") and c.parent.name not in (slug,):
                hist.append((f"reel {c.parent.name}", g, j["accent"]))
        except Exception:  # noqa: BLE001
            pass
    return hist


def font_history(slug, n_posts=6, n_reels=5):
    reg = json.loads(FONT_REG.read_text()) if FONT_REG.exists() else {}
    used = [(k, v.get("head","")) for k, v in [(k, reg[k]) for k in before(slug, reg)][-n_posts:]]
    reels = sorted((p for p in (ROOT / "studio/reels").iterdir() if (p / "shots").is_dir()), key=lambda q: q.stat().st_mtime)[-n_reels:]
    for r in reels:
        if r.name.startswith(slug.split("-")[0]) and "carousel" in r.name:
            continue
        txt = " ".join(f.read_text(errors="ignore") for f in (r / "shots").glob("*.js"))
        for fam in set(re.findall(r"'([A-Z][A-Za-z ]+?)'", txt)):
            used.append((f"reel {r.name}", fam))
    return used


def freshness(slug, d, spec, slides):
    """editor 2026-11-18: "show me which things are different from last [post] … font, colour etc." → freshness.md on every render:
    this post vs the last post (fonts, palettes, looks, meme) and each slide vs the one before it (ground/accent ΔE, look)."""
    preg = json.loads(PALETTE_REG.read_text()) if PALETTE_REG.exists() else {}
    freg = json.loads(FONT_REG.read_text()) if FONT_REG.exists() else {}
    prev = before(slug, preg)[-1:] or [None]
    last = prev[0]
    lf = freg.get(last, {}) if last else {}
    f = spec.get("fonts") or {}
    L = [f"# Freshness · {slug}", "", f"Compared with the last post: **{last or '—'}**. Written by engine/carousel.py on every render.", "",
         "## Post vs last post", "| | last post | this post | fresh? |", "|---|---|---|---|",
         f"| Headline face | {lf.get('head', '—')} | {f.get('head', '—')} | {'✓ new' if lf.get('head') != f.get('head') else '✗ same'} |",
         f"| Body face | {lf.get('body', '—')} | {f.get('body', '—')} | {'✓ new' if lf.get('body') != f.get('body') else '= fixed by the editor (roster.fixed.body)'} |"]
    lp = preg.get(last, []) if last else []
    def fmt(e): return f"`{e.get('look')}` {e['ground']} / {e.get('accent') or '—'}"
    for n, sl in enumerate(slides, 1):
        pl = sl.get("palette")
        old = next((e for e in lp if e["slide"] == n), None)
        if not pl or sl["type"] == "meme":
            L.append(f"| Slide {n} | {fmt(old) if old else '—'} | `{sl.get('look')}` ({sl.get('source', '')}) | ✓ {'meme format ' + sl.get('format', '') if sl['type'] == 'meme' else ''} |")
            continue
        if old:
            dg, da = delta_e(pl["ground"], old["ground"]), (delta_e(pl["accent"], old["accent"]) if pl.get("accent") and old.get("accent") else 99)
            ok = dg >= 25 or da >= 20
            L.append(f"| Slide {n} | {fmt(old)} | `{sl.get('look')}` {pl['ground']} / {pl.get('accent', '—')} | {'✓' if ok else '✗'} ground ΔE {dg:.0f} · accent ΔE {da:.0f} |")
        else:
            L.append(f"| Slide {n} | — | `{sl.get('look')}` {pl['ground']} / {pl.get('accent', '—')} | ✓ |")
    L += ["", "## Slide to slide (the swipe must change ground, medium or scale)", "| swipe | from | to | ground ΔE | accent ΔE |", "|---|---|---|---|---|"]
    for n in range(1, len(slides)):
        a, b = slides[n - 1], slides[n]
        pa, pb = a.get("palette"), b.get("palette")
        dg = f"{delta_e(pa['ground'], pb['ground']):.0f}" if pa and pb else "photo"
        da = f"{delta_e(pa['accent'], pb['accent']):.0f}" if pa and pb and pa.get('accent') and pb.get('accent') else "—"
        L.append(f"| {n} → {n + 1} | `{a.get('look')}` | `{b.get('look')}` | {dg} | {da} |")
    (d / "freshness.md").write_text("\n".join(L) + "\n")
    return d / "freshness.md"


# ---------------------------------------------------------------- burnt-in copy: measure what the viewer actually sees
# (editor 2026-11-18: "so many font sizes? … why audit failed in typography rules" — the audit only measured the carousel's own
# HTML overlay, never the text inside the companion reel's video slides; E-039)
TYPE_TIERS = {"tag": 28, "body": 44, "heading": 96}          # px on the 1080 canvas; the hero is any ONE size ≥ 118 per slide
SHOT_TEXT_JS = """() => { const out = []; for (const e of document.querySelectorAll('body *')) {
  if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
  if (e.closest('[data-ui]')) continue;                      // interface chrome inside a shot (sheet letters, row numbers, a formula bar)
  let op = 1, el = e; while (el && el !== document.body) { const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') { op = 0; break } op *= parseFloat(cs.opacity); el = el.parentElement }
  if (op < 0.3) continue; const r = e.getBoundingClientRect(); if (r.width < 2 || r.bottom < 300 || r.top > 1620) continue;
  out.push({ text: [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' ').trim(), px: parseFloat(getComputedStyle(e).fontSize), y: r.top, l: r.left, r: r.right }) }
  return out }"""


def shot_text(slides):
    """{slide index: [{text, px}]} for every slide cut from a companion reel, measured on its final (held) frame"""
    import render as R
    from playwright.async_api import async_playwright
    want, out = {}, {}
    for i, s in enumerate(slides):
        if s["type"] == "cover" and s.get("poster"):
            mf = poster_dir(s) / "measure.json"
            if mf.exists():                         # brand chrome, credits and the object's own print are excluded, as for a reel cover
                out[i] = [{"text": x["text"], "px": x["px"], "y": x["t"], "l": x["l"], "r": x["r"]}
                          for x in json.loads(mf.read_text())["texts"] if x["role"] not in ("chrome", "credit", "object") and not x.get("bleed")]
            continue
        src = s.get("clip") if s["type"] in ("cover", "end") else s
        if not isinstance(src, dict) or not src.get("src") or s["type"] == "meme":
            continue
        pm = re.match(r"studio/posters/([^/]+)/poster\.(png|jpg)$", str(src["src"]))
        if pm and (ROOT / "studio/posters" / pm.group(1) / "measure.json").exists():   # a poster still used as a slide: measure its own print (E-050)
            mf = ROOT / "studio/posters" / pm.group(1) / "measure.json"
            out[i] = [{"text": x["text"], "px": x["px"], "y": x["t"], "l": x["l"], "r": x["r"]}
                      for x in json.loads(mf.read_text())["texts"] if x["role"] not in ("chrome", "credit", "object") and not x.get("bleed")]
            continue
        reel = ROOT / "studio/reels" / src["src"]
        if not (reel / "build/timeline.json").exists():
            continue
        t = float(src["frame"]) if src.get("frame") is not None else float(src.get("to", 8)) - 0.05
        want.setdefault(reel, []).append((i, t))
    if not want:
        return out
    port = R.serve()

    async def run():
        async with async_playwright() as p:
            for reel, items in want.items():
                b, pg = await R.open_page(p, R.page_url(port, reel), 1)
                for i, t in items:
                    await pg.evaluate(f"window.render({t})")
                    out[i] = await pg.evaluate(SHOT_TEXT_JS)
                await b.close()
    asyncio.run(run())
    return out


def ladder_problems(items, least=None):
    """least: the smallest headline a cover may carry besides the ladder's own (art_direction.least_headline)"""
    bad, heroes = [], set()
    if least and max((round(x["px"]) for x in items), default=0) >= TYPE_TIERS["heading"] - 3:
        least = None                        # the headline stands on the ladder: nothing smaller beside it takes the exception (E-631)
    top = max((round(x["px"]) for x in items), default=0)      # the exception is the headline's alone, never its context line's (E-637)
    for x in items:
        px = round(x["px"])
        if px >= 118:
            heroes.add(px); continue
        if not any(abs(px - v) <= (3 if v >= 90 else 2) for v in TYPE_TIERS.values()) and not (least and least <= px < TYPE_TIERS["heading"] and px >= top - 1):
            bad.append(f"{px}px '{x['text'][:24]}'")
    if len(heroes) > 1:
        bad.append("heroes at " + "/".join(f"{h}px" for h in sorted(heroes)) + " (one hero size a slide)")
    return bad


COVER_MOTION_SINCE = "2026-12-01T10:00:00Z"
COVER_HONEST_SINCE = "2026-12-08T12:00:00Z"     # E-090: Seedance motion + honesty gates on the cover loop
COVER_SEAMLESS_SINCE = "2026-12-08T18:00:00Z"   # E-091: the cover is one seamless unit played back to back, no frozen hold
COVER_SECONDS = 8.0                             # slide 1 ≈ 8 s: the loop unit repeated (engine/poster.py COVER_SECONDS)
SEAM_MAX = 2.5                                  # engine/poster.py SEAM_MAX


def cover_loop(s):
    """slide 1 that plays the poster's own seamless loop (studio/posters/<slug>/loop.mp4, engine/poster.py loop)"""
    c = s.get("clip") if s.get("type") == "cover" and s.get("poster") else None
    return isinstance(c, dict) and str(c.get("src", "")).startswith("studio/posters/") and str(c["src"]).endswith("/loop.mp4")


def cover_loop_clip(s):
    """E-091 (editor 2026-12-08: "if we are able to perfectly we can just loop first 4 second again to put it in a seamless way"):
    the loop unit played back to back to ≈ COVER_SECONDS, never cut mid-unit, never a frozen hold. Returns (clip spec, hold)."""
    src = clip_source(s["clip"]["src"])
    unit = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                capture_output=True, text=True, check=True).stdout.strip() or 4.0)
    reps = max(1, round(COVER_SECONDS / unit))
    return {**s["clip"], "from": 0, "to": round(unit * reps, 3), "_loops": reps}, 0.0


def video_motion(path, seconds=4.0):
    """(peak, mean) share of the frame that moves in the first seconds of a video slide — engine/poster.py loop_motion"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(seconds), "-i", str(path), "-vf", "scale=216:270,format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    if not raw:
        return None
    from poster import loop_motion                             # one measure for the loop and the slide, in colour (E-500)
    return loop_motion(np.frombuffer(raw, np.uint8).reshape(-1, 270, 216, 3))


def depth_of(path):
    """the reels' Netflix-vs-Discovery measure (style_audit.py, T17) on one slide: flat share + cinema score"""
    import numpy as np
    vf = "scale=108:135" if str(path).lower().endswith((".png", ".jpg", ".jpeg")) else "fps=1,scale=108:135"   # fps=1 on a still gives 0 frames (E-050)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", vf, "-frames:v", "12", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if not raw:
        return None
    F = np.frombuffer(raw, np.uint8).reshape(-1, 135, 108, 3).astype(float)
    flat = np.array([(np.abs(f - np.median(f.reshape(-1, 3), 0)).max(2) < 14).mean() for f in F])
    L = F @ [0.299, 0.587, 0.114]
    depth = float(np.mean([np.percentile(x, 90) - np.percentile(x, 10) for x in L]))
    sat = float(np.mean((F.max(3) - F.min(3)) / (F.max(3) + 1e-3)))
    return {"flat": float(flat.mean()), "cinema": depth / 90 + sat / 0.45 + (1 - float((flat > 0.55).mean()))}


# plain English on explainer slides (editor 2026-11-18: "how were rivals capped? price or quantity … use full English sentences in
# explainer slides else it will get skipped … 'Volume was the edge'? by whom? … 80% what? … hard to copy what?")
# "capped nine straight sessions of gains" ends a run and limits nothing (E-547)
VAGUE = {r"\bcapped\b(?!(?: (?!(?:after|before|at|by|during|on|in|for|since|until|when)\b)[^\s.,;]+){0,4} (?:sessions?|run|rally|streak|gains?)\b)(?![^.]*\b(quantit|volume|price|amount|number)\w*)": "capped what: the quantity or the price?",
         r"^\s*(volume|scale|it|this|they)\b[^.]*\b(edge|next)\b": "whose edge / next for whom? name the subject",
         r"\bhard to copy\b(?![^.]*\b(like|such as|e\.g\.|inhaler|injectable|peptide|biosimilar))": "hard to copy: give the example",
         r"\bway out\b\s*:": "'way out: X' is a fragment; write the sentence"}


WRITING_FROM = "2026-12-17"      # post-level writing rules and the header-band check (E-105) apply to posts from this date
HEADER_INK_MAX = 1.8             # % of edge pixels in a slide picture's top 124 px; a baked-in wordmark measured 2.9 %, a clean ground ≤ 1 %


def grammar_post_date(slug, spec):
    import grammar
    return grammar.post_date(slug, spec)


def writing_rules(slug, spec):
    import grammar
    return grammar.rules_date(slug, spec) >= WRITING_FROM


def header_band_ink(path):
    from PIL import Image, ImageFilter
    import numpy as np
    im = Image.open(path).convert("L")
    w, h = im.size
    band = im.crop((0, 0, w, max(1, round(124 * h / 1350))))
    return float((np.asarray(band.filter(ImageFilter.FIND_EDGES)) > 60).mean() * 100)


def payment_problems(texts):
    # Check every slot, including titles, short overlays and poster text.
    return [f"name the expense or amount in '{t[:70]}'" for t in texts
            if re.search(r"\b(?:paid|spent|cost|pays?|spends?)\s+(?:this|that|it)(?:\s+much)?\s*(?:$|[.!?…])", t, re.I)]


NEG = re.compile(r"\b(?:didn't|didn’t|did not|wasn't|wasn’t|was not|weren't|isn't|isn’t|is not|aren't|don't|doesn't|"
                 r"won't|can't|never|nothing|no one|nobody|not)\b", re.I)


def negative_lines(s):
    """the headline-like lines that say what did not happen (gate "Say what happened"); also read when the words are written
    (slide_build.problems), before a picture is bought"""
    if s.get("type") == "meme":
        return []
    cp = [str(x) for x in (s.get("copy") or [])]
    heads = [s.get(k) for k in ("title", "kicker", "sub", "text", "line", "label")] + cp[:2] + [x for x in cp[2:] if len(x.split()) <= 12]
    # the rule is for headlines (T59). A body line may say what did not happen when that is the slide's own fact: "the board did not
    # seek the committee's recommendation" was refused three times, and the writer turned it into "skipped a committee's approval" (E-441)
    body = {str(x) for x in cp if x not in (s.get("heading"), s.get("dek"))} if s.get("heading") and NEG.search(str(s.get("fact") or "")) else set()
    return [t for h in heads if h and str(h) not in body and NEG.search(t := str(h).replace("*", ""))]


# a % that is a move says what moved and is no "% of what?" (test 21, sixth try, 2026-12-24: the desk's own sentence "Consulting
# revenue rose 5% in the quarter ended 30 November" was refused, and the rule had taught the writer "Gold climbed 1.3% of its value",
# which the reader called muddled; E-196)
MOVED = re.compile(r"\b(?:rose|rises?|risen|fell|falls?|fallen|gained|gains?|lost|loses?|jumped|jumps?|climbed|climbs?|dropped|drops?|"
                   r"slipped|slips?|grew|grows?|grown|declined|declines?|surged|surges?|slid|slides?|plunged|plunges?|soared|soars?|"
                   r"tumbled|tumbles?|eased|eases?|advanced|advances?|increased|increases?|decreased|decreases?|up|down|"
                   # "The stock reached ₹2,749 after rising nine sessions in a row, gaining over 18%" (evening-2026-12-18-v2 slide 3)
                   r"rising|falling|gaining|losing|jumping|climbing|dropping|slipping|growing|declining|surging|sliding|adding)\s+"
                   r"(?:by\s+|about\s+|nearly\s+|almost\s+|over\s+|around\s+|more than\s+|as much as\s+|up to\s+)?"
                   r"(?:[₹$]?\d[\d.,]*(?:\s+points?)?(?:,?\s+or\s+|\s*\())?"          # "gained 58.08 points, or 0.24%" is the same move (test 41)
                   r"[+−-]?\d[\d.,]*\s?%|%\s+(?:lower|higher)\b|%\s+(?:from|above|below|vs\.?|versus)\s+(?:its\b|the\b|their\b|previous\b|\w+day['’]s\b)[^.]*\bclose\b", re.I)


def english_problems(s, texts):
    if (s.get("slot") not in ("explainer", "proof", "signature-return", "data", "signature-follow") and not str(s.get("component", "")).startswith("BODY")) or s["type"] == "meme":
        return []
    bad = []
    for x in texts:
        t = x.strip()
        n = words(t)
        name_list = re.fullmatch(r"[A-Z][\w'’-]*(?: [A-Z][\w'’-]*)*(?:, (?:and )?[A-Z][\w'’-]*(?: [A-Z][\w'’-]*)*)+", t)   # a table label listing names (E-050)
        if n >= 5 and not name_list and not re.search(r"[.!?…]['’”)]?$", t):
            bad.append(f"not a full sentence: '{t[:40]}'")
        if "%" in t and n >= 3 and not re.fullmatch(r"[₹$]?[\d.,]+%?(?: to [₹$]?[\d.,]+%?)?", t) and not re.search(r"\bof\b|\bper\b|\bshare\b|\bmargin\b|\b(?:inflation|yields?|(?:interest|repo|lending|policy|deposit|benchmark) rates?|(?:target|rate) range|rates? (?:to|at|from) (?:an? |about |around )?(?=\d))\b", t, re.I) \
                and not MOVED.search(t):   # a bare figure ("99% to 90%") is a hero, not a sentence
            bad.append(f"% of what? '{t[:40]}'")
        for pat, why in VAGUE.items():
            if re.search(pat, t, re.I):
                bad.append(f"{why} ('{t[:36]}')")
    return bad

# ---------------------------------------------------------------- audit
# real acronyms stay in capitals; anything else in caps is shouting (editor 2026-11-18). A post adds its own in carousel.json `acronyms`.
ACRONYMS = set("NSE BSE SEBI RBI IPO QIP OFS FII FPI DII GDP CPI EV AI US UK USD INR LIC SBI HDFC ICICI TCS IT PAT EBITDA PE EPS ETF "
               "CEO CFO MD OMC PSU MSP FRP ESY PLA PET CAGR YoY QoQ GST UPI NBFC AMC SIP NAV MF DLF ONGC NTPC BPCL HPCL IOC "
               # market names that are acronyms (midday-2026-12-19 failed "Type case" on FTSE Russell)
               "FTSE MSCI IMF OPEC LME ADR GDR OECD WTO FOMC ECB BOJ NYSE ESG REIT AUM NPA CASA NII NIM ARPU EBIT ROE ROCE "
               "AMD WTI IST PMI WPI IIP FDI LTCG STCG STT TDS IRDAI PFRDA NCLT SAT CCI MCX NCDEX VIX SEZ PLI GIFT".split())
CAPS_OK = re.compile(r"^(?:(?:FY|CY)(?:\d\d){0,2}|Q[1-4]|H[12]|[A-Z]|II|III|IV|VI{1,3}|IX)$")      # a Roman numeral: "CPCB IV+", "Basel III" (E-555)


# the cover drives the story (editor 2026-11-26, COVER-PLAYBOOK §8): posts made before the rule keep their covers
COVER_STORY_GRANDFATHERED = {"us-stocks-3-risks", "balrampur-chini-pla-plant", "pharma-us-pricing-edge", "apl-apollo-tata-steel",
                             "market-rally-nov25"}


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


STORY_MODES = ("literal", "metaphor", "mix")


def cover_story_problems(ct):
    # the overall picture carries the context (literal, a metaphor charged with this story, or a mix); the slides need not repeat it.
    # Recorded, not keyword-matched: the judgement is the 3-second test (editor 2026-11-26, the green-bull cover)
    st, probs = ct.get("story") or {}, []
    for k, why in (("news", "the news in one line"), ("shows", "what the picture shows"), ("why", "how the picture tells this news")):
        if not str(st.get(k, "")).strip(): probs.append(f"coverTest.story.{k} missing ({why})")
    if st.get("mode") not in STORY_MODES: probs.append(f"coverTest.story.mode '{st.get('mode', '')}' (literal | metaphor | mix)")
    for n, r in enumerate(ct.get("inspiration") or [], 1):
        if not (isinstance(r, dict) and r.get("ref") and r.get("took") and r.get("ours")):
            probs.append(f"inspiration[{n}] needs ref + took (the grammar) + ours (from this story)")
    return probs


# the solo follow slide (editor 2026-11-25, studio/follow/README.md): every post made after the rule ends on it; these came before
# pre-market, post-market and both deep dives are 8 slides (editor 2026-11-27); premarket-2026-11-27 was built with 9 before the rule
FORMAT_SLUG = re.compile(r"(premarket|postmarket|midday|evening)-\d{4}-\d{2}-\d{2}(-v?\d+)?$")
FORMAT_SLIDES = 8
FORMAT_GRANDFATHERED = {"premarket-2026-11-27"}
FOLLOW_GRANDFATHERED = {"us-stocks-3-risks", "balrampur-chini-pla-plant", "pharma-us-pricing-edge", "apl-apollo-tata-steel"}


# the follow call on slide 3 (editor 2026-11-27, studio/follow/README.md "Slide 3"): every post made after this rule carries TWO
# signature artworks — the cover, and slide 3 = its regular story text over a signature background art plus "Follow Rupee
# Mechanics" with an arrow toward Instagram's Follow button — AND still ends on the solo follow slide (editor 2026-11-27, on
# trump-tariff-exporters: "last slide is not of follow rupee mechanics one … make one rule so it doesn't get missed"):
# receipt second-last, solo follow last. Both follow calls are also read off the rendered pictures (gate "Follow visible").
FOLLOW3_GRANDFATHERED = FOLLOW_GRANDFATHERED | {"market-rally-nov25", "market-top5-nov26", "news-20261126-1717"}
# no summary slide (editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required"): every
# post after these ends closing + CTA slide → solo follow slide; no slide is a `receipt` / recap
RECEIPT_GRANDFATHERED = FOLLOW3_GRANDFATHERED | {"gold-rebound", "premarket-2026-11-27", "trump-tariff-exporters"}
FOLLOW_ARROWS = ("up-left", "up", "up-right")          # Instagram shows "Follow" beside the page name above the post (top left)
TEXT_ON = ("open-space", "scrim", "plate")             # how slide 3 keeps its text readable over the art
# no arrow on slide 3 from 2026-11-28 (editor, on evening-2026-11-28: "stop showing arrow in 3rd slide now onwards, esp this
# long"): the follow call is the accent line in the slide's text only — no drawn arrow, pointer or ruler to Instagram's button.
# These posts were made with an arrow and keep it.
ARROW_ERA = {"evening-2026-11-27", "gold-rebound", "postmarket-2026-11-27", "premarket-2026-11-27", "trump-tariff-exporters"}
ARROW_KEYS = ("followArrow", "followArrowTip", "followPointer")


def follow3_problems(slug, slides):
    import follow as F
    if len(slides) < 5:
        return [f"{len(slides)} slides: follow on slide 3, the closing slide second-last and the solo follow slide last need ≥ 5 slides"]
    s3, probs = slides[2], []
    if s3.get("slot") != "signature-follow":
        probs.append(f"slide 3 is `{s3.get('slot')}`, not `signature-follow` (the second signature art + the follow call)")
    line = s3.get("follow")
    lines = {l["id"]: l for l in F.lib()["lines"]}
    if F.legacy(slug):                       # made before 2026-11-30: a library line id, rotating (the post's own lines from then on)
        if line not in lines:
            probs.append("slide 3 has no `follow` line id from studio/follow/lines.json (python3 engine/follow.py suggest " + slug + ")")
        elif line in F.resting(slug) and line != F.FALLBACK:
            probs.append(f"line `{line}` is resting (used in the last {F.lib().get('rest', 8)} posts)")
        if line in lines:
            ok, tags = F.fits_story(slug, line)
            if not ok:
                probs.append(f"line `{line}` (fits {', '.join(lines[line]['fits'])}) has nothing to do with this story (tags: {', '.join(sorted(tags)) or '—'}) — "
                             f"use a line that fits the story, or the general `{F.FALLBACK}` (editor 2026-11-29, E-073)")
    burnt = " ".join(str(x) for x in (s3.get("copy") or [s3.get("title", ""), s3.get("line", ""), s3.get("cta", "")]))
    if isinstance(s3.get("follow"), str) and not F.legacy(slug):   # compose.py prints the planner's follow line as slide 3's
        burnt += " " + s3["follow"]          # footer (test 7 of premarket-2026-12-22: slide 3 had copy, so its follow went unread;
        # gate "Follow visible" still reads the render with OCR)
    if F.follow_phrase(slug) not in burnt:
        probs.append(f"no \"{F.follow_phrase(slug)}\" on slide 3")
    if slug in ARROW_ERA or slug in FOLLOW3_GRANDFATHERED:
        if s3.get("followArrow") not in FOLLOW_ARROWS:
            probs.append(f"slide 3 has no `followArrow` ({' | '.join(FOLLOW_ARROWS)}): the arrow points to where Instagram shows Follow")
    elif any(s3.get(k) for k in ARROW_KEYS):
        probs.append("slide 3 draws an arrow/pointer to Instagram's Follow — retired 2026-11-28 (editor: 'stop showing arrow in 3rd slide'): remove "
                     + ", ".join(k for k in ARROW_KEYS if s3.get(k)) + " and the drawn arrow; the accent follow line alone")
    if s3.get("textOn") not in TEXT_ON:
        probs.append(f"slide 3 has no `textOn` ({' | '.join(TEXT_ON)}): how its text stays readable over the art")
    if not s3.get("art"):
        probs.append("slide 3 has no `art` (the signature background: what it shows and how it complements the slide's text)")
    # the cover's character comes back on slide 3 (editor 2026-11-28, on evening-2026-11-28: "the 3rd slide visual rule needs to be
    # better, like cover art — now it comes generic. A character or signature thing shown on the cover comes back in the 3rd slide,
    # not in the same pose, in a different way, keeping the context"): coverEcho {element, cover, s3, context}
    if slug not in ARROW_ERA and slug not in FOLLOW3_GRANDFATHERED:
        ce = s3.get("coverEcho") or {}
        el, cv, mine, ctx = (str(ce.get(k, "")).strip() for k in ("element", "cover", "s3", "context"))
        if not (el and cv and mine and ctx):
            probs.append("slide 3 has no `coverEcho` {element, cover, s3, context}: the cover's character / signature object comes back here "
                         "in a new pose or role that acts out this slide's point (COVER-PLAYBOOK §9) — a generic texture is not a signature")
        elif _kw(cv) and len(_kw(cv) & _kw(mine)) / len(_kw(cv) | _kw(mine)) >= 0.6:
            probs.append(f"slide 3's `coverEcho.s3` repeats the cover's pose (\"{mine[:40]}\") — same character, a different pose, angle or action")
    if s3.get("receipt") or s3.get("type") == "meme" or s3.get("wild"):
        probs.append("slide 3 doubles as the receipt / a meme / the wild slide")
    # bad visual vocabulary V-01 (studio/BAD-VISUAL-VOCABULARY.md, editor 2026-11-27, gold-rebound; PLAYBOOK T61):
    # the label + swoosh arrow + sentence follow kit and the stacked "Follow Rupee / Mechanics" end slide are never used again
    if slug not in BADTASTE_GRANDFATHERED:
        copy3 = [str(x).strip().lower() for x in (s3.get("copy") or [])]
        if any(c.startswith("follow us here") for c in copy3):
            probs.append("slide 3 uses the rejected \"Follow us here\" + swoosh-arrow kit (studio/BAD-VISUAL-VOCABULARY.md V-01): invent the pointer as an object of this post's world")
        if s3.get("followStyle") == "footer":
            probs.append("slide 3 `followStyle: footer` is the rejected plain sentence footer (studio/BAD-VISUAL-VOCABULARY.md V-01): give the nudge a form from this post's world")
        if slug not in NOVELTY_GRANDFATHERED:          # built before the follow no-repeat rule (2026-11-27 evening); seeded in pointers.json
            probs += follow_novelty(slug, s3, need_pointer=slug in ARROW_ERA)
        last = slides[-1]
        copyN = [str(x).strip() for x in (last.get("copy") or [])]
        if ("Follow Rupee" in copyN and "Mechanics" in copyN) or ("Follow The Rupee" in copyN and "Magazine" in copyN):
            probs.append("the solo follow slide stacks the brand (\"Follow Rupee / Mechanics\") as a big two-line block (studio/BAD-VISUAL-VOCABULARY.md V-01)")
    return probs


POINTERS = ROOT / "studio/follow/pointers.json"
WHITESPACE_GRANDFATHERED = {"us-stocks-3-risks", "balrampur-chini-pla-plant", "pharma-us-pricing-edge", "apl-apollo-tata-steel", "market-rally-nov25",
                            "market-top5-nov26", "news-20261126-1717", "gold-rebound", "premarket-2026-11-27", "postmarket-2026-11-27", "trump-tariff-exporters"}   # before 2026-11-28
PRACTICAL_GRANDFATHERED = {"us-stocks-3-risks", "balrampur-chini-pla-plant", "pharma-us-pricing-edge", "apl-apollo-tata-steel", "market-rally-nov25",
                           "market-top5-nov26", "news-20261126-1717", "gold-rebound", "premarket-2026-11-27", "postmarket-2026-11-27", "trump-tariff-exporters"}   # before §11 (2026-11-28)
NOVELTY_GRANDFATHERED = {"gold-rebound", "postmarket-2026-11-27", "evening-2026-11-27"}
PLAIN_CARRIERS = {"", "footer", "sentence", "text", "line", "plain", "none", "caption", "footer line", "footer sentence"}
STOP = set("a an the of to on in at by with from and or its it is up into onto over for that this which as".split())


def _kw(t):
    return {w for w in re.findall(r"[a-z]+", str(t).lower()) if w not in STOP and len(w) > 2}


def chrome_pixel_contrast(d, slides, meas, pad=14):
    from PIL import Image
    wm = f"{BRAND['wordmark'][0]} {BRAND['wordmark'][1]}"
    lum = lambda c: 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
    import numpy as np

    def lin(a):
        a = a / 255.0
        return np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    low = []
    for i, (s, m) in enumerate(zip(slides, meas), 1):
        f = d / "out" / f"{i:02d}.png"
        if not f.exists():
            continue
        im = np.asarray(Image.open(f).convert("RGB").resize((W, H)), dtype=float)
        L = lum(lin(im))
        for x in m:
            t = x["text"]
            if not (t == wm or t == BRAND.get("tagline") or t.startswith("Swipe") or re.fullmatch(r"\d\d / \d\d", t)):
                continue
            x0, y0 = max(0, int(x["x"]) - pad), max(0, int(x["y"]) - pad)
            x1, y1 = min(W, int(x["x"] + x["w"]) + pad), min(H, int(x["y"] + x["h"]) + pad)
            ring = np.ones((y1 - y0, x1 - x0), bool)
            ring[pad:-pad or None, pad:-pad or None] = False          # only the band around the text: what it sits on
            bg = L[y0:y1, x0:x1][ring]
            if bg.size == 0:
                continue
            for c in [x["color"], *x["kids"]]:
                rgb = np.array(css_rgb(c), dtype=float)
                lt = float(lum(lin(rgb)))
                ratio = (np.maximum(lt, bg) + 0.05) / (np.minimum(lt, bg) + 0.05)
                r10 = float(np.percentile(ratio, 10))
                if r10 < 3.0:
                    low.append(f"{i} “{t[:16]}” {c} {r10:.1f}:1")
                    break
    return low


def follow_novelty(slug, s3, rest=8, need_pointer=True):
    """slide 3's follow call is invented per post (editor 2026-11-27: "this dotted star going upwards was also repeated design
    from previous post. Why our creativity is limited"): `followPointer` (what points to Instagram's Follow — object + path) and
    `followCarrier` (what the "Follow The Rupee Magazine" line sits on or in — never a plain sentence footer), and neither the
    style, the pointer nor the carrier may echo any of the last `rest` posts (studio/follow/pointers.json)."""
    probs = []
    ptr, car, sty = str(s3.get("followPointer", "")).strip(), str(s3.get("followCarrier", "")).strip(), str(s3.get("followStyle", "")).strip()
    if need_pointer and len(_kw(ptr)) < 3:
        probs.append("slide 3 has no `followPointer` (what in this post's world points to Instagram's Follow, and how — e.g. \"the crane's hook cable pulled up to the header\")")
    if car.lower() in PLAIN_CARRIERS:
        probs.append("slide 3 has no `followCarrier` (the object the \"Follow The Rupee Magazine\" line sits on or in — a tag, a stamp, a ticket; a plain sentence footer is V-01)")
    reg = json.loads(POINTERS.read_text()) if POINTERS.exists() else {"posts": {}}
    posts = reg.setdefault("posts", {})
    recent = sorted(((v.get("at", ""), k, v) for k, v in posts.items() if not same_post(k, slug)), reverse=True)[:rest]
    for _, k, v in recent:
        if sty and sty.lower() not in ("object",) and sty.lower() == str(v.get("style", "")).lower():
            probs.append(f"slide 3 `followStyle: {sty}` repeats {k} — invent a new follow form for this post")
        for name, mine, theirs in (("pointer", ptr, v.get("pointer", "")), ("carrier", car, v.get("carrier", ""))):
            a_, b_ = _kw(mine), _kw(theirs)
            if a_ and b_ and len(a_ & b_) / len(a_ | b_) >= 0.5:
                probs.append(f"slide 3's follow {name} \"{mine[:50]}\" echoes {k} (\"{str(theirs)[:50]}\") — make one of this post's own world")
    if ptr or car:
        posts[slug] = {"at": posts.get(slug, {}).get("at") or datetime.now().astimezone().isoformat(timespec="seconds"),
                       "style": sty, "pointer": ptr, "carrier": car}
        POINTERS.parent.mkdir(parents=True, exist_ok=True)
        POINTERS.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    return probs


# posts made before the bad-visual-vocabulary ruling of 2026-11-27 (gold-rebound) keep their follow kit
BADTASTE_GRANDFATHERED = {"premarket-2026-11-27", "trump-tariff-exporters", "news-20261126-1717", "market-top5-nov26",
                          "market-rally-nov25", "apl-apollo-tata-steel", "balrampur-chini-pla-plant", "pharma-us-pricing-edge",
                          "us-stocks-3-risks"}


def size_fix(files):
    """every slide is the cover's size, 1080×1350 portrait 4:5 (editor 2026-11-27: "all the images will be of same size portrait
    wise … 4:5 … so that it remains consistent"). A 4:5 render at another pixel size (a 2× supersample) is scaled to 1080×1350
    with Lanczos; anything that is not 4:5 is left as it is so the gate "Slide size" fails it — art is remade at 4:5, never
    cropped blind."""
    from PIL import Image
    for f in files:
        if not f.exists():
            continue
        if f.suffix == ".png":
            im = Image.open(f)
            if im.size != (W, H) and im.size[0] * H == im.size[1] * W:
                im.convert("RGB").resize((W, H), Image.LANCZOS).save(f)
        elif f.suffix == ".mp4":
            w, h = video_size(f)
            if (w, h) != (W, H) and w * H == h * W:
                tmp = f.with_suffix(".resized.mp4")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", f"scale={W}:{H}:flags=lanczos", "-c:v", "libx264", "-crf", "18",
                                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(tmp)], check=True)
                tmp.replace(f)


def video_size(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True).stdout.strip()
    try:
        return tuple(int(x) for x in r.split(",")[:2])
    except ValueError:
        return (0, 0)


def size_problems(d, n):
    from PIL import Image
    bad = []
    for i in range(1, n + 1):
        png, mp4 = d / "out" / f"{i:02d}.png", d / "out" / f"{i:02d}.mp4"
        f = png if png.exists() else mp4 if mp4.exists() else None
        if not f:
            bad.append(f"slide {i}: no render"); continue
        sz = Image.open(f).size if f.suffix == ".png" else video_size(f)
        if tuple(sz) != (W, H):
            bad.append(f"slide {i}: {sz[0]}×{sz[1]}" + ("" if sz[0] * H == sz[1] * W else " (not 4:5 — remake the art at 4:5)"))
    return bad


def _ocr_png(d, i):
    n = f"{i + 1:02d}"
    png, mp4 = d / "out" / f"{n}.png", d / "out" / f"{n}.mp4"
    if png.exists():
        return png
    if mp4.exists():
        src = Path("/tmp") / f"rm-ocr-{d.name}-{n}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.5", "-i", str(mp4), "-frames:v", "1", str(src)], check=False)
        return src if src.exists() else None
    return None


def follow_accent(d, i=2):
    """slide 3's "Follow <brand>" sits in the slide's text in a CONTRASTING ACCENT (editor 2026-11-27: "Follow Rupee
    Mechanics should come on 3rd as part of other text in a contrasting accent"): its ink must differ clearly from the body
    ink and read ≥ 3:1 on its ground. Measured on the render (OCR word boxes → the ink inside each box)."""
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
    except Exception:
        return ["OCR unavailable — install it: apt-get install -y tesseract-ocr && pip install pytesseract"]
    from PIL import Image
    src = _ocr_png(d, i)
    if not src:
        return [f"slide {i + 1}: no render to read"]
    im = Image.open(src).convert("RGB")

    def read(img, dy=0, z=1, how=""):
        D = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT, config=how)
        return [(D["text"][k], (D["left"][k] // z, dy + D["top"][k] // z, D["width"][k] // z, D["height"][k] // z)) for k in range(len(D["text"]))
                if D["text"][k].strip() and float(D["conf"][k]) > 50 and D["width"][k] > 2 * z and D["height"][k] > 2 * z]
    words = read(im)
    med = lambda L: tuple(sorted(ch)[len(ch) // 2] for ch in zip(*L)) if L else None
    def ink(box):
        x, y, w, h = box
        c = im.crop((x, y, x + w, y + h)); px = list(c.getdata())
        border = [c.getpixel((u, 0)) for u in range(w)] + [c.getpixel((u, h - 1)) for u in range(w)]
        bg = med(border)
        far = [q for q in px if sum((m - n) ** 2 for m, n in zip(q, bg)) > 90 ** 2]
        return (med(far), bg) if far else (None, bg)
    import follow as F
    phrase = F.follow_phrase(d.name); nw = len(phrase.split())

    def line(said):
        for k in range(len(said)):
            for n in (nw, nw - 1):                       # OCR may drop "The"
                if re.fullmatch(F.phrase_rx(d.name) + r"\W*", " ".join(w[0] for w in said[k:k + n]).lower()):
                    return said[k:k + n]
        return []
    fol = line(words)
    if not fol:                                      # a plain bold line the whole-page read skipped (midday-2026-12-17-v2, E-300): the
        half = im.height // 2                        # lower half again at twice the size, as follow_visible reads it
        low = read(im.crop((0, half, im.width, im.height)).resize((im.width * 2, (im.height - half) * 2)), half, 2)
        if fol := line(low):
            words = [w for w in words if w[1][1] < half] + low
    if not fol:                                      # two clear lines right under a photo, both reads took them for the photo: the foot alone, as one
        foot = im.height * 4 // 5                    # block of text (evening-2026-12-27-v3, E-615)
        low = read(im.crop((0, foot, im.width, im.height)).resize((im.width * 2, (im.height - foot) * 2)), foot, 2, "--psm 6")
        if fol := line(low):
            words = [w for w in words if w[1][1] < foot] + low
    if not fol:
        return [f"slide {i + 1}: \"{phrase}\" not found on the render"]
    # the rest of the follow sentence ("… for gold's link to lending stocks") is the follow line, not body text: on a short
    # slide its words pulled the body median halfway to the follow ink (test 9 of premarket-2026-12-22, ΔE 20)
    ftop, fbot = min(b[1] for _, b in fol), max(b[1] + b[3] for _, b in fol)
    fh = max(b[3] for _, b in fol)
    tail = [w for w in words if w not in fol and ftop - fh * 0.3 <= w[1][1] + w[1][3] / 2 <= fbot + fh * 1.6]
    others = [w for w in words if w not in fol and w not in tail and len(w[0]) > 3] or \
             [w for w in words if w not in fol and len(w[0]) > 3]
    # nor are the coloured wordmark and the follow line's second row: with few words read they moved the body to ΔE 23, and a good repair
    # was taken back (midday-2026-12-19-v3, E-456)
    others = [w for w in others if w[1][1] >= 124 and not (w[1][1] > fbot and w[1][1] < fbot + 3 * fh)] or others
    fi = [ink(b) for _, b in fol]; oi = [ink(b)[0] for _, b in others]
    f_ink, f_bg = med([x[0] for x in fi if x[0]]), med([x[1] for x in fi])
    o_ink = med([x for x in oi if x])
    if not f_ink or not o_ink:
        return [f"slide {i + 1}: couldn't read the text colours"]
    def lum(c):
        c = [v / 255 for v in c]; c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
        return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    cr = (max(lum(f_ink), lum(f_bg)) + .05) / (min(lum(f_ink), lum(f_bg)) + .05)
    def lab(c):                                      # CIE L*a*b* (D65): colour difference as the eye sees it
        c = [v / 255 for v in c]; c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
        X, Y, Z = ((.4124 * c[0] + .3576 * c[1] + .1805 * c[2]) / .95047, .2126 * c[0] + .7152 * c[1] + .0722 * c[2],
                   (.0193 * c[0] + .1192 * c[1] + .9505 * c[2]) / 1.08883)
        f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
        return 116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))
    # ΔE76, not RGB distance (2026-11-28): RGB called sage-on-lilac (ΔE 33, plainly another colour) "the body colour" and let
    # white vs light grey (ΔE 16, the same ink family) count as contrasting
    dist = sum((m - n) ** 2 for m, n in zip(lab(f_ink), lab(o_ink))) ** .5
    probs = []
    hs = [b[3] for _, b in fol]; tops = [b[1] for _, b in fol]
    if max(hs) > 48:      # editor 2026-11-27: "don't show such a bold highlight … just a nice subtle footer; just nudge once"
        probs.append(f"slide {i + 1}: the follow line is {max(hs)} px tall — slide 3 carries a subtle footer (tag size, ≤ 48 px), not a bold CTA")
    if min(tops) < 0.72 * im.size[1]:
        probs.append(f"slide {i + 1}: the follow line sits at y {min(tops)} — put it in the footer (bottom quarter of the slide)")
    if dist < 25:
        probs.append(f"slide {i + 1}: \"{phrase}\" is in the body colour (ink {f_ink} vs body {o_ink}, ΔE {dist:.0f} < 25) — set it in the post's contrasting accent")
    if cr < 3:
        probs.append(f"slide {i + 1}: the follow line reads only {cr:.1f}:1 on its ground (≥ 3:1)")
    return probs


IG_FOLLOW_ZONE = (0.25, 0.60, 0.10)   # x from–to, max y (0–1 of the slide): Instagram shows "Follow" beside the page name, in the
                                       # header right above the post, for viewers who don't follow us (editor 2026-11-27)


def arrow_problems(s3):
    tip = s3.get("followArrowTip")
    if not (isinstance(tip, (list, tuple)) and len(tip) == 2):
        return ["slide 3 has no `followArrowTip` [x, y] (0–1 of the slide): where the drawn arrow ends"]
    x, y = tip; x0, x1, ym = IG_FOLLOW_ZONE
    probs = []
    if not x0 <= x <= x1:
        probs.append(f"the arrow ends at x {x:.2f} — Instagram's Follow button sits beside the page name at x {x0:.2f}–{x1:.2f} of the width")
    if y > ym:
        probs.append(f"the arrow ends at y {y:.2f} — it must reach the top edge (≤ {ym:.2f}): the Follow button is in the header above the post")
    return probs


MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def date_label_problems(d, slug, slides):
    """pre/post-market posts show '<D Month> · Open' (pre) / '· Close' (post) on the cover (+ the receipt on older posts) (editor 2026-11-27)"""
    m = re.match(r"(premarket|postmarket)-(\d{4})-(\d{2})-(\d{2})(?:-v\d+)?$", slug)
    if not m:
        return []
    want = "Open" if m.group(1) == "premarket" else "Close"
    day = int(m.group(4)); month = MONTHS.split("|")[int(m.group(3)) - 1]
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
    except Exception:
        return ["OCR unavailable — install it: apt-get install -y tesseract-ocr && pip install pytesseract"]
    from PIL import Image
    probs = []
    rec = next((k for k in range(len(slides) - 1, -1, -1) if slides[k].get("receipt")), None)
    for k, name in ((0, "cover"),) + (((rec, "receipt"),) if slug in RECEIPT_GRANDFATHERED and rec is not None else ()):
        src = _ocr_png(d, k)
        if not src:
            probs.append(f"{name}: no render to read"); continue
        im = Image.open(src).convert("L")
        W_, H_ = im.size; bands = []           # small labels on busy art: read the slide in overlapping bands at 2×
        for y0 in range(0, H_, 240):
            b = im.crop((0, y0, W_, min(H_, y0 + 320))); b = b.resize((b.width * 2, b.height * 2))
            bands += [pytesseract.image_to_string(b), pytesseract.image_to_string(b.point(lambda v: 255 - v))]
        txt = " ".join(" ".join([pytesseract.image_to_string(im)] + bands).split())
        label = re.compile(rf"\b{day}\s+{month}\W{{0,6}}{want}\b", re.I)
        if not label.search(txt):              # a second look in narrow strips: right above a huge headline the wide bands misread it (E-134)
            strips = (im.crop((0, y0, W_, min(H_, y0 + 120))) for y0 in range(0, H_, 60))
            txt = next((s for s in (" ".join(pytesseract.image_to_string(b.resize((b.width * 2, b.height * 2)), config="--psm 6").split())
                                    for b in strips) if label.search(s)), "")
        if not label.search(txt):
            probs.append(f"{name} (slide {k + 1}): no \"{day} {month} · {want}\" on the render")
    return probs


def follow_visible(d, slides, idxs):
    """read "Follow <brand>" off the rendered slides (OCR) — the spec saying so is not enough (editor 2026-11-27); the brand is
    The Rupee Magazine from 2026-11-30, "Rupee Mechanics" on the posts made before (engine/brand.json formerly.posts)"""
    import follow as F
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
    except Exception:
        return ["OCR unavailable — install it: apt-get install -y tesseract-ocr && pip install pytesseract (a gate that can't be verified fails)"]
    from PIL import Image
    probs = []
    for i in idxs:
        n = f"{i + 1:02d}"
        png, mp4 = d / "out" / f"{n}.png", d / "out" / f"{n}.mp4"
        src = png if png.exists() else None
        if not src and mp4.exists():
            src = Path("/tmp") / f"rm-ocr-{d.name}-{n}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.5", "-i", str(mp4), "-frames:v", "1", str(src)], check=False)
        if not src or not src.exists():
            probs.append(f"slide {i + 1}: no render to read"); continue
        im = Image.open(src).convert("L")
        lo = im.crop((0, im.height * 2 // 3, im.width, im.height)); lo = lo.resize((lo.width * 2, lo.height * 2))
        bands = (im, im.crop((0, im.height // 2, im.width, im.height)), lo)   # whole page + the bottom half the follow footer lives in (E-066: busy art made the whole-page read "Rupes")
        txt = " ".join(" ".join(pytesseract.image_to_string(x) for b in bands for x in (b, b.point(lambda v: 255 - v))).split())
        if not re.search(F.phrase_rx(d.name), txt, re.I):
            probs.append(f"slide {i + 1}: \"{F.follow_phrase(d.name)}\" not visible on the render")
    return probs


def follow_problems(slug, slides):
    import follow as F
    last, probs = slides[-1], []
    if last["type"] != "end":
        return [f"the last slide is a `{last['type']}`, not the solo follow slide (`end` + `follow`)"]
    line = last.get("follow")
    lines = {l["id"]: l for l in F.lib()["lines"]}
    if F.legacy(slug):                       # made before 2026-11-30: a library line id, rotating
        if line not in lines:
            probs.append("no `follow` line id from studio/follow/lines.json (python3 engine/follow.py suggest " + slug + ")")
        elif line in F.resting(slug) and line != F.FALLBACK:
            probs.append(f"line `{line}` is resting (used in the last {F.lib().get('rest', 8)} posts)")
        if line in lines:
            ok, tags = F.fits_story(slug, line)
            if not ok:
                probs.append(f"line `{line}` (fits {', '.join(lines[line]['fits'])}) has nothing to do with this story (tags: {', '.join(sorted(tags)) or '—'}) — "
                             f"use a line that fits the story, or the general `{F.FALLBACK}` (editor 2026-11-29, E-073)")
    else:                                    # from 2026-11-30 (editor: "Follow XX for such foresights in advance. This is being
        probs += F.novelty(slug, {"slides": slides})   # repeated, we need to change it to more dynamic"): its own lines, never an echo
    burnt = " ".join(str(x) for x in (last.get("copy") or [last.get("line", ""), last.get("cta", "")]))
    if F.brand_name(slug) not in burnt:
        probs.append(f"no \"{F.follow_phrase(slug)}\" on the slide")
    if re.search(r"[₹%]|\d{2,}", burnt.replace("20%", "")):
        probs.append("figures on the follow slide (it is solo: the numbers stay in the story slides)")
    if words(burnt) > 24:
        probs.append(f"{words(burnt)} words (≤ 24: one line + the follow)")
    if last.get("receipt"):
        probs.append("the follow slide is marked `receipt`")
    return probs


def allcaps(text, extra=()):
    """True when a string has a word in capitals that is not a real acronym or an exchange ticker."""
    text = re.sub(r"\b(?:NSE|BSE):\s*[A-Z0-9&-]+", "", text)
    ok = ACRONYMS | set(extra)
    return any(w.isupper() and not CAPS_OK.match(w) and w not in ok for w in re.findall(r"[A-Za-z]+\d*", text))


GATE_TIERS = json.loads((ROOT / "studio/gates.json").read_text()) if (ROOT / "studio/gates.json").exists() else {}


# Gates that only an end stage can pass (token plan S5, 2026-12-22). The commands shoot the cover loop last and run the
# freshness review on the final render (premarket.md 4b, carousel.md step 5), so every draft audit failed them by design:
# 101 carousel audits on 7 posts from 19 Dec, none PASS, "Sameness review" in 97 and "Cover moves" in 92. A worker reading
# ✗ lines kept trying to clear them early. They now print as ◌ pending: the verdict still counts them (nothing ships
# without the loop and the review), but they leave the ✗ fix list (autofix.failing, audit_learn) until their stage comes.
END_STAGE_PENDING = {
    "Cover moves": ("slide 1 is a still",),
    # an old PASS after a new cover loop waits for the next look too: as ✗ it stopped the loop stage just before that look (E-319)
    "Sameness review": ("no sameness.md", "review is older than the latest render"),
    "Cover motion reviewed": ("no motion.review",),   # the review looks at the loop after it is shot (produce_end.py, cold_read)
}


def end_stage_pending(name, seen):
    """the gate fails only because its end stage has not run yet (no loop shot, no review written)"""
    marks = END_STAGE_PENDING.get(name)
    if not marks:
        return False
    parts = [p.strip() for p in str(seen).split(";") if p.strip()]
    # test 17 (2026-12-22): with no review yet, the measured echo ("measured close to <post> … the review names nothing they
    # share") is the review's own question — the combined review answers it after the render
    ok_parts = ("no sameness.md", "no elements recorded", "slide 1 is a still", "no motion.review", "measured close to", "review is older than the latest render")
    return any(str(seen).startswith(m) for m in marks) and all(p.startswith(ok_parts) for p in parts)


def named_sources(row, notes):
    """a fact row's two source cells, and whether it rests on one article as printed (editor 2026-12-22). The fact pack's table has a `who`
    column before its sources: read by position, `who` was the first source, so a fact with one article passed as "two named sources". The engine's own
    market rows (GIFT Nifty, the session's closes) have the exchange as their one source"""
    at = 3 if re.search(r"^\|[^\n]*\|\s*who\s*\|\s*source 1\s*\|\s*source 2\s*\|", notes, re.M | re.I) else 2
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    srcs = cells[at:at + 2] if len(cells) >= at + 2 else []
    one = at == 3 and len(srcs) == 2 and bool(re.fullmatch(r"[SM]\d+|(?:\w+ )?market data|exchange session data.*", srcs[0])) and srcs[1] in ("-", "—", "") and cells[-1].upper().startswith("OK")
    return srcs, one


def audit(slug, d, spec, slides, theme, meas):
    T = THEMES[theme]
    rows, fails = [], 0

    taste = set(GATE_TIERS.get("carousel_taste", []))

    def check(name, ok, seen, want):
        nonlocal fails
        if not ok and end_stage_pending(name, seen):    # token plan S5 (2026-12-22): still a fail, never a ✗ to fix now
            fails += 1
            rows.append(f"◌ {name} · {seen} · pending end stage — do it once every ✗ gate passes, not before · want {want}")
            return
        if not ok and name in taste:                 # a taste signal, never a fail (studio/gates.json, editor 2026-12-01)
            rows.append(f"◦ {name} · {seen} · taste signal — fix it or say in notes.md why the post is better without it · {want}")
            return
        fails += 0 if ok else 1
        rows.append(f"{'✓' if ok else '✗'} {name} · {seen} · want {want}")

    def note(name, seen, want):                      # guidance, never a fail (editor 2026-11-27: "guidelines are guidelines and not rules")
        rows.append(f"◦ {name} · {seen} · guide {want}")

    N = len(slides)
    daily_news = any(s["type"] == "news" for s in slides)
    lo, hi = (2, 8) if daily_news else LIMITS["slides"]
    check("Slide count", lo <= N <= hi, N, f"{lo}–{hi}")
    fm = FORMAT_SLUG.match(slug)
    if fm and not daily_news and slug not in FORMAT_GRANDFATHERED:   # the written formats were only prose (audit 2026-11-28): now a gate
        from reserve_stories import slides_of
        want_n = slides_of(slug) or FORMAT_SLIDES        # fewer only when the engine counted too few stories (edition-size.json)
        check("Format slides", N == want_n, N, f"{want_n} — the {fm.group(1)} format (.claude/commands/premarket.md · "
              "postmarket.md · studio/schedule/DEEPDIVE.md §5: closing + CTA on slide 7, solo follow slide 8, no summary slide)")
    check("Opens on a cover", slides[0]["type"] == "cover", slides[0]["type"], "cover")
    if daily_news:
        check("Daily News slides", all(s["type"] == "news" for s in slides[1:]), N - 1, "one story per slide after the cover")
    elif slug in FOLLOW3_GRANDFATHERED:
        check("Closes on the end card", slides[-1]["type"] == "end", slides[-1]["type"], "end")
    else:                                            # editor 2026-11-27: follow on slide 3 AND the solo follow slide last
        check("Closes on the follow slide", slides[-1]["type"] == "end" and bool(slides[-1].get("follow")), slides[-1]["type"] + (" + follow" if slides[-1].get("follow") else ""),
              "the last slide is the solo follow slide (`end` + `follow`); the closing slide is second-last")
    cw = words(slides[0].get("title", ""))
    check("Cover headline", cw <= LIMITS["cover_words"], f"{cw} words", f"≤ {LIMITS['cover_words']}")
    # no short forms on the cover (editor 2026-11-29: "Why build the market means what? What market, which market? Don't use short
    # forms in cover. Make rule.") — household names only (COVER-PLAYBOOK §1b); posts from 2026-11-30
    if str(spec.get("postDate") or "0") >= "2026-11-30":
        COVER_OK = {"SEBI", "RBI", "IPO", "IPOs", "US", "UK", "AI"}
        ctxt = " ".join([str(slides[0].get(k, "")) for k in ("title", "kicker", "sub")] + [x["text"] for x in SHOT_TXT.get(0, []) if x.get("px", 0) >= 40 and not re.match(r"\s*(NSE|BSE):", x["text"])])   # the quiet ticker tag is a label (COVER-PLAYBOOK §1)
        sf = sorted({t for t in re.findall(r"\b[A-Z][A-Z0-9&]{1,}s?\b", plain(ctxt)) if t not in COVER_OK})
        vague = re.findall(r"\b(?:a|the|this|that) (?:market|thing|move|deal|plan|number|rule)\?", plain(ctxt), re.I)
        check("Cover plain words", not sf and not vague, ("short forms: " + ", ".join(sf) if sf else "") + ("; vague: " + ", ".join(vague) if vague else "") or "no short forms, nothing vague",
              "the cover says everything in full words a newcomer knows (only SEBI, RBI, IPO, US, UK, AI allowed) and names what it means — never 'a market?' (COVER-PLAYBOOK §1b)")
    over, heavy, multi, low, outside, counts = [], [], [], [], [], []
    for i, (s, m) in enumerate(zip(slides, meas), 1):
        n_words = sum(words(x["text"]) for x in m if not re.fullmatch(r"\d\d / \d\d", x["text"]) and x["text"] not in
                      (f"{BRAND['wordmark'][0]} {BRAND['wordmark'][1]}", BRAND["tagline"], "Swipe →"))
        if i - 1 in SHOT_TXT:
            n_words += sum(words(x["text"]) for x in SHOT_TXT[i - 1])
        elif s["type"] == "clip" and not n_words:        # a bespoke still (clip with a .png): its words live in copy[] (audit 2026-11-28:
            lab = {str(x) for x in (s.get("labels") or [])}            # labels inside the drawing are counted separately (editor 2026-11-29)
            n_words = sum(words(str(x)) for x in (s.get("copy") or []) if str(x) not in lab)   # the gate counted 0 on such slides and always passed)
            lw = sum(words(x) for x in lab)
            lcap = LIMITS["label_words_data"] if s.get("kind") in DATA_KINDS else LIMITS["label_words"]   # a table/chart needs its cells (editor 2026-11-29)
            if lw > lcap:
                heavy.append(f"{i}: labels {lw}>{lcap}")
        cap = slide_word_limit(s)
        counts.append(f"{i}:{n_words}/{cap}")
        if n_words > cap:
            heavy.append(f"{i}:{n_words}>{cap}")
        for k in ("title", "label", "text", "line"):
            if s.get(k) and words(s[k]) > LIMITS["heading_words"] and s["type"] not in ("statement",):
                heavy.append(f"{i}:{k} {words(s[k])}w")
        if sum(1 for x in m if x["hero"]) > 1:
            multi.append(str(i))
        for x in m:
            if x["over"]:
                over.append(f"{i} “{x['text'][:24]}”")
            if x["x"] < MARGIN - 1 or x["x"] + x["w"] > W - MARGIN + 1 or x["y"] < 40 or x["y"] + x["h"] > H - 30:
                outside.append(f"{i} “{x['text'][:24]}”")
            bgc = hex_rgb(x["bg"]) if x.get("bg", "").startswith("#") else hex_rgb(T["canvas"][1])
            large = x["size"] >= 36 or (x["size"] >= 28 and x["weight"] >= 600)
            need = 3.0 if large else 4.5
            for c in [x["color"], *x["kids"]]:
                rgb = css_rgb(c)
                r_ = contrast(rgb, bgc)
                if r_ < need:
                    low.append(f"{i} “{x['text'][:18]}” {r_:.1f}:1")
                    break
    check("Words per slide", not heavy, (", ".join(heavy) + " · ") * bool(heavy) + "words/limit per slide " + " ".join(counts),
          f"≤ {LIMITS['slide_words']} a slide (≤ {LIMITS['explain_words']} on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ {LIMITS['heading_words']}")
    check("One hero per slide", not multi, ", ".join(multi) or "ok", "≤ 1 hero figure")
    check("Text fits its box", not over, "; ".join(over) or "no overflow", "no clipped text")
    check("Safe area", not outside, "; ".join(outside) or f"all inside {MARGIN} px margins", f"text inside {MARGIN} px sides")
    check("Text contrast", not low, "; ".join(low) or "all ≥ 4.5:1 (large ≥ 3:1)", "WCAG AA")
    # the wordmark, count and footer measured on the rendered pixels around them, not the declared background (editor
    # 2026-11-27: "the contrast of Mechanics header is weird" — a near-white "Rupee" over a cream cover passed on data-bg)
    chrome_low = chrome_pixel_contrast(d, slides, meas)
    ct0 = slides[0].get("coverTest") or {}
    eart = [x for x in (ct0.get("inspiration") or []) if "editor-assets/" in str(x.get("ref", ""))]
    if eart:
        pdir = ROOT / "studio/posters" / str(slides[0].get("poster", "")) if slides[0].get("poster") else None
        has_side = bool(pdir and (pdir / "lineage.jpg").exists())
        note("Art lineage", (f"route {ct0.get('route', '—')} · " + (ct0.get("lineage") or "no coverTest.lineage yet")[:120]
                             + (" · lineage.jpg ✓" if has_side else " · no lineage.jpg")),
             "COVER-PLAYBOOK §7e: one thread a viewer would recognise from the editor's picture, then go beyond it")
    check("Header contrast (pixels)", not chrome_low, "; ".join(chrome_low) or "wordmark + footer readable on the real pixels",
          "every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)")
    uncited = []
    for i, s in enumerate(slides, 1):
        vals = [s] if s["type"] == "figure" else [s["left"], s["right"]] if s["type"] == "compare" else [it for it in s.get("items", []) if it.get("value")] if s["type"] == "steps" else []
        vals += [s] if s["type"] == "cover" and s.get("figure") else []
        uncited += [f"{i}" for v in vals if not str(v.get("cite", "")).strip()]
    check("Every figure cited", not uncited, ("uncited on slide " + ", ".join(sorted(set(uncited)))) if uncited else "all cite notes", "cite on every value")
    import second_source
    close_errors = second_source.check_rows(slug, slides)
    if close_errors:
        check("Dated index close", False, "; ".join(close_errors), "match the dated market close and change")
    heroes = {}
    for i, m in enumerate(meas, 1):
        for x in m:
            if x["hero"]:
                heroes.setdefault(x["text"], []).append(i)
    dup = [f"{k} on {v}" for k, v in heroes.items() if len(v) > 1]
    check("One number, one place", not dup, "; ".join(dup) or "no hero repeated", "a hero figure appears once")
    try:
        import source_guard as sg
        story = spec.get("story") or slug
        t = sg.terms(story)
        blob = " ".join(x["text"] for m in meas for x in m) + " " + spec.get("caption", "")
        hits = sg.find(blob, t) if (t["names"] or t["domains"]) else []
        imgs = [s.get("image", "") for s in slides]
        hits += [im for im in imgs if im and any(dm in im.lower() for dm in t["domains"] if "." in dm)]
        check("Source never shown", not hits, ", ".join(hits) or (f"clean ({', '.join(t['names'] + t['domains'])} absent)" if t["names"] or t["domains"] else "no source recorded"), "never named or shown (T36)")
    except Exception as e:  # noqa: BLE001
        check("Source never shown", False, f"guard failed: {e}", "never named or shown (T36)")
    # golden script rulebook (studio/SCRIPT-RULEBOOK.md §8–9, editor 2026-11-17): the structure map lives in notes.md
    try:
        import script_check as scc
        nt = (d / "notes.md").read_text() if (d / "notes.md").exists() else ""
        burnt = [str(x) for s in slides for x in (s.get("copy") or [])]
        import grammar
        burnt += [line for s in slides if s.get("block") for line in grammar.words_of(s)]   # everything a grammar slide prints, its rows and bullets too (E-101, E-399)
        burnt += [s.get(k, "") for s in slides if s["type"] in ("cover", "end") and (s.get("clip") or s.get("poster")) for k in ("kicker", "title", "sub", "line", "cta")]
        copy = " ".join(x["text"] for m in meas for x in m) + " " + " ".join(burnt).replace("*", "")
        rb = scc.rulebook(nt, copy)
        if not spec.get("structure"):
            rb.append("carousel.json has no `structure` map {component: slide}")
        check("Script rulebook", not rb, "; ".join(rb) or "hook · lock-in · bodies · rehook · CTA mapped", "studio/SCRIPT-RULEBOOK.md structure")
    except Exception as e:  # noqa: BLE001
        check("Script rulebook", False, f"check failed: {e}", "studio/SCRIPT-RULEBOOK.md structure")
    # type case (editor 2026-11-18: "no letter spacing or caps letters, it's AI slop looking"): sentence case, zero tracking
    caps_bad = []
    for i, (s, m) in enumerate(zip(slides, meas), 1):
        if s["type"] == "meme":
            continue  # the meme keeps its native lettering
        for x in m:
            if allcaps(x["text"], spec.get("acronyms", ())):
                caps_bad.append(f"{i}: '{x['text'][:40]}'")
    for i, (s, m) in enumerate(zip(slides, meas), 1):
        if s["type"] != "meme":
            caps_bad += [f"{i}: tracked '{x['text'][:24]}'" for x in m if x.get("ls")]
            caps_bad += [f"{i}: uppercase '{x['text'][:24]}'" for x in m if x.get("caps")]
    # burnt-in copy of video slides + the companion reel's own shots (their text never reaches the page measure)
    for i, s in enumerate(slides, 1):
        if s["type"] == "meme":
            continue
        for x in [str(c) for c in (s.get("copy") or [])] + [str(s.get(k, "")) for k in ("kicker", "title", "sub", "line", "cta", "label", "note", "text")]:
            if allcaps(x.replace("*", ""), spec.get("acronyms", ())):
                caps_bad.append(f"{i}: '{x[:40]}'")
    for src in sorted({(s.get("clip") or {}).get("src") for s in slides} - {None}):
        sl = ROOT / "studio/reels" / src / "shotlist.json"
        def strings(o):
            if isinstance(o, str): yield o
            elif isinstance(o, dict): yield from (y for v in o.values() for y in strings(v))
            elif isinstance(o, list): yield from (y for v in o for y in strings(v))
        for sh in (json.loads(sl.read_text()).get("shots", []) if sl.exists() else []):
            for x in strings(sh.get("props", sh)):
                if " " in x and allcaps(x, spec.get("acronyms", ())):
                    caps_bad.append(f"{src}/{sh.get('type', '?')}: '{x[:32]}'")
        for js in sorted((ROOT / "studio/reels" / src / "shots").glob("*.js")):
            code = js.read_text()
            for pat in (r"letter-spacing:\s*-?\.?\d[^;'\"`]*", r"letterSpacing\s*=\s*'[^']+'", r"toUpperCase\(\)", r"text-transform:\s*uppercase"):
                for hit in re.findall(pat, code):
                    if not re.fullmatch(r"letter-spacing:\s*0(?:em|px)?|letterSpacing\s*=\s*'0(?:px)?'", hit.strip()):
                        caps_bad.append(f"{src}/{js.name}: {hit.strip()[:28]}")
    check("Type case", not caps_bad, "; ".join(caps_bad[:5]) or "sentence case, letter-spacing 0",
          "no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)")
    # say what happened (editor 2026-11-25, E-048): headlines, sub-headlines and rehook/closing lines state what DID happen,
    # never what didn't ("India didn't change today" ✗ → "The AI scare paid India" ✓). Checked on the cover title/kicker/sub,
    # statement text, figure/chart titles, the end line, and on clip/end slides copy[0..1] (kicker + heading by convention)
    # plus any copy line ≤ 12 words (rehooks, closers). Meme captions keep their native voice.
    neg_bad = [f"slide {n}: '{x[:44]}'" for n, s in enumerate(slides, 1) for x in negative_lines(s)]
    check("Say what happened", not neg_bad, "; ".join(neg_bad[:4]) or "headlines state what happened",
          "headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)")
    # visual rotation inside a post (editor 2026-11-17): no two neighbouring slides share a look, and every post has one
    # WILD slide in a look no other post has used (studio/carousels/wild-looks.json)
    looks = [s.get("look") for s in slides]
    if any(looks):
        miss = [str(i) for i, l in enumerate(looks, 1) if not l]
        rep = [f"{i}–{i + 1} '{a}'" for i, (a, b) in enumerate(zip(looks, looks[1:]), 1) if a and a == b]
        check("Look rotation", not miss and not rep, "; ".join(([f"no look on slide {', '.join(miss)}"] if miss else []) + ([f"repeated on {', '.join(rep)}"] if rep else [])) or
              " → ".join(looks), "every slide declares `look`; neighbours never share one")
        reg = json.loads(WILD_REG.read_text()) if WILD_REG.exists() else {}
        wild = [s.get("look") for s in slides if s.get("wild")]
        taken = [f"'{w}' (used by {reg[w]})" for w in wild if w in reg and reg[w] != slug]
        check("Wild slide", bool(wild) and not taken, ("none declared" if not wild else "; ".join(taken)) or ", ".join(wild) + " (new to every post)",
              "≥ 1 `wild: true` slide in a look no other post used")
    else:
        check("Look rotation", False, "no `look` on any slide", "every slide declares `look`; neighbours never share one")
    # palette rotation (T17 for carousels): every slide declares palette {ground, accent}; neighbours differ, and no slide
    # repeats a ground+accent pair from the last 5 posts or the last 5 reels
    pals = [(n, s.get("palette")) for n, s in enumerate(slides, 1) if s["type"] != "meme"]
    missing = [str(n) for n, pl in pals if not (isinstance(pl, dict) and pl.get("ground") and pl.get("accent"))]
    if missing:
        check("Palette rotation", False, "no `palette` {ground, accent} on slide " + ", ".join(missing), "every slide declares its palette; none repeats a recent post or reel")
    else:
        hist, hits = palette_history(slug), []
        for n, pl in pals:
            for who, g, a in hist:
                dg, da = delta_e(pl["ground"], g), (delta_e(pl["accent"], a) if pl.get("accent") else 99)
                if dg < 25 and da < 20:
                    hits.append(f"slide {n} ≈ {who} (ground ΔE {dg:.0f}, accent ΔE {da:.0f})")
        nb = [f"{a[0]}→{b[0]}" for a, b in zip(pals, pals[1:]) if delta_e(a[1]["ground"], b[1]["ground"]) < 25]
        # editor override (quoted verbatim in carousel.json): a white/paper run asked for by the editor may keep one light
        # ground family; the swipe must then change medium + scale (Look rotation still applies), and the repeat-vs-history rule stands
        if nb and (spec.get("editorOverrides") or {}).get("lightGrounds"):
            light = all(delta_e(pl["ground"], "#FFFFFF") < 25 for _, pl in pals)
            if light:
                nb = []
        rep = (spec.get("editorOverrides") or {}).get("replicate")   # replicate mode (AGENTS.md): the palette follows the editor's reference,
        if hits and rep and not nb:                                    # so a repeat vs history is reported, not failed; neighbours still differ
            check("Palette rotation", True, f"replicate of the editor's reference — editorOverrides.replicate: “{rep}” · repeats vs history: " + "; ".join(hits[:3]),
                  "no slide repeats a recent post's ground + accent, unless the editor asked to replicate a reference (palette follows it); neighbours' grounds differ (T17)")
        else:
         check("Palette rotation", not hits and not nb, "; ".join(hits + [f"neighbours share a ground: {x}" for x in nb]) or f"{len(pals)} palettes, new vs {len(hist)} recent post slides / reels",
              "no slide repeats a ground (ΔE < 25) + accent (ΔE < 20) of the last 5 posts or reels; neighbours' grounds differ (T17)")
    # font rotation: the headline face rests 6 posts and must not be in the last 5 reels' shots; the body is the editor's fixed voice
    head = (spec.get("fonts") or {}).get("head")
    roster = json.loads((ROOT / "studio/type/roster.json").read_text())
    fixed = roster.get("fixed", {}).get("body", "")
    if not head:
        check("Font rotation", False, "no fonts.head", "one headline face per post, not used by the last 6 posts or 5 reels")
    else:
        rep = sorted({who for who, fam in font_history(slug) if fam.lower() == head.lower()})
        cls = lambda fam: next((("serif" if "serif" in " ".join(f.get("feel", [])) else "condensed" if "condensed" in " ".join(f.get("feel", [])) else "sans")
                                for f in roster["fonts"].values() if f.get("family", "").lower() == fam.lower()), "sans")
        freg = json.loads(FONT_REG.read_text()) if FONT_REG.exists() else {}
        last = [v["head"] for k, v in freg.items() if not same_post(k, slug)][-1:]
        if last and cls(last[0]) == cls(head):
            rep.append(f"the last post ({last[0]}) — same family of face ({cls(head)}): it reads as the same font")
        same = (spec.get("editorOverrides") or {}).get("sameFont")     # editor 2026-11-26: "Use the same font style as previous post which was clean"
        if rep and same:
            check("Font rotation", True, f"{head} repeats ({'; '.join(rep)}) — editorOverrides.sameFont: “{same}”",
                  "the headline face rests 6 posts unless the editor asks for the same type (quoted in editorOverrides.sameFont)")
        else:
         check("Font rotation", not rep, (f"{head} already used by " + ", ".join(rep)) if rep else f"{head} is new vs the last 6 posts and 5 reels · body {(spec.get('fonts') or {}).get('body', 'Satoshi')} (fixed by the editor, roster.fixed.body = {fixed})",
                      "the headline face rests 6 posts, is not in the last 5 reels and changes family (serif / sans / condensed) from the last post (studio/type/used.json)")
    # type ladder on every slide, burnt-in copy included (E-039): tag 28 · body 44 · heading 96 · one hero ≥ 118, nothing else
    tl_bad = []
    for i, (s, m) in enumerate(zip(slides, meas), 1):
        if s["type"] == "meme":
            continue
        items = [{"text": x["text"], "px": x["size"]} for x in m if x["text"] not in ("Swipe →",)] + SHOT_TXT.get(i - 1, [])
        import art_direction
        b = ladder_problems(items, art_direction.least_headline(slug) if s["type"] == "cover" else None)
        if b:
            tl_bad.append(f"slide {i}: " + ", ".join(b[:4]))
    check("Type ladder", not tl_bad, "; ".join(tl_bad) or "every slide on the house ladder (tag 28 · body 44 · heading 96 · one hero)",
          "only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)")
    # depth (T17 for carousels, E-039): a slide is a lit world, not a flat canvas with cards
    dp_bad, dp_seen = [], []
    for i, s in enumerate(slides, 1):
        if s["type"] == "meme":
            continue
        f = d / "out" / (f"{i:02d}.mp4" if is_video(s) else f"{i:02d}.png")
        m_ = depth_of(f) if f.exists() else None
        if not m_:
            continue
        dp_seen.append(f"{i}: {m_['cinema']:.1f}/{m_['flat']:.0%}")
        if m_["flat"] > 0.55 or m_["cinema"] < 1.6:
            dp_bad.append(f"slide {i} flat {m_['flat']:.0%} · cinema {m_['cinema']:.2f}")
    # cover motion (editor 2026-12-01: "the initial slides needs to have motion, probably a good visible motion"): slide 1 is a
    # moving cover on every post made from now on, and the move is big enough to see on a phone (engine/poster.py loop_motion)
    try:
        _idx = json.loads((ROOT / "studio/previews/index.json").read_text())
    except (OSError, ValueError):
        _idx = {}
    _created = created_of(slug, _idx, spec)
    if _created >= COVER_MOTION_SINCE and not (spec.get("editorOverrides") or {}).get("stillCover"):
        f1 = d / "out" / "01.mp4"
        mv = video_motion(f1) if is_video(slides[0]) and f1.exists() else None
        # editor 2026-12-08 (E-090): the share-of-pixels target is only a visibility floor now; honesty is judged below
        honest_era = _created >= COVER_HONEST_SINCE
        pk, mn = (0.06, 0.025) if honest_era else (0.10, 0.05)
        good = bool(mv) and mv[0] >= pk and mv[1] >= mn
        check("Cover moves", good, (f"peak {mv[0]:.0%} · mean {mv[1]:.1%} of the frame moves" if mv else "slide 1 is a still"),
              f"slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ {pk:.0%} of the frame moves at the peak, ≥ {mn:.1%} on average")
        if honest_era and is_video(slides[0]):
            # real motion in the objects, not parallax (editor 2026-12-08: "We want some actual motion in the objects"): the
            # loop passed poster.py's honesty gates (no cut-out window, nothing slides as one piece, a named action) and the
            # reviewer signed the phone-size strip against that action
            cover_slug = slides[0].get("poster") or f"{slug}-cover"
            pdir = ROOT / "studio/posters" / cover_slug
            try:
                lj = json.loads((pdir / "loop.json").read_text())
            except (OSError, ValueError):
                lj = {}
            try:
                mo = json.loads((pdir / "poster.json").read_text()).get("motion") or {}
            except (OSError, ValueError):
                mo = {}
            review = str(mo.get("review") or "")
            check("Cover motion honest", bool(lj.get("ok")) and bool(lj.get("action")),
                  f"{lj.get('engine', '?')} · action: {lj.get('action') or '—'} · window {lj.get('rect_window', '—')} · "
                  f"slide {(lj.get('band_slide') or {}).get('score', '—')}",
                  "`poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band "
                  "of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)")
            import cold_read
            if review.lower().startswith("pass") and not cold_read.motion_passed(pdir, mo):
                review = "no motion.review of this clip: the pass was given to an earlier cut"
            check("Cover motion reviewed", review.lower().startswith("pass") and len(review.split()) >= 5,
                  review or "no motion.review",
                  "the reviewer looked at loop-strip.jpg at phone size and wrote poster.json motion.review \"pass: <what moves>\" — "
                  "the named action reads, no hole, no half-object left behind, no moving ground (E-090)")
            if _created >= COVER_SEAMLESS_SINCE:
                # E-091 (editor 2026-12-08, the lady and the Scotch): "it abruptly ends on 4 secs without coming on the initial
                # pose and from 4-8 secs is weird cutting animation" — one seamless unit, back to back, moving all the way
                seam, alive, under = lj.get("seam"), lj.get("alive"), lj.get("type_over_motion")
                dur = None
                if f1.exists():
                    try:
                        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                                    str(f1)], capture_output=True, text=True).stdout.strip())
                    except ValueError:
                        dur = None
                good = (cover_loop(slides[0]) and seam is not None and seam <= SEAM_MAX and (alive or 0) >= 0.8
                        and (under or 0) <= 0.15 and dur is not None and dur >= COVER_SECONDS - 1.5)
                check("Cover loops seamlessly", good,
                      f"seam {seam if seam is not None else '—'}× · alive {alive if alive is not None else '—'} · type over motion "
                      f"{under if under is not None else '—'} · slide 1 {f'{dur:.1f} s' if dur else '—'}",
                      f"slide 1 = the cover's seamless loop unit (`poster.py loop` with the seam fix) played back to back to ≈ "
                      f"{COVER_SECONDS:.0f} s with no frozen hold; seam ≤ {SEAM_MAX}× a frame step, motion in ≥ 80 % of frames, "
                      "≤ 15 % of the motion under the words and their boxes (E-091)")
    check("Depth (not flat)", not dp_bad, "; ".join(dp_bad) or "cinema/flat " + " · ".join(dp_seen),
          "every slide ≤ 55 % one flat colour and cinema ≥ 1.6 (the reels' Netflix measure, studio/NETFLIX.md)")
    from editorial import copy_issues, market_issues
    reader_errors = []
    for n, slide in enumerate(slides, 1):
        # Raster clips have no text DOM. Their copy transcript must include every table row.
        visible = [x["text"] for x in SHOT_TXT.get(n - 1, [])] or [x["text"] for x in meas[n - 1]]
        transcript = [str(x) for x in (slide.get("copy") or [])]
        errors = copy_issues(visible) + copy_issues(transcript)
        if n == 2 and not daily_news:
            errors += market_issues(slug, slide, transcript or visible)
        reader_errors.extend(f"slide {n}: {e}" for e in dict.fromkeys(errors))
    check("Reader clarity", not reader_errors, "; ".join(reader_errors) or "copy and market comparisons checked",
          "state the event, keep each figure in one place and label the comparison base")
    # ---- post-level writing rules (editor 2026-12-16, E-105): general rules, not phrase lists, from posts dated 2026-12-17
    if writing_rules(slug, spec):
        from editorial import writing_issues
        wr_bad = writing_issues(spec, slides, [x["text"] for x in SHOT_TXT.get(0, [])])
        check("Writing: named, one home, no gloss", not wr_bad, "; ".join(wr_bad[:5]) or "every headline names a fact, each figure once, no dangling 'this', no glued definition",
              "every headline holds a name or a number (no mood metaphors), a figure lives on one slide, 'this/that' points at a named thing, "
              "a term is explained by what it did here, never as an '<X> is the …' sentence (editor 2026-12-16, studio/COPY-LESSONS.md, E-105)")
        # a composed slide picture carries no wordmark/text in the header band: the chrome draws the wordmark (premarket-2026-12-16
        # slides 2–3 printed it twice)
        hb_bad = []
        for n, s_ in enumerate(slides, 1):
            src = str(s_.get("src") or "")
            if n == 1 or not re.search(r"\.(png|jpe?g|webp)$", src, re.I) or not (ROOT / src).is_file():
                continue
            ink = header_band_ink(ROOT / src)
            if ink > HEADER_INK_MAX:
                hb_bad.append(f"slide {n}: {ink:.1f}% edge ink in the top 124 px of {Path(src).name}")
        check("Header band clear in art", not hb_bad, "; ".join(hb_bad) or "slide pictures leave the wordmark band to the chrome",
              f"a slide's picture prints nothing in the top 124 px (edge ink ≤ {HEADER_INK_MAX}%): the chrome draws the one wordmark (SLIDE-GRAMMAR)")
    # plain English on explainer / proof / data / receipt slides
    en_bad = []
    for i, s in enumerate(slides, 1):
        if i - 1 in SHOT_TXT:     # measured: statements are body/heading/hero size; tag-size text is a label and may stay one
            texts = [x["text"] for x in SHOT_TXT[i - 1] if x["px"] >= 40]
        else:
            lab = {str(x) for x in (s.get("labels") or [])}      # labels drawn in the art are captions, not sentences (editor 2026-11-29)
            texts = [str(x) for x in (s.get("copy") or []) if str(x) not in lab]
        visible = [x["text"] for x in meas[i - 1]] + [x["text"] for x in SHOT_TXT.get(i - 1, [])]
        b = payment_problems(sorted(set(visible + texts))) + english_problems(s, sorted(set(texts)))
        if b:
            en_bad.append(f"slide {i}: " + "; ".join(b[:3]))
    check("Plain English", not en_bad, " | ".join(en_bad) or "full sentences · every % says of what · no vague shorthand",
          "explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)")
    # voice shelf (editor 2026-12-08: newspaper / Instagram pages are a model, "I fear it will cage the thinking to those words"):
    # the writers learn principles from studio/VOICE.md; no phrase of an uploaded page may land on a slide
    try:
        import voice as _voice
        _vt = [" ".join(x["text"] for x in SHOT_TXT[i]) if i in SHOT_TXT else " ".join(str(x) for x in (s.get("copy") or []))
               for i, s in enumerate(slides)]
        _vok, _vseen = _voice.gate(slug, _vt + [_voice.post_text(slug)])
        try:                        # the editor's saved headlines this post carries rest 30 days (voice.py headlines)
            _vh = _voice.settle(slug, "\n".join(_vt + [_voice.post_text(slug)]))
            if _vh:
                _vseen += f" · editor headline(s) used: {', '.join(_vh)}"
        except Exception:
            pass
    except Exception as e:          # the guard is cheap and local; a crash must not pass silently
        _vok, _vseen = False, f"voice guard error: {e}"
    check("Voice not copied", _vok, _vseen,
          "no run of 4 words (≥ 2 content words) or any 6 words lifted from the voice pages (studio/voice/README.md)")
    # ---- 2026-11-29 rules (editor's review of evening-2026-11-29, E-066). New posts only: older posts keep their verdicts.
    if str(spec.get("postDate") or "9999") >= "2026-11-29":
        from grammar import words_of
        copy_by = []                                  # (slide no., text) for every line a reader sees, burnt-in copy and the cover included
        for i_, s_ in enumerate(slides, 1):
            # the headline, dek and body blocks too, in reading order: without them a term explained on slide 2 counted as new on the
            # last slide, after every picture was made (E-175)
            if writing_rules(slug, spec):
                copy_by += [(i_, str(x).replace("*", "")) for x in words_of([s_.get(k) for k in ("kicker", "heading", "dek", "rows", "items", "bullets")])]
            copy_by += [(i_, str(x).replace("*", "")) for x in (s_.get("copy") or [])]
            copy_by += [(i_, str(s_.get(k, ""))) for k in ("title", "sub", "kicker", "line", "cta") if s_.get(k)]
            copy_by += [(i_, x["text"]) for x in SHOT_TXT.get(i_ - 1, [])]
        cap_txt = str(spec.get("caption", ""))
        # full company names: "Kalyan Jewellers", never "Kalyan" — on slides, the cover and the caption (SCRIPT-RULEBOOK §12)
        cos = [c for c in ((spec.get("practical") or {}).get("companies") or []) if len(c.split()) > 1]
        fn_bad = []
        new_rules = writing_rules(slug, spec)
        for c in cos:
            if new_rules:
                fn_bad += short_names([c], copy_by, cap_txt)
                continue
            first, rest = c.split()[0], " ".join(c.split()[1:])
            pat = re.compile(rf"\b{re.escape(first)}\b(?!['’]?s?\s+{re.escape(rest)})(?!\s+{re.escape(rest)})", re.I)
            for i_, t in copy_by + [("caption", cap_txt)]:
                if pat.search(t) and not re.search(rf"\b{re.escape(c)}\b", t[pat.search(t).start():], re.I):
                    fn_bad.append(f"slide {i_}: '{first}' alone — write '{c}' ('{t[:40]}')")
        lens_ = str(spec.get("lens", "")).lower()
        if lens_ == "stock" and not cos and not (spec.get("practical") or {}).get("companies"):
            fn_bad.append("a stock post: list the companies' full listed names in practical.companies")
        check("Full company names", not fn_bad, "; ".join(sorted(set(fn_bad))[:4]) or (", ".join(cos) or "no multi-word names") + " in full everywhere",
              "every company by its name of ≥ 2 words — 'Kalyan Jewellers', never 'Kalyan' (editor 2026-11-29, SCRIPT-RULEBOOK §12); "
              "from 2026-12-17 the legal 'Ltd' form at most once, then the short name 'Rico Auto' (editor 2026-12-16)")
        # the cover of a stock post shows the NSE ticker, small and quiet (COVER-PLAYBOOK §1)
        if lens_ == "stock":
            cov = SHOT_TXT.get(0, []) + [{"text": str(slides[0].get(k, "")), "px": 28} for k in ("ticker",) if slides[0].get(k)]
            tk = [x for x in cov if re.search(r"\b(NSE|BSE):\s?[A-Z0-9&-]{2,}", x["text"])]
            ok = tk and all(x["px"] <= 44 for x in tk)
            check("Cover ticker", bool(ok), (f"{tk[0]['text']} at {tk[0]['px']:.0f}px" if tk else "no 'NSE: <SYMBOL>' on the cover"),
                  "a stock post's cover shows its NSE ticker small and quiet (tag size ≤ 44 px, never the headline), e.g. 'NSE: KALYANKJIL' (editor 2026-11-29, COVER-PLAYBOOK §1)")
        # every fact a slide cites stands on two real sources — 'via search', 'consistent with', 'logic of' are not sources
        # (evening-2026-11-29: a land-sale gain went on screen as a duty gain on the strength of 'sahi.com (via search)')
        notes_all = (d / "notes.md").read_text(errors="ignore") if (d / "notes.md").exists() else ""
        rows_ = {m.group(1): m.group(0) for m in re.finditer(r"^\|\s*(F\d+)\s*\|.*$", notes_all, re.M)}
        single = []                                 # one article, used as printed (editor 2026-12-22, fact_pack.check "article")
        cited = sorted({f for s_ in slides for f in re.findall(r"\bF\d+\b", str(s_.get("cite", "")) + " " + json.dumps(s_.get("coverTest", {})))}, key=lambda x: int(x[1:]))
        market_refs = {ref for slide in slides for ref in re.findall(r"\bF\d+\b", json.dumps(slide.get("marketMoves", {})))}
        cited = sorted(set(cited) | market_refs)
        weak = re.compile(r"via search|consistent with|logic of|inferred|assumed|same family|not found|unverified|single source|\?\s*\|", re.I)
        src_bad = []
        for f in cited:
            r = rows_.get(f)
            if not r:
                if f in market_refs:
                    src_bad.append(f"{f}: missing market baseline or value citation in notes.md")
                continue
            srcs, one = named_sources(r, notes_all)
            if one:
                single.append(f)
                continue
            if len(srcs) < 2 or any(not c or c in ("-", "—") or weak.search(c) for c in srcs):
                src_bad.append(f"{f}: '{' | '.join(srcs)[:70]}'")
        check("Two real sources", not src_bad, "; ".join(src_bad[:4]) or
              f"{len(cited)} cited facts: {len(cited) - len(single)} with two named sources"
              + (f", {len(single)} from one article as printed or exchange data ({', '.join(single)})" if single else ""),
              "every notes.md fact a slide cites has two named sources (outlet/URL), never 'via search', 'consistent with', 'logic of'; a one-time item names WHAT it was in both (E-066)")
        # jargon explained the first time it appears (studio/glossary.json, SCRIPT-RULEBOOK §12)
        from editorial import jargon_issues
        jg_bad = jargon_issues(copy_by)
        check("Jargon explained", not jg_bad, "; ".join(jg_bad[:4]) or "every trade word explained where it first appears",
              "a trade word (studio/glossary.json) is explained in the sentence that first uses it, so a 12-year-old could repeat the point (editor 2026-11-29, SCRIPT-RULEBOOK §12)")
        # every slide after the cover carries an art object, never a plain-colour ground (editor 2026-11-29: "5th and 6th slide
        # background is too boring", "last slide is also plain colour")
        art_bad = [f"slide {i_}" for i_, s_ in enumerate(slides, 1) if i_ > 1 and s_["type"] != "meme"
                   and (not str(s_.get("art", "")).strip() or str(s_.get("art")).strip().lower() in ("none", "no", "-"))]
        check("Art on every slide", not art_bad, ", ".join(art_bad) + " — no `art`" if art_bad else "every slide names its drawn world",
              "every slide after the cover declares `art` (the drawn object/world behind the copy: a ring tray, coin stacks under a lamp…) and shows it — never a plain-colour ground with text and bars only (editor 2026-11-29)")
    # ---- Shape gates (editor 2026-11-29: "one notch above" — studio/SHAPES.md, studio/shapes.json). Deep dives that declare a
    # `shape` or are dated from shapes.json "from"; roundups (pre/post-market) join later.
    SH = json.loads((ROOT / "studio/shapes.json").read_text())
    is_dd = bool(re.match(r"(midday|evening)-\d{4}-\d{2}-\d{2}", slug))
    if not daily_news and (spec.get("shape") or (is_dd and str(spec.get("postDate") or "0") >= SH["from"])):
        N_ = len(slides)
        body_ix = list(range(2, N_ - 1))          # slides 2 … the CTA slide (cover and solo follow aside)
        hist = []                                  # earlier posts, newest first: (slug, spec)
        for f in (ROOT / "studio/carousels").glob("*/carousel.json"):
            if same_post(f.parent.name, slug):
                continue
            try:
                o = json.loads(f.read_text())
            except Exception:  # noqa: BLE001
                continue
            if str(o.get("postDate") or "") and str(o.get("postDate")) <= str(spec.get("postDate") or "9999"):
                hist.append((str(o.get("postDate")), f.stat().st_mtime, f.parent.name, o))
        hist = [(n, o) for _, _, n, o in sorted(hist, reverse=True)]
        def lines_of(o, i):
            sl = o["slides"][i - 1]
            return [str(x).replace("*", "") for x in (sl.get("copy") or [])] + [str(sl.get(k, "")) for k in ("title", "kicker", "sub", "text", "line", "cta") if sl.get(k)]
        def heading_of(o, i):
            sl = o["slides"][i - 1]
            if sl.get("heading"):
                return str(sl["heading"])
            c = [str(x).replace("*", "") for x in (sl.get("copy") or [])]
            return c[1] if len(c) > 1 else (c[0] if c else str(sl.get("title", "")))
        # 1 · the shape: declared, known, a deep-dive shape, and rested
        shp, why = spec.get("shape"), spec.get("shapeWhy", "")
        dd_shapes = [k for k, v in SH["shapes"].items() if v["for"] == "deep dive"]
        recent = [n for n, o in hist if o.get("shape") and re.match(r"(midday|evening)-", n)][:SH["rest"]]
        recent_sh = [o.get("shape") for n, o in hist if o.get("shape") and re.match(r"(midday|evening)-", n)][:SH["rest"]]
        sb = []
        if shp not in dd_shapes:
            sb.append(f"shape '{shp}' — one of {', '.join(dd_shapes)}")
        if not why:
            sb.append("no shapeWhy (why this story fits this shape, one line)")
        if shp in recent_sh:
            sb.append(f"'{shp}' rested: used by {recent[recent_sh.index(shp)]}")
        check("Shape", not sb, "; ".join(sb) or f"{shp} — {why}", f"one story shape per deep dive from studio/SHAPES.md; a shape rests {SH['rest']} deep dives")
        # 2 · slide kinds: every body slide declares its kind; neighbours differ; ≥ 4 kinds in the post
        kinds = {i: slides[i - 1].get("kind") for i in body_ix}
        kb = [f"slide {i}: kind '{k}'" for i, k in kinds.items() if k not in SH["kinds"]]
        kb += [f"slides {i}/{i + 1} both '{kinds[i]}'" for i in body_ix[:-1] if kinds.get(i) and kinds.get(i) == kinds.get(i + 1)]
        if len(set(kinds.values())) < 4:
            kb.append(f"only {len(set(kinds.values()))} kinds")
        check("Slide kinds", not kb, "; ".join(kb) or " · ".join(f"{i}:{k}" for i, k in kinds.items()),
              "every body slide is a different kind of slide from its neighbours (number, chart, sentence, quote, photo, data-art, character, quiz/answer …), ≥ 4 kinds a post — never a deck of heading + number + paragraph (SHAPES §3)")
        # 3 · no scaffolding labels ("The twist", "The evidence", "What to watch")
        bk = [re.compile(x, re.I) for x in SH["bannedKickers"]]
        lab = [f"slide {i}: '{t}'" for i in range(1, N_ + 1) for t in lines_of(spec, i) if any(r.search(t.strip()) for r in bk)]
        check("No scaffold labels", not lab, "; ".join(lab[:4]) or "no outline labels on screen",
              "no kicker that names the outline ('The twist', 'The evidence', 'What happened', 'What to watch'): the reader feels the story, never its skeleton (SHAPES §1)")
        def on_page(i):          # headline and dek too: a slide built from the slide grammar prints its line or its number there
            return " ".join([*(str(slides[i - 1].get(k) or "").replace("*", "") for k in ("heading", "dek")), *lines_of(spec, i)])
        # 4 · open lines: every slide before the CTA slide ends on a line the next slide pays off
        ob = []
        for i in range(2, N_ - 2):
            ol = str(slides[i - 1].get("openLine") or "")
            if not ol:
                ob.append(f"slide {i}: no openLine")
            elif ol.replace("*", "") not in on_page(i):
                ob.append(f"slide {i}: openLine not on the slide")
            elif not slides[i].get("pays"):
                ob.append(f"slide {i + 1}: no `pays` (how it answers slide {i}'s open line)")
        if slides[0].get("type") == "cover" and not slides[1].get("pays"):
            ob.append("slide 2: no `pays` (how it answers the cover)")
        check("Open lines", not ob, "; ".join(ob[:4]) or f"slides 2–{N_ - 3} each end on an open line the next slide pays",
              "every slide ends on a line that only the next swipe answers (openLine on the slide, `pays` on the next) — swipe tension (SHAPES §1)")
        # 5 · insight first, the dinner-table number, rupee maths
        ins, dn, rm = spec.get("insight") or {}, spec.get("dinnerNumber") or {}, spec.get("rupeeMaths") or {}
        cb = []
        if not ins.get("line") or int(ins.get("slide") or 99) > 3:
            cb.append("insight {line, slide ≤ 3}: the non-obvious point leads, never sits at #2 of a list on slide 4")
        if not dn.get("text") or not dn.get("cite") or not dn.get("slide") or str(dn.get("text", "")).replace("*", "") not in on_page(int(dn["slide"])):
            cb.append("dinnerNumber {text, slide, cite}: the one fact people repeat, on its slide")
        if not rm.get("text") or "₹" not in str(rm.get("text")) or not rm.get("slide") or str(rm.get("text")).replace("*", "") not in on_page(int(rm["slide"])):
            cb.append("rupeeMaths {text with ₹, slide}: the story turned into a reader's rupees, on its slide")
        check("Insight + money", not cb, "; ".join(cb) or f"insight on slide {ins.get('slide')} · dinner number on {dn.get('slide')} · ₹ maths on {rm.get('slide')}",
              "the insight leads (slide ≤ 3), one dinner-table number, one rupee-maths line (SHAPES §2)")
        # 6 · art carries a fact; data art is big; one real photo
        ab = [f"slide {i}" for i in range(2, N_) if not str(slides[i - 1].get("artFact") or "").strip()]
        big = [f"slide {i} {float(slides[i - 1].get('chartArea') or 0):.0%}" for i in body_ix if slides[i - 1].get("kind") in ("chart", "data-art", "number", "versus", "map")
               and float(slides[i - 1].get("chartArea") or 0) < 0.5 and slides[i - 1].get("kind") != "number"]
        ph = [i for i in range(1, N_ + 1) if slides[i - 1].get("photo") and (ROOT / str(slides[i - 1]["photo"])).exists()]
        vb = (["no artFact (the fact the drawing encodes): " + ", ".join(ab)] if ab else []) + (["data art under half the slide: " + ", ".join(big)] if big else []) \
            + ([] if ph else ["no real photo (a slide's `photo`: a repo image of the real person, place or product)"])
        check("Art carries facts", not vb, "; ".join(vb) or f"every slide's art encodes a fact · data art ≥ 50% · photo on slide {ph[0]}",
              "no decorative corner props: each slide's art carries one fact (artFact), charts/data art fill ≥ half the slide (chartArea), ≥ 1 real photo a post (SHAPES §4)")
        # 7 · words: body copy ≤ 25 words under the heading
        wb = []
        for i in body_ix:
            ls = [t for t in (str(x).replace("*", "") for x in (slides[i - 1].get("copy") or []))]
            h = heading_of(spec, i)
            skip = {h, str(slides[i - 1].get("cta", "")).replace("*", "")} | {str(x).replace("*", "") for x in (slides[i - 1].get("labels") or [])}
            fi = next((k for k, t in enumerate(ls) if re.search(r"Follow (?:The Rupee Magazine|Rupee Mechanics)", t)), None)       # slide 3's follow footer is a nudge, not body
            if fi is not None:
                skip |= set(ls[fi:fi + 2])
            n_ = sum(len(t.split()) for t in ls if t not in skip)     # art labels (`labels`) and the CTA button are not body copy
            if n_ > BODY_WORDS:
                wb.append(f"slide {i}: {n_}")
        check("Body ≤ 25 words", not wb, ", ".join(wb) or "every body under 25 words",
              "under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)")
        # 8 · headline rest list + CTA rotation
        hb = []
        for rule in SH["headlineRest"]:
            r = re.compile(rule["pattern"], re.I)
            mine = [i for i in range(1, N_ + 1) if r.search(heading_of(spec, i).strip())]
            if len(mine) > 1:
                hb.append(f"'{rule['id']}' twice (slides {mine})")
            if mine:
                prev = [n for n, o in hist[:rule["rest"]] if any(r.search(heading_of(o, j).strip()) for j in range(1, len(o["slides"]) + 1))]
                if prev:
                    hb.append(f"slide {mine[0]} '{heading_of(spec, mine[0])}' — '{rule['id']}' rests {rule['rest']} posts (used by {', '.join(prev)})")
        ck = spec.get("ctaKind")       # editor 2026-12-01: no CTA line on the second-last slide → no ctaKind; only an old post carries one
        def cta_kind(o):
            if o.get("ctaKind"):
                return o["ctaKind"]
            c = " ".join(str(sl.get("cta", "")) for sl in o["slides"][:-1])
            return "save-question" if re.match(r"\s*save this", c, re.I) else ("send-to" if re.search(r"send this", c, re.I) else None)
        prev_ck = [cta_kind(o) for _, o in hist[:SH["ctaRest"]]]
        if ck and ck not in SH["ctaKinds"]:
            hb.append(f"ctaKind '{ck}' — one of {', '.join(SH['ctaKinds'])}")
        elif ck and ck in prev_ck:
            hb.append(f"ctaKind '{ck}' used by the last {SH['ctaRest']} posts")
        check("Headline + CTA rest", not hb, "; ".join(hb) or "no resting headline pattern" + (f" · CTA {ck}" if ck else " · no CTA line (editor 2026-12-01)"),
              "template headlines ('Three simple reasons.') rest 3 posts (SHAPES §6); no CTA line on the second-last slide since 2026-12-01")
        # 8b · the editor's artwork shelf was looked at (editor 2026-11-29: "did it use any reference artwork from the app"): the cover
        # records the bookmark it took, or "none" + why (COVER-PLAYBOOK §7e: chosen by fit, never forced)
        sh_ = spec.get("artShelf") or {}
        ok_ = bool(sh_.get("why")) and (sh_.get("bookmark") == "none" or (ROOT / "bookmarks" / str(sh_.get("bookmark"))).exists() or str(sh_.get("bookmark", "")).startswith("editor-pick"))
        check("Artwork shelf", ok_, f"{sh_.get('bookmark')} — {sh_.get('why', '')}" if ok_ else "no artShelf {bookmark|none, why}: run `schedule.py art auto <date> --slot <edition>` and let the poster-artist choose by fit",
              "the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e)")
        # 9 · the screenshot slide + the cover loop
        ss = spec.get("screenshot") or {}
        xb = [] if ss.get("slide") and ss.get("why") and 2 <= int(ss["slide"]) <= N_ - 1 else ["screenshot {slide, why}: the one slide made to be sent on WhatsApp alone"]
        if not is_video(slides[0]):
            xb.append("slide 1 is a still: a deep dive's cover is a 3–5 s loop (engine/poster.py loop → cover.clip)")
        check("Screenshot + loop", not xb, "; ".join(xb) or f"screenshot slide {ss.get('slide')} · cover loops",
              "one slide passes the screenshot test (stands alone when forwarded); the deep-dive cover is a loop that opens and ends on the finished poster (SHAPES §5–6)")
    # macro made practical (editor 2026-11-28, SCRIPT-RULEBOOK §11): a macro / sector post names the listed companies it hits,
    # says the P&L / balance-sheet effect on the same slide as the cause, and shows what their stocks did — never advice
    notes_txt = (d / "notes.md").read_text(errors="ignore") if (d / "notes.md").exists() else ""
    lens = str(spec.get("lens") or (re.search(r"Lens:\s*\**(macro|sector)", notes_txt, re.I) or [None, ""])[1]).lower()
    if lens in ("macro", "sector") and slug not in PRACTICAL_GRANDFATHERED:
        pr, pb = spec.get("practical") or {}, []
        def slide_text(i):
            return " ".join(x["text"] for x in SHOT_TXT[i - 1]) if i - 1 in SHOT_TXT else " ".join(str(x) for x in (slides[i - 1].get("copy") or []))
        alltxt = " ".join(slide_text(i) for i in range(1, len(slides) + 1))
        cos, fb = pr.get("companies") or [], pr.get("fallback") or {}
        if len(cos) < 2 and not (fb.get("why") and fb.get("impact")):   # priority 1 = named companies (editor 2026-11-28)
            pb.append("carousel.json has no `practical.companies` (2–4 listed companies this macro story hits — first priority); only if "
                      "none can be tied to the news, `practical.fallback` {why, impact}: the closest capital-market / sector impact")
        if len(cos) < 2 and fb.get("impact") and fb["impact"].lower() not in alltxt.lower():
            pb.append(f"fallback impact '{fb['impact']}' is not on screen")
        miss = [c for c in cos if c.lower() not in alltxt.lower()]
        if miss:
            pb.append("named but not on screen: " + ", ".join(miss))
        es = pr.get("effectSlide")
        if not es or not re.search(r"margin|profit|earning|interest income|balance sheet|P&L|funding cost|cost of funds|NIM", slide_text(int(es)), re.I):
            pb.append("no slide says the P&L / balance-sheet effect in words (`practical.effectSlide`: margins, profit, earnings, funding costs …)")
        if not re.search(r"\b(rose|fell|gained|lost|slipped|jumped|climbed|dropped|up|down)\b[^.]{0,40}\d+(\.\d+)?%|\d+(\.\d+)?%[^.]{0,30}\b(rise|fall|gain|loss|drop)", alltxt, re.I):
            pb.append("no named stock's (or, on the fallback, the sector / market measure's) move up/down x% on screen")
        if re.search(r"if you (hold|own)|your (shares|stock)|\b(buy|sell) (the|this|these)\b", alltxt, re.I):
            pb.append("reads as advice ('if you hold …', buy/sell)")
        check("Practical", not pb, " | ".join(pb) or f"{lens} → " + (", ".join(cos) if len(cos) >= 2 else f"fallback: {fb.get('impact')} ({fb.get('why')})") + f" · effect on slide {es} · moves on screen",
              "a macro/sector post names the companies it hits, the P&L effect beside the cause and their stock moves (studio/SCRIPT-RULEBOOK.md §11)")
    # shareable: every video slide carries an audio stream and the post stays light (2026-11-19: "Post to Instagram is failing" — soundless
    # 7–11 Mbps slides, 42 MB in all; Instagram's Android importer rejects soundless video shares and big payloads stall the share sheet)
    sh_bad, total = [], 0
    for i, s in enumerate(slides, 1):
        f = d / "out" / (f"{i:02d}.mp4" if is_video(s) else f"{i:02d}.png")
        if not f.exists():
            continue
        total += f.stat().st_size
        if f.suffix == ".mp4":
            r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(f)], capture_output=True, text=True)
            if "audio" not in r.stdout:
                sh_bad.append(f"slide {i} has no audio track")
    if total > 35 * 1024 * 1024:
        sh_bad.append(f"post is {total / 1048576:.0f} MB (> 35 MB)")
    check("Shareable", not sh_bad, "; ".join(sh_bad) or f"every video slide has audio · {total / 1048576:.0f} MB in all",
          "every video slide carries an audio track (silent — no sound in carousels, editor 2026-11-29) and the post is ≤ 35 MB, so the phone share sheet → Instagram accepts it")
    # grid thumbnail (2026-11-20: the profile grid showed a blank blue square): Instagram uses a carousel's first slide, and for a video
    # its FIRST frame, as the grid thumbnail; it can't be chosen. Slide 1 must be a still, or a video whose first frame is the finished cover.
    g_bad, f1 = "", d / "out" / ("01.mp4" if is_video(slides[0]) else "01.png")
    if is_video(slides[0]) and f1.exists():
        import numpy as np
        def fr(args):
            raw = subprocess.run(["ffmpeg", "-v", "error", *args, "-i", str(f1), "-frames:v", "1", "-vf", "scale=108:135", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            return np.frombuffer(raw, np.uint8).astype(float)
        a_, b_ = fr([]), fr(["-sseof", "-0.05" if cover_loop(slides[0]) else "-0.3"])   # a seamless cover loop ends on its first pose: judge the very last frame, not 0.3 s before the wrap (E-092)
        if a_.size and b_.size and np.abs(a_ - b_).mean() > 12:
            g_bad = f"slide 1 is a video whose first frame differs from its finished cover (Δ {np.abs(a_ - b_).mean():.0f}): the grid shows an unfinished frame"
    # the grid crops 4:5 to 3:4 (34 px a side on 1080): burnt-in cover text must sit ≥ 72 px in from the left/right edges (COVER-PLAYBOOK §7)
    cov_txt = [x for x in SHOT_TXT.get(0, []) if "l" in x]
    edge = [f"'{x['text'][:20]}' at {round(x['l'])}–{round(x['r'])} px" for x in cov_txt if x["l"] < GRID_EDGE or x["r"] > W - GRID_EDGE]
    tight = min([min(x["l"], W - x["r"]) for x in cov_txt] or [W])
    if edge:
        g_bad = "; ".join(filter(None, [g_bad, "cover text inside the 3:4 grid crop margin: " + ", ".join(edge[:3])]))
    check("Grid thumbnail", not g_bad, g_bad or ("slide 1 is a still: the grid shows the finished cover" + (f" · cover text {tight:.0f} px from an edge ({tight - GRID_CROP:.0f} px clear of the grid crop" + (f"; aim ≥ {GRID_AIM})" if tight < GRID_AIM else ")") if tight < W else "") if not is_video(slides[0]) else "slide 1 opens on its finished cover"),
          "the profile grid shows slide 1's first frame: make the cover a still (cover.clip.frame) or a video that opens on the finished poster; keep cover text ≥ 54 px from the left/right edges (the 3:4 grid crop takes 34 px a side)")
    # poster-artist cover (engine/poster.py, editor 2026-11-24): slide 1 can be a poster built in carousel-cover mode; it must have
    # passed its own audit (grid crop, chrome zones, cover budget, cover test, cited figures) and its photo credit travels to the caption
    if slides[0].get("poster"):
        pd = poster_dir(slides[0])
        pj = json.loads((pd / "poster.json").read_text())
        pa = (pd / "audit.txt").read_text() if (pd / "audit.txt").exists() else "✗ never audited"
        pb = [l for l in pa.splitlines() if l.startswith("✗")]
        if pj.get("for") != "carousel-cover": pb.insert(0, f"poster is for '{pj.get('for')}', not carousel-cover")
        miss = [c for c in pj.get("credits", []) if c not in spec.get("caption", "")]
        if miss: pb.append("credit not in the caption: " + "; ".join(miss))
        check("Poster cover", not pb, "; ".join(pb) or f"{pd.name} · poster audit clean · credits in the caption",
              "python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption")
    # cover playbook (studio/COVER-PLAYBOOK.md, editor 2026-11-18): bold claim + tension word + one focal point + huge type + contrast,
    # the 3-second test 5/5; framework: slide 2 densest, CTA on the second-last slide, the last slide is the receipt
    cov, ct = slides[0], spec.get("coverTest") or {}
    if not ct and cov.get("poster"):                # a poster-artist cover carries its own cover test (poster.json coverTest)
        ct = json.loads((poster_dir(cov) / "poster.json").read_text()).get("coverTest") or {}
    title = plain(cov.get("title", ""))
    TENSION = {"squeez", "cost", "nobody", "quiet", "silent", "before", "kill", "mistake", "never", "stop", "hidden", "trap", "lose", "losing",
               "lost", "crash", "bleed", "burn", "betting", "bet", "wrong", "only", "secret", "nothing", "eat", "steal", "drain", "cliff"}
    probs = []
    if words(title) > 10: probs.append(f"claim {words(title)} words (≤ 10)")
    if not (ct.get("tension") and ct["tension"].lower() in title.lower()) and not any(t in title.lower() for t in TENSION):
        probs.append("no tension word in the claim")
    for k, why in (("oneThing", "say one thing"), ("gap", "leave a gap"), ("focal", "one focal point")):
        if not ct.get(k): probs.append(f"coverTest.{k} missing ({why})")
    if float(ct.get("typePx", 0)) < 120: probs.append(f"claim type {ct.get('typePx', '?')} px (make it big: ≥ 120)")
    ink_ovr = (spec.get("editorOverrides") or {}).get("coverInk")   # the editor chose the reference's ink over the ≥ 7 rule (quoted, E-051)
    if float(ct.get("contrast", 0)) < 7 and not ink_ovr: probs.append(f"contrast {ct.get('contrast', '?')} (≥ 7)")
    if not ct.get("claim"): probs.append("not marked a claim (claim, not topic)")
    if int(ct.get("score", 0)) < 5: probs.append(f"3-second test {ct.get('score', 0)}/5")
    check("Cover test", not probs, "; ".join(probs) or f"5/5 · {ct.get('style', '')} · focal: {ct.get('focal')} · tension: {ct.get('tension', '')}",
          "studio/COVER-PLAYBOOK.md: claim ≤ 10 words + tension word + one focal point + type ≥ 120 px + contrast ≥ 7, 3-second test 5/5")
    # the cover drives the story (editor 2026-11-26, COVER-PLAYBOOK §8): the cover's picture comes from the news the slides tell;
    # literal, metaphor or a mix; references / editor visuals lend the treatment only
    if slug not in COVER_STORY_GRANDFATHERED:
        cs = cover_story_problems(ct)
        st = ct.get("story") or {}
        check("Cover drives the story", not cs, "; ".join(cs) or f"{st.get('mode')} · shows: {st.get('shows', '')}",
              "studio/COVER-PLAYBOOK.md §8: the overall picture gives the news's context (literal | metaphor | mix); coverTest.story {news, shows, mode, why} + inspiration[] {ref, took, ours}")
    # cover budget (COVER-PLAYBOOK §6, E-042): the object is the poster, the type is a few loud words. Measured on the burnt-in text of
    # the cover's final frame (brand chrome and the object's own print excluded): ≤ 12 words in ≤ 3 groups; heroShare ≥ 35 % when declared
    sx = SHOT_TXT.get(0) or []
    if slides[0].get("dek"):                         # the cover's dek is the slide grammar's context line (SLIDE-GRAMMAR §2), not a budget group
        import grammar as GR0
        dk = set(GR0.toks(slides[0]["dek"]))
        sx = [e for e in sx if not (GR0.toks(e["text"]) and len(set(GR0.toks(e["text"])) & dk) >= 0.8 * len(set(GR0.toks(e["text"]))))]
    if sx:
        cw = sum(len(re.findall(r"[\w₹$%'’+−-]+", e["text"])) for e in sx)
        grp = []
        for e in sorted(sx, key=lambda e: e["y"]):          # a span inside its headline shares its row; a new row ≈ a new group
            if not grp or e["y"] - grp[-1]["y"] > 0.5 * max(grp[-1]["px"], e["px"]):
                grp.append(e)
        cb = []
        if cw > 12: cb.append(f"{cw} words on the cover (≤ 12: lead-in · headline · action)")
        if len(grp) > 3: cb.append(f"{len(grp)} text groups (≤ 3: drop the sub line / badge, or put the number on the object)")
        if ct.get("heroShare") is not None and float(ct["heroShare"]) < 35: cb.append(f"hero {ct['heroShare']} % of the frame (≥ 35, aim 40+)")
        check("Cover budget", not cb, "; ".join(cb) or f"{cw} words · {len(grp)} groups" + (f" · hero {ct['heroShare']} %" if ct.get("heroShare") is not None else ""),
              "studio/COVER-PLAYBOOK.md §6: hero ≥ 35 % of the frame, ≤ 3 text groups, ≤ 12 burnt-in words, one accent used once")
    fw = []
    if not daily_news and len(slides) >= 2 and slides[1].get("slot") not in ("data", "proof"): fw.append("slide 2 is not the dense payoff (data/proof)")
    ovr = spec.get("editorOverrides") or {}          # a post-level editor decision, quoted verbatim, beats a house default for that post only
    follow3 = not daily_news and slug not in FOLLOW3_GRANDFATHERED
    follow_rule = not daily_news and slug not in FOLLOW_GRANDFATHERED              # the solo follow slide last: every post since 2026-11-25
    no_receipt = slug not in RECEIPT_GRANDFATHERED
    if not daily_news:
        if follow_rule and no_receipt and len(slides) >= 4:
            # editor 2026-11-27: no summary slide — closing + CTA second-last, the solo follow slide last
            rc = [i + 1 for i, s in enumerate(slides) if s.get("receipt") or s.get("slot") in ("receipt", "summary", "recap")]
            if rc: fw.append(f"slide {', '.join(map(str, rc))} is a summary/receipt slide — not used any more (editor 2026-11-27): end on the closing slide")
            # editor 2026-12-01: "remove the tag that we put in second last slide — Come back or see it in this month type… that's
            # irrelevant": the second-last slide is the closing only; the solo follow slide is the post's one ask
            if slides[-2].get("cta") and not ovr.get("ctaOnSecondLast"):
                fw.append("the second-last slide carries a `cta` line (\"Come back in January…\") — removed since 2026-12-01: closing only, then the solo follow slide")
        elif follow_rule and len(slides) >= 4:
            # editor 2026-11-25: the last slide is a solo "Follow Rupee Mechanics" slide; the receipt moves to second-last
            if not slides[-2].get("receipt"): fw.append("the second-last slide is not the receipt (`receipt: true`): the last is the solo follow slide")
        elif len(slides) >= 4 and slides[-1]["type"] == "end":
            if ovr.get("ctaOnLast"):
                if not slides[-1].get("cta"): fw.append("editorOverrides.ctaOnLast: the last slide carries no `cta`")
            elif not slides[-2].get("cta"): fw.append("the second-last slide carries no `cta`")
            if not slides[-1].get("receipt"): fw.append("the last slide is not the receipt (`receipt: true`)")
        elif len(slides) >= 4:
            fw.append("no end card yet (CTA + receipt unchecked)")
    try:                                             # editor 2026-11-27: line and block spacing, measured in each slide's page
        sys.path.insert(0, str(ROOT / "engine")); import spacing as SP
        sp_res = SP.measure(slug)
        spp = SP.problems(sp_res)
    except Exception as e:
        sp_res = None
        spp = [f"spacing couldn't be measured: {type(e).__name__} {str(e)[:120]}"]
    check("Spacing", not spp, "; ".join(spp[:6]) + (f" (+{len(spp) - 6} more)" if len(spp) > 6 else "") or "every gap on the house scale, consistent across slides",
          "no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)")
    # the slide grammar (editor 2026-12-14, E-101, studio/SLIDE-GRAMMAR.md): header band, headline + dek, body blocks, text on clear
    # ground, script words only, one picture per slide, the picture plan and the Close format — measured on each slide's page and
    # its pixels, posts dated from grammar.FROM. One fixed pattern decided once; builders fill it, they never invent the structure.
    import grammar as GR
    if not daily_news and GR.applies(slug, spec):
        try:
            import edition
            measured = GR.measure(slug)
            gp = GR.problems(slug, res=measured)
            if edition.applies(slug, spec):
                notes = d / "notes.md"
                gp["Edition copy"] = edition.problems(slug, spec, notes.read_text() if notes.exists() else "",
                                                      {r["slide"]: r for r in measured})
        except Exception as e:
            gp = {"Slide grammar": [f"couldn't be measured: {type(e).__name__} {str(e)[:120]}"]}
        for gname, gv in gp.items():
            check(gname, not gv, "; ".join(gv[:5]) + (f" (+{len(gv) - 5} more)" if len(gv) > 5 else "") or "ok", GR.WANT.get(gname, "studio/SLIDE-GRAMMAR.md"))
    # the logo is the editor's (editor 2026-12-14: "The rupee magazine logo is not this so dont use that"): never an RM monogram
    mono = [i for i, m in enumerate(meas, 1) for x in m if re.fullmatch(r"R\.?\s?M\.?", x["text"].strip())]
    check("Brand logo", not mono, ("an “RM” monogram on slide " + ", ".join(map(str, sorted(set(mono))))) if mono else "the editor's logo only",
          "the end card and every brand mark use the editor's logo (engine/brand.json `logo`: red disc, ₹, rule, serif caps) — never an “RM” disc")
    # whitespace (editor 2026-11-28: "we have filled the slide with too much text … more whitespace"): measured on each slide's
    # page — ≤ 10 lines of body/caption text and ≤ 60 % of the slide's height carrying text, so the art and the air stay in
    ws_bad, ws_seen = [], []
    for r in sp_res or []:
        lbl = [b for b in r["blocks"] if b.get("svg")]                 # labels drawn into the art: their own, lighter cap (editor 2026-11-29)
        bl = [b for b in r["blocks"] if b["fs"] >= 28 and not b.get("svg")]
        small = sum(max(1, round((b["y1"] - b["y0"]) / (b["fs"] * 1.15))) for b in bl if b["fs"] <= 60)
        lcap = LIMITS["label_lines_data"] if (slides[r["slide"] - 1].get("kind") if r["slide"] <= len(slides) else None) in DATA_KINDS else LIMITS["label_lines"]
        if len(lbl) > lcap:
            ws_bad.append(f"slide {r['slide']}: {len(lbl)} labels in the art (≤ {lcap})")
        cov, cur = 0, None
        for a_, b_ in sorted((b["y0"], b["y1"]) for b in bl):
            if cur and a_ <= cur[1]:
                cur = (cur[0], max(cur[1], b_))
            else:
                cov += (cur[1] - cur[0]) if cur else 0
                cur = (a_, b_)
        cov = (cov + ((cur[1] - cur[0]) if cur else 0)) / 1350
        ws_seen.append(f"{r['slide']}:{small}l/{cov:.0%}")
        if small > 10 or cov > 0.60:
            ws_bad.append(f"slide {r['slide']}: {small} lines of body text, {cov:.0%} of the height is text")
    if sp_res is not None and slug not in WHITESPACE_GRANDFATHERED:
        check("Whitespace", not ws_bad, "; ".join(ws_bad) or "lines/text-height per slide " + " ".join(ws_seen),
              "≤ 10 lines of body/caption text and ≤ 60 % of the slide's height carrying text (editor 2026-11-28: too much text, more whitespace); labels drawn in the art counted separately, ≤ 12 (editor 2026-11-29)")
    # the audit never passes blind (2026-11-28: "Words per slide" read 0 words on bespoke stills and always passed): every slide
    # that has copy must have been read by the word count and by the page measure
    blind = []
    read_pages = {r["slide"]: len(r["blocks"]) for r in (sp_res or [])}
    for i, s_ in enumerate(slides, 1):
        if s_.get("copy") and sp_res is not None and not read_pages.get(i):
            blind.append(f"slide {i}: copy[] but no text measured on its page")
    broken_img = [f"slide {r['slide']}: {', '.join(r['broken'])} did not load" for r in (sp_res or []) if r.get("broken")]
    check("Pictures load", not broken_img, "; ".join(broken_img) or "every picture on every slide page loaded",
          "no broken-image icon or empty frame: every <img> on a slide page resolves (paths are relative to the page — build/slides.html needs ../assets/…, not ../../assets/…)")
    check("Audit read every slide", not blind, "; ".join(blind) or "every slide's text measured",
          "a gate that reads nothing fails instead of passing (E-060)")
    # claims as the sources allow (desk-editor 2026-11-28, v3 fixes): a stock move is never given a cause the notes don't hold,
    # and a forecast / 'most exposed' / 'will hit' is attributed to whoever says it — never stated as our fact
    cl_bad = []
    move = re.compile(r"\b(fell|rose|gained|lost|slipped|jumped|climbed|dropped|surged|tumbled)\b[^.;]{0,40}\d+(\.\d+)?%", re.I)
    cause = re.compile(r"\b(because|due to|on the back of|as a result|driven by|after the (shortfall|squeeze|deficit|shortage|rule|cut|hike)|the (week|day|session|month) after)\b", re.I)
    fcast = re.compile(r"\b(will (hit|hurt|fall|rise|shrink|squeeze|cut|drop|lift|boost)|most exposed|set to (fall|rise|gain|lose)|likely to (fall|rise|gain|lose)|margin hit)\b", re.I)
    attrib = re.compile(r"\b(analysts?|expects?|expected by|sees?|according to|said|says|estimates?|forecasts?|data shows|projects?|believes?|warns?)\b", re.I)
    for i, s_ in enumerate(slides, 1):
        for line in (s_.get("copy") or []):
            for sent in re.split(r"(?<=[.!?])\s+", str(line)):
                if move.search(sent) and cause.search(sent) and not (spec.get("practical") or {}).get("causeSourced"):
                    cl_bad.append(f"slide {i}: a cause for a price move — '{sent[:60]}' (sources give dates only? set practical.causeSourced with the notes row)")
                if fcast.search(sent) and not attrib.search(sent):
                    cl_bad.append(f"slide {i}: a forecast stated as fact — '{sent[:60]}' (say who expects it)")
    if slug not in WHITESPACE_GRANDFATHERED:
        check("Claims as sourced", not cl_bad, "; ".join(cl_bad[:4]) or "no unsourced cause on a price move · forecasts attributed",
              "price moves carry no cause the notes don't hold; forecasts and 'most exposed' say who says so (desk-editor, 2026-11-28)")
    sz = size_problems(d, len(slides))
    check("Slide size", not sz, "; ".join(sz) or f"all {len(slides)} slides 1080×1350 (4:5)", "every slide the cover's size: 1080×1350 portrait 4:5 (editor 2026-11-27)")
    if follow_rule or follow3:
        fv = follow_visible(d, slides, ([2] if follow3 else []) + [len(slides) - 1])
        check("Follow visible", not fv, "; ".join(fv) or ("read on slides 3 and " if follow3 else "read on slide ") + str(len(slides)),
              "\"Follow The Rupee Magazine\" (\"Rupee Mechanics\" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json")
    dl = date_label_problems(d, slug, slides)
    if re.match(r"(premarket|postmarket)-", slug):
        check("Date label", not dl, "; ".join(dl) or "the cover shows the date · " + ("Open" if slug.startswith("pre") else "Close"),
              "pre-market posts show '<D Month> · Open', post-market '<D Month> · Close', on the cover (editor 2026-11-27)")
    if follow3 and slug in ARROW_ERA:
        ap = arrow_problems(slides[2]) if len(slides) > 2 else ["no slide 3"]
        check("Follow arrow placement", not ap, "; ".join(ap) or f"arrow ends at {slides[2].get('followArrowTip')} — Instagram's Follow button (header, beside the page name)",
              "slide 3's drawn arrow ends at the top edge, x 0.25–0.60 of the width: where Instagram shows Follow for viewers who don't follow us")
    if follow3 and slug not in ARROW_ERA and len(slides) > 2:
        na = [k for k in ARROW_KEYS if slides[2].get(k)]
        check("No follow arrow", not na, ("slide 3 declares " + ", ".join(na)) if na else "slide 3's follow call is the accent line only",
              "no drawn arrow or pointer on slide 3 from 2026-11-28 (editor: 'stop showing arrow in 3rd slide now onwards')")
    if follow3:
        fa = follow_accent(d)
        check("Follow accent", not fa, "; ".join(fa) or "slide 3's follow line in a contrasting accent, inside the slide's text",
              "\"Follow The Rupee Magazine\" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)")
    if follow3:
        fp = follow3_problems(slug, slides)
        check("Follow on slide 3", not fp, "; ".join(fp) or f"slide 3 · line `{slides[2].get('follow')}` · arrow {slides[2].get('followArrow')} · text on {slides[2].get('textOn')}",
              "slide 3 = `signature-follow`: its story text over a second signature art, \"Follow The Rupee Magazine\" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)")
    if follow_rule:
        fp = follow_problems(slug, slides)
        check("Follow slide", not fp, "; ".join(fp) or f"solo follow slide · line `{slides[-1].get('follow')}`",
              "the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), \"Follow The Rupee Magazine\", no figures, ≤ 24 words (studio/follow/README.md)")
    if not daily_news:
        check("Carousel framework", not fw, "; ".join(fw) or (("cover opens the loop · slide 2 densest · closing second-last (no CTA line) · solo follow last" if no_receipt else "cover opens the loop · slide 2 densest · receipt second-last · solo follow last") if follow_rule else "cover opens the loop · slide 2 densest · CTA second-last · receipt last"),
              "studio/COVER-PLAYBOOK.md §3: one job per slide")
        # the visual matrix (studio/VISUAL-MATRIX.md §3)
        slots = [s.get("slot") for s in slides]
        probs = []
        if not all(slots):
            probs.append("no `slot` on slide " + ", ".join(str(i) for i, x in enumerate(slots, 1) if not x))
        cnt = lambda k: slots.count(k)
        if slots and slots[0] != "signature": probs.append("slide 1 is not the signature")
        if cnt("signature") != 1: probs.append(f"{cnt('signature')} signature (want 1)")
        if slug not in FOLLOW3_GRANDFATHERED and (len(slots) < 3 or slots[2] != "signature-follow" or cnt("signature-follow") != 1):
            probs.append("slide 3 must be the one `signature-follow` (the second signature art, with the follow call)")
        if cnt("wild") != 1: probs.append(f"{cnt('wild')} wild (want 1)")
        if cnt("meme") > 1: probs.append(f"{cnt('meme')} memes (at most 1)")   # memes are optional: the editor adds them by hand (2026-11-26)
        if cnt("data") < 1: probs.append("no data slide")
        wild_teaches = any(x == "wild" and str(slides[i].get("component", "")).startswith("BODY") for i, x in enumerate(slots))
        if not (0 if wild_teaches else 1) <= cnt("explainer") <= 2: probs.append(f"{cnt('explainer')} explainer (want 1–2, or a wild slide that carries a BODY)")
        for i, x in enumerate(slots):
            if x == "wild" and not slides[i].get("wild"): probs.append(f"slide {i + 1}: slot wild without `wild: true`")
            if x == "meme" and i in (0, len(slots) - 1): probs.append("the meme sits on the first or last slide")
            if x and not slides[i].get("source"): probs.append(f"slide {i + 1}: no `source`")
        for s in slides:
            if s["type"] == "meme" and not meme_format(s["format"])["_template"]:
                probs.append(f"meme '{s['format']}' has no template.* yet")
        check("Slot mix", not probs, "; ".join(probs) or " · ".join(x or "?" for x in slots), "studio/VISUAL-MATRIX.md: 1 signature (slide 1) · 1 signature-follow (slide 3, posts from 2026-11-27) · 1 wild · ≥1 data · 1–2 explainer (or the wild carries a BODY) · memes are the editor's, added by hand")
    if slug not in GRANDFATHERED_1130:               # editor 2026-11-30: away from noir / earthy, no repeated round design (E-076)
        check("Theme tag retired", not spec.get("theme"), f"carousel.json theme '{spec['theme']}'" if spec.get("theme") else "none — the colorist's color.json tokens drive the post",
              "no `theme` (launch/ember/noir/paper) in carousel.json: colour = color.json")
        gb, earth, dark = ground_budget_problems(slug, slides)
        check("No earth / noir", not gb, "; ".join(gb) or "no earth or noir ground on any slide",
              "no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'")
        pp = plan_problems(d, slides)
        check("Colour plan followed", not pp, "; ".join(pp) or "every slide's ground + accent = the colorist's slide plan (ΔE ≤ 10)",
              "build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide")
        try:
            import motif
            meas_m = motif.probe(slug)
        except Exception as e:                       # no browser: the declared motifs still gate
            meas_m = None
            note("Round shapes (measured)", f"probe skipped: {e}", "engine/motif.py probe needs Playwright + Chromium")
        for name, ok, seen, want in motif.problems(slug, slides, meas_m):
            check(name, ok, seen, want)
        MOTIF_MEAS[slug] = meas_m
        ap = artwork_problems(slug, slides)
        sh_, now_, _ = artwork_share(slug, slides)
        import marks
        own_ = f"stands on the real mark of {' and '.join(who_)}" if (who_ := marks.stands(slug)) else "own cover, inspired by the taste sheet"
        check("Artwork 60/40", not ap, "; ".join(ap) or f"{'uses a bookmark picture' if now_ else own_} · share {sh_:.0%}",
              "≥ 60 % of the last 10 posts take the editor's artwork; the rest are our own but inspired by it; coverTest.artwork {offered, chose, why, taste} (COVER-PLAYBOOK §7e)")
        lp_, lc_ = layout_problems(slug, slides)
        check("Layout rotation", not lp_, "; ".join(lp_) or " · ".join(f"{k} {v}" for k, v in lc_.items()),
              "every slide's `layout` from engine/carousel.py LAYOUTS; ≤ 2 slides each, neighbours differ, cover layout ≠ the last post's; only the type system is fixed (editor 2026-11-30)")
        ct_ = dict(slides[0].get("coverTest") or {})
        if slides[0].get("poster"):
            pj_ = ROOT / "studio/posters" / slides[0]["poster"] / "poster.json"
            if pj_.exists():
                ct_ = {**(json.loads(pj_.read_text()).get("coverTest") or {}), **ct_}
        try:
            _idx2 = json.loads((ROOT / "studio/previews/index.json").read_text())
        except (OSError, ValueError):
            _idx2 = {}
        born2_ = created_of(slug, _idx2, spec)
        series_ = ct_.get("mode") in ("keep", "reimagine") and born2_ >= SERIES_SINCE
        nosvg_ = born2_ >= NO_SVG_SINCE
        mp, mc = medium_problems(slides, series_, nosvg_)
        if not daily_news:
            check("Medium mix", not mp, ("; ".join(mp) or ("one artist's series in the cover art's medium — " if series_ else "") + " · ".join(f"{k} {v}" for k, v in mc.items())),
              f"every slide's `medium` from {sorted(MEDIA)}; ≥ 3 media, none on > 4 slides, ≤ {SVG_MAX} hand-drawn SVG, ≥ {RASTER_MIN} picture media (studio/MEDIA.md, E-077)")
        if nosvg_:
            # the code behind every slide, not only its label (E-086): figures drawn in SVG or 2D canvas fail; charts may draw
            sv_ = svg_sections(slug, slides)
            drawn2_ = [f"{i}: medium {s_.get('medium')}" for i, s_ in enumerate(slides, 1) if s_.get("medium") in SVG_MEDIA]
            drawn2_ += [f"{i}: {a} SVG shapes, {c} 2D-canvas drawing calls" for i, (a, c) in sv_.items()
                        if slides[i - 1].get("medium") != "chart" and (a > SVG_FURNITURE or c > CANVAS_DRAWN)]
            check("No SVG illustration", not drawn2_, "; ".join(drawn2_) or f"{len(sv_)} slide source(s) scanned · no drawn figures",
                  f"pictures are pixels — the editor's art upscaled (engine/upscale.py), photos, archive prints, 3D, shaders; code draws only "
                  f"furniture (≤ {SVG_FURNITURE} shapes, ≤ {CANVAS_DRAWN} canvas calls) and charts on `medium: chart` slides (editor 2026-12-01, BAD-VISUAL-VOCABULARY V-06)")
        # the whole post speaks the cover's language (editor 2026-11-30, E-080, on the tote cover: "Redo the full carousel" in the photo's
        # look): when the cover is built on an editor picture that is a photo (coverTest.mode keep|reimagine, artMedium photo), the
        # other slides stay in that world: picture slides are crops/composites of that photo, never a flat hand-drawn illustration
        ct_ = dict(slides[0].get("coverTest") or {})
        if slides[0].get("poster"):
            pj_ = ROOT / "studio/posters" / slides[0]["poster"] / "poster.json"
            if pj_.exists():
                ct_ = {**(json.loads(pj_.read_text()).get("coverTest") or {}), **ct_}
        # famous business with public-facing leaders → their real faces on the post (editor 2026-12-11, COVER-PLAYBOOK §7h, E-097);
        # one matcher with the early check before the cover options (engine/leaders.py, E-098)
        if (ROOT / "studio/leaders.json").exists():
            sys.path.insert(0, str(ROOT / "engine"))
            import leaders as leaders_
            if leaders_.applies(slug):
                hit_, ok_, seen_ = leaders_.check(d)
                if hit_:
                    check("Business face", ok_, seen_,
                          "the story names a famous business with public-facing leaders (studio/leaders.json): show a real leader's photo (cover or a slide, "
                          "from the story's context, any web source, upscaled) — or `leaderFace.none` with a real reason. Never a stand-in scene (cows, a garden keeper) for a story whose leaders are the face (editor 2026-12-11)")
        # the caption: an intriguing first sentence, words for the reader only (editor 2026-12-13, engine/caption.py)
        m2_ = re.search(r"\d{4}-\d{2}-\d{2}", slug)
        if not m2_ or m2_.group(0) >= "2026-12-13":
            sys.path.insert(0, str(ROOT / "engine"))
            import caption as caption_
            cp_ = caption_.problems(spec.get("caption", ""))
            check("Caption", not cp_, "; ".join(cp_) or "hook: " + caption_.first_sentence(spec.get("caption", "")),
                  "carousel.json caption: first sentence ≤ 125 chars that makes the reader want the next line (tension, the number, "
                  "you), then the story in plain lines, the save/share nudge, the one-line disclaimer; never sources, image/art credits, "
                  "licence notes, paths or links (editor 2026-12-13)")
        if ct_.get("mode") in ("keep", "reimagine") and str(ct_.get("artMedium", "")).lower() == "photo":
            drawn_ = [str(i) for i, s_ in enumerate(slides[1:], 2) if s_.get("medium") in ("code-illustration", "isometric")]
            check("Cover family", not drawn_, f"slides 2–{len(slides)} stay in the cover's photographic world" if not drawn_ else
                  f"slide(s) {', '.join(drawn_)} are flat drawn illustration next to a photo cover",
                  "COVER-PLAYBOOK §7g: a photo cover (keep/reimagine) sets the whole post's language: crops, cut-outs, cloth/texture and type from that photo; "
                  "no flat code-drawn illustration beside it (editor 2026-11-30)")
        if series_ and not daily_news:
            # editor 2026-12-01 (the origami post, again after the tote): "It should be like the original art guy created the 2
            # pieces of artwork, one we used and one which is saved" — every picture slide is made by the same artist, in the
            # art's own medium and material; the data is built from that material too (paper strips, folded numerals, cut-outs)
            lang_ = ct_.get("language") or {}
            off_ = [f"{i}:{s_.get('medium')}" for i, s_ in enumerate(slides[1:-1], 2) if s_.get("medium") not in ("editor-art", "type")
                    and not (s_.get("medium") == "photo" and str(ct_.get("artMedium", "")).lower() == "photo")]
            noart_ = [] if lang_.get("medium") and lang_.get("kept") else ["coverTest.language {medium, kept} missing"]
            check("Same artist", not off_ and not noart_, "; ".join(noart_ + ([f"slide(s) {', '.join(off_)} leave the cover art's medium ({lang_.get('medium', '?')})"] if off_ else []))
                  or f"slides 2–{len(slides) - 1} in the art's medium ({lang_.get('medium')}) · editor-art",
                  "a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light "
                  "and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art "
                  "(COVER-PLAYBOOK §7g, editor 2026-12-01)")
        import sameness
        for name, ok, seen, want in sameness.problems(slug):
            check(name, ok, seen, want)
    snd = []
    if spec.get("music"):
        snd.append("carousel.json has `music` — remove it")
    for i_, s_ in enumerate(slides, 1):
        f_ = d / "out" / f"{i_:02d}.mp4"
        if is_video(s_) and f_.exists():
            r_ = subprocess.run(["ffmpeg", "-v", "info", "-i", str(f_), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
            mx = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", r_.stderr)
            if mx and mx.group(1) != "-inf" and float(mx.group(1)) > -60:
                snd.append(f"slide {i_} has sound (max {mx.group(1)} dB)")
    check("No sound", not snd, "; ".join(snd) or "video slides carry a silent track only",
          "no music or sound in a carousel: the editor adds music in Instagram (editor 2026-11-29); video slides keep a SILENT track so the share sheet accepts them")
    short = [str(i) for i, s in enumerate(slides, 1) if is_video(s) and not cover_loop(s)
             and float(s.get("hold", 4.0 if s["type"] == "end" else HOLD_DEFAULT)) < 2.5]   # a seamless cover loop never holds (E-091)
    check("End hold", not short, ("hold < 2.5 s on slide " + ", ".join(short)) if short else "every video slide ends on a held last frame (≥ 2.5 s)", "Instagram loops: the full frame stays readable before the loop")
    third = [str(i) for i, s in enumerate(slides, 1) if s["type"] == "end" and (s.get("image") or s.get("logo"))]
    check("End card clean", not third, ", ".join(third) or "brand only", "no third-party marks")
    small = []
    from PIL import Image
    for i, s in enumerate(slides, 1):
        if s.get("image"):
            with Image.open(ROOT / s["image"]) as im:
                if min(im.size) < 1000:
                    small.append(f"{i}: {im.size[0]}×{im.size[1]}")
    for i, s in enumerate(slides, 1):           # clip sources too (editor 2026-12-01, studio/UPSCALE.md)
        src_ = s.get("src") or ((s.get("clip") or {}).get("src") if isinstance(s.get("clip"), dict) else None)
        if src_ and str(src_).lower().endswith((".mp4", ".mov", ".webm", ".m4v")) and (ROOT / src_).exists():
            o_ = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(ROOT / src_)],
                                capture_output=True, text=True).stdout.strip().split(",")
            if len(o_) == 2 and o_[0].isdigit() and min(int(o_[0]), int(o_[1])) < 1000:
                small.append(f"{i}: clip {o_[0]}×{o_[1]}")
    check("Photo resolution", not small, "; ".join(small) or "all photos and clips ≥ 1000 px short side",
          "≥ 1000 px — upscale and use: python3 engine/upscale.py <file> --min-short 1350 (images and clips; studio/UPSCALE.md — never search online for a bigger copy)")
    waits = sum(r.startswith("◌ ") for r in rows)      # a missing sign-off is not a refusal (ChatGPT audit F, 2026-12-23); both block
    verdict = "PASS" if not fails else f"FAIL — {fails} gate(s)" + (f" · {fails - waits} refused, {waits} pending review" if waits else "")
    txt = f"{verdict}\ncarousel {slug} · {N} slides · {'colour ' + T['label'].split('· ', 1)[-1] if theme == 'post' else 'theme ' + theme} · {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n" + "\n".join(rows) + "\n"
    (d / "audit.txt").write_text(txt)
    import audit_learn                               # every run is remembered and learned from (editor 2026-12-08)
    audit_learn.after_audit("carousel", slug)
    return txt, not fails


# ---------------------------------------------------------------- preview (RM Inbox → Studio)

def created_of(slug, idx, spec=None):
    """when the post was first made (editor 2026-11-28: "put a creation time against a post in studio"): the post's own
    `created`, else its job's start (studio/jobs/<slug>.json), else the first preview's time — never moved by a re-render"""
    if spec and spec.get("created"):
        return spec["created"]
    old = next((e for e in idx.get("carousels", []) if e.get("slug") == slug), {})
    if old.get("created"):
        return old["created"]
    jp = ROOT / "studio/jobs" / f"{slug}.json"
    try:
        j = json.loads(jp.read_text())
        t = j.get("started") or (j.get("history") or [{}])[0].get("at")
        if t:
            return datetime.fromisoformat(t).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (OSError, ValueError, TypeError):
        pass
    return old.get("rendered") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def cover_options(spec, slug=None):
    """slide 1's poster concepts → the RM Inbox "Cover options" block (3 options × cover + slides 2–3 as stills, COVER-PLAYBOOK §11).
    Before the cover is finished slide 1 has no "poster" yet (it is set by cover_build finish), so the post's own <slug>-cover
    folder is read (premarket-2026-12-23-v9, 2026-12-23: the first live controller run parked at the pick with "no cover options")"""
    s1 = spec["slides"][0] if spec.get("slides") else {}
    if not s1.get("poster") and not (slug and s1.get("type") == "cover"):
        return None
    pslug = (s1["poster"] if isinstance(s1["poster"], str) else s1["poster"].get("slug")) if s1.get("poster") else f"{slug}-cover"
    cj = ROOT / "studio/posters" / str(pslug) / "concepts" / "concepts.json"
    try:
        cs = json.loads(cj.read_text()) if cj.exists() else None
    except ValueError:
        cs = None
    if not (cs and cs.get("concepts")):
        return None
    return {"poster": pslug, "chosen": cs.get("chosen"), "why": cs.get("why", ""), "editor_pick": cs.get("editor_pick"),
            "options": [{**{k: c.get(k) for k in ("id", "kind", "title", "idea", "beats", "src")}, "slides": c.get("slides_src") or []}
                        for c in cs["concepts"] if c.get("src")]}


def options_preview(slug):
    """--options (editor 2026-12-01: "at selection level of 3 slides the options are only images and then once I choose the cover gets
    into videos"): put the 3 options × 3 stills in RM Inbox → Studio before anything else is built; the post's card shows option
    `chosen`'s three stills and audit "CHOOSE" until the editor picks (or the studio's pick after 60 min on unattended runs)"""
    spec = json.loads((ROOT / "studio/carousels" / slug / "carousel.json").read_text())
    co = cover_options(spec, slug)
    if not co:
        sys.exit(f"✗ no cover options for {slug}: run `python3 engine/poster.py concepts <cover>` first")
    idx_p = ROOT / "studio/previews/index.json"
    idx = json.loads(idx_p.read_text()) if idx_p.exists() else {}
    cur = next((x for x in co["options"] if x["id"] == (co.get("editor_pick") or co.get("chosen"))), co["options"][0])
    entry = {"slug": slug, "kind": "carousel", "title": spec.get("title", slug), "theme": "", "audit": "CHOOSE",
             "slides": [{"type": "image", "src": s, "full": s} for s in [cur["src"], *cur.get("slides", [])]],
             "caption": spec.get("caption", ""), "rendered": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "created": created_of(slug, idx, spec), "coverOptions": co}
    old = next((e for e in idx.get("carousels", []) if e["slug"] == slug), None)
    if old and old.get("cost"):
        entry["cost"] = old["cost"]
    idx["carousels"] = [e for e in idx.get("carousels", []) if e["slug"] != slug] + [entry]
    idx["carousels"].sort(key=lambda e: e["rendered"], reverse=True)
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ cover options → RM Inbox ({len(co['options'])} options × {1 + len(cur.get('slides', []))} stills) · waiting for the editor's pick")


def sync_index_audit(slug, ok):
    """RM Inbox's tag comes from previews/index.json, written only by preview(); audit.txt is rewritten by every audit run. A later
    --audit / --no-preview run left the card at FAIL while its audit file said PASS (editor 2026-12-10, postmarket-2026-12-10)."""
    idx_p = ROOT / "studio/previews/index.json"
    if not idx_p.exists():
        return
    idx = json.loads(idx_p.read_text())
    e = next((x for x in idx.get("carousels", []) if x["slug"] == slug), None)
    if e and e.get("audit") != "CHOOSE" and e.get("audit") != ("PASS" if ok else "FAIL"):
        e["audit"] = "PASS" if ok else "FAIL"
        idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")


def preview(slug, d, spec, files, ok):
    from PIL import Image
    out = ROOT / "studio/previews/carousels" / slug
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    slides = []
    for f in files:
        if f.suffix == ".png":
            Image.open(f).convert("RGB").resize((720, 900), Image.LANCZOS).save(out / f"{f.stem}.jpg", quality=82)
            slides.append({"type": "image", "src": f"studio/previews/carousels/{slug}/{f.stem}.jpg", "full": f"studio/carousels/{slug}/out/{f.name}"})
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "scale=720:900:flags=lanczos", "-c:v", "libx264", "-crf", "27",
                            "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out / f"{f.stem}.mp4")], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(f), "-frames:v", "1", "-vf", "scale=720:900", "-q:v", "4", str(out / f"{f.stem}.jpg")], check=True)
            slides.append({"type": "video", "src": f"studio/previews/carousels/{slug}/{f.stem}.mp4", "poster": f"studio/previews/carousels/{slug}/{f.stem}.jpg",
                           "full": f"studio/carousels/{slug}/out/{f.name}"})
    idx_p = ROOT / "studio/previews/index.json"
    idx = json.loads(idx_p.read_text()) if idx_p.exists() else {"version": 1, "reels": []}
    entry = {"slug": slug, "kind": "carousel", "title": spec.get("title") or plain(spec["slides"][0].get("title", slug)),
             "theme": spec.get("theme", "") if slug in GRANDFATHERED_1130 else "",     # no theme tags shown from 2026-11-30 (editor)
             "audit": "PASS" if ok else "FAIL", "slides": slides, "caption": spec.get("caption", ""),
             "rendered": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "created": created_of(slug, idx, spec),
             **({"postDate": spec["postDate"]} if spec.get("postDate") else {})}
    co_ = cover_options(spec, slug)
    if co_:                       # the cover's 3 options → RM Inbox "Cover options" (editor 2026-12-01: "easy ui for me to chose one of the options of cover art")
        entry["coverOptions"] = co_
    old = next((e for e in idx.get("carousels", []) if e["slug"] == slug), None)
    if old and old.get("cost") and not entry.get("cost"):
        entry["cost"] = old["cost"]                 # the Claude session % stays on the post when it is re-rendered (editor 2026-12-01)
    import jobs
    why = jobs.held(slug)
    if why:                                         # a re-render keeps the editor's hold on the card (Account 2 review of PR 640)
        entry["state"], entry["issues"] = "needs-repair", [f"DO NOT PUBLISH: {why}", *[i for i in (old or {}).get("issues") or []
                                                                                       if not str(i).startswith("DO NOT PUBLISH")]][:12]
    idx["carousels"] = [e for e in idx.get("carousels", []) if e["slug"] != slug] + [entry]
    idx["carousels"].sort(key=lambda e: e["rendered"], reverse=True)
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ preview → studio/previews/carousels/{slug}/ ({len(slides)} slides) + studio/previews/index.json")
    sys.path.insert(0, str(ROOT / "engine")); from previews import prune; prune(quiet=True)   # older versions leave RM Inbox → Studio
    try:                                     # bookmark art: used only if this post shows it, else released (editor 2026-11-27)
        from schedule import art_settle
        for line in art_settle(slug):
            print("  artwork " + line)
    except Exception as e:
        print(f"  artwork settle skipped: {e}")
    if ok and (d / "color.json").is_file():
        from palette_seeds import record_use
        record_use(d, json.loads((d / "color.json").read_text()))
    if ok:                                   # pop-culture cue: used once the post renders PASS with it (editor 2026-11-28)
        try:
            from popculture import settle as pop_settle
            for line in pop_settle(slug):
                print("  pop culture " + line)
        except Exception as e:
            print(f"  pop-culture settle skipped: {e}")


def publish_cover(slug, d, slides, theme):
    """Replace the published slide 1 still and thumbnail without rendering the other slides."""
    from PIL import Image
    cover = dict(slides[0])
    poster = poster_dir(cover) if cover.get("poster") else None
    if not poster:
        raise SpecError("--publish-cover needs a poster on slide 1")
    audit_path = poster / "audit.txt"
    if not audit_path.is_file() or not audit_path.stat().st_size or any(
        line.startswith("✗") for line in audit_path.read_text().splitlines()
    ):
        raise SpecError("--publish-cover needs a passing poster audit")
    idx_path = ROOT / "studio/previews/index.json"
    idx = json.loads(idx_path.read_text())
    entry = next((row for row in idx.get("carousels", []) if row["slug"] == slug), None)
    if not entry or len(entry["slides"]) != len(slides):
        raise SpecError("--publish-cover needs an existing full carousel preview")
    out = d / "out"
    preview_dir = ROOT / "studio/previews/carousels" / slug
    cover.pop("clip", None)
    overlay = out / ".01-overlay.png"
    still = out / "01.png"
    asyncio.run(render_html([(slide_html(cover, 1, len(slides), theme, transparent=True), overlay, True)]))
    make_frame(cover, overlay, still)
    overlay.unlink()
    Image.open(still).convert("RGB").resize((720, 900), Image.LANCZOS).save(preview_dir / "01.jpg", quality=82)
    (out / "01.mp4").unlink(missing_ok=True)
    (preview_dir / "01.mp4").unlink(missing_ok=True)
    spec_path = d / "carousel.json"
    saved_spec = json.loads(spec_path.read_text())
    saved_spec["slides"][0].pop("clip", None)
    spec_path.write_text(json.dumps(saved_spec, indent=2, ensure_ascii=False) + "\n")
    entry["slides"][0] = {"type": "image", "src": str((preview_dir / "01.jpg").relative_to(ROOT)),
                          "full": str(still.relative_to(ROOT))}
    contact(out, [ROOT / slide["full"] for slide in entry["slides"]], d / "contact.jpg")
    entry["rendered"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    idx["carousels"].sort(key=lambda row: row["rendered"], reverse=True)
    idx_path.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    from schedule import art_settle
    art_settle(slug)
    print(f"PASS · published cover still for {slug}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--audit", action="store_true", help="re-measure and audit without writing the slides again")
    ap.add_argument("--no-preview", action="store_true")
    ap.add_argument("--options", action="store_true", help="put the cover's 3 options × 3 stills in RM Inbox and stop (COVER-PLAYBOOK §11)")
    ap.add_argument("--cover", action="store_true", help="rebuild only slide 1 (a still cover) into out/01.png, nothing else touched: fast cover iteration "
                    "after `python3 engine/render.py <reel> stills <frame>` (COVER-PLAYBOOK §6)")
    ap.add_argument("--publish-cover", action="store_true", help="replace only the published slide 1 with its audited poster still")
    a = ap.parse_args()
    if a.options:
        options_preview(a.slug)
        return
    if not (a.audit or a.cover or a.publish_cover) and os.environ.get("RM_PREFLIGHT") != "off":
        # Phase 7 P1 (2026-12-19): the engine, not the planner's instructions, runs preflight before every full render —
        # mechanical problems are fixed in the spec, a figure no cited fact holds stops the render
        sys.path.insert(0, str(ROOT / "engine"))
        import preflight
        fixed = preflight.fix(a.slug)
        for line in fixed:
            print(f"· preflight fixed {line}")
        if stale := preflight.set_again(a.slug, fixed):
            sys.exit(f"✗ the repaired words could not be set: {stale}")
        found = preflight.check(a.slug) or {}
        money = preflight.financial(found)
        if money:
            sys.exit("✗ preflight (financial): " + "; ".join(money) + " — fix the copy or the facts; nothing was rendered")
        # token plan S5b (2026-12-22): the copy gates preflight reads off carousel.json + notes.md fail the final audit
        # in the same way (19–21 Dec, 7 posts: 0 preflight-only flags), so a full render past them only buys another
        # repair round. Stop here, fix the words, render once. CAROUSEL_COPY_GATE=off lets the editor render anyway.
        words = preflight.copy_blockers(found)
        if words and os.environ.get("CAROUSEL_COPY_GATE", "on").lower() != "off":
            sys.exit("✗ preflight (copy): " + " | ".join(words[:12]) + " — fix these words in carousel.json / notes.md "
                     "(python3 engine/preflight.py " + a.slug + " lists them), then render; nothing was rendered")
    try:
        d, spec, slides, theme = load(a.slug)
        sys.path.insert(0, str(ROOT / "engine")); import color_gate; color_gate.require(d)   # IRON GATE: colour is the colorist's (E-043)
        if spec.get("engineFields"):
            # P1 (O27): chrome the engine chose on a planned ground is measured again on the finished picture, before the render
            import slide_fields
            raw_ = json.loads((d / "carousel.json").read_text())
            if slide_fields.refresh_chrome(d, raw_.get("slides") or [], a.slug):
                (d / "carousel.json").write_text(json.dumps(raw_, indent=2, ensure_ascii=False) + "\n")
                d, spec, slides, theme = load(a.slug)
        POST_FONTS.update(spec.get("fonts") or {})
        POST_CHROME.update(spec.get("chrome") or {})
        import follow as F_
        BRAND["wordmark"] = F_.brand_wordmark(a.slug)   # The Rupee Magazine from 2026-11-30; posts made before keep their old wordmark
        POST_APPROVED.clear()                          # one post's colours never approve another's
        for cj in [d / "color.json"] + [ROOT / "studio/posters" / sl["poster"] / "color.json" for sl in slides if sl.get("poster")]:
            if cj.exists():
                own = json.loads(cj.read_text())
                POST_APPROVED.update(h.upper() for h in own.get("approved", []))
                # the grounds the colorist gave each slide are the colorist's too: color_gate.py reads them so, and a short "approved" list
                # stopped a slide that compose.py had set again on its own ground (E-622)
                POST_APPROVED.update(slide_colours(own))
        SCALE[0] = max(1, min(3, int(spec.get("supersample", spec.get("scale", 1)))))
        T = THEMES[theme]
        out = d / "out"
        if a.publish_cover:
            publish_cover(a.slug, d, slides, T)
            return
        if a.cover:                                  # cover iteration: slide 1 only, out/ kept (the video slides need the reel's MP4)
            s = slides[0]
            if not is_frame(s):
                raise SpecError("--cover needs slide 1 to be a still cover (cover.clip.frame)")
            out.mkdir(parents=True, exist_ok=True); ov = out / ".01-overlay.png"
            asyncio.run(render_html([(slide_html(s, 1, len(slides), T, transparent=True), ov, True)]))
            make_frame(s, ov, out / "01.png"); ov.unlink(missing_ok=True)
            print(f"✓ {(out / '01.png').relative_to(ROOT)} (then: python3 engine/carousel.py {a.slug} --audit --no-preview)")
            sys.exit(0)
        kept_clips = {f.name: f.read_bytes() for f in out.glob("[0-9][0-9].mp4")} if not a.audit and out.exists() else {}
        if not a.audit and out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True, exist_ok=True)
        N = len(slides)
        pages, files = [], []
        for n, s in enumerate(slides, 1):
            if is_frame(s):
                pages.append((slide_html(s, n, N, T, transparent=True), out / f".{n:02d}-overlay.png", True))
                files.append(out / f"{n:02d}.png")
            elif is_video(s):
                pages.append((slide_html(s, n, N, T, transparent=True), out / f".{n:02d}-overlay.png", True))
                files.append(out / f"{n:02d}.mp4")
            else:
                pages.append((slide_html(s, n, N, T), out / (f".{n:02d}-audit.png" if a.audit else f"{n:02d}.png"), False))
                files.append(out / f"{n:02d}.png")
        meas = asyncio.run(render_html(pages))
        made = {}
        track = music_track(spec)
        m_at = float(track[2].get("start", 0)) if track else 0.0
        # no credits, sources or paths in the caption (editor 2026-12-13: "remove the source context images etc."): poster and music
        # credits stay recorded in poster.json / notes.md; the 2026-12-12 caption came out a letter per line because a poster's
        # `credits` was a string and was looped over character by character
        sys.path.insert(0, str(ROOT / "engine"))
        import caption as caption_
        if spec.get("caption"):
            spec["caption"] = caption_.clean(spec["caption"])
        for (doc, png, transparent), f, s in zip(pages, files, slides):
            if is_video(s) and not a.audit:
                src_s = s.get("clip") if s["type"] in ("cover", "end") else s
                hold = float(s.get("hold", 4.0 if s["type"] == "end" else HOLD_DEFAULT))
                if cover_loop(s):
                    src_s, hold = cover_loop_clip(s)
                mus = None
                if track:
                    mus = (track[1], m_at, track[2]); m_at += float(src_s.get("to", 8)) - float(src_s.get("from", 0)) + max(0.0, hold)
                key = clip_inputs(src_s, png, hold, mus)
                if not keep_clip(d, f, key, kept_clips.get(f.name)):
                    make_clip(src_s, png, f, hold, mus)
                made[f.name] = key
            if is_frame(s) and not a.audit:
                make_frame(s, png, f)
            if png.name.startswith("."):
                png.unlink(missing_ok=True)
        if not a.audit:
            size_fix(files)                          # every slide 1080×1350 (4:5), the cover's size
            note_clips(d, out, made)
            contact(out, files, d / "contact.jpg")
            (d / "caption.txt").write_text((spec.get("caption", "").strip() + "\n") if spec.get("caption") else "")
        SHOT_TXT.clear(); SHOT_TXT.update(shot_text(slides))
        txt, ok = audit(a.slug, d, spec, slides, theme, meas)
        if ok and spec.get("shape"):              # the shape ledger RM Inbox → More → Carousels reads (studio/SHAPES.md, editor 2026-11-29)
            lp = ROOT / "studio/ledger/shapes.json"
            led = json.loads(lp.read_text()) if lp.exists() else {}
            led[a.slug] = {"shape": spec["shape"], "postDate": spec.get("postDate"), "title": slides[0].get("title", ""),
                           "ctaKind": spec.get("ctaKind"), "kinds": [s.get("kind") for s in slides[1:-1]], "version": spec.get("version", "")}
            lp.parent.mkdir(parents=True, exist_ok=True)
            lp.write_text(json.dumps(dict(sorted(led.items(), key=lambda kv: str(kv[1].get("postDate")))), indent=1, ensure_ascii=False) + "\n")
        sync_index_audit(a.slug, ok)              # the app's PASS/FAIL tag follows the latest audit, even on --audit / --no-preview runs
        if ok:                                    # rotation memory: every pass, the full render's and the certifying --audit's alike (E-336)
            remember(a.slug, spec, slides)
        fr = freshness(a.slug, d, spec, slides)
        print(f"· freshness → {fr.relative_to(ROOT)}")
        print(txt.rstrip())
        if not a.audit:
            reg = json.loads(WILD_REG.read_text()) if WILD_REG.exists() else {}
            for s in slides:
                if s.get("wild") and s.get("look") and s["look"] not in reg:
                    reg[s["look"]] = a.slug
            if reg:
                WILD_REG.write_text(json.dumps(dict(sorted(reg.items())), indent=1, ensure_ascii=False) + "\n")
            print(f"✓ {len(files)} slides → {out.relative_to(ROOT)}/ · contact.jpg")
            if not a.no_preview:
                preview(a.slug, d, spec, files, ok)
        sys.exit(0 if ok else 1)
    except SpecError as e:
        sys.exit(f"✗ {e}")


if __name__ == "__main__":
    main()
