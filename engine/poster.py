#!/usr/bin/env python3
"""Poster engine — single-image poster art (4:5 post, or slide 1 of a carousel) for the poster-artist agent.

  python3 engine/poster.py new <slug> [--cover <carousel slug>] [--replicate]   scaffold studio/posters/<slug>/
  python3 engine/poster.py check <slug>       before building: moves already used, last poster's recipe/ground (novelty + rotation)
  python3 engine/poster.py grid <photo> [--box x0,y0,x1,y1] [--step 100]       gridded crop to pin landmarks (source px)
  python3 engine/poster.py render <slug>      layers → poster.html → poster.png + poster.jpg + measure.json + audit.txt (+ preview)
  python3 engine/poster.py compare <slug> [<reference image>]                  side-by-side (reference | ours) → compare.jpg
  python3 engine/poster.py curve              the learning curve: one line per poster (new move, moves, rating)
  python3 engine/poster.py rate <slug> <1-5> [published|not-published]        record the editor's rating in the registry

studio/posters/<slug>/poster.json drives it (spec: .claude/agents/poster-artist.md § poster.json). Layers come from recipes
(engine/poster_recipes/<name>.py, or the poster's own recipes/<name>.py) and are cached in build/. The page is the poster's
own poster.html (fonts: /engine/runtime/fonts/library.css, helpers: /engine/runtime/poster-kit.js), rendered by Chromium at
`scale`× (2160×2700 for a 4:5 post). Exit 1 = an audit gate failed; the registry (studio/posters/registry.json) is written
only for a poster that passes. A carousel uses a poster as its cover with slide 1 {"type": "cover", "poster": "<slug>"}.
"""
import argparse, asyncio, functools, hashlib, http.server, importlib.util, json, re, shutil, sys, threading
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTERS = ROOT / "studio/posters"
# no SVG/canvas illustration at all (editor 2026-12-01, E-086, on the motocross cover: "Can we stop svg illustration totally.
# Upscale images and use."): pictures are pixels — the editor's art upscaled, photos, archive prints, 3D, shaders; code
# draws only furniture (rules, pills, ticks) and charts on chart slides. Posters made from this date are gated.
NO_SVG_SINCE = "2026-12-01"
SVG_FURNITURE = 24          # inline <path|circle|…> allowed for rules, pills, arrows, ticks — a figure needs far more


def svg_illustration(html):
    """count hand-drawn figure primitives in a page: inline SVG shapes and 2D-canvas path calls (3D/shader canvases excepted)"""
    shapes = len(re.findall(r"<(path|circle|ellipse|polygon|polyline|line|rect)\b", html, re.I))
    gl = bool(re.search(r"stage3d|shader\.js|three(\.module)?(\.min)?\.js|getContext\(\s*['\"]webgl", html))
    canvas = 0 if gl else len(re.findall(r"\.(beginPath|arc|bezierCurveTo|quadraticCurveTo|lineTo|ellipse|moveTo)\(", html))
    return shapes, canvas
REGISTRY = POSTERS / "registry.json"
RECIPES = ROOT / "engine/poster_recipes"
INDEX = ROOT / "references/index.json"
GRID_EDGE, GRID_AIM = 54, 72          # carousel grid crop (4:5 → 3:4 takes 34 px a side): text ≥ 54 px from the side edges, aim 72
COVER_BAR, COVER_FOOT = 124, 92       # (124 = engine/grammar.py HEADER, E-101) a carousel cover leaves the top bar (wordmark) and the footer (Swipe →) to the carousel chrome


class SpecError(Exception):
    pass


# ---------------------------------------------------------------- spec + context
# covers made before "the cover drives the story" (editor 2026-11-26) keep theirs
COVER_LADDER_SINCE = "2026-12-22"                    # poster audit holds carousel covers to the type ladder (S5c)
COVER_STORY_GRANDFATHERED = {"apl-apollo-tata-steel-cover", "market-rally-nov25-cover"}

def load(slug):
    d = POSTERS / slug
    f = d / "poster.json"
    if not f.exists():
        raise SpecError(f"no {f.relative_to(ROOT)} (python3 engine/poster.py new {slug})")
    spec = json.loads(f.read_text())
    spec.setdefault("size", [1080, 1350]); spec.setdefault("scale", 2); spec.setdefault("mode", "learn")
    spec.setdefault("for", "post"); spec.setdefault("html", "poster.html"); spec.setdefault("layers", [])
    if spec["mode"] not in ("learn", "replicate"):
        raise SpecError("mode: learn | replicate")
    if spec["for"] not in ("post", "carousel-cover"):
        raise SpecError("for: post | carousel-cover")
    if spec["for"] == "carousel-cover" and list(spec["size"]) != [1080, 1350]:
        raise SpecError("a carousel cover is 1080 × 1350")
    if not (d / spec["html"]).exists():
        raise SpecError(f"no {spec['html']} in {d.relative_to(ROOT)}")
    return d, spec


class Ctx:
    def __init__(self, d, spec):
        self.dir, self.build = d, d / "build"
        self.build.mkdir(exist_ok=True)
        self.scale = int(spec["scale"])
        self.W, self.H = spec["size"][0] * self.scale, spec["size"][1] * self.scale

    def path(self, rel):
        p = self.dir / rel
        return p if p.exists() else ROOT / rel

    def out(self, name):
        return self.build / name

    def layer(self, name):
        p = self.build / name
        if not p.exists():
            raise SpecError(f"layer {name} not built yet (order the layers so it comes first)")
        return p


def recipe(d, name):
    mod = name.replace("-", "_")
    for f in (d / "recipes" / f"{mod}.py", RECIPES / f"{mod}.py"):
        if f.exists():
            pkg = "poster_recipes" if f.parent == RECIPES else None
            if pkg:
                sys.path.insert(0, str(ROOT / "engine"))
                return importlib.import_module(f"poster_recipes.{mod}"), f
            spec = importlib.util.spec_from_file_location(f"local_{mod}", f)
            m = importlib.util.module_from_spec(spec)
            sys.path.insert(0, str(ROOT / "engine"))
            spec.loader.exec_module(m)
            return m, f
    have = sorted(p.stem.replace("_", "-") for p in RECIPES.glob("[!_]*.py"))
    raise SpecError(f"unknown recipe '{name}' (engine: {', '.join(have)}; or write studio/posters/<slug>/recipes/{mod}.py)")


def build_layers(d, spec, ctx):
    cache_f = ctx.build / ".layers.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    chain = ""                                       # a layer rebuilds when it, its inputs or any earlier layer changed
    for p in spec["layers"]:
        if "recipe" not in p or "out" not in p:
            raise SpecError("every layer needs recipe + out")
        mod, f = recipe(d, p["recipe"])
        deps = [f] + [ctx.path(p[k]) for k in ("photo",) if p.get(k)]
        for dp in deps:
            if not dp.exists():
                raise SpecError(f"{p['recipe']}: missing {dp}")
        key = hashlib.sha1((chain + json.dumps(p, sort_keys=True) + f"{ctx.W}x{ctx.H}" +
                            "".join(f"{x}:{x.stat().st_mtime_ns}" for x in deps)).encode()).hexdigest()
        chain = key
        if cache.get(p["out"]) == key and (ctx.build / p["out"]).exists():
            print(f"· {p['out']} (cached)")
            continue
        print(f"· {p['recipe']} → build/{p['out']}")
        mod.build(p, ctx)
        cache[p["out"]] = key
    cache_f.write_text(json.dumps(cache, indent=1) + "\n")


# ---------------------------------------------------------------- render + measure
MEASURE_JS = """() => {
  const out = [];
  for (const e of document.querySelectorAll('[data-t]')) {
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    const c = getComputedStyle(e);
    const cite = e.closest('[data-cite]');
    out.push({ role: e.getAttribute('data-t') || 'copy', text: (e.innerText ?? e.textContent).replace(/\\s+/g, ' ').trim(), px: Math.max(...[e, ...e.querySelectorAll('*')].filter(k => [...k.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(k => parseFloat(getComputedStyle(k).fontSize)), 0) || parseFloat(c.fontSize),   // the size the words are set in, not the wrapper's (E-066)
               l: r.left, r: r.right, t: r.top, b: r.bottom, cite: cite ? cite.getAttribute('data-cite') : '',
               bleed: e.hasAttribute('data-bleed'), hero: e.hasAttribute('data-hero'), sub: e.hasAttribute('data-sub'),
               fams: [...new Set([e, ...e.querySelectorAll('*')].filter(k => k.textContent.trim()).map(k => getComputedStyle(k).fontFamily.split(',')[0].replace(/["']/g, '').trim()))],
               lh: (() => { const k = [e, ...e.querySelectorAll('*')].find(k => [...k.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) || e;
                 const s = getComputedStyle(k), v = parseFloat(s.lineHeight), f = parseFloat(s.fontSize);
                 return v && f ? +(v / f).toFixed(3) : 0 })(),   // leading ÷ size of the words (E-107); 0 = 'normal'
               squeeze: (() => { let k = e, sx = 1, sy = 1; while (k && k !== document.body) { const t = getComputedStyle(k).transform;
                 if (t && t !== 'none') { const m = new DOMMatrixReadOnly(t); sx *= Math.hypot(m.a, m.b); sy *= Math.hypot(m.c, m.d) } k = k.parentElement }
                 return Math.abs(sx / sy - 1) > 0.02 ? +(sx / sy).toFixed(3) : 0 })() });
  }
  // Measure rendered text ranges, rather than the containing block, and sample a
  // letter's crossbar at 360 px wide to catch hairlines that vanish on phones.
  const thumbScale = Math.min(1, 360 / window.innerWidth);
  const title = [];
  const tested = new Map();
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  for (const e of document.querySelectorAll('[data-t="headline"]')) {
    const walker = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (!node.textContent.trim()) continue;
      const style = getComputedStyle(node.parentElement);
      const range = document.createRange();
      range.selectNodeContents(node);
      const rects = [...range.getClientRects()].filter(r => r.width && r.height);
      if (!rects.length) continue;
      const font = `${style.fontStyle} ${style.fontWeight} ${parseFloat(style.fontSize) * thumbScale}px ${style.fontFamily}`;
      let bridge = null;
      if (/[A-Za-z]/.test(node.textContent)) {
        if (!tested.has(font)) {
          ctx.clearRect(0, 0, 128, 128);
          ctx.font = font;
          ctx.fillText('H', 64, 64);
          const px = ctx.getImageData(64, 0, 1, 128).data;
          let alpha = 0;
          for (let i = 3; i < px.length; i += 4) alpha += px[i] / 255;
          tested.set(font, +alpha.toFixed(2));
        }
        bridge = tested.get(font);
      }
      for (const r of rects) title.push({l: r.left, r: r.right, t: r.top, b: r.bottom,
        family: style.fontFamily.split(',')[0], bridge});
    }
  }
  const fonts = [...document.fonts].filter(f => f.status === 'error').map(f => f.family);
  // pictures: how much the browser had to blow each <img> up (editor 2026-11-28: bookmarks come in small — never shown soft)
  const imgs = [...document.images].filter(i => i.naturalWidth && i.getBoundingClientRect().width > 40).map(i => {
    const r = i.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    return { src: (i.getAttribute('src') || '').split('/').pop().slice(0, 60), nat: [i.naturalWidth, i.naturalHeight],
             shown: [Math.round(r.width), Math.round(r.height)], up: +Math.max(r.width * dpr / i.naturalWidth, r.height * dpr / i.naturalHeight).toFixed(2),
             ok: i.hasAttribute('data-lowres-ok') };
  });
  return { texts: out, failedFonts: fonts, imgs, title };
}"""



def cover_type_problems(spec, measured):
    """Guard new cover options and final renders against clipped or fragile headline type."""
    if spec.get("for") != "carousel-cover" or str(spec.get("created") or "") < "2026-12-06":
        return []
    title = measured.get("title") or []
    if not title:
        return ['mark the headline data-t="headline" so the renderer can measure it']
    width, height = spec["size"]
    problems = []
    if min(r["l"] for r in title) < 54 or max(r["r"] for r in title) > width - 54:
        problems.append("headline ink needs at least 54 px on each side for the grid crop")
    top = min(r["t"] for r in title)
    bottom = max(r["b"] for r in title)
    if bottom - top > height * 0.32:
        problems.append("headline occupies over 32% of the cover height; tighten the copy or type block")
    fragile = sorted({r["family"] for r in title if r["bridge"] is not None and r["bridge"] < 0.9})
    if fragile:
        problems.append("headline hairlines lose weight at 360 px: " + ", ".join(fragile))
    return problems

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


async def shoot(d, spec, out_png):
    from playwright.async_api import async_playwright
    port = serve()
    w, h = spec["size"]
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:  # noqa: BLE001 — cloud sessions ship their own Chromium
            import glob
            exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None)
            exe = exe or shutil.which("chromium")
            if not exe:
                raise
            b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=int(spec["scale"]))
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/{d.relative_to(ROOT).as_posix()}/{spec['html']}")
        await pg.wait_for_load_state("networkidle")
        await pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
        if errors:
            raise SpecError(f"poster.html: {errors[0]}")
        m = await pg.evaluate(MEASURE_JS)
        await pg.screenshot(path=str(out_png), type="png")
        if spec.get("for") == "carousel-cover":
            from editorial import inspect_cover
            m["readerIssues"] = await inspect_cover(pg, m, out_png, int(spec["scale"]))
            if m["readerIssues"]:
                # a tile of the first picture not drawn yet reads as words without contrast: evening-2026-12-24-v4 stopped on a line that
                # reads 8:1, with both covers paid for, and never again in 110 looks (E-489). A real fault is there the second time too
                await pg.wait_for_timeout(400)
                await pg.screenshot(path=str(out_png), type="png")
                m["readerIssues"] = await inspect_cover(pg, m, out_png, int(spec["scale"]))
        await b.close()
    return m


async def shoot_loop(d, spec, frames_dir, seconds, fps):
    """the cover loop (editor 2026-11-29, studio/SHAPES.md §5): poster.html exposes window.coverLoop(t), t in [0, 1); t = 0 is the
    finished poster and the motion returns to it at t = 1, so the video opens AND ends on the still (grid thumbnail)."""
    from playwright.async_api import async_playwright
    port = serve()
    w, h = spec["size"]
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:  # noqa: BLE001
            import glob
            exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None)
            if not exe:
                raise
            b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        # 1× (1080×1350, the loop's output size): shooting at the still's 2× and scaling down cost 4× the pixels — ~25 min a
        # loop on the runner, and every cover fix re-shot it (midday-2026-12-01 ran out of time doing that; audit 2026-12-01)
        pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        await pg.goto(f"http://127.0.0.1:{port}/{d.relative_to(ROOT).as_posix()}/{spec['html']}")
        await pg.wait_for_load_state("networkidle")
        await pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
        if not await pg.evaluate("typeof window.coverLoop === 'function'"):
            raise SpecError("poster.html has no window.coverLoop(t): a cover loop needs it (t 0→1, t = 0 is the finished poster)")
        n = int(round(seconds * fps))
        for k in range(n):
            await pg.evaluate(f"async () => {{ await window.coverLoop({k / n}); }}")
            await pg.screenshot(path=str(frames_dir / f"f{k:04d}.png"), type="png")
        await b.close()
    return n


HIDE_TYPE_JS = """() => {
  const s = document.createElement('style');
  s.textContent = '*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;' +
    '-webkit-text-stroke:0!important;text-decoration-color:transparent!important;caret-color:transparent!important}' +
    'svg text,svg tspan{fill:transparent!important;stroke:transparent!important}[data-static]{visibility:hidden!important}';
  document.head.appendChild(s);
  const W = innerWidth * innerHeight;
  for (const el of document.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    if ((cs.webkitBackgroundClip || cs.backgroundClip) === 'text') { el.style.setProperty('visibility', 'hidden', 'important'); continue; }
    // editor 2026-12-08 (E-091): "black boxes for texts should be stationary" — a box that carries words (a chip, tag, label
    // plate, pill, card) is type furniture: hidden from the plate so Seedance never animates it, laid back static by the mask
    const r = el.getBoundingClientRect();
    const painted = (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent') ||
      cs.backgroundImage !== 'none' || parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0 || cs.boxShadow !== 'none';
    if (painted && el.tagName !== 'IMG' && el.textContent.trim() && r.width * r.height < 0.4 * W &&
        !el.querySelector('img,video,canvas,picture'))
      el.style.setProperty('visibility', 'hidden', 'important');
  }
}"""


async def shoot_plate(d, spec, full_png, plate_png):
    """the cover at 1× twice: as finished (full_png) and with every word, every box that carries words (chips, tags, label plates)
    and every [data-static] element hidden (plate_png). The plate is what Seedance animates; the difference between the two is
    the type mask laid back, still, over every frame (E-091: text boxes never move)."""
    from playwright.async_api import async_playwright
    port = serve()
    w, h = spec["size"]
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:  # noqa: BLE001
            import glob
            exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None)
            if not exe:
                raise
            b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        await pg.goto(f"http://127.0.0.1:{port}/{d.relative_to(ROOT).as_posix()}/{spec['html']}")
        await pg.wait_for_load_state("networkidle")
        await pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
        await pg.screenshot(path=str(full_png), type="png")
        await pg.evaluate(HIDE_TYPE_JS)
        await pg.screenshot(path=str(plate_png), type="png")
        await b.close()


# editor 2026-12-08 (E-090): the 10 % / 5 % share-of-pixels target rewarded crude moves — sliding the whole ground, strips of the
# photo, a window cut out of the picture — because moving a big area is the cheapest way to change pixels. The loop now has to
# show a NAMED physical action of an object (poster.json motion.action, reviewed on loop-strip.jpg), never a moving rectangle or
# a band of the picture sliding as one piece. The floor below is only "can it be seen on a phone"; recalibrate on the first
# Seedance loops (studio/SHAPES.md §5).
LOOP_PEAK, LOOP_MEAN = 0.06, 0.025
LOOP_ALIVE = 0.80                      # E-091: share of frames with visible frame-to-frame motion (the loop never goes still)
TYPE_OVER_MOTION = 0.15                # E-091: at most this share of the motion may happen under the words and their boxes
LOOP_SINCE = "2026-12-08"               # posters whose loop must pass the honesty gates (rect window, band slide, named action)


def loop_motion(frames):
    """how much of the frame moves: (peak, mean) share of pixels that differ from frame 0 by > 24 levels (216×270, grey or colour).
    In colour a grey change reads as before, and gold pouring over pink, as light as itself, is seen too: 5.4 % in grey, 8.4 % in
    colour, a paid clip refused as too small. The nine loops known to be invisible stay under the floor (midday-2026-12-26-v2, E-500).
    Measured 2026-12-01 on the 9 loops so far: 7 moved ≤ 4 % (invisible on a phone), the visible ones 10.7 % / 5.7 %."""
    import numpy as np
    F = np.asarray(frames, float)
    d = np.abs(F - F[0])
    a = ((d.mean(3) if d.ndim == 4 else d) > 24).mean(axis=(1, 2))
    return float(a.max()), float(a.mean())


def loop_alive(frames, thresh=0.004):
    """E-091 ("the animation of water splashing is too less … else it will appear as stationary image"): share of frames whose
    step from the frame before moves ≥ 0.4 % of the picture by > 6 levels (216×270 grey) — 1.0 = motion all the way round."""
    import numpy as np
    F = np.asarray(frames, float)
    if len(F) < 3:
        return 0.0
    step = (np.abs(np.diff(F, axis=0)) > 6).mean(axis=(1, 2))
    return float((step >= thresh).mean())


def _largest_component(mask):
    """pixels of the largest 4-connected region of a small boolean mask"""
    from collections import deque
    import numpy as np
    h, w = mask.shape
    seen = np.zeros(mask.shape, bool)
    best = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        q, pts = deque([(y0, x0)]), []
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            pts.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    q.append((yy, xx))
        if len(pts) > len(best):
            best = pts
    return best


def loop_rect_window(frames):
    """editor 2026-12-08 (the closing-bell cover: "the black square which comes behind is off"): the biggest moving region of a
    frame is a near-perfect rectangle — a window cut out of the flat picture and moved or darkened. Returns (fill, area) of the
    worst frame: fill = region / its bounding box. Measured 2026-12-08 on 22 loops: the bell window 1.00, honest motion ≤ 0.81."""
    import numpy as np
    from PIL import Image, ImageFilter
    F = np.asarray(frames, float)

    def morph(m, f):
        return np.asarray(Image.fromarray((m * 255).astype("uint8")).filter(f)) > 127
    worst = (0.0, 0.0)
    for k in range(1, len(F), 4):
        m = (np.abs(F[k] - F[0]) > 24)[::2, ::2]
        m = morph(morph(m, ImageFilter.MaxFilter(5)), ImageFilter.MinFilter(5))
        m = morph(morph(m, ImageFilter.MinFilter(3)), ImageFilter.MaxFilter(3))
        pts = _largest_component(m)
        if not pts:
            continue
        ys, xs = np.array([q[0] for q in pts]), np.array([q[1] for q in pts])
        box = (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1)
        area, fill = len(pts) / m.size, len(pts) / box
        if area >= 0.05 and box / m.size < 0.9 and fill > worst[0]:
            worst = (float(fill), float(area))
    return worst


def loop_band_slide(frames):
    """editor 2026-12-08 (the oil cover: "the ground is weirdly shaking"): a horizontal third of the frame moves as ONE rigid
    piece — a crop of the picture translated (parallax, a sliding ground or reflection). Returns the worst (score, band, dx, dy):
    score = how much of the band's change a single shift explains. Real objects shudder by a pixel or two; a slide is ≥ 4 px here
    (≈ 20 px on the 1080 frame). Measured 2026-12-08: the oil ground 0.42 at 10 px; idle shimmer 0."""
    import numpy as np
    F = np.asarray(frames, float)
    h = F.shape[1]
    worst = (0.0, "", 0, 0)
    for name, (y0, y1) in {"top": (0, h // 3), "middle": (h // 3, 2 * h // 3), "bottom": (2 * h // 3, h)}.items():
        A, here, at = F[0][y0:y1], (0.0, "", 0, 0), None
        for k in range(1, len(F), 6):
            B = F[k][y0:y1]
            if (np.abs(B - A) > 24).mean() < 0.15:
                continue
            core = np.abs(B - A)[13:-13, 13:-13].mean()
            if core < 2:
                continue
            err, dx, dy = min((np.abs(B[13:-13, 13:-13] - np.roll(np.roll(A, dy, 0), dx, 1)[13:-13, 13:-13]).mean(), dx, dy)
                              for dy in range(-12, 13, 2) for dx in range(-12, 13, 2) if abs(dx) + abs(dy) >= 4)
            score = 1 - err / core
            if score > here[0]:
                here, at = (float(score), name, dx, dy), B
        if here[0] > worst[0] and not sides_hold(A, at, *here[2:]):
            worst = here
    return worst


def sides_hold(A, B, dx, dy, edge=22, tile=9):
    """does the picture stand still at BOTH sides of a band that seems to move as one? A shifted crop moves to its very edges (the oil cover);
    a wide hammock that swings between two palm trunks leaves the trunks and the ground beside it where they are. Its good, paid clip was
    refused as a shaking ground (evening-2026-12-27-v2, E-611). Only tiles the shift would change are asked, at least three a side"""
    import numpy as np
    S = np.roll(np.roll(A, dy, 0), dx, 1)
    w = A.shape[1]
    for cols in (range(4, edge - tile + 1, tile), range(w - edge, w - tile - 3, tile)):
        seen = []
        for r in range(13, A.shape[0] - 13 - tile + 1, tile):
            for c in cols:
                a, b, s = (X[r:r + tile, c:c + tile] for X in (A, B, S))
                if (would := np.abs(s - a).mean()) >= 4:
                    seen.append(np.abs(b - a).mean() < 0.35 * would)
        if len(seen) < 3 or sum(seen) < 0.6 * len(seen):
            return False
    return True


def loop_strip(frames_rgb, out, n=6):
    """loop-strip.jpg: n frames across the loop at phone size — what the reviewer signs (poster.json motion.review)"""
    from PIL import Image
    picks = [frames_rgb[round(i * (len(frames_rgb) - 1) / (n - 1))] for i in range(n)]
    tiles = [Image.open(f).convert("RGB").resize((240, 300), Image.LANCZOS) for f in picks]
    sheet = Image.new("RGB", (240 * n + 8 * (n - 1), 300), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 248, 0))
    sheet.save(out, quality=88)


def loop_is_push_in(frames):
    """editor 2026-12-04: a cover that only pushes in / zooms on the finished picture is redundant. True when the frame at the
    peak is explained by frame 0 scaled about its centre (best scale 1.02–1.40): the motion is the camera, not the subject.
    A character gesture, parallax of cut-out layers or an animated part leaves a residual the scale cannot remove."""
    import numpy as np
    from PIL import Image
    F = [np.asarray(f, float) for f in frames]
    k = int(np.argmax([np.abs(f - F[0]).mean() for f in F]))
    if np.abs(F[k] - F[0]).mean() < 1.0:
        return False
    h, w = F[0].shape
    base = Image.fromarray(F[0].astype("uint8"))
    best = min(np.abs(F[k] - np.asarray(base.crop((w * (1 - 1 / s) / 2, h * (1 - 1 / s) / 2, w * (1 + 1 / s) / 2, h * (1 + 1 / s) / 2))
                                         .resize((w, h), Image.BILINEAR), float)).mean() for s in np.arange(1.02, 1.41, 0.02))
    return best < 0.35 * np.abs(F[k] - F[0]).mean()


def loop_retrace_ratio(frames):
    """Compare mirrored phases with the amount of motion away from the opening."""
    import numpy as np
    frames = np.asarray(frames, dtype=np.float32)
    middle = (len(frames) + 1) // 2
    if middle < 3:
        return 1.0
    forward = frames[1:middle]
    reverse = frames[-1:-middle:-1]
    motion = float(np.abs(forward - frames[0]).mean())
    return float(np.abs(forward - reverse).mean()) / motion if motion else 1.0


# three cover options (editor 2026-12-01: "when you give me 3 options one could be same artstyle, other could be same artstyle
# different palette and third could be Wild creative … we can do this only cover and then I can choose"): COVER-PLAYBOOK §11
CONCEPT_KINDS = ("same-art", "new-palette", "wild")      # 2026-12-01 … 2026-12-03: three options × 3 slides
TWO_COVER_KINDS = ("same-art", "wild")                     # from 2026-12-04 (editor: "Go with your two-cover plan"): two covers only
TWO_COVER_SINCE = "2026-12-04"
LEGACY_KINDS = ("faithful", "push", "wild")          # posts before the 2026-12-01 SOP


def clean_caption(text):
    """words for the reader only: no credits, sources or paths (editor 2026-12-13, engine/caption.py)"""
    sys.path.insert(0, str(ROOT / "engine"))
    from caption import clean
    return clean(text)


def cmd_concepts(slug):
    """the ceiling step (editor 2026-12-01: "increase its ceiling limit and push it right direction and prevent downside"):
    before building, the poster-artist makes 3 cover options in studio/posters/<slug>/concepts/ (COVER-PLAYBOOK §11, editor
    2026-12-01): `same-art` (the art style and its own palette) · `new-palette` (the same art style in the colorist's second palette,
    color.json "options", concept field `palette`) · `wild` (a wild creative idea in any pixel medium). Before 2026-12-01: `faithful` (inside the
    art's language), `push` (same language, beats the reference in one named way: a better character, sharper acting, a
    bigger idea — the Dino poster), `wild` (a fresh idea of our own, same floor). concepts.json:
    {"concepts": [{"id": "a", "kind": "faithful|push|wild", "title", "idea", "beats", "html": "a.html"}], "chosen": "b", "why": "…"}
    This renders each page at 1× → <id>.jpg, a sheet.jpg (the editor's art first, when there is one) for the judge, and the
    editor's pick in RM Inbox (Studio → the post → Cover options)."""
    from PIL import Image
    d, spec = load(slug)
    cd = d / "concepts"
    cj = cd / "concepts.json"
    if not cj.exists():
        raise SpecError(f"no {cj.relative_to(ROOT)} — write the cover concepts first (same-art · wild; before 2026-12-04 also new-palette)")
    cs = json.loads(cj.read_text())
    items = cs.get("concepts") or []
    probs = []
    two = str(spec.get("created") or "") >= TWO_COVER_SINCE
    want = TWO_COVER_KINDS if two else CONCEPT_KINDS
    kinds = [c.get("kind") for c in items]
    legacy = not two and sorted(kinds) == sorted(LEGACY_KINDS)
    if len(items) != (len(want) if not legacy else 3):
        probs.append(f"{len(items)} concepts, want {len(want)}")
    if sorted(kinds) != sorted(want) and not legacy:
        probs.append(f"kinds {kinds}, want one each of {', '.join(want)} (COVER-PLAYBOOK §11)")
    # a famous business's leader is named BEFORE any option is drawn (COVER-PLAYBOOK §7h, E-098): the gate used to fire only at the
    # final carousel audit, after the editor had already picked an abstract cover
    if spec.get("for") == "carousel-cover" or slug.endswith("-cover"):
        sys.path.insert(0, str(ROOT / "engine"))
        import leaders as leaders_
        pd_ = leaders_.post_dir(slug)
        if pd_ and leaders_.applies(slug):
            lok_, lwhy_ = leaders_.strategy(pd_)
            if not lok_:
                probs.append(lwhy_)
    pal_ok = set((json.loads((d / "color.json").read_text()).get("options") or {}).keys()) if (d / "color.json").exists() else set()
    for c in items:
        if c.get("kind") in ("push", "wild") and len(str(c.get("beats", "")).split()) < 4:
            probs.append(f"concept {c.get('id')}: `beats` — say how it goes beyond the reference (character, acting, idea, composition)")
        if c.get("kind") == "new-palette" and c.get("palette") not in pal_ok:
            probs.append(f"concept {c.get('id')}: `palette` must name the colorist's second palette in color.json \"options\" (have: {sorted(pal_ok) or 'none'})")
        # a carousel cover's option shows the first 3 slides as stills (editor 2026-12-01: "3 options with 3 slides … at selection
        # level of 3 slides the options are only images and then once I choose the cover gets into videos"): `slides` = the
        # option's slide 2 and slide 3 pages in concepts/ (option b may reuse a's pages with its palette swapped)
        if two and c.get("slides"):
            probs.append(f"concept {c.get('id')}: covers only from {TWO_COVER_SINCE} — no `slides`; slides 2–3 are drawn after the pick (COVER-PLAYBOOK §11)")
        if not two and not legacy and spec.get("for") == "carousel-cover" and len(c.get("slides") or []) != 2:
            probs.append(f"concept {c.get('id')}: `slides` — its slide 2 and slide 3 pages (stills), e.g. [\"{c.get('id')}-2.html\", \"{c.get('id')}-3.html\"]")
        for page in [c.get("html", "")] + list(c.get("slides") or []):
            h_ = cd / str(page)
            if not h_.exists():
                probs.append(f"concept {c.get('id')}: no {page}")
            elif str(spec.get("created") or "") >= NO_SVG_SINCE:
                sh_, cv_ = svg_illustration(h_.read_text(errors="ignore"))
                if sh_ > SVG_FURNITURE or cv_:
                    probs.append(f"concept {c.get('id')} {page}: drawn in SVG/canvas ({sh_} shapes, {cv_} canvas calls) — every option is pixels (E-086)")
    if probs:
        raise SpecError("; ".join(probs))
    w, h = spec["size"]
    for c in items:
        sub = {**spec, "html": f"concepts/{c['html']}", "scale": 1}
        png = cd / f"{c['id']}.png"
        try:
            measured = asyncio.run(shoot(d, sub, png))
            issues = cover_type_problems(sub, measured) + measured.get("readerIssues", [])
            if issues:
                raise SpecError(f"cover option {c['id']} · " + "; ".join(issues))
            Image.open(png).convert("RGB").save(cd / f"{c['id']}.jpg", quality=84)
        finally:
            png.unlink(missing_ok=True)
        c["src"] = f"{(cd / (c['id'] + '.jpg')).relative_to(ROOT).as_posix()}"
        c["slides_src"] = []
        for k, page in enumerate(c.get("slides") or [], 2):          # stills only — no loop until the editor picks
            png = cd / f"{c['id']}-{k}.png"
            asyncio.run(shoot(d, {**spec, "html": f"concepts/{page}", "scale": 1}, png))
            Image.open(png).convert("RGB").save(cd / f"{c['id']}-{k}.jpg", quality=84)
            png.unlink()
            c["slides_src"].append(f"{(cd / (c['id'] + f'-{k}.jpg')).relative_to(ROOT).as_posix()}")
    art = next(iter(sorted((ROOT / "studio/editor-assets").glob(f"{slug.removesuffix('-cover')}/cover-*.*"))), None) if (ROOT / "studio/editor-assets").exists() else None
    tw, th = 432, 540
    if any(c.get("slides_src") for c in items):          # one row per option: cover · slide 2 · slide 3 (the editor's art first)
        rows_ = [[cd / f"{c['id']}.jpg"] + [ROOT / s for s in c.get("slides_src") or []] for c in items]
        ncol = max(len(r) for r in rows_) + (1 if art else 0)
        sheet = Image.new("RGB", (tw * ncol + 16 * (ncol - 1), th * len(rows_) + 16 * (len(rows_) - 1)), "white")
        for ri, r in enumerate(rows_):
            cells = ([art] if art else []) + r
            for ci, f in enumerate(cells):
                t = Image.open(f).convert("RGB"); t.thumbnail((tw, th)); sheet.paste(t, (ci * (tw + 16), ri * (th + 16)))
    else:
        tiles = ([Image.open(art).convert("RGB")] if art else []) + [Image.open(cd / f"{c['id']}.jpg") for c in items]
        sheet = Image.new("RGB", (tw * len(tiles) + 16 * (len(tiles) - 1), th), "white")
        for i, t in enumerate(tiles):
            t = t.copy(); t.thumbnail((tw, th)); sheet.paste(t, (i * (tw + 16), 0))
    sheet.save(cd / "sheet.jpg", quality=85)
    cj.write_text(json.dumps(cs, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {len(items)} concepts → {(cd / 'sheet.jpg').relative_to(ROOT)}" + (f" (editor art first: {art.name})" if art else "")
          + f" · chosen: {cs.get('chosen') or '— pick one, with why'}")
    return True


def motion_spec(spec, html):
    """poster.json `motion` (editor 2026-12-08, E-090): {"engine": "seedance" | "code", "action": "<the physical action: what
    moves and how>", "still": "<what must not move>", "parts": [<alpha cut-outs>], "plate": "<clean plate>", "review": "pass: …",
    "loop": "cycle" | "pingpong"}. Seedance is the default. loop (E-091): how the take becomes one seamless unit — cycle cuts it where
    the repeating action comes back to its opening; pingpong plays an oscillation forward and back on an eased clock. "code" is the fallback for one reason only (Seedance unavailable or it mangled the picture) and moves
    ONLY separately generated cut-outs over a clean plate, or adds light (a glare sweep, smoke, sparks) — never a crop of the
    flat picture. Covers made before LOOP_SINCE without `motion` keep their old coverLoop(t)."""
    m = dict(spec.get("motion") or {})
    stamp = re.search(r"(20\d\d)-?(\d\d)-?(\d\d)", spec.get("_slug", ""))
    dated = f"{stamp[1]}-{stamp[2]}-{stamp[3]}" if stamp else "9999-12-31"
    legacy = not m and "window.coverLoop" in html and dated < LOOP_SINCE
    m.setdefault("engine", "code" if legacy else "seedance")
    if m["engine"] not in ("seedance", "code"):
        raise SpecError("motion.engine: seedance | code")
    if m.setdefault("loop", "cycle") not in LOOP_MODES:
        raise SpecError("motion.loop: cycle (a repeating action, the default) | pingpong (an oscillation: sway, bob, flicker, tilt)")
    return m, legacy


def short_clip(slug):
    """a bought take is two seconds, not four, for half the price at the same sharpness (phase 19_short_clip, Archit 2026-12-23)"""
    import post_budget
    return post_budget.phase_on("19_short_clip", slug.split("-cover")[0])


def free_clip(d, slug, m, plate, sent):
    """(path, made) of the loop code can make of a soft subject, or None. Never over a clip already bought for this picture and
    action, and never again once a loop of this cover was refused (motion.avoid): then a real take is wanted"""
    import hashlib
    import seedance
    import soft_motion
    if (m.get("avoid") and not m.get("free")) or m.get("loop") not in LOOP_MODES or not soft_motion.on(slug):
        return None
    said = (m.get("action"), m.get("still") or "")
    if not m.get("free") and seedance.bought(d / "assets/seedance/loop.mp4", hashlib.sha256(sent.read_bytes()).hexdigest(),
                       [seedance.video_prompt(*said, short=x) for x in (True, False)]):
        return None
    out = d / "assets/soft/loop.mp4"
    made = soft_motion.make(plate, m.get("action"), out)
    print("  " + (f"free loop from the cover's own pixels · {made['action']}" if made.get("action") else f"no free loop: {made['why']}"))
    if m.get("free") and not made.get("action"):       # asked for after the bought take was refused: never a reason to film again (E-233)
        raise SystemExit(f"no free loop: {made['why']}")
    return (out, made) if made.get("action") else None


def clip_seconds(clip):
    import subprocess
    said = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)],
                          capture_output=True, text=True).stdout
    return float(said.strip() or 0)


def seedance_clip(d, slug, m, plate_rel, model=None, name="loop"):
    """the Seedance take of the plate, through the Studio role server (build-now) or a local key; reused when unchanged.
    Returns (path, model, takes_last_frame). Seedance 1.0 Pro Fast only (editor 2026-12-08)."""
    import os
    request = {"poster": slug, "name": name, "plate": plate_rel, "action": m.get("action"), "still": m.get("still") or "",
               "exact": bool(m.get("exact")), "short": short_clip(slug), **({"avoid": m["avoid"]} if m.get("avoid") else {})}
    if model:
        request.update(model=model, strict_model=True)      # a named model (the bake-off) never falls back to another
    if os.environ.get("RM_STUDIO_ROLE_SOCKET"):
        sys.path.insert(0, str(ROOT / "engine"))
        from studio_role import call_role_server
        reply = call_role_server("seedance-video", json.dumps(request))
    elif os.environ.get("SEEDANCE_API_KEYS"):
        sys.path.insert(0, str(ROOT / "engine"))
        import seedance
        try:
            reply = seedance.generate(ROOT, d, os.environ["SEEDANCE_API_KEYS"], slug.split("-cover")[0], request)
        except seedance.ImageError as exc:
            reply = {"error": str(exc)}
    else:
        raise SpecError("Seedance needs the BytePlus key: run the loop inside build-now (the role server holds it), or set "
                        "motion.engine to \"code\" only for the reasons motion_spec names")
    if reply.get("error"):
        raise SpecError(f"Seedance: {reply['error']}")
    print(f"  seedance {reply.get('model')} → {reply['path']}" + (" (reused, nothing spent)" if reply.get("reused") else
          f" · ≈ ${(reply.get('usage') or {}).get('spend', 0):.2f}"))
    return ROOT / reply["path"], reply.get("model"), bool(reply.get("last_frame"))


# editor 2026-12-08 (E-091, the post-market lady and the midday Scotch): "it abruptly ends on 4 secs without coming on the initial
# pose and from 4-8 secs is weird cutting animation … if we are able to perfectly we can just loop first 4 second again". Two
# causes, measured on both clips: (1) Seedance 1.0 returns 832×1120 (3:4) and CENTRE-CROPS a 4:5 plate to it (≈ 42 px off each
# side); the old code then zoomed that back up to 4:5, so every frame sat ≈ 8 % larger than the cover (clip Δ 19) and the last
# 0.6 s dissolved back to the still as a visible jump; (2) the slide then froze for 3 s (the clip hold). Now the plate is padded
# to Seedance's own frame (nothing cropped), every frame is registered back onto the cover, the take is cut into ONE seamless
# unit (frame 0 = the cover, the last frame flows into frame 0) and slide 1 plays that unit back to back for COVER_SECONDS with
# no frozen hold.
SD_RATIO = 832 / 1120          # Seedance 1.0 portrait 720p frame (w / h)
COVER_SECONDS = 8.0            # slide 1 = the seamless unit repeated to ≈ 8 s (engine/carousel.py), never a frozen hold
SEAM_MAX = 2.5                 # the loop seam may be at most this many times the take's median frame-to-frame step
LOOP_MODES = ("cycle", "pingpong")


def seedance_plate(plate_png, out_png):
    """the 4:5 plate padded top and bottom (mirrored picture) to Seedance's 3:4 frame, so the model crops nothing. Returns the
    pad in plate pixels (the bands are cut off again by register_clip)."""
    from PIL import Image
    im = Image.open(plate_png).convert("RGB")
    w, h = im.size
    pad = max(0, round((w / SD_RATIO - h) / 2))
    out = Image.new("RGB", (w, h + 2 * pad))
    out.paste(im, (0, pad))
    if pad:
        out.paste(im.crop((0, 0, w, pad)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
        out.paste(im.crop((0, h - pad, w, h)).transpose(Image.FLIP_TOP_BOTTOM), (0, h + pad))
    out.save(out_png)
    return pad


def register_clip(first, plate):
    """the crop box (x, y, cw, ch) of the clip frame that lands on the plate: searched, so a model that crops, pads or rescales
    is lined up whatever it did. first, plate: PIL RGB. Returns (box, Δ after alignment on a 216-px grey)."""
    import numpy as np
    from PIL import Image
    W, H = first.size
    pw, ph = plate.size
    small = (162, round(162 * ph / pw))
    ref = np.asarray(plate.convert("L").resize(small, Image.BILINEAR), np.float32)

    def score(box):
        x, y, cw, ch = box
        if x < -0.5 or y < -0.5 or x + cw > W + 0.5 or y + ch > H + 0.5 or cw < 8:
            return 1e9
        return float(np.abs(np.asarray(first.convert("L").crop((x, y, x + cw, y + ch)).resize(small, Image.BILINEAR),
                                       np.float32) - ref).mean())
    cands = []
    for fit in ("width", "height"):                         # the two ways a frame can hold the plate whole
        cw = W if fit == "width" else H * pw / ph
        ch = cw * ph / pw
        if ch <= H + 0.5 and cw <= W + 0.5:
            cands.append(((W - cw) / 2, (H - ch) / 2, cw, ch))
    cw = H * pw / ph if W / H > pw / ph else W                # centre crop (the model cropped the plate)
    cands.append(((W - cw) / 2, (H - cw * ph / pw) / 2, cw, cw * ph / pw))
    best = min((score(b), b) for b in cands)
    step = max(W, H) * 0.02
    while step >= 0.5:                                        # local refine: position and scale
        x, y, cw, ch = best[1]
        moved = False
        for dx, dy, ds in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (0, 0, step), (0, 0, -step)):
            ncw = cw + ds
            b = (x + dx - ds / 2, y + dy - ds * ph / pw / 2, ncw, ncw * ph / pw)
            sc = score(b)
            if sc < best[0] - 1e-3:
                best, moved = (sc, b), True
        if not moved:
            step /= 2
    return best[1], best[0]


KEPT_TOUCH = 0.02              # a subject behind this share of the bare words has reached them (E-159)
CROSS_MAX = 0.18               # a moving subject may pass behind at most this share of bare words in any frame
LINE_TOUCH = 0.05              # … or behind this share of one line: an earring over one word of the dek (midday-2026-12-17-v2, E-270)
LINE_MAX = 0.35                # and no line may lose more than this: the ribbon the review refused twice stood behind 54 % of one


def word_lines(words):
    """[(first row, last row + 1)] of the printed lines in a mask of the words"""
    rows, out, k = words.any(1), [], 0
    while k < len(rows):
        end = k
        while end < len(rows) and rows[end]:
            end += 1
        if words[k:end].sum() >= 30:
            out.append((k, end))
        k = max(end, k + 1)
    return out


def line_covered(a, b, words, lines=None):
    """the most of any one line that the subject stands behind: a share of all the words hides a covered last line (E-270)"""
    return max((changed_share(a[y:e], b[y:e], words[y:e]) for y, e in (word_lines(words) if lines is None else lines)), default=0.0)


def word_covered(a, b, words, lines, cell=12):
    """a whole word-sized piece of a line stands over the moving subject"""
    import numpy as np
    hit = (np.abs(a - b).mean(2) > 24) & words
    for y, e in lines:
        for x in range(0, words.shape[1] - cell + 1, cell // 2):
            ink = words[y:e, x:x + cell].sum()
            if ink >= 12 and hit[y:e, x:x + cell].sum() > ink / 2:
                return True
    return False


def changed_share(a, b, mask=None):
    """share of the pixels (of the mask) that clearly differ between two frames"""
    import numpy as np
    diff = np.abs(a - b).mean(2) > 24
    return float(diff.mean() if mask is None else (diff & mask).sum() / max(1, mask.sum()))


def loop_unit(frames, mode="cycle", fps=25, slow=1.0):
    """frames (float arrays, registered, frame 0 ≈ the plate) → (unit, seam): the frames of ONE seamless loop and its seam
    ratio (jump from the last frame into frame 0 ÷ the median frame step; ≤ SEAM_MAX reads as continuous on a phone).
    cycle: cut where the take comes back closest to its opening (searched in its second half) and cross-dissolve the last
    0.32 s into the opening, so the motion keeps going through the seam. pingpong (oscillations only — a sway, a bob, a
    flicker, a tilt, slices drifting up and back): forward and back on an eased clock, so the turn has no snap."""
    import numpy as np
    n = len(frames)
    G = [f[::6, ::6].mean(2) for f in frames]
    steps = [float(np.abs(G[k] - G[k - 1]).mean()) for k in range(1, n)]
    med = max(0.05, float(np.median(steps)))
    if mode == "whole":                                        # made as one seamless round (engine/soft_motion.py): nothing to cut
        return list(frames), float(np.abs(G[-1] - G[0]).mean()) / med
    if mode == "pingpong":
        span = n - 1
        u = round(2 * span * slow)
        unit = []
        for k in range(u):
            pos = span * (1 - np.cos(2 * np.pi * k / u)) / 2
            a, t = int(pos), pos - int(pos)
            unit.append(frames[a] * (1 - t) + frames[min(a + 1, span)] * t)
        seam = float(np.abs(unit[-1][::6, ::6].mean(2) - unit[0][::6, ::6].mean(2)).mean()) / med
        return unit, seam
    x = max(4, round(0.32 * fps))
    lo = max(x + 2, n // 2)
    L = min(range(lo, n), key=lambda k: float(np.abs(G[k] - G[0]).mean()) + 0.5 * float(np.abs((G[k] - G[k - 1]) - (G[1] - G[0])).mean()))
    unit = [f.copy() for f in frames[:L]]
    for j in range(x):                                        # the last x frames dissolve into the opening (smoothstep)
        t = (j + 1) / (x + 1)
        t = t * t * (3 - 2 * t)
        k = L - x + j
        unit[k] = frames[k] * (1 - t) + frames[0] * t
    seam = float(np.abs(unit[-1][::6, ::6].mean(2) - unit[0][::6, ::6].mean(2)).mean()) / med
    return unit, seam


def cut_frames(frames, way, fps):
    """the loop one of engine/loop_cut.py's cuts makes of these frames"""
    import loop_cut
    name, end = way
    return loop_unit(frames, "cycle", fps)[0] if name == "dissolve" else loop_cut.back(frames[:end])


def cut_passes(unit, full, plate, words, bare):
    """cmd_loop's own checks of the motion, on small frames: is this cut worth writing?"""
    import numpy as np
    typed, rows = np.abs(full - plate).max(2) > 10, word_lines(words)
    grey = [np.where(typed, full.mean(2), f.mean(2)) for f in unit]
    peak, mean = loop_motion([np.where(typed[..., None], full, f) for f in unit])
    slide = loop_band_slide(grey)
    moved = sum(np.abs(f - plate).max(2) for f in unit)
    return (peak >= LOOP_PEAK and mean >= LOOP_MEAN and loop_alive(grey) >= LOOP_ALIVE and loop_rect_window(grey)[0] < 0.92
            and not (slide[0] >= 0.35 and abs(slide[2]) + abs(slide[3]) >= 4) and not loop_is_push_in(grey)
            and float((moved * typed).sum() / max(1.0, moved.sum())) <= TYPE_OVER_MOTION
            and not (bare and (max(changed_share(f, plate, words) for f in unit) > CROSS_MAX
                               or max(line_covered(f, plate, words, rows) for f in unit) > LINE_MAX)))


def stray_marks(small, plate, typed):
    """what a take draws on empty ground under the words, away from everything the picture shows → a mask, or None. The model wrote
    red and grey letters across a plain sky behind the headline (evening-2026-12-24-v4, E-497). A subject that moves there carries its
    own outline or is joined to it, and a ground that drifts in shade is no mark: neither is one of these."""
    import numpy as np
    import cv2
    most = np.max([np.abs(f - plate).max(2) for f in small], axis=0)
    moved = (most > 14).astype(np.uint8)
    moved = cv2.dilate(cv2.morphologyEx(moved, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((5, 5), np.uint8))
    grey = plate.mean(2).astype(np.float32)
    drawn = cv2.dilate((np.hypot(cv2.Sobel(grey, cv2.CV_32F, 1, 0), cv2.Sobel(grey, cv2.CV_32F, 0, 1)) > 60).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    n, label = cv2.connectedComponents(moved)
    out = np.zeros_like(moved)
    for k in range(1, n):
        part = label == k
        if (part & (most > 60)).sum() >= 30 and (part & typed).any() and (part & drawn).sum() <= 0.01 * part.sum():
            out[part] = 1
    return cv2.dilate(out, np.ones((3, 3), np.uint8)) if out.any() else None


def laid_back(frame, full, plate, typed):
    """what is laid over a frame of the take: the type itself, and round it the frame's own ground with only what the type adds there. The
    still picture's ground went with it before: PhonePe's dark sleeve stood behind the date label, and a black rim stayed round the box
    when the sleeve moved away (evening-2026-12-24-v2, E-506). On frame 0 the ground is the plate, so it is the poster to the pixel"""
    import numpy as np
    return np.where(typed, full, frame + full - plate)


def composite_clip(clip, full_png, plate_png, frames_dir, w, h, seconds, fps, tail=8, mode="cycle", stats=None, bare=False, action="", first=0):
    """every frame = the Seedance frame registered onto the plate, with the poster's type (words, their boxes, [data-static])
    laid back on top, still; cut into one seamless loop unit (loop_unit). Frame 0 is the finished poster.
    Returns (frame count, clip-vs-plate Δ at frame 0 after registration, seam ratio, type-over-motion share). stats takes the mode
    used, how far the cut was from the opening (ghost) and the most of the words the subject passed behind in one frame (cross)."""
    import subprocess
    import cv2
    import numpy as np
    from PIL import Image, ImageFilter
    full = np.asarray(Image.open(full_png).convert("RGB").resize((w, h)), np.float32)
    plate_im = Image.open(plate_png).convert("RGB").resize((w, h))
    plate = np.asarray(plate_im, np.float32)
    typed = np.abs(full - plate).max(2)[..., None] > 10
    mask = Image.fromarray((typed[..., 0] * 255).astype("uint8"))
    mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    a = (np.asarray(mask, np.float32) / 255)[..., None]
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(clip)], capture_output=True, text=True, check=True).stdout.strip().split(",")
    W, H = int(probe[0]), int(probe[1])
    n = int(round(seconds * fps))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"fps={fps}", "-frames:v", str(n), "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    got = len(raw) // (W * H * 3)
    if got < n * 0.8:
        raise SpecError(f"the Seedance clip has {got} frames, want ≈ {n}")
    clip_frames = np.frombuffer(raw[: got * W * H * 3], np.uint8).reshape(got, H, W, 3)
    box, _ = register_clip(Image.fromarray(clip_frames[0]), plate_im)
    x0, y0, cw, ch = box
    x0, y0 = max(0.0, x0), max(0.0, y0)
    cw, ch = min(cw, W - x0), min(ch, H - y0)
    reg = [np.asarray(Image.fromarray(f).resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32)
           for f in clip_frames]
    # exposure match: a video model's take can come back a flat shade darker/lighter than the plate (E-092); one per-channel gain
    # from the first frame onto the plate, applied to every frame, keeps "the picture keeps its exact brightness" true
    gain = (plate[::4, ::4].reshape(-1, 3).mean(0) + 1) / (reg[0][::4, ::4].reshape(-1, 3).mean(0) + 1)
    if 0.8 < gain.min() and gain.max() < 1.25:
        reg = [(f * gain).clip(0, 255) for f in reg]
    delta0 = float(np.abs(reg[0][::4, ::4] - plate[::4, ::4]).mean())
    # the opening eases from the plate into the take over 3 frames, so frame 0 is exactly the cover
    for k in range(1, 3):
        reg[k] = plate + (reg[k] - plate) * (k / 3)
    reg[0] = plate.copy()
    import loop_cut
    small = [np.asarray(Image.fromarray(f.clip(0, 255).astype("uint8")).resize((216, 270)), np.float32) for f in reg]
    s_full, s_plate = (np.asarray(Image.fromarray(x.astype("uint8")).resize((216, 270)), np.float32) for x in (full, plate))
    words = np.abs(s_full - s_plate).max(2) > 24
    rows = word_lines(words)
    stray = stray_marks(small, s_plate, np.abs(s_full - s_plate).max(2) > 10) if bare else None
    if stray is not None:                                      # the picture's own ground goes back there, still (E-497)
        hold = np.asarray(Image.fromarray(stray * 255).resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255
        rim = cv2.dilate(stray, np.ones((9, 9), np.uint8)) > stray      # the take's own shade of that ground, so no patch shows
        shade = [np.median((f - s_plate)[rim], axis=0) for f in small]
        reg = [f * (1 - hold) + (plate + x) * hold for f, x in zip(reg, shade)]
        small = [np.asarray(Image.fromarray(f.clip(0, 255).astype("uint8")).resize((216, 270)), np.float32) for f in reg]
    behind = [changed_share(f, small[0], words) for f in small]
    on_line = [line_covered(f, small[0], words, rows) for f in small]
    name, later = mode, []
    if mode == "whole":
        unit, seam = loop_unit(reg, mode, fps)
        cross, line, ghost = max(behind), max(on_line), 0.0
    else:
        # one paid take, several free cuts: the first that passes every check below (engine/loop_cut.py, E-223)
        clear = [next((k for k in range(len(small)) if met(k)), None) for met in (
            lambda k: word_covered(small[k], small[0], words, rows),
            lambda k: behind[k] > KEPT_TOUCH or on_line[k] > LINE_TOUCH)] if bare else []
        ways = loop_cut.options(small, action, mode, fps, clear)
        good = [k for k in range(min(first, len(ways) - 1), len(ways))
                if cut_passes(cut_frames(small, ways[k], fps), s_full, s_plate, words, bare)]
        at = good[0] if good else min(first, len(ways) - 1)
        name, later = ways[at][0], good[1:]
        unit = cut_frames(reg, ways[at], fps)
        mode = "cycle" if name == "dissolve" else "pingpong"
        shown = small[: ways[at][1]]
        ghost = changed_share(shown[len(unit) - 1], shown[0]) if name == "dissolve" else 0.0
        cross, line = max(behind[: len(shown)]), max(on_line[: len(shown)])
        step = sorted(float(np.abs(y - x).mean()) for x, y in zip(shown, shown[1:]))
        seam = float(np.abs(unit[-1][::6, ::6].mean(2) - unit[0][::6, ::6].mean(2)).mean()) / max(.05, step[len(step) // 2])
    if stats is not None:
        stats.update(stray=stray is not None, loop=mode, ghost=round(ghost, 3), cross=round(cross, 3), line=round(line, 3), cut=name, cuts_left=later)
    # type over motion (E-091: "boxes for texts should be stationary in a way that it does not overlap with animation areas"):
    # share of the take's motion that happens under the type
    motion = np.zeros((h, w), np.float32)
    for f in unit[:: max(1, len(unit) // 12)]:
        motion += np.abs(f - plate).max(2)
    under = float((motion * a[..., 0]).sum() / max(1.0, motion.sum()))
    for k, f in enumerate(unit):
        out = f * (1 - a) + laid_back(f, full, plate, typed) * a
        Image.fromarray(out.clip(0, 255).astype("uint8")).save(frames_dir / f"f{k:04d}.png")
    return len(unit), delta0, seam, under


def bakeoff(d, slug, m, full, plate, w, h, seconds, fps):
    """one-off model comparison (editor 2026-12-08: "switch to Pro Fast, test it in the mid day post"): when
    studio/schedule/seedance-bakeoff.json names this post, take the same plate + action on every other listed model and write
    bakeoff/loop-<model>.mp4, bakeoff/compare.jpg (one row of 6 frames per model) and bakeoff/report.json. Never fails the loop."""
    import subprocess, tempfile
    import numpy as np
    from PIL import Image, ImageDraw
    cfg_path = ROOT / "studio/schedule/seedance-bakeoff.json"
    try:
        cfg = json.loads(cfg_path.read_text())
    except (OSError, ValueError):
        return
    if slug.split("-cover")[0] != cfg.get("post") or cfg.get("done"):
        return
    out_dir = d / "bakeoff"
    out_dir.mkdir(exist_ok=True)
    rows, report = [], {"post": cfg["post"], "action": m.get("action"), "takes": []}
    main = d / "loop-plate-sd.png"
    if not main.exists():
        seedance_plate(d / "loop-plate.png", main)
    for model in cfg.get("models", []):
        tag = model.split("-2")[0].replace("seedance-", "").replace("dreamina-", "")
        entry = {"model": model}
        try:
            with tempfile.TemporaryDirectory() as td:
                td = Path(td)
                clip, used, last_frame = seedance_clip(d, slug, m, main.relative_to(ROOT).as_posix(), model=model, name=f"bake-{tag}")
                n, delta0, _seam, _under = composite_clip(clip, full, plate, td, w, h, seconds, fps, mode=m.get("loop", "cycle"))
                pngs = sorted(td.glob("f*.png"))
                grey = [np.asarray(Image.open(f).convert("L").resize((216, 270))) for f in pngs]
                peak, mean = loop_motion(grey)
                vid = out_dir / f"loop-{tag}.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(td / "f%04d.png"), "-vf",
                                f"scale={w}:{h}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                                "-movflags", "+faststart", str(vid)], check=True)
                picks = [pngs[round(i * (len(pngs) - 1) / 5)] for i in range(6)]
                rows.append((tag, [Image.open(f).convert("RGB").resize((240, 300), Image.LANCZOS) for f in picks]))
                entry.update(used=used, last_frame=last_frame, video=vid.relative_to(ROOT).as_posix(), clip_delta0=round(delta0, 1),
                             peak=round(peak, 3), mean=round(mean, 3), rect_window=round(loop_rect_window(grey)[0], 3),
                             band_slide=round(loop_band_slide(grey)[0], 3))
        except (SpecError, OSError, subprocess.CalledProcessError) as exc:
            entry["error"] = str(exc)[:300]
        report["takes"].append(entry)
        print(f"  bake-off {model}: " + (entry.get("error") or f"peak {entry['peak']:.0%} · Δ {entry['clip_delta0']}"))
    if rows:
        sheet = Image.new("RGB", (140 + 248 * 6, 308 * len(rows)), "white")
        draw = ImageDraw.Draw(sheet)
        for r, (tag, tiles) in enumerate(rows):
            draw.text((8, 308 * r + 140), tag, fill="black")
            for i, t in enumerate(tiles):
                sheet.paste(t, (140 + 248 * i, 308 * r))
        sheet.save(out_dir / "compare.jpg", quality=88)
    (out_dir / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    cfg["done"] = datetime.now(timezone.utc).isoformat()
    cfg_path.write_text(json.dumps(cfg, indent=1) + "\n")


def old_words(d, page):
    """a line the finished poster was drawn with that its page no longer has: the words were edited after poster.png was made"""
    import html
    bare = lambda x: re.sub(r"\W+", "", html.unescape(x)).lower()  # noqa: E731
    try:
        drawn = json.loads((d / "measure.json").read_text())["texts"]
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    lines = [bare(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r"<div data-t=[^>]*>(.*?)</div>", page, re.S)]       # the engine's own pages: line by line
    now = lines if len(lines) >= len(drawn) else bare(re.sub(r"<[^>]+>", "", page))
    return next((x["text"] for x in drawn if bare(x.get("text") or "") not in now), "")


def cmd_loop(slug, seconds=4.0, fps=25, free_ok=True):
    """studio/posters/<slug>/loop.mp4: a seamless 1080×1350 loop of the poster (cover loop). Frame 0 must match poster.png.
    Motion comes from Seedance by default (poster.json motion.action; editor 2026-12-08, E-090), coverLoop(t) only as the fallback."""
    import subprocess, tempfile
    import numpy as np
    from PIL import Image
    d, spec = load(slug)
    asked_seconds = seconds
    if not (d / "poster.png").exists():
        raise SpecError(f"render the still first: python3 engine/poster.py render {slug}")
    html = (d / spec["html"]).read_text()
    if gone := old_words(d, html):        # else the loop, drawn with today's words, "does not open on the finished poster" (E-586)
        print(f"· the poster still says “{gone}”: drawn again before its loop")
        cmd_render(slug, no_preview=True)
    m, legacy = motion_spec({**spec, "_slug": slug}, html)
    new = not legacy
    if new and not (isinstance(m.get("action"), str) and len(m["action"].split()) >= 6):
        raise SpecError("poster.json motion.action: name the physical action in a sentence — what moves in the picture and how "
                        "(the engine idles and the body shudders, a thin smoke curls from the exhaust, one glint crosses the "
                        "windscreen). Never parallax, a sliding crop, a moving ground or a zoom (E-090)")
    w, h = spec["size"]
    delta0, seam, under, stats, free = None, None, 0.0, {}, None
    bare = not re.search(r'class="(?:hl|dk)"[^>]*background:', html)      # words on a box of their own hide what moves behind them
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        if m["engine"] == "seedance":
            full, plate = td / "full.png", d / "loop-plate.png"
            asyncio.run(shoot_plate(d, spec, full, plate))
            # Seedance's frame is 3:4: send the plate padded to it, so nothing is cropped (E-091), and register it back
            sd_plate = d / "loop-plate-sd.png"
            seedance_plate(plate, sd_plate)
            free = free_clip(d, slug, m, plate, sd_plate) if free_ok else None
            if free:
                clip, used, seconds = free[0], "soft-motion", free[1]["seconds"]
                m.update(action=free[1]["action"], loop="whole")
            else:
                import cover_assess
                if why := cover_assess.clip_refused(slug.removesuffix("-cover"), d / "poster.png"):         # nothing unless switch 40 is on for this post
                    raise SpecError(why)
                clip, used, last_frame = seedance_clip(d, slug, m, sd_plate.relative_to(ROOT).as_posix())
                if short_clip(slug):
                    seconds = min(seconds, float(round(clip_seconds(clip)) or seconds))
            n, delta0, seam, under = composite_clip(clip, full, plate, td, w, h, seconds, fps, mode=m.get("loop", "cycle"), stats=stats, bare=bare,
                                                   action=m.get("action"), first=int(m.get("cut") or 0))
            m["model_used"], m["loop"] = used, stats["loop"]
            if not free:
                bakeoff(d, slug, m, full, plate, w, h, seconds, fps)
        else:
            if new:
                missing = [x for x in [m.get("plate"), *(m.get("parts") or [])] if not x or not (ROOT / x).is_file()]
                alpha = [x for x in (m.get("parts") or []) if (ROOT / x).is_file() and Image.open(ROOT / x).mode in ("RGBA", "LA")]
                if not m.get("plate") or not m.get("parts") or missing or len(alpha) != len(m["parts"]):
                    raise SpecError("motion.engine code moves only separately generated cut-outs: motion.plate = the clean plate "
                                    "(the picture without the moving parts) and motion.parts = each moving part as its own PNG with "
                                    "alpha. A crop of the flat picture never moves — it leaves a hole (E-090)")
            n = asyncio.run(shoot_loop(d, spec, td, seconds, fps))
        a = np.asarray(Image.open(td / "f0000.png").convert("RGB").resize((216, 270)), float)
        b = np.asarray(Image.open(d / "poster.png").convert("RGB").resize((216, 270)), float)
        diff = float(np.abs(a - b).mean())
        pngs = sorted(td.glob("f*.png"))
        grey = [np.asarray(Image.open(f).convert("L").resize((216, 270))) for f in pngs]
        peak, mean = loop_motion([np.asarray(Image.open(f).convert("RGB").resize((216, 270))) for f in pngs])
        alive = loop_alive(grey)
        push_in = loop_is_push_in(grey)
        retrace = loop_retrace_ratio(grey)
        rect_fill, rect_area = loop_rect_window(grey)
        slide = loop_band_slide(grey)
        loop_strip(pngs, d / "loop-strip.jpg")
        out = d / "loop.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(td / "f%04d.png"), "-vf",
                        f"scale={w}:{h}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "17",
                        "-preset", "slow", "-movflags", "+faststart", str(out)], check=True)
    ok0 = diff <= 8         # page grain + colour rounding read ≈ 5; a misdrawn t = 0 reads far higher
    moves = peak >= LOOP_PEAK and mean >= LOOP_MEAN
    window = rect_fill >= 0.92
    sliding = slide[0] >= 0.35 and abs(slide[2]) + abs(slide[3]) >= 4
    aligned = delta0 is None or delta0 <= 9      # registered: compression + colour read ≈ 5–7; a restyled take far higher
    pingpong = m.get("loop") == "pingpong" or bool(free and free[1].get("returns"))
    progresses = retrace >= 0.16 or pingpong     # a pingpong is an oscillation by design (sway, bob, flicker): it may mirror
    seamless = seam is None or seam <= SEAM_MAX
    lively = not new or alive >= LOOP_ALIVE
    crossed = bare and (stats.get("cross", 0) > CROSS_MAX or stats.get("line", 0) > LINE_MAX)
    clear = under <= TYPE_OVER_MOTION and not crossed
    honest = not (new and (window or sliding))
    ok = ok0 and moves and not push_in and progresses and honest and aligned and seamless and lively and clear
    invents = None
    if not free:                                 # what the bought take shows that the picture never had: reported, never a stop (E-337)
        try:
            import clip_invention
            invents = (clip_invention.of_poster(d) or {}).get("invents")
        except Exception as e:  # noqa: BLE001 — a report never costs the loop
            invents = [f"not read: {type(e).__name__}"]
    # letters the model wrote into the picture: a stop unless the picture's own ground went back over them. On the 42 saved takes of
    # 26 Dec the reading named two, both real (E-497)
    lettered = [x for x in invents or [] if x.startswith("lettering the picture never had")] if not stats.get("stray") else []
    ok = ok and not lettered
    (d / "loop.json").write_text(json.dumps({
        "engine": m["engine"], "model": m.get("model_used"), "action": m.get("action"), "peak": round(peak, 3), "mean": round(mean, 3), "frames": n,
        "seconds": seconds, "retrace_ratio": round(retrace, 3), "rect_window": round(rect_fill, 3),
        "band_slide": {"score": round(slide[0], 3), "band": slide[1], "dx": slide[2], "dy": slide[3]},
        "clip_delta0": None if delta0 is None else round(delta0, 1), "loop": m.get("loop", "cycle"),
        "seam": None if seam is None else round(seam, 2), "alive": round(alive, 3), "type_over_motion": round(under, 3),
        "ghost": stats.get("ghost"), "cross": stats.get("cross"), "line": stats.get("line"), "crossed": crossed, "cut": stats.get("cut"), "cuts_left": stats.get("cuts_left") or [],
        "unit_seconds": round(n / fps, 2), "stray": bool(stats.get("stray")), "invents": invents, "ok": ok}) + "\n")
    import audit_learn
    audit_learn.after_audit("loop", slug)
    print(f"{'✓' if ok0 else '✗'} {out.relative_to(ROOT)} · {m.get('model_used') or m['engine']} · {n} frames · {seconds:.1f} s · frame 0 vs poster.png Δ {diff:.1f}"
          + ("" if ok0 else " — the loop must open on the finished poster"))
    if invents is not None:
        print("· the bought take invents " + ("; ".join(invents) if invents else "nothing the picture lacks (lettering, scenery)")
              + (" · put right: the picture's own ground stands there" if stats.get("stray") else " · scenery is a report only"))
    if lettered:
        print("✗ no lettering in the clip · " + lettered[0] + " — take it again: the ground stays empty, no text of any kind (E-497)")
    if delta0 is not None:
        print(f"{'✓' if aligned else '✗'} {'the free loop' if free else 'Seedance clip'} matches the plate · Δ {delta0:.1f}"
              + ("" if aligned else " — the take reframed or restyled the picture: re-brief (camera locked, style kept) or fall back"))
    if seam is not None:
        print(f"{'✓' if seamless else '✗'} seamless loop ({stats.get('cut') or m.get('loop', 'cycle')}) · seam {seam:.1f}× the median frame step · unit {n / fps:.2f} s"
              + ("" if seamless else " — the take never comes back to its opening: brief a REPEATING action (two full cycles in 4 s, "
                 "back at the start pose at the end) and take it once more, or use loop \"pingpong\" for an oscillation (E-091)"))
    print(f"{'✓' if lively else '✗'} moves the whole loop · {alive:.0%} of frames show visible motion · want ≥ {LOOP_ALIVE:.0%}"
          + ("" if lively else " — the action dies out or is too small (the Scotch: only a flame flickered): the hero object "
             "moves continuously across a real area — liquid swirls and laps, steam keeps rising, the figure keeps swaying (E-091)"))
    print(f"{'✓' if clear else '✗'} type sits clear of the motion · {under:.0%} of the motion is under words or their boxes · want ≤ {TYPE_OVER_MOTION:.0%}"
          + (f" · the subject passes behind {stats['cross']:.0%} of the words (want ≤ {CROSS_MAX:.0%}) and {stats['line']:.0%} of one line (want ≤ {LINE_MAX:.0%})" if crossed else "")
          + ("" if clear else " — move the text boxes off the moving object, or move the action away from them (E-091)"))
    print(f"{'✓' if moves else '✗'} visible on a phone · peak {peak:.0%} · mean {mean:.1%} · want ≥ {LOOP_PEAK:.0%} peak and ≥ {LOOP_MEAN:.1%} mean"
          + ("" if moves else " — make the action bigger or longer: the object does its thing across a real area"))
    print(f"{'✗' if push_in else '✓'} subject moves, not just the camera"
          + (" — a push-in/zoom on the finished picture (redundant, editor 2026-12-04)" if push_in else ""))
    print(f"{'✗' if window and new else '✓'} no cut-out window · biggest moving region fills {rect_fill:.0%} of its box"
          + (" — a rectangle of the picture moves or darkens: a hole with nothing behind it (the closing-bell square, E-090)" if window and new else ""))
    print(f"{'✗' if sliding and new else '✓'} nothing slides as one piece · worst band {slide[1] or '—'} {slide[0]:.2f} at ({slide[2]}, {slide[3]})"
          + (" — a band of the picture is translated: parallax / a shaking ground (the oil cover, E-090)" if sliding and new else ""))
    print(f"{'✓' if progresses else '✗'} action progression · mirrored movement ratio {retrace:.2f}"
          + ("" if progresses else " — the action visibly reverses; use an independent response and hide the reset"))
    if new:
        print(f"  review {(d / 'loop-strip.jpg').relative_to(ROOT)} at phone size: is it the named action — \"{m.get('action')}\"? "
              "No hole, no half-object left behind, no torn strip, no moving ground? Then write poster.json motion.review "
              "\"pass: <what you see>\" (gate \"Cover motion reviewed\")")
    if free and not ok:
        print("the free loop did not pass: a bought take instead")
        return cmd_loop(slug, asked_seconds, fps, free_ok=False)
    return ok


# ---------------------------------------------------------------- audit
NUM = re.compile(r"[+−-]?[₹$€]\s?\d(?:[\d,]*\d)?(?:\.\d+)?\s?(?:Cr|cr|crore|lakh|bn|B|M|k|T)?|[+−-]?\d(?:[\d,]*\d)?(?:\.\d+)?\s?%|\d+[\d,]*\.\d+")


def registry():
    return json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}


def replaced(slug):
    """the posters this one redoes under a new name (poster.json "replaces", editor 2026-11-30): its own drafts, never rivals"""
    try:
        r = json.loads((POSTERS / slug / "poster.json").read_text()).get("replaces")
    except Exception:  # noqa: BLE001
        return set()
    return set([r] if isinstance(r, str) else (r or []))


def ref_ids():
    try:
        return {c["id"] for c in json.loads(INDEX.read_text())["cards"]}
    except Exception:  # noqa: BLE001
        return set()


def cover_depth(png):
    """engine/carousel.py depth_of on the still: flat share + cinema score"""
    try:
        import numpy as np
        from PIL import Image
        f = np.asarray(Image.open(png).convert("RGB").resize((108, 135)), float)
    except Exception:  # noqa: BLE001
        return None
    flat = float((np.abs(f - np.median(f.reshape(-1, 3), 0)).max(2) < 14).mean())
    L = f @ [0.299, 0.587, 0.114]
    depth = float(np.percentile(L, 90) - np.percentile(L, 10))
    sat = float(np.mean((f.max(2) - f.min(2)) / (f.max(2) + 1e-3)))
    return {"flat": flat, "cinema": depth / 90 + sat / 0.45 + (1 - float(flat > 0.55))}


def cover_ladder(spec, m):
    """the carousel audit's slide-1 type ladder on a carousel cover's measured text (None: the check does not apply)"""
    if spec.get("for") != "carousel-cover" or str(spec.get("created") or "") < COVER_LADDER_SINCE:
        return None
    import art_direction
    import carousel
    return carousel.ladder_problems([{"text": x.get("text", ""), "px": x.get("px", 0)}
                                     for x in ((m or {}).get("texts") or []) if x.get("text") and x.get("px")], art_direction.least_headline(spec.get("carousel")))


def audit(slug, d, spec, m, png):
    from PIL import Image
    w, h = spec["size"]
    rows, ok = [], True

    gt = ROOT / "studio/gates.json"
    taste = set((json.loads(gt.read_text()) if gt.exists() else {}).get("poster_taste", []))

    def check(name, good, seen, want=""):
        nonlocal ok
        if not good and name in taste:               # a taste signal, never a fail (studio/gates.json, editor 2026-12-01)
            rows.append(f"◦ {name}: {seen}  → taste signal: fix it or say in notes.md why the poster is better without it · {want}")
            return
        ok &= bool(good)
        rows.append(f"{'✓' if good else '✗'} {name}: {seen}" + ("" if good or not want else f"  → {want}"))

    im = Image.open(png)
    check("Size", im.size == (w * spec["scale"], h * spec["scale"]), f"{im.size[0]}×{im.size[1]}", f"{w * spec['scale']}×{h * spec['scale']}")
    # token plan S5c (2026-12-22): the carousel audit holds slide 1 to the house type ladder, but the cover's type is set
    # here, by the poster-artist. Every "Type ladder" fail from 19 Dec was slide 1 (88, 100, 112, 34 px), found only after
    # the cover was handed over, and repeated in up to 33 audit runs of one post because the slide workers don't own the
    # cover's type. The same check now runs in the poster-artist's own loop, for carousel covers from 2026-12-22.
    ladder = cover_ladder(spec, m)
    if ladder is not None:
        check("Type ladder", not ladder, "; ".join(ladder[:4]) or "tag 28 · body 44 · heading 96 · one hero ≥ 118",
              "only 28 / 44 / 96 px and ONE hero size ≥ 118 on the cover (the carousel audit fails slide 1 otherwise)")
        # token plan S5d: 66 of the 67 carousel "Spacing" fails from 19 Dec were slide 1-only, the cover (lines overlapping,
        # tag→heading 22 px, text past the safe area): measured here with the carousel's own spacing check
        page = d / "poster.html"
        if page.exists():
            try:
                import spacing
                col = json.loads((d / "color.json").read_text()) if (d / "color.json").exists() else {}
                spp = spacing.page_problems(page, col)
                check("Spacing", not spp, "; ".join(spp[:4]) or "every gap on the house scale, nothing overlaps, inside the safe area",
                      "the carousel's Spacing gate on slide 1: no overlaps, tag→heading 28, heading→body 32, hero→body 28, 72 px sides")
            except Exception as e:  # noqa: BLE001 — a measurement error is reported, the carousel audit still measures slide 1
                rows.append(f"◦ Spacing: couldn't be measured here ({type(e).__name__} {str(e)[:80]}) — the carousel audit measures slide 1")
    # type style (editor 2026-11-26 "do font style audit", E-052): no faux-condensed type (a scaleX squeeze distorts the strokes and reads
    # cheap — use a true condensed cut, e.g. Archivo at font-stretch 62 %), and ≤ 2 families + the Devanagari pairing (CAROUSEL.md type system)
    DEVA = {"Mukta", "Tiro Devanagari Hindi"}
    fams = sorted({f for x in m["texts"] if x.get("role") != "chrome" for f in x.get("fams", [])} - DEVA)
    sq = [f"'{x['text'][:18]}' ×{x['squeeze']}" for x in m["texts"] if x.get("squeeze")]
    check("Type style", len(fams) <= 2 and not sq, f"{' + '.join(fams) or '—'}" + (f" · squeezed: {', '.join(sq[:3])}" if sq else " · no squeezed type"),
          "≤ 2 families (headline + Satoshi) plus Devanagari; no scaleX-squeezed type (use a true condensed cut)")
    # leading (E-107, editor 2026-12-17: "the heading of this cover was not readable" — postmarket-2026-12-16 set its 3-line headline
    # at line-height .64, so every line sat inside the one above). A wrapped line of mixed case needs ≥ 0.9 × its size so ascenders
    # (h, d, l) clear the descenders above (g, p); all-caps with no descenders may go to 0.82.
    tight = []
    for x in m["texts"]:
        lh, px = x.get("lh") or 0, x.get("px") or 0
        lines = round((x.get("b", 0) - x.get("t", 0)) / (lh * px)) if lh and px else 1
        if x.get("role") == "chrome" or lines < 2 or not lh:
            continue
        text = x.get("text", "")
        floor = 0.82 if text == text.upper() and not re.search(r"[gjpqyQJ,]", text) else 0.9
        if lh < floor:
            tight.append(f"'{text[:24]}' {lines} lines at {lh:.2f} (want ≥ {floor})")
    if str(spec.get("created") or "") >= "2026-12-17":
        check("Leading", not tight, "; ".join(tight) or "every wrapped line clears the one above",
              "line-height ≥ 0.9 × size on wrapped mixed-case lines (≥ 0.82 all caps, no descenders)")
    if spec.get("for") == "carousel-cover" and str(spec.get("created") or "") >= "2026-12-06":
        type_issues = cover_type_problems(spec, m)
        check("Cover typography", not type_issues, "; ".join(type_issues) or "grid-safe headline with stable strokes at 360 px")
    soft = [f"{i['src']} {i['nat'][0]}×{i['nat'][1]} shown {i['shown'][0]}×{i['shown'][1]} (×{i['up']})" for i in m.get("imgs", []) if i["up"] > 1.25 and not i["ok"]]
    check("Picture resolution", not soft, "; ".join(soft[:3]) or f"{len(m.get('imgs', []))} picture(s), none blown up past ×1.25",
          "a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok only for a deliberate pixel/halftone look")
    check("Fonts", not m["failedFonts"], "all loaded" if not m["failedFonts"] else "failed: " + ", ".join(m["failedFonts"]),
          "use a family from engine/runtime/fonts/library.css")
    if spec.get("for") == "carousel-cover":
        issues = m.get("readerIssues", ["missing cover measurements"])
        check("Cover readability", not issues, "; ".join(issues) or "copy and local glyph contrast checked")
    T = m["texts"]
    check("Text roles", bool(T), f"{len(T)} measured" if T else "no [data-t] elements", 'mark every text element data-t="headline|copy|figure|object|credit|chrome"')
    out = [x["text"][:24] for x in T if not x["bleed"] and (x["l"] < -0.5 or x["r"] > w + 0.5 or x["t"] < -0.5 or x["b"] > h + 0.5)]
    check("Text in frame", not out, "all inside" if not out else "outside: " + ", ".join(out), "only display type marked data-bleed may run off the frame")
    # figures: every money / percent / decimal figure must carry a source (data-cite on it or an ancestor, or a cited fact)
    facts = [f for f in spec.get("facts", []) if f.get("cite")]
    miss = []
    for x in T:
        if x["role"] in ("credit", "chrome"):
            continue
        for tok in NUM.findall(x["text"]):
            t = tok.replace(" ", "")
            if not x["cite"] and not any(t in f["text"].replace(" ", "") for f in facts):
                miss.append(tok.strip())
    check("Figures cited", not miss, "every figure has a source" if not miss else "no source: " + ", ".join(dict.fromkeys(miss)),
          "data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)")
    photos = [p["photo"] for p in spec["layers"] if p.get("photo")]
    burnt = any(x["role"] == "credit" for x in T)
    # credits are recorded here, never shown in the caption (editor 2026-12-13); a burnt-in credit line still counts
    cr_ok = not photos or bool(spec.get("credits")) or burnt
    cr_seen = ("burnt in" if burnt else "recorded in poster.json (off the caption)") if photos and cr_ok else ("no photo" if not photos else "photo without a credit")
    check("Credit", cr_ok, cr_seen, 'credits ["Photo: <source>"] in poster.json (any source — licences are held, P12); never in the post caption')
    heroes = [x for x in T if x["hero"]]
    sz = list(spec.get("size") or [])
    check("Size 4:5", sz == [1080, 1350], f"{sz[0]}×{sz[1]}" if len(sz) == 2 else "no size", "1080×1350 portrait 4:5 — every poster, cover and slide the same size (editor 2026-11-27)")
    check("One focal point", len(heroes) <= 1, f"{len(heroes)} data-hero" + (f" · {heroes[0]['text'][:24]}" if heroes else ""), "one data-hero at most")

    if spec["for"] == "carousel-cover":
        # the carousel's "Depth (not flat)" gate, measured here on the still — so a flat cover is fixed BEFORE the loop is shot,
        # never after (one loop per post; audit 2026-12-01). Same measure and limits as engine/carousel.py depth_of.
        dp = cover_depth(png)
        if dp:
            check("Depth (not flat)", dp["flat"] <= 0.55 and dp["cinema"] >= 1.6, f"flat {dp['flat']:.0%} · cinema {dp['cinema']:.2f}",
                  "≤ 55 % one flat colour and cinema ≥ 1.6 (the carousel gate on slide 1) — fix the still before `poster.py loop`")
        body = [x for x in T if x["role"] not in ("chrome", "credit", "object")]
        edge = [f"'{x['text'][:18]}' {round(x['l'])}–{round(x['r'])}" for x in body if not x["bleed"] and (x["l"] < GRID_EDGE or x["r"] > w - GRID_EDGE)]
        check("Grid crop", not edge, "all text ≥ 54 px from the sides" if not edge else ", ".join(edge),
              "the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges")
        own = [x["text"][:20] for x in T if x["role"] == "chrome"]
        zone = [x["text"][:20] for x in T if x["role"] != "credit" and (x["t"] < COVER_BAR or x["b"] > h - COVER_FOOT) and not x["bleed"]]
        check("Carousel chrome zones", not own and not zone, "top bar + footer left to the carousel" if not (own or zone) else
              "; ".join(filter(None, ["own chrome: " + ", ".join(own) if own else "", "text in the bar/footer zone: " + ", ".join(zone) if zone else ""])),
              f"the carousel overlays the wordmark (top {COVER_BAR} px) and Swipe → (bottom {COVER_FOOT} px): no data-t=chrome, nothing in those bands")
        # the editor's plain sub-heading under the claim (editor 2026-11-29: "mentioned below in sub-heading that Kalyan rose xx% vs xx%
        # of gold … spell it out clearly as explaining to a 10-year-old"): only with editorOverrides.coverSub (the editor's words,
        # verbatim); one data-sub copy line, body size (≤ 48 px), ≤ 30 words, kept out of the 12-word claim budget but still a group
        # from 2026-12-14 every cover carries its dek (editor: "The headline should be followed with a sub tagline which explains the
        # context in one-two sentence max … explaining to the child", studio/SLIDE-GRAMMAR.md §2): poster.json `dek`, one data-sub line
        sub_ovr = (spec.get("editorOverrides") or {}).get("coverSub") or spec.get("dek")
        subs = [x for x in body if x.get("sub")] if sub_ovr else []
        nw = lambda x: len(re.findall(r"[\w₹$%'’+−-]+", x["text"]))
        sub_ok = len(subs) <= 1 and all(x["role"] == "copy" and x["px"] <= 48 and nw(x) <= 30 for x in subs)
        words = sum(nw(x) for x in body if x not in subs)
        grp = []
        for x in sorted((x for x in body if x not in subs or not spec.get("dek")), key=lambda e: e["t"]):   # the dek is the grammar's, not a group
            if not grp or x["t"] - grp[-1]["t"] > 0.5 * max(grp[-1]["px"], x["px"]):
                grp.append(x)
        check("Cover budget", words <= 12 and len(grp) <= 3 and sub_ok, f"{words} words · {len(grp)} groups"
              + (f" · editor sub-heading {nw(subs[0])} words at {subs[0]['px']:.0f} px" if subs else "") + ("" if sub_ok else " · sub-heading must be 1 copy line ≤ 48 px, ≤ 30 words"),
              "studio/COVER-PLAYBOOK.md §6: ≤ 12 words in ≤ 3 groups (cards and object print as data-t=object)")
        ct = spec.get("coverTest") or {}
        probs = [k for k in ("claim", "tension", "focal", "oneThing", "gap") if not ct.get(k)]
        if float(ct.get("typePx", 0)) < 120: probs.append(f"typePx {ct.get('typePx', '?')} (≥ 120)")
        ink_ovr = (spec.get("editorOverrides") or {}).get("coverInk")   # the editor chose the reference's ink over the ≥ 7 rule (quoted, E-051)
        if float(ct.get("contrast", 0)) < 7 and not ink_ovr: probs.append(f"contrast {ct.get('contrast', '?')} (≥ 7)")
        if int(ct.get("score", 0)) < 5: probs.append(f"score {ct.get('score', 0)}/5")
        check("Cover test", not probs, "5/5 · " + str(ct.get("claim", "")) if not probs else "missing/low: " + ", ".join(probs),
              "studio/COVER-PLAYBOOK.md — the carousel copies this block into its coverTest")
        if slug not in COVER_STORY_GRANDFATHERED:   # the cover drives the story (editor 2026-11-26, COVER-PLAYBOOK §8)
            st = ct.get("story") or {}
            sp = [f"story.{k}" for k in ("news", "shows", "why") if not str(st.get(k, "")).strip()]
            sp += [] if st.get("mode") in ("literal", "metaphor", "mix") else ["story.mode (literal|metaphor|mix)"]
            sp += [f"inspiration[{n}] needs ref/took/ours" for n, r in enumerate(ct.get("inspiration") or [], 1)
                   if not (isinstance(r, dict) and r.get("ref") and r.get("took") and r.get("ours"))]
            check("Cover story", not sp, f"{st.get('mode')} · shows: {st.get('shows', '')}" if not sp else "missing: " + ", ".join(sp),
                  "studio/COVER-PLAYBOOK.md §8: the cover's picture comes from the news that follows; references lend the treatment only")
            # both routes, alternating (editor 2026-11-29: "the peacock was good … abstract from the news but unique creativity — we should
            # do such designs as well along with such direct creativity as well of salesman in the image"): abstract = metaphor,
            # direct = literal | mix; never three carousel covers in a row on one side
            side = lambda m: "abstract" if m == "metaphor" else "direct" if m in ("literal", "mix") else None
            prev = []
            for k_, v_ in sorted(registry().items(), key=lambda kv: kv[1].get("date", "")):
                pj_ = POSTERS / k_ / "poster.json"
                if k_ == slug or k_ in replaced(slug) or v_.get("for") != "carousel-cover" or not pj_.exists():
                    continue
                m_ = ((json.loads(pj_.read_text()).get("coverTest") or {}).get("story") or {}).get("mode")
                if side(m_):
                    prev.append((k_, side(m_)))
            last2, me = prev[-2:], side(st.get("mode"))
            same = me and len(last2) == 2 and all(s_ == me for _, s_ in last2)
            check("Cover route", not same, (f"{me} — and so were " + ", ".join(k_ for k_, _ in last2) + f": make this one {'direct' if me == 'abstract' else 'abstract'}")
                  if same else f"{me} · last: " + (", ".join(f"{k_} {s_}" for k_, s_ in last2) or "none"),
                  "COVER-PLAYBOOK §8b: abstract (metaphor: a unique symbol, the bowing brass peacock) and direct (literal/mix: the story's own "
                  "character or object, the jeweller holding both stacks) both belong — never three covers in a row on one side")
            # the editor's picture is kept, not redrawn flat (editor 2026-11-30, E-079, on the tote-bag cover: "The artwork I had
            # shared was already in the best shape just the text maybe needed to add … we want to use the same aesthetic play and
            # design language as well"): when an editor picture is the cover's base, its own pixels carry the post (as-is /
            # heavy-copy / mix: upscaled, cleaned, our words in its type language); a code redraw only when the picture is itself
            # a drawing (coverTest.artIsDrawing) — never a photo or mockup turned into flat 2D vector (BAD-VISUAL-VOCABULARY V-05).
            # Two modes (editor 2026-11-30): keep = the picture as it is + our words; reimagine = its visual language, a fresh angle.
            born_ = str(spec.get("created") or "")
            art_ = (ct.get("artwork") or {}).get("chose") or next((r for r in spec.get("references") or []
                                                                    if "studio/editor-assets/" in str(r) or "studio/artwork/" in str(r)), None)
            if art_ and born_ >= "2026-11-30":
                html_ = (POSTERS / slug / spec.get("html", "poster.html")).read_text() if (POSTERS / slug / spec.get("html", "poster.html")).exists() else ""
                base_ = str(ct.get("base") or "")
                kp = []
                mode_ = ct.get("mode") or ("keep" if ct.get("route") == "as-is" else None)   # §7g: keep (the tote) | reimagine (Dino TV, F1 garage)
                lang_ = ct.get("language") or {}
                photo_ = str(ct.get("artMedium") or ("illustration" if ct.get("artIsDrawing") else "photo")).lower() == "photo"
                img_srcs_ = {i["src"] for i in m.get("imgs", [])}
                if born_ >= NO_SVG_SINCE and not (base_ and base_ in html_ and Path(base_).name[:60] in img_srcs_):
                    # editor 2026-12-01 (E-086): keep AND reimagine bring the editor's own pixels — upscaled — never a code redraw of
                    # a drawing either (the motocross print became flat SVG under "reimagine · illustration")
                    kp.append("coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — "
                              "no code redraw of editor art, photo OR drawing (E-086)")
                if mode_ not in ("keep", "reimagine"):
                    kp.append('coverTest.mode missing: "keep" (the picture itself + our words) or "reimagine" (same visual language, fresh angle)')
                elif mode_ == "keep":
                    if not (base_ and base_ in html_):
                        kp.append("keep: coverTest.base (the upscaled, cleaned picture) is not an <img> in the poster")
                else:
                    kp += [f"reimagine: coverTest.language.{k_} missing" for k_ in ("medium", "kept", "fresh") if not str(lang_.get(k_, "")).strip()]
                    if lang_.get("medium") and ct.get("artMedium") and str(lang_["medium"]).lower() != str(ct["artMedium"]).lower():
                        kp.append(f"reimagine changed the medium ({ct['artMedium']} → {lang_['medium']}): keep the picture's medium")
                    if photo_ and not (base_ and base_ in html_):
                        kp.append("reimagine of a photo: the photo must reach the poster as an <img> (coverTest.base), never a flat vector redraw (V-05)")
                check("Editor art kept", not kp, "; ".join(kp) or (f"keep · base {base_}" if mode_ == "keep" else f"reimagine · {lang_.get('medium')} · fresh: {str(lang_.get('fresh'))[:80]}"),
                      "COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same medium and language, a fresh angle) — never a photo redrawn flat")
            # no SVG illustration (editor 2026-12-01, E-086): from this date a poster's pictures are pixels, never drawn in code
            if str(spec.get("created") or "") >= NO_SVG_SINCE:
                html2_ = (POSTERS / slug / spec.get("html", "poster.html"))
                sh_, cv_ = svg_illustration(html2_.read_text(errors="ignore")) if html2_.exists() else (0, 0)
                check("No SVG illustration", sh_ <= SVG_FURNITURE and cv_ == 0,
                      f"{sh_} SVG shapes (≤ {SVG_FURNITURE} furniture) · {cv_} 2D-canvas drawing calls",
                      "pictures are pixels: the editor's art upscaled (engine/upscale.py), photos, archive prints, 3D (stage3d) or shaders — "
                      "no figure, character, prop or scene drawn in SVG or 2D canvas (editor 2026-12-01, BAD-VISUAL-VOCABULARY V-06)")
            # no box behind the carousel's "Swipe →" (editor 2026-12-09, E-092, midday-2026-12-09: an opaque butter plate was laid on the seat
            # at the bottom right "not in the middle of the centre … very odd"): the footer sits on the picture, never on a made-up panel
            if str(spec.get("created") or "") >= "2026-12-09":
                html3_ = (POSTERS / slug / spec.get("html", "poster.html"))
                src3_ = html3_.read_text(errors="ignore") if html3_.exists() else ""
                box_ = re.findall(r"\.[\w-]*(?:swipe|foot)[\w-]*\s*\{[^}]*background", src3_, re.I) + re.findall(r"class=\"[^\"]*(?:swipe|foot)[\w-]*plate", src3_, re.I)
                check("No box behind Swipe", not box_, "the footer sits on the picture" if not box_ else f"{len(box_)} panel(s) behind the Swipe → footer",
                      "never a plate/box/pill under 'Swipe →': keep the picture's bottom-right calm in the Seedream prompt and pick a legible approved ink "
                      "(carousel.json slide 1 chromeColors.swipe, colorist token) — COVER-PLAYBOOK §11, E-092")
            # the data becomes a world (editor 2026-11-29, on market-top5-nov26's glass ceiling: "empower our workflows that they can
            # independently create such visuals both in terms of thinking and visual independence … they were not prompted from my
            # side but it went to make it itself"): the artist writes the world it invented — COVER-PLAYBOOK §10. New covers only.
            born = spec.get("created") or (registry().get(slug) or {}).get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
            if str(born) >= "2026-11-30" or ct.get("world"):
                w_ = ct.get("world") or {}
                wp = [k_ for k_ in ("place", "number", "headline") if not str(w_.get(k_, "")).strip()]
                own = [c_ for c_ in (spec.get("concepts") or []) if isinstance(c_, dict) and str(c_.get("from", "")).lower() == "story"]
                if not own:
                    wp.append("no concept invented from the story alone (concepts[].from = \"story\")")
                check("Data becomes a world", not wp, (f"{w_.get('place')} · number: {w_.get('number')}") if not wp else "missing: " + ", ".join(wp),
                      "COVER-PLAYBOOK §10: the artist invents the picture from the story's own numbers — coverTest.world {place: what the market/company is in "
                      "this picture, number: the headline number drawn as a physical thing, props: the other news as objects, headline: how the picture alone "
                      "tells the claim} and ≥ 1 concept made from the story with no reference")

    reg = {k: v for k, v in registry().items() if k != slug and k not in replaced(slug)}
    if spec["mode"] == "learn":
        refs = spec.get("references", [])
        known = ref_ids()
        bad = [r for r in refs if r not in known and not (ROOT / r).exists() and not (d / r).exists()]
        check("Taste references", refs and not bad, f"{len(refs)} ({', '.join(refs[:3])})" if refs and not bad else ("none" if not refs else "unknown: " + ", ".join(bad)),
              "learn mode starts from ≥ 1 studied reference card (references/index.json, tag poster) or an image path")
        used = {(mv if isinstance(mv, str) else json.dumps(mv, sort_keys=True)) for e in reg.values() for mv in e.get("moves", [])}
        nm = spec.get("newMove", "")
        check("New move", bool(nm) and nm not in used and nm in spec.get("moves", []), nm or "none declared",
              "every poster adds one move no earlier poster used (python3 engine/poster.py check <slug>), listed in moves[]")
    else:
        ri = spec.get("referenceImage")
        good = bool(ri) and ((d / ri).exists() or (ROOT / ri).exists())
        check("Reference image", good, ri or "none", "replicate mode: referenceImage (the editor's reference, saved in the poster folder)")
        check("Side-by-side", (d / "compare.jpg").exists(), "compare.jpg" if (d / "compare.jpg").exists() else "missing", "python3 engine/poster.py compare <slug>")
    last = sorted(reg.items(), key=lambda kv: kv[1].get("date", ""))[-1:] if reg else []
    if last:
        lk, lv = last[0]
        def _ground(pal, layers):          # palette may be a note string ("tokens from color.json"): read the lead layer's ground then
            if isinstance(pal, dict) and pal.get("ground"):
                return str(pal["ground"]).lower()
            lp = (layers[0].get("pal") or {}) if layers else {}
            return "|".join(str(lp.get(k, "")).lower() for k in ("ground_top", "ground_mid", "ground_bot", "ground", "sky_top", "sky_bot", "bg"))
        try:
            lspec = json.loads((POSTERS / lk / "poster.json").read_text())
        except Exception:  # noqa: BLE001
            lspec = {}
        same = lv.get("recipe") == (spec["layers"][0]["recipe"] if spec["layers"] else "") and \
            _ground(lv.get("palette"), lspec.get("layers") or []) == _ground(spec.get("palette"), spec.get("layers") or [])
        check("Rotation", not same or spec["mode"] == "replicate", f"vs {lk}: " + ("same lead recipe + ground" if same else "different"),
              "two posters in a row never share the lead recipe AND the ground colour")
    return "\n".join(rows) + "\n", ok


# ---------------------------------------------------------------- outputs
def write_registry(slug, spec):
    reg = registry()
    old = reg.get(slug, {})
    reg[slug] = {"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "title": spec.get("title", slug), "mode": spec["mode"],
                 "for": spec["for"], "carousel": spec.get("carousel"), "story": spec.get("story"),
                 "recipe": spec["layers"][0]["recipe"] if spec["layers"] else None, "recipes": [p["recipe"] for p in spec["layers"]],
                 "moves": spec.get("moves", []), "newMove": spec.get("newMove"), "palette": spec.get("palette"), "fonts": spec.get("fonts"),
                 "references": spec.get("references", []) + ([spec["referenceImage"]] if spec.get("referenceImage") else []),
                 "file": f"studio/posters/{slug}/poster.png", "rating": old.get("rating"), "published": old.get("published"), "notes": old.get("notes")}
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text(json.dumps(dict(sorted(reg.items(), key=lambda kv: kv[1]["date"])), indent=1, ensure_ascii=False) + "\n")


def preview(slug, d, spec, ok):
    from PIL import Image
    out = ROOT / "studio/previews/posters"
    out.mkdir(parents=True, exist_ok=True)
    Image.open(d / "poster.png").convert("RGB").resize((720, round(720 * spec["size"][1] / spec["size"][0])), Image.LANCZOS).save(out / f"{slug}.jpg", quality=84)
    idx_p = ROOT / "studio/previews/index.json"
    idx = json.loads(idx_p.read_text()) if idx_p.exists() else {"version": 1, "reels": []}
    entry = {"slug": slug, "kind": "poster", "title": spec.get("title", slug), "theme": "poster", "audit": "PASS" if ok else "FAIL",
             "slides": [{"type": "image", "src": f"studio/previews/posters/{slug}.jpg", "full": f"studio/posters/{slug}/poster.jpg"}],
             "caption": clean_caption(spec.get("caption", "")), "rendered": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    old = next((e for e in idx.get("carousels", []) if e.get("slug") == slug), {})
    entry["created"] = spec.get("created") or old.get("created") or old.get("rendered") or entry["rendered"]   # first made (editor 2026-11-28)
    idx["carousels"] = [e for e in idx.get("carousels", []) if e["slug"] != slug] + [entry]   # RM Inbox → Studio → Carousels lists it with Share / Save
    idx["carousels"].sort(key=lambda e: e["rendered"], reverse=True)
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    sys.path.insert(0, str(ROOT / "engine")); from previews import prune; prune(quiet=True)   # older versions leave RM Inbox → Studio
    if ok and not slug.endswith("-cover"):   # a carousel cover settles with its carousel; pop-culture cue (editor 2026-11-28)
        try:
            from popculture import settle as pop_settle
            for line in pop_settle(slug):
                print("  pop culture " + line)
        except Exception as e:
            print(f"  pop-culture settle skipped: {e}")


def cmd_render(slug, no_preview=False):
    from PIL import Image
    d, spec = load(slug)
    if not slug.startswith("_"):                      # IRON GATE (E-043): every colour in poster.json / poster.html / recipes is the colorist's
        sys.path.insert(0, str(ROOT / "engine")); import color_gate; color_gate.require(d)
    ctx = Ctx(d, spec)
    build_layers(d, spec, ctx)
    png = d / "poster.png"
    m = asyncio.run(shoot(d, spec, png))
    (d / "measure.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    Image.open(png).convert("RGB").save(d / "poster.jpg", quality=95, subsampling=0)
    if spec["mode"] == "replicate" and spec.get("referenceImage"):
        cmd_compare(slug, None, quiet=True)
    txt, ok = audit(slug, d, spec, m, png)
    (d / "audit.txt").write_text(txt)
    print(txt.rstrip())
    import audit_learn                               # every run is remembered and learned from (editor 2026-12-08)
    audit_learn.after_audit("poster", slug)
    if ok and not slug.startswith("_"):              # _slugs are scratch/test posters: never in the registry or RM Inbox
        write_registry(slug, spec)
    if not no_preview and not slug.startswith("_"):
        preview(slug, d, spec, ok)
    print(f"{'✓' if ok else '✗'} {png.relative_to(ROOT)} · {(d / 'poster.jpg').relative_to(ROOT)}" + ("" if ok else " — fix the ✗ gates"))
    return ok


def cmd_compare(slug, ref, quiet=False):
    from PIL import Image
    d, spec = load(slug)
    ref = ref or spec.get("referenceImage")
    if not ref:
        raise SpecError("compare: give a reference image (or referenceImage in poster.json)")
    rp = d / ref if (d / ref).exists() else ROOT / ref if (ROOT / ref).exists() else Path(ref)
    a, b = Image.open(rp).convert("RGB"), Image.open(d / "poster.png").convert("RGB")
    H = 1080
    a = a.resize((round(a.width * H / a.height), H), Image.LANCZOS); b = b.resize((round(b.width * H / b.height), H), Image.LANCZOS)
    s = Image.new("RGB", (a.width + b.width + 30, H), "white"); s.paste(a, (0, 0)); s.paste(b, (a.width + 30, 0))
    s.save(d / "compare.jpg", quality=86)
    if not quiet:
        print(f"✓ {(d / 'compare.jpg').relative_to(ROOT)} (reference | ours) — list every visible difference, fix, re-render")


def cmd_check(slug):
    reg = {k: v for k, v in registry().items() if k != slug}
    used = {}
    for k, v in reg.items():
        for mv in v.get("moves", []):
            used.setdefault(mv, []).append(k)
    print(f"{len(reg)} earlier poster(s) · {len(used)} moves used")
    for mv, ks in sorted(used.items()):
        print(f"  {mv}  ({', '.join(ks)})")
    if reg:
        lk, lv = sorted(reg.items(), key=lambda kv: kv[1].get("date", ""))[-1]
        pal = lv.get('palette') if isinstance(lv.get('palette'), dict) else {}
        print(f"last: {lk} · lead recipe {lv.get('recipe')} · ground {pal.get('ground') or 'color.json'} → change at least one")
    routes = []                         # the cover drives the story (COVER-PLAYBOOK §8): literal / metaphor / mix, varied post to post
    for k, v in sorted(reg.items(), key=lambda kv: kv[1].get("date", "")):
        pj = POSTERS / k / "poster.json"
        st = (json.loads(pj.read_text()).get("coverTest") or {}).get("story") or {} if pj.exists() else {}
        if st.get("mode"): routes.append(f"{k} {st['mode']}")
    if routes:
        print("cover routes (vary them): " + " · ".join(routes[-4:]))
        print("  abstract = metaphor (the bowing brass peacock) · direct = literal/mix (the jeweller holding both stacks): never three in a row on one side (COVER-PLAYBOOK §8b)")
    rated = [(k, v) for k, v in reg.items() if v.get("rating")]
    for k, v in sorted(rated, key=lambda kv: -kv[1]["rating"])[:3]:
        print(f"best rated: {k} {v['rating']}/5 · {v.get('notes') or ''}")
    print(f"recipes: {', '.join(sorted(p.stem.replace('_', '-') for p in RECIPES.glob('[!_]*.py')))}")


def cmd_curve():
    reg = sorted(registry().items(), key=lambda kv: kv[1].get("date", ""))
    seen = set()
    print(f"{'#':>2}  {'date':10}  {'poster':34}  {'mode':9}  {'new move':34}  moves  total  rating")
    for i, (k, v) in enumerate(reg, 1):
        seen |= set(v.get("moves", []))
        print(f"{i:>2}  {v.get('date', ''):10}  {k[:34]:34}  {v.get('mode', '')[:9]:9}  {(v.get('newMove') or '—')[:34]:34}  {len(v.get('moves', [])):>5}  {len(seen):>5}  "
              f"{(str(v['rating']) + '/5') if v.get('rating') else '—'}{' ★' if v.get('published') else ''}")
    rs = [v["rating"] for _, v in reg if v.get("rating")]
    if rs:
        print(f"mean rating {sum(rs) / len(rs):.2f} over {len(rs)} rated · last 3: {', '.join(str(r) for r in rs[-3:])}")


def cmd_rate(slug, score, pub):
    reg = registry()
    if slug not in reg:
        raise SpecError(f"{slug} is not in the registry (it never passed its audit)")
    reg[slug]["rating"] = int(score)
    if pub:
        reg[slug]["published"] = pub == "published"
    REGISTRY.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {slug} {score}/5" + (f" · {pub}" if pub else ""))


def cmd_grid(photo, box=None, step=100):
    from PIL import Image, ImageDraw
    p = Path(photo)
    im = Image.open(p).convert("RGB")
    x0, y0, x1, y1 = [int(v) for v in box.split(",")] if box else (0, 0, im.width, im.height)
    c = im.crop((x0, y0, x1, y1)); dr = ImageDraw.Draw(c)
    lw = max(2, (x1 - x0) // 700)
    for x in range((x0 // step + 1) * step, x1, step):
        dr.line([(x - x0, 0), (x - x0, y1 - y0)], fill=(255, 0, 0) if x % (step * 5) == 0 else (0, 230, 255), width=lw); dr.text((x - x0 + 4, 4), str(x), fill=(255, 0, 0))
    for y in range((y0 // step + 1) * step, y1, step):
        dr.line([(0, y - y0), (x1 - x0, y - y0)], fill=(255, 0, 0) if y % (step * 5) == 0 else (0, 230, 255), width=lw); dr.text((4, y - y0 + 4), str(y), fill=(255, 0, 0))
    c.thumbnail((1200, 1200))
    out_dir = p.parent.parent / "build" if p.parent.name == "assets" else p.parent
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"grid-{p.stem}.jpg"
    c.save(out, quality=88)
    print(f"✓ {out} — lines every {step} source px (labels = source coordinates)")


TEMPLATE_HTML = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<script src="/engine/runtime/poster-kit.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#111}
.stage{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:'Inter',Arial,sans-serif}
.layer{position:absolute;left:0;top:0;width:100%;height:100%}
.head{position:absolute;left:-200px;width:1480px;text-align:center;white-space:nowrap;line-height:1;font-family:'Archivo',Arial,sans-serif;font-weight:860;font-stretch:125%;color:#fff}
</style></head>
<body><div class="stage">
  <!-- layers from poster.json (build/*.png), type in between, figure on top -->
  <div class="head" id="h1" data-t="headline" data-bleed data-hero>HEADLINE</div>
</div>
<script>
window.posterReady = async () => { await PK.fonts(); PK.fitWidth('#h1', 1000); PK.capTop('#h1', 560); };
</script>
</body></html>
"""


def cmd_new(slug, cover=None, replicate=False):
    d = POSTERS / slug
    if (d / "poster.json").exists():
        raise SpecError(f"{d.relative_to(ROOT)} exists")
    (d / "assets").mkdir(parents=True, exist_ok=True)
    spec = {"title": "", "story": cover or "", "mode": "replicate" if replicate else "learn", "for": "carousel-cover" if cover else "post",
            "carousel": cover, "size": [1080, 1350], "scale": 2, "references": [], "referenceImage": "" if replicate else None,
            "concepts": [], "moves": [], "newMove": "", "palette": "colour tokens come from color.json (the colorist): /color studio/posters/<slug>", "fonts": {"display": "", "body": "Inter"},
            "layers": [], "html": "poster.html", "facts": [], "credits": [], "caption": ""}
    if cover:
        spec["coverTest"] = {"claim": "", "tension": "", "focal": "", "oneThing": "", "gap": "", "typePx": 0, "contrast": 0, "score": 0, "style": "",
                             "story": {"news": "", "shows": "", "mode": "", "why": ""}, "inspiration": []}
    spec = {k: v for k, v in spec.items() if v is not None}
    (d / "poster.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    (d / "poster.html").write_text(TEMPLATE_HTML)
    print(f"✓ {d.relative_to(ROOT)}/ poster.json + poster.html + assets/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new"); s.add_argument("slug"); s.add_argument("--cover"); s.add_argument("--replicate", action="store_true")
    s = sub.add_parser("check"); s.add_argument("slug")
    s = sub.add_parser("grid"); s.add_argument("photo"); s.add_argument("--box"); s.add_argument("--step", type=int, default=100)
    s = sub.add_parser("render"); s.add_argument("slug"); s.add_argument("--no-preview", action="store_true")
    s = sub.add_parser("loop"); s.add_argument("slug"); s.add_argument("--seconds", type=float, default=4.0); s.add_argument("--fps", type=int, default=25)
    s = sub.add_parser("concepts"); s.add_argument("slug")
    s = sub.add_parser("compare"); s.add_argument("slug"); s.add_argument("ref", nargs="?")
    sub.add_parser("curve")
    s = sub.add_parser("rate"); s.add_argument("slug"); s.add_argument("score", type=int, choices=range(1, 6)); s.add_argument("pub", nargs="?", choices=["published", "not-published"])
    a = ap.parse_args()
    try:
        if a.cmd == "new": cmd_new(a.slug, a.cover, a.replicate)
        elif a.cmd == "check": cmd_check(a.slug)
        elif a.cmd == "grid": cmd_grid(a.photo, a.box, a.step)
        elif a.cmd == "render": sys.exit(0 if cmd_render(a.slug, a.no_preview) else 1)
        elif a.cmd == "loop": sys.exit(0 if cmd_loop(a.slug, a.seconds, a.fps) else 1)
        elif a.cmd == "concepts": cmd_concepts(a.slug)
        elif a.cmd == "compare": cmd_compare(a.slug, a.ref)
        elif a.cmd == "curve": cmd_curve()
        elif a.cmd == "rate": cmd_rate(a.slug, a.score, a.pub)
    except SpecError as e:
        sys.exit(f"✗ {e}")


if __name__ == "__main__":
    main()
