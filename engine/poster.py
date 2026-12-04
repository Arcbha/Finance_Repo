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
COVER_BAR, COVER_FOOT = 110, 92       # a carousel cover leaves the top bar (wordmark) and the footer (Swipe →) to the carousel chrome


class SpecError(Exception):
    pass


# ---------------------------------------------------------------- spec + context
# covers made before "the cover drives the story" (editor 2026-11-26) keep theirs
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
               squeeze: (() => { let k = e, sx = 1, sy = 1; while (k && k !== document.body) { const t = getComputedStyle(k).transform;
                 if (t && t !== 'none') { const m = new DOMMatrixReadOnly(t); sx *= Math.hypot(m.a, m.b); sy *= Math.hypot(m.c, m.d) } k = k.parentElement }
                 return Math.abs(sx / sy - 1) > 0.02 ? +(sx / sy).toFixed(3) : 0 })() });
  }
  const fonts = [...document.fonts].filter(f => f.status === 'error').map(f => f.family);
  // pictures: how much the browser had to blow each <img> up (editor 2026-11-28: bookmarks come in small — never shown soft)
  const imgs = [...document.images].filter(i => i.naturalWidth && i.getBoundingClientRect().width > 40).map(i => {
    const r = i.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    return { src: (i.getAttribute('src') || '').split('/').pop().slice(0, 60), nat: [i.naturalWidth, i.naturalHeight],
             shown: [Math.round(r.width), Math.round(r.height)], up: +Math.max(r.width * dpr / i.naturalWidth, r.height * dpr / i.naturalHeight).toFixed(2),
             ok: i.hasAttribute('data-lowres-ok') };
  });
  return { texts: out, failedFonts: fonts, imgs };
}"""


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
        await pg.evaluate(MOVES_JS)
        texts = await pg.evaluate("() => window.__mvTexts()")
        moved = []
        for k in range(n):
            await pg.evaluate(f"async () => {{ await window.coverLoop({k / n}); }}")
            moved.append(await pg.evaluate("() => window.__mvNow()"))
            await pg.screenshot(path=str(frames_dir / f"f{k:04d}.png"), type="png")
        await b.close()
    return n, texts, moved


# what moves in a cover loop (editor 2026-12-02, E-089): every element's animatable style at t = 0, compared on each frame.
# A "camera" change = only the transform of a big layer (≥ 35 % of the frame: the picture pushed in, pulled out, panned); every
# other change is an element move (a part of the picture, a light, particles, a figure, a flap). Canvas / video layers redraw
# without a style change, so they are listed every frame with `cam` = whether a camera layer carries them.
MOVES_JS = """() => {
  const P = ['transform', 'translate', 'scale', 'rotate', 'opacity', 'filter', 'clipPath', 'backgroundPosition', 'left', 'top', 'right',
             'bottom', 'width', 'height', 'maskPosition', 'strokeDashoffset', 'color', 'backgroundColor', 'visibility'];
  const T = new Set(['transform', 'translate', 'scale', 'rotate']);
  const els = [...document.querySelectorAll('body *')].filter(e => !['SCRIPT', 'STYLE', 'LINK', 'META', 'TITLE'].includes(e.tagName));
  const sig = e => { const c = getComputedStyle(e); return P.map(p => c[p]).concat([[...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('')]) };
  const s0 = els.map(sig), W = innerWidth, H = innerHeight;
  const box = e => { const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom,
    area: Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0)) / (W * H) } };
  window.__mvTexts = () => [...document.querySelectorAll('[data-t]')].filter(e => e.getBoundingClientRect().width)
    .map(e => ({ text: (e.innerText || e.textContent).replace(/\\s+/g, ' ').trim().slice(0, 40), kinetic: !!e.closest('[data-kinetic]'), ...box(e) }));
  window.__mvNow = () => {
    const out = [], cams = [];
    els.forEach((e, i) => {
      const s = sig(e), d = P.concat(['text']).filter((p, k) => s[k] !== s0[i][k]);
      if (!d.length) return;
      const b = box(e), cam = d.every(p => T.has(p)) && b.area >= 0.35 && !e.closest('[data-t]');
      if (cam) cams.push(e);
      out.push({ tag: e.tagName, cam, text: !!e.closest('[data-t]'), kinetic: !!e.closest('[data-kinetic]'), props: d, ...b });
    });
    for (const e of document.querySelectorAll('canvas, video')) {
      const b = box(e); if (b.area < 0.005) continue;
      out.push({ tag: e.tagName, render: true, cam: cams.some(c => c.contains(e)), text: false, kinetic: false, props: ['pixels'], ...b });
    }
    return out;
  };
}"""


LOOP_PEAK, LOOP_MEAN = 0.10, 0.05      # editor 2026-12-01: "the initial slides needs to have motion, probably a good visible motion"


def loop_motion(frames):
    """how much of the frame moves: (peak, mean) share of pixels that differ from frame 0 by > 24 levels (216×270 grey).
    Measured 2026-12-01 on the 9 loops so far: 7 moved ≤ 4 % (invisible on a phone), the visible ones 10.7 % / 5.7 %."""
    import numpy as np
    F = np.asarray(frames, float)
    a = (np.abs(F - F[0]) > 24).mean(axis=(1, 2))
    return float(a.max()), float(a.mean())


LOOP_LANG_SINCE = "2026-12-02T08:00:00Z"    # the motion-language gates apply to covers made from this day (old loops are never re-shot)
LOOP_TEXT_MAX = 0.04                # ≤ 4 % of a text box may change on any frame (grain + anti-aliasing read ≤ 1 %)
LOOP_ELEMENT_MIN = 0.03             # an element move covers ≥ 3 % of the frame at its peak (smaller is invisible on a phone)
CAMERA_KINDS = {"push-in", "pull-out", "pan", "tilt", "dolly", "orbit", "rack-focus", "camera"}


def motion_vocab():
    """the cover motion vocabulary: studio/COVER-MOTION.md § Vocabulary — one `id` per line as `- **id** (family) …`"""
    f = ROOT / "studio/COVER-MOTION.md"
    out = {}
    for m in re.finditer(r"^- \*\*([a-z0-9-]+)\*\* \(([a-z ]+)\)", f.read_text() if f.exists() else "", re.M):
        out[m.group(1)] = m.group(2).strip()
    return out


def loop_language(grey, texts, moved, spec):
    """the cover loop's motion language (editor 2026-12-02, E-089: "we are getting stuck at only close in close out … aim for more
    motion/animation like the stock market board spinning numbers/alphabets … the bike moving slightly or smoke coming up" and
    "the motion of close in close out of buffet post came over text which should never happen"). Returns the measures for
    loop.json and the gate lines: words stay clear · not a camera move alone · moves declared from the vocabulary."""
    import numpy as np
    F = np.asarray(grey, float)
    M = np.abs(F - F[0]) > 24
    h, w = M.shape[1:]
    sx, sy = w / spec["size"][0], h / spec["size"][1]
    cut = lambda b, pad=0: (slice(max(int((b["t"] - pad) * sy), 0), max(int(np.ceil((b["b"] + pad) * sy)), 0)),
                            slice(max(int((b["l"] - pad) * sx), 0), max(int(np.ceil((b["r"] + pad) * sx)), 0)))
    # 1. words stay clear: nothing moves inside or behind a text box (8 px around it), except type marked data-kinetic
    worst, wname, kin_bad = 0.0, "", []
    for t in texts:
        ys, xs = cut(t, 8)
        a = M[:, ys, xs]
        if not a.size:
            continue
        per = a.mean(axis=(1, 2))
        if t["kinetic"]:          # kinetic type (a split-flap, a counter): it must sit still, readable, ≥ 40 % of the loop
            if (per <= LOOP_TEXT_MAX).mean() < 0.4:
                kin_bad.append(t["text"])
        elif per.max() > worst:
            worst, wname = float(per.max()), t["text"]
    # 2. what moved: camera layers vs element moves, by pixels inside each changed element's box
    cam_seen, el_peak, el_kinds = False, 0.0, set()
    for k, items in enumerate(moved):
        if not items:
            continue
        mask = np.zeros((h, w), bool)
        for it in items:
            if it.get("cam") and not it.get("render"):
                cam_seen = True
                continue
            if it.get("render") and it.get("cam"):
                continue
            if it.get("text") and not it.get("kinetic"):
                continue
            ys, xs = cut(it)
            mask[ys, xs] = True
            el_kinds.add("render" if it.get("render") else "type" if it.get("kinetic") else "element")
        if mask.any():
            el_peak = max(el_peak, float((M[k] & mask).sum() / (h * w)))
    loop = spec.get("loop") or {}
    vocab = motion_vocab()
    declared = [str(x) for x in (loop.get("moves") or [])]
    unknown = [x for x in declared if x not in vocab]
    fams = {vocab.get(x, "") for x in declared if x in vocab}
    non_cam = [x for x in declared if x in vocab and x not in CAMERA_KINDS and vocab[x] != "camera"]
    new = str(spec.get("created") or "") >= LOOP_LANG_SINCE
    checks = [("Words stay clear", worst <= LOOP_TEXT_MAX and not kin_bad,
               f"worst text box {worst:.0%} moving" + (f" ({wname})" if wname else "") + (f"; kinetic type never settles: {', '.join(kin_bad)}" if kin_bad else ""),
               f"nothing moves into, over or behind the words (≤ {LOOP_TEXT_MAX:.0%} of any text box, 8 px around it): keep moving layers clear of "
               "every text box at every frame, or mark type that animates on purpose data-kinetic and let it sit readable ≥ 40 % of the loop (E-089)")]
    if new:
        checks += [("Not a camera move alone", el_peak >= LOOP_ELEMENT_MIN,
                    f"element moves cover {el_peak:.0%} of the frame at their peak" + (" · a camera push/pan also runs" if cam_seen else ""),
                    f"something IN the picture moves (≥ {LOOP_ELEMENT_MIN:.0%} of the frame): a part, a light, particles, a figure, flaps — a push-in / pull-out / pan "
                    "of the whole picture is at most a support (studio/COVER-MOTION.md)"),
                   ("Moves from the vocabulary", bool(declared) and not unknown and bool(non_cam),
                    f"poster.json loop.moves = {declared or 'none'}" + (f"; unknown: {unknown}" if unknown else ""),
                    "declare 1–3 moves in poster.json \"loop\": {\"moves\": [ids from studio/COVER-MOTION.md § Vocabulary], \"idea\": \"…\"}, at least one not a camera move")]
    return {"textWorst": round(worst, 3), "elementPeak": round(el_peak, 3), "camera": cam_seen, "elementKinds": sorted(el_kinds),
            "moves": declared, "families": sorted(f for f in fams if f), "checks": checks}


# three cover options (editor 2026-12-01: "when you give me 3 options one could be same artstyle, other could be same artstyle
# different palette and third could be Wild creative … we can do this only cover and then I can choose"): COVER-PLAYBOOK §11
CONCEPT_KINDS = ("same-art", "new-palette", "wild")
LEGACY_KINDS = ("faithful", "push", "wild")          # posts before the 2026-12-01 SOP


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
        raise SpecError(f"no {cj.relative_to(ROOT)} — write 3 concepts first (faithful · push · wild)")
    cs = json.loads(cj.read_text())
    items = cs.get("concepts") or []
    probs = []
    if len(items) != 3:
        probs.append(f"{len(items)} concepts, want 3")
    kinds = [c.get("kind") for c in items]
    legacy = sorted(kinds) == sorted(LEGACY_KINDS)
    if sorted(kinds) != sorted(CONCEPT_KINDS) and not legacy:
        probs.append(f"kinds {kinds}, want one each of {', '.join(CONCEPT_KINDS)} (COVER-PLAYBOOK §11)")
    pal_ok = set((json.loads((d / "color.json").read_text()).get("options") or {}).keys()) if (d / "color.json").exists() else set()
    for c in items:
        if c.get("kind") in ("push", "wild") and len(str(c.get("beats", "")).split()) < 4:
            probs.append(f"concept {c.get('id')}: `beats` — say how it goes beyond the reference (character, acting, idea, composition)")
        if c.get("kind") == "new-palette" and c.get("palette") not in pal_ok:
            probs.append(f"concept {c.get('id')}: `palette` must name the colorist's second palette in color.json \"options\" (have: {sorted(pal_ok) or 'none'})")
        # a carousel cover's option shows the first 3 slides as stills (editor 2026-12-01: "3 options with 3 slides … at selection
        # level of 3 slides the options are only images and then once I choose the cover gets into videos"): `slides` = the
        # option's slide 2 and slide 3 pages in concepts/ (option b may reuse a's pages with its palette swapped)
        if not legacy and spec.get("for") == "carousel-cover" and len(c.get("slides") or []) != 2:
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
        asyncio.run(shoot(d, sub, png))
        Image.open(png).convert("RGB").save(cd / f"{c['id']}.jpg", quality=84)
        png.unlink()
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


def cmd_loop(slug, seconds=4.0, fps=25):
    """studio/posters/<slug>/loop.mp4: a seamless 1080×1350 loop of the poster (cover loop). Frame 0 must match poster.png."""
    import subprocess, tempfile
    import numpy as np
    from PIL import Image
    d, spec = load(slug)
    if not (d / "poster.png").exists():
        raise SpecError(f"render the still first: python3 engine/poster.py render {slug}")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        n, texts, moved = asyncio.run(shoot_loop(d, spec, td, seconds, fps))
        a = np.asarray(Image.open(td / "f0000.png").convert("RGB").resize((216, 270)), float)
        b = np.asarray(Image.open(d / "poster.png").convert("RGB").resize((216, 270)), float)
        diff = float(np.abs(a - b).mean())
        grey = [np.asarray(Image.open(f).convert("L").resize((216, 270))) for f in sorted(td.glob("f*.png"))]
        peak, mean = loop_motion(grey)
        lang = loop_language(grey, texts, moved, spec)
        out = d / "loop.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(td / "f%04d.png"), "-vf",
                        f"scale={spec['size'][0]}:{spec['size'][1]}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "17",
                        "-preset", "slow", "-movflags", "+faststart", str(out)], check=True)
    ok0 = diff <= 8         # page grain + colour rounding read ≈ 5; a misdrawn t = 0 reads far higher
    moves = peak >= LOOP_PEAK and mean >= LOOP_MEAN
    (d / "loop.json").write_text(json.dumps({"peak": round(peak, 3), "mean": round(mean, 3), "frames": n, "seconds": seconds, **lang}, ensure_ascii=False) + "\n")
    print(f"{'✓' if ok0 else '✗'} {out.relative_to(ROOT)} · {n} frames · {seconds:.1f} s · frame 0 vs poster.png Δ {diff:.1f}"
          + ("" if ok0 else " — coverLoop(0) must draw the finished poster"))
    print(f"{'✓' if moves else '✗'} visible motion · peak {peak:.0%} of the frame moves · mean {mean:.0%} · want ≥ {LOOP_PEAK:.0%} peak and ≥ {LOOP_MEAN:.0%} mean"
          + ("" if moves else " — a bigger move: the hero object travels, turns, opens or the scene shifts; a small hop or shimmer is invisible on a phone"))
    for name, ok, seen, want in lang["checks"]:
        print(f"{'✓' if ok else '✗'} {name} · {seen}" + ("" if ok else f" — {want}"))
    return ok0 and moves and all(c[1] for c in lang["checks"])


# ---------------------------------------------------------------- audit
NUM = re.compile(r"[+−-]?[₹$€]\s?\d[\d,]*(?:\.\d+)?\s?(?:Cr|cr|crore|lakh|bn|B|M|k|T)?|[+−-]?\d[\d,]*(?:\.\d+)?\s?%|\d+[\d,]*\.\d+")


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
    # type style (editor 2026-11-26 "do font style audit", E-052): no faux-condensed type (a scaleX squeeze distorts the strokes and reads
    # cheap — use a true condensed cut, e.g. Archivo at font-stretch 62 %), and ≤ 2 families + the Devanagari pairing (CAROUSEL.md type system)
    DEVA = {"Mukta", "Tiro Devanagari Hindi"}
    fams = sorted({f for x in m["texts"] if x.get("role") != "chrome" for f in x.get("fams", [])} - DEVA)
    sq = [f"'{x['text'][:18]}' ×{x['squeeze']}" for x in m["texts"] if x.get("squeeze")]
    check("Type style", len(fams) <= 2 and not sq, f"{' + '.join(fams) or '—'}" + (f" · squeezed: {', '.join(sq[:3])}" if sq else " · no squeezed type"),
          "≤ 2 families (headline + Satoshi) plus Devanagari; no scaleX-squeezed type (use a true condensed cut)")
    soft = [f"{i['src']} {i['nat'][0]}×{i['nat'][1]} shown {i['shown'][0]}×{i['shown'][1]} (×{i['up']})" for i in m.get("imgs", []) if i["up"] > 1.25 and not i["ok"]]
    check("Picture resolution", not soft, "; ".join(soft[:3]) or f"{len(m.get('imgs', []))} picture(s), none blown up past ×1.25",
          "a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok only for a deliberate pixel/halftone look")
    check("Fonts", not m["failedFonts"], "all loaded" if not m["failedFonts"] else "failed: " + ", ".join(m["failedFonts"]),
          "use a family from engine/runtime/fonts/library.css")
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
    if spec["for"] == "carousel-cover":
        cr_ok = not photos or bool(spec.get("credits"))
        cr_seen = "credits travel to the carousel caption/receipt" if photos else "no photo"
    else:
        cr_ok = not photos or (bool(spec.get("credits")) and (burnt or spec.get("creditIn") == "caption"))
        cr_seen = ("burnt in" if burnt else "in the caption") if photos and cr_ok else ("no photo" if not photos else "photo without a credit")
    check("Credit", cr_ok, cr_seen, 'credits ["Photo: <source>"] (any source — licences are held, P12) and a data-t="credit" line (or creditIn: "caption")')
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
        sub_ovr = (spec.get("editorOverrides") or {}).get("coverSub")
        subs = [x for x in body if x.get("sub")] if sub_ovr else []
        nw = lambda x: len(re.findall(r"[\w₹$%'’+−-]+", x["text"]))
        sub_ok = len(subs) <= 1 and all(x["role"] == "copy" and x["px"] <= 48 and nw(x) <= 30 for x in subs)
        words = sum(nw(x) for x in body if x not in subs)
        grp = []
        for x in sorted(body, key=lambda e: e["t"]):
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
        used = {mv for e in reg.values() for mv in e.get("moves", [])}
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
             "caption": spec.get("caption", ""), "rendered": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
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
