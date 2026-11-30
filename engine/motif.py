#!/usr/bin/env python3
"""engine/motif.py — the SHAPE vocabulary of carousel slides: what each slide's main picture is made of, and the round-design
budget (editor 2026-11-30: "that round round design coming in slides we keep repeating, how do we stop it and bring fresh
angles").

Why: the look rotation compared look NAMES and palette distance, so a sun disc renamed "two-ledges-sun-gap", "sun-dial-four-
moments", "dusk-sun-skyline", "calendar-ring" passed every gate while the post kept showing the same round shape (premarket-
2026-11-30: a sun disc on 5 of 8 slides; postmarket-2026-11-27: coin, sun, solar burst, calendar ring). E-076.

    python3 engine/motif.py probe <carousel slug>          → per slide: hard round shapes measured in the slide's own page
    python3 engine/motif.py check <carousel slug>          → the motif gates (exit 1 on a ✗)
    python3 engine/motif.py ledger                         → the recent posts' motifs + round slides (studio/carousels/motifs.json)
    python3 engine/motif.py seed <slug> [<slug> …]         → probe already-published posts into the ledger (history)

Every slide declares `"motif"` in carousel.json: one word from MOTIFS below — the main SHAPE of its picture, not its subject.
Gates (engine/carousel.py runs them; posts made before 2026-11-30 are exempt — carousel.py GRANDFATHERED_1130):
  · "Motif declared"   every slide has a motif from the vocabulary
  · "Motif repeat"     no motif on more than 2 slides of a post; the cover's motif is not either of the last 2 covers' motif
  · "Round shapes"     at most 1 slide per post is round (a ROUND motif declared, or a hard round shape measured in its page —
                       an SVG circle/ellipse, an arc path or a border-radius 50% box, ≥ 150 px across or ≥ 3 of them ≥ 90 px;
                       soft glows that fade to nothing don't count); and 0 when each of the last 2 posts already had one.
Fresh angles to reach for instead: studio/VISUAL-MATRIX.md § Fresh angles.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "studio/carousels/motifs.json"

# the SHAPE a slide's main picture is made of (one word). ROUND = the family the editor called repetitive.
ROUND = {"disc", "sun", "coin", "ring", "dial", "gauge", "orb", "globe", "halo", "bubbles", "contour-rings", "target", "pie", "donut"}
MOTIFS = ROUND | {
    "photo", "duotone-photo", "portrait", "figure", "caricature", "face", "crowd", "hands",
    "object", "isometric", "machine", "building", "vehicle", "product",
    "document", "receipt", "ticket", "stamp", "certificate", "newspaper", "file",
    "map", "route", "terrain", "skyline", "landscape", "sea", "sky",
    "bars", "line-chart", "candles", "area-chart", "scatter", "table", "ladder", "ruler", "timeline", "calendar",
    "grid", "pattern", "stripes", "ribbons", "waves", "lattice", "texture", "halftone",
    "type", "numeral", "split-screen", "collage", "paper-cut", "board", "led-board", "screen", "diagram", "arrow", "steps",
    "flag", "signpost", "ledge", "bridge", "door", "window", "stairs", "scale", "lens", "shadow",
}

# measured in the page: hard round primitives (not soft glows), in 1080×1350 slide px
JS = r"""
(sel) => {
  const root = sel ? document.querySelector(sel) : document.body, base = root.getBoundingClientRect(), out = [];
  const vis = el => { for (let e = el; e && e !== document.documentElement; e = e.parentElement) { const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.2) return false; } return true; };
  const box = el => { const r = el.getBoundingClientRect(); return { x: r.left - base.left, y: r.top - base.top, w: r.width, h: r.height }; };
  const inFrame = b => b.x + b.w > 0 && b.y + b.h > 0 && b.x < 1080 && b.y < 1350;
  const soft = el => {               // a radial-gradient fill that fades out = a glow, not a shape
    const f = el.getAttribute('fill') || getComputedStyle(el).fill || '', m = f.match(/url\(["']?#([^"')]+)/);
    if (!m) return f === 'none' && !(el.getAttribute('stroke') && el.getAttribute('stroke') !== 'none');
    const g = document.getElementById(m[1]); if (!g || g.tagName.toLowerCase() !== 'radialgradient') return false;
    const st = [...g.querySelectorAll('stop')]; if (!st.length) return false;
    const op = s => +(s.getAttribute('stop-opacity') ?? (getComputedStyle(s).stopOpacity || 1));
    return op(st[st.length - 1]) < 0.2;
  };
  root.querySelectorAll('circle, ellipse').forEach(el => {
    if (!vis(el) || soft(el)) return; const b = box(el); if (!inFrame(b)) return;
    out.push({ kind: el.tagName.toLowerCase(), d: Math.round(Math.min(b.w, b.h)), x: Math.round(b.x + b.w / 2), y: Math.round(b.y + b.h / 2) });
  });
  root.querySelectorAll('path').forEach(el => {
    const d = el.getAttribute('d') || ''; if (!/[Aa]/.test(d) || !vis(el) || soft(el)) return;
    const rs = [...d.matchAll(/[Aa]\s*([\d.]+)[\s,]+([\d.]+)/g)].map(m => Math.min(+m[1], +m[2]));
    const ctm = el.getScreenCTM(), k = ctm ? Math.hypot(ctm.a, ctm.b) : 1, r = Math.max(0, ...rs) * k;
    const b = box(el); if (!inFrame(b) || r < 45) return;
    out.push({ kind: 'arc', d: Math.round(2 * r), x: Math.round(b.x + b.w / 2), y: Math.round(b.y + b.h / 2) });
  });
  root.querySelectorAll('*').forEach(el => {
    if (el instanceof SVGElement) return; const cs = getComputedStyle(el), b = box(el);
    if (b.w < 90 || b.h < 90 || b.w / b.h > 1.3 || b.h / b.w > 1.3 || !inFrame(b) || !vis(el)) return;
    const rad = parseFloat(cs.borderTopLeftRadius) || 0, pct = cs.borderTopLeftRadius.includes('%');
    if (!(pct ? parseFloat(cs.borderTopLeftRadius) >= 45 : rad >= Math.min(b.w, b.h) / 2 - 2)) return;
    const filled = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || (cs.backgroundImage !== 'none' && !cs.backgroundImage.startsWith('radial'));
    const ringed = parseFloat(cs.borderTopWidth) >= 2 && cs.borderTopStyle !== 'none';
    if (filled || ringed) out.push({ kind: 'css', d: Math.round(Math.min(b.w, b.h)), x: Math.round(b.x + b.w / 2), y: Math.round(b.y + b.h / 2) });
  });
  return out;
}
"""
BIG, SMALL, SMALL_N = 150, 90, 3


def is_round(shapes):
    big = [s for s in shapes if s["d"] >= BIG]
    small = [s for s in shapes if s["d"] >= SMALL]
    return bool(big) or len(small) >= SMALL_N


def probe(slug):
    """per slide: {"slide", "source", "shapes": [...], "round": bool} — slides without a page (photos, engine layouts, video) → None"""
    sys.path.insert(0, str(ROOT / "engine"))
    import spacing
    from playwright.sync_api import sync_playwright
    d, src = spacing.sources(slug)
    color = json.loads((d / "color.json").read_text()) if (d / "color.json").exists() else {}
    srv = spacing.serve(); base = f"http://127.0.0.1:{srv.server_address[1]}/"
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
                res.append({"slide": n, "source": None, "shapes": [], "round": None}); continue
            pg.goto(base + str(html.relative_to(ROOT)))
            pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
            sel = None
            if sec:
                pg.evaluate(f"typeof show === 'function' && show({sec})"); sel = f"#s{sec}"
            sh = pg.evaluate(JS, sel)
            sh = [s for s in sh if s["d"] >= SMALL]
            res.append({"slide": n, "source": str(html.relative_to(ROOT)) + (f"#s{sec}" if sec else ""), "shapes": sh, "round": is_round(sh)})
        b.close()
    srv.shutdown()
    return res


def ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {"posts": []}


def record(slug, slides, measured):
    """write this post into the ledger (carousel.py calls it when the post passes)"""
    L = ledger()
    m = {r["slide"]: r for r in (measured or [])}
    entry = {"slug": slug, "motifs": [s.get("motif") for s in slides],
             "round": [i for i, s in enumerate(slides, 1) if s.get("motif") in ROUND or (m.get(i) or {}).get("round")]}
    L["posts"] = [p for p in L.get("posts", []) if p["slug"] != slug] + [entry]
    LEDGER.write_text(json.dumps(L, indent=1) + "\n")
    return entry


def previous(slug, n=2):
    """the last n OTHER posts (a -v2 rebuild never compares with its own drafts)"""
    import re
    base = lambda x: re.sub(r"-v\d+$", "", str(x))
    return [p for p in ledger().get("posts", []) if base(p["slug"]) != base(slug)][-n:]


def problems(slug, slides, measured):
    """[(gate name, ok, seen, want)] for engine/carousel.py's audit"""
    rows = []
    m = {r["slide"]: r for r in (measured or [])}
    bad = [f"{i}:{s.get('motif') or '—'}" for i, s in enumerate(slides, 1) if s.get("motif") not in MOTIFS]
    rows.append(("Motif declared", not bad, "all slides" if not bad else "missing/unknown " + ", ".join(bad),
                 "every slide's carousel.json \"motif\" from engine/motif.py MOTIFS (the picture's main shape)"))
    from collections import Counter
    c = Counter(s.get("motif") for s in slides if s.get("motif"))
    over = [f"{k}×{v}" for k, v in c.items() if v > 2]
    prev = previous(slug)
    covers = [p["motifs"][0] for p in prev if p.get("motifs")]
    cov = slides[0].get("motif") if slides else None
    cov_rep = bool(cov) and cov in covers
    rows.append(("Motif repeat", not over and not cov_rep,
                 (", ".join(over) or "no motif > 2 slides") + f" · cover {cov} vs last covers {covers or '—'}",
                 "no motif on > 2 slides; the cover's motif not one of the last 2 covers'"))
    rnd = [i for i, s in enumerate(slides, 1) if s.get("motif") in ROUND or (m.get(i) or {}).get("round")]
    both_prev = len(prev) == 2 and all(p.get("round") for p in prev)
    cap = 0 if both_prev else 1
    detail = "; ".join(f"{i}:" + ("declared " + slides[i - 1]["motif"] if slides[i - 1].get("motif") in ROUND else "")
                       + (" measured " + ",".join(f"{s['kind']} {s['d']}px" for s in (m.get(i) or {}).get("shapes", [])[:4]) if (m.get(i) or {}).get("round") else "")
                       for i in rnd)
    rows.append(("Round shapes", len(rnd) <= cap, f"{len(rnd)} round slide(s)" + (f" — {detail}" if detail else "") + (" · last 2 posts both had one" if both_prev else ""),
                 f"≤ {cap} slide with a sun/coin/ring/dial/disc/arc (studio/VISUAL-MATRIX.md § Fresh angles)"))
    return rows


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "probe":
        for r in probe(a[1]):
            print(f"slide {r['slide']}: {'—' if r['round'] is None else ('ROUND' if r['round'] else 'ok')} · {r['source'] or 'no page'} · "
                  + ", ".join(f"{s['kind']} {s['d']}px" for s in r["shapes"][:8]))
    elif a[0] == "check":
        spec = json.loads((ROOT / "studio/carousels" / a[1] / "carousel.json").read_text())
        rows = problems(a[1], spec["slides"], probe(a[1]))
        for name, ok, seen, want in rows:
            print(f"{'✓' if ok else '✗'} {name} · {seen} · want {want}")
        sys.exit(0 if all(r[1] for r in rows) else 1)
    elif a[0] == "ledger":
        for p in ledger().get("posts", []):
            print(f"{p['slug']:<28} round {p.get('round') or '—'} · {p.get('motifs')}")
    elif a[0] == "seed":
        for slug in a[1:]:
            spec = json.loads((ROOT / "studio/carousels" / slug / "carousel.json").read_text())
            print(record(slug, spec["slides"], probe(slug)))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
