#!/usr/bin/env python3
"""engine/spacing.py — line and block spacing of every carousel slide, measured in the page (editor 2026-11-27: "see the spacing
issue in the post cover … this is the second time we have made this mistake … spacing between heading, sub heading, content
body etc. and keep it consistent across all slides").

    python3 engine/spacing.py <carousel slug>            → table of every text block and gap, per slide + problems; exit 1 on any
    python3 engine/spacing.py <carousel slug> --json     → the same as JSON (the spacer agent and the carousel audit read it)

How it measures: each slide's own page is opened in Chromium (the cover / slide posters: studio/posters/<p>/poster.html after
posterReady(); bespoke stills: the carousel's build/slides.html section #s<n>). Every visible element that carries text is a
block: its box, font size and role by size — tag ≤ 32 px · body ≤ 60 · heading ≤ 110 · hero > 110. Vertical neighbours that
share a column are compared, top of the lower box minus bottom of the upper one, where a box spans the text's line height.

The house spacing scale (engine/CAROUSEL.md § Spacing):
  · lines of one block (same role, same left edge): may touch, never overlap (gap ≥ −4 px)
  · different blocks never overlap, and keep the SCALE minimum for their role pair (kicker → heading 28, heading → hero/figure 32,
    figure/hero → its caption 12, caption → body 24, body → next section label 32, list items 16, …); a gap ≥ 120 px is open
    space for art and is not judged
  · consistency: the same pair of roles (kicker→heading, heading→hero, hero→tag, tag→body, body→body, …) keeps the same gap on
    every slide of the post, within ±16 px of that pair's median
Engine-native slides (figure, chart, steps, compare, statement, end without art) are laid out by engine/carousel.py's own grid
and are reported as "engine layout".
"""
import functools, http.server, json, statistics, sys, threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import re
def ROLE(fs, text=""):
    t = re.sub(r"\s", "", text or "")
    if fs > 60 and t and sum(c.isdigit() for c in t) >= 0.4 * len(t) and len(t) <= 14:
        return "figure"                                   # a number set big (₹92.4, $95+, 25 bp) — its caption may hug it
    return "tag" if fs <= 32 else "body" if fs <= 60 else "heading" if fs <= 110 else "hero"
# the house spacing scale: minimum gap (px, at 1080×1350) between two different blocks, by role pair
SCALE = {"tag→heading": 28, "tag→hero": 28, "tag→figure": 28, "heading→figure": 32, "heading→hero": 32, "hero→tag": 12, "figure→tag": 12,
         "hero→body": 28, "figure→body": 28, "tag→body": 24, "body→tag": 32, "body→body": 16, "heading→body": 32, "heading→tag": 24,
         "body→heading": 40, "tag→tag": 16, "figure→figure": 24, "hero→hero": 0, "heading→heading": 0}
DEFAULT, CONSIST, LAYOUT = 20, 16, 120
HIERARCHY = {"tag→heading", "tag→hero", "heading→figure", "heading→hero", "figure→tag", "hero→tag", "tag→body", "heading→body"}   # kept equal across slides          # a gap ≥ LAYOUT px is open space for art, not text spacing

JS = r"""
(sel) => {
  const root = sel ? document.querySelector(sel) : document.body, out = [];
  const walk = el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return;
    if (el.closest('[data-t="object"]')) return;   // print on a drawn object (a typeset page, a tag's label) is art, as in poster.py's measure
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && !['SCRIPT', 'STYLE'].includes(el.tagName)) {
      const r = el.getBoundingClientRect(), base = root.getBoundingClientRect();
      // where the glyphs really are (a nowrap line can run past its own box and the frame — evening-2026-11-28 slide 7)
      const rg = document.createRange(); rg.selectNodeContents(el); const t = rg.getBoundingClientRect();
      // a cell of a ruled table (.g-rows): its padding IS the row's spacing, so the gap is read between the lines of text, not
      // between cell boxes baseline-aligned to a taller value (test 20, v9 slide 3: two-line row names measured 12 px apart, 60 seen)
      const cell = !!el.closest('.g-rows') && t.height > 0, y0 = cell ? t.top : r.top, y1 = cell ? t.bottom : r.bottom;
      if (r.width > 2 && r.height > 2) out.push({ text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 60), fs: parseFloat(cs.fontSize),
        x0: r.left - base.left, x1: r.right - base.left, y0: y0 - base.top, y1: y1 - base.top,
        tx0: (t.width ? t.left : r.left) - base.left, tx1: (t.width ? t.right : r.right) - base.left,
        clipped: el.scrollWidth > el.clientWidth + 2 && ['hidden', 'clip'].includes(cs.overflowX), bleed: !!el.closest('[data-bleed]'), svg: !!el.closest('svg') });
      return;
    }
    [...el.children].forEach(walk);
  };
  walk(root);
  return out;
}
"""


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def sources(slug):
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    out = []
    for n, s in enumerate(spec["slides"], 1):
        src = ((s.get("clip") or {}).get("src") or s.get("src")) if s["type"] in ("cover", "end") else s.get("src")
        if s.get("poster"):
            out.append((n, ROOT / "studio/posters" / s["poster"] / "poster.html", None))
        elif src and "/posters/" in src:
            out.append((n, ROOT / Path(src).parent / "poster.html", None))
        elif src and "/build/slide-" in src:
            k = Path(src).stem.split("-")[-1]
            h = d / "build/slides.html"
            if not re.search(rf'id="s{k}"', h.read_text()) and (d / "build/slides-5-8.html").exists():   # custom builds split over two pages
                h = d / "build/slides-5-8.html"
            out.append((n, h, k))
        else:
            out.append((n, None, None))
    return d, out


def one_text(a, b):
    """two lines of one text. A headline whose last line is only its number ("Belrise jumps / 15.6%.") is still one headline: read
    as a figure of its own it lacked a gap, and Opus was asked again for 9,893 tokens (E-262)"""
    ra, rb = ROLE(a["fs"], a["text"]), ROLE(b["fs"], b["text"])
    return ra == rb in ("heading", "hero", "body") or "figure" in (ra, rb) and ROLE(a["fs"]) == ROLE(b["fs"]) and ra != rb


def blocks_to_gaps(bl):
    bl = sorted(bl, key=lambda b: (b["y0"], b["x0"]))
    gaps = []
    for i, a in enumerate(bl):
        below = [b for b in bl[i + 1:] if b["x0"] < a["x1"] - 8 and a["x0"] < b["x1"] - 8 and b["y0"] >= a["y0"] + 4]
        if not below:
            continue
        b = min(below, key=lambda b: b["y0"])
        gaps.append({"from": a["text"], "to": b["text"], "pair": f"{ROLE(a['fs'], a['text'])}→{ROLE(b['fs'], b['text'])}", "same": one_text(a, b) and abs(a["fs"] - b["fs"]) < 2 and abs(a["x0"] - b["x0"]) < 6,
                     "gap": round(b["y0"] - a["y1"]), "fs": max(a["fs"], b["fs"]), "art": bool(a.get("svg") or b.get("svg"))})
    return gaps


def measure(slug):
    from playwright.sync_api import sync_playwright
    d, src = sources(slug)
    color = json.loads((d / "color.json").read_text()) if (d / "color.json").exists() else {}
    lay = {n: s.get("layout", "") for n, s in enumerate(json.loads((d / "carousel.json").read_text())["slides"], 1)}
    srv = serve(); base = f"http://127.0.0.1:{srv.server_address[1]}/"
    res = []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            import glob
            b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.add_init_script(f"window.C={json.dumps(color)};")
        for n, html, sec in src:
            if not html or not html.exists():
                res.append({"slide": n, "source": "engine layout", "blocks": [], "gaps": [], "layout": lay.get(n, "")}); continue
            pg.goto(base + str(html.relative_to(ROOT)))
            pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
            sel = None
            if sec:
                pg.evaluate(f"typeof show === 'function' ? show({sec}) : document.querySelectorAll('section.page').forEach(e => {{ e.hidden = e.id !== 's{sec}'; }})"); sel = f"#s{sec}"
            bl = pg.evaluate(JS, sel)
            # every picture on the page must have loaded (editor 2026-12-10: HFCL slides 2/3/4/6 shipped with a broken-image icon and
            # a blank half — a wrong ../../ path; no gate looked at images)
            broken = pg.evaluate("""(sel) => { const root = sel ? document.querySelector(sel) : document;
                return [...(root ? root.querySelectorAll('img') : [])].filter(i => i.offsetParent !== null || i.getClientRects().length)
                  .filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.getAttribute('src') || '(no src)'); }""", sel)
            res.append({"slide": n, "source": str(html.relative_to(ROOT)) + (f"#s{sec}" if sec else ""), "blocks": bl, "gaps": blocks_to_gaps(bl),
                        "layout": lay.get(n, ""), "broken": broken})
        b.close()
    srv.shutdown()
    return res


def page_problems(html, color=None, slide=1):
    """the carousel "Spacing" gate on ONE page (a carousel cover's poster.html), labelled as the slide it becomes: the same JS,
    gaps and problems() the carousel audit runs, without the cross-slide consistency a single page has no peers for
    (token plan S5d, 2026-12-22)"""
    from playwright.sync_api import sync_playwright
    html = Path(html)
    srv = serve(); base = f"http://127.0.0.1:{srv.server_address[1]}/"
    try:
        with sync_playwright() as p:
            try:
                b = p.chromium.launch()
            except Exception:
                import glob
                b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
            pg = b.new_page(viewport={"width": 1080, "height": 1350})
            pg.add_init_script(f"window.C={json.dumps(color or {})};")
            pg.goto(base + str(html.resolve().relative_to(ROOT)))
            pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
            bl = pg.evaluate(JS, None)
            b.close()
    finally:
        srv.shutdown()
    return problems([{"slide": slide, "blocks": bl, "gaps": blocks_to_gaps(bl), "layout": ""}])


EDGE = 72                                                # CAROUSEL.md safe area: 72 px sides at 1080 wide


def problems(res):
    probs, pairs = [], {}
    for r in res:
        for bl in r["blocks"]:                           # text inside the frame (editor 2026-11-28: slide 7's line ran off the edge)
            if bl.get("bleed"):
                continue
            m = EDGE if bl["fs"] > 32 else 24              # small chart/axis labels may sit closer; nothing may leave the frame
            if bl.get("clipped") or bl.get("tx1", 0) > 1080 - m + 8 or bl.get("tx0", m) < m - 8:   # 8 px: glyph side bearings
                probs.append(f"slide {r['slide']}: text outside the safe area ({round(bl.get('tx0', 0))}–{round(bl.get('tx1', 0))} px of 1080"
                             + (", clipped" if bl.get("clipped") else "") + f") — “{bl['text'][:32]}”: rewrap or shorten")
        for g in r["gaps"]:
            if g["gap"] < -4 and not g["same"]:
                probs.append(f"slide {r['slide']}: blocks overlap ({g['gap']} px) — “{g['from'][:24]}” / “{g['to'][:24]}”"); continue
            if g["same"]:
                if g["gap"] < -4:
                    probs.append(f"slide {r['slide']}: lines overlap ({g['gap']} px) “{g['from'][:24]}” / “{g['to'][:24]}”")
                continue
            if g["gap"] >= LAYOUT:
                continue
            need = SCALE.get(g["pair"], DEFAULT)
            if g["gap"] < need:
                probs.append(f"slide {r['slide']}: {g['pair']} gap {g['gap']} px < {need} — “{g['from'][:24]}” → “{g['to'][:24]}”")
            if not g.get("art"):                    # labels drawn in the art are not the type hierarchy: no cross-slide consistency for them
                # consistency is kept within one layout (editor 2026-11-30: layouts rotate, only the type is fixed)
                pairs.setdefault((r.get("layout", ""), g["pair"]), []).append((r["slide"], g["gap"]))
    for (lay, pair), v in pairs.items():
        if pair in HIERARCHY and len(v) >= (2 if lay else 3) and len({n for n, _ in v}) > 1:      # one slide's own two gaps are not a drift (E-296)
            med = statistics.median(x for _, x in v)
            off = [f"{s}:{x}" for s, x in v if abs(x - med) > CONSIST]
            if off:
                probs.append(f"{pair} gaps differ across {'the ' + lay + ' slides' if lay else 'slides'} (median {med:.0f} px; off by > {CONSIST}: slide {', '.join(off)})")
    return probs


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    res = measure(a[0]); pr = problems(res)
    if "--json" in a:
        print(json.dumps({"slides": res, "problems": pr}, indent=1)); sys.exit(1 if pr else 0)
    for r in res:
        print(f"slide {r['slide']} · {r['source']}")
        for g in r["gaps"]:
            print(f"   {g['pair']:15} {g['gap']:5} px  “{g['from'][:30]}” → “{g['to'][:30]}”")
    print("\n" + ("\n".join("✗ " + x for x in pr) if pr else "✓ spacing on the house scale, consistent across slides"))
    sys.exit(1 if pr else 0)
