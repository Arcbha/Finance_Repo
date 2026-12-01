#!/usr/bin/env python3
"""engine/style_audit.py — measure a rendered reel against the house style (golden/MOTION-SYSTEM.md §8).

    python engine/style_audit.py <slug> [--video other.mp4]     audit renders/<slug>.mp4
    python engine/style_audit.py --calibrate                    refit targets from studio/exemplars (≥3 needed)

Checks (targets: studio/audit-targets.json — seeded from golden/metrics.json, refit from exemplars, never looser than
the hard limits):
  camera pan frames · direction reversals · mean motion · hard cuts       measured on the video (engine/ingest.py)
  longest gap between content events                                        resolved anchors + caption changes
  fonts / weights / minimum text size / one display size per frame          DOM scan of the engine page
  figures equal prices.json, and the spoken figure matches the screen      timeline + timings + DOM at each landing
  length ≤ voice end + 1.8 s
  visual comparison sheet                                                   audit/style-sheet.jpg (judged by the critic)
Writes audit/style.json and audit/style.txt (one ✓/✗ line per check). Exit 1 if any check fails.
"""
import argparse, asyncio, json, math, re, statistics, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import compile as compiler  # noqa: E402
import ingest  # noqa: E402
import render  # noqa: E402

TARGETS = ROOT / "studio/audit-targets.json"
EXEMPLARS = ROOT / "studio/exemplars"
GOLDEN_REEL = ROOT / "studio/reels/cxmt-memory-shock"
GOLDEN_MP4 = ROOT / "golden/golden-reel-v3.mp4"
FONT = ROOT / "engine/runtime/fonts/Inter-Variable.woff2"
HARD = {"pan_frames_pct_max": 25, "direction_reversals_per_s_max": 1.0, "mean_motion_range": [2.0, 4.0],
        "max_gap_between_content_events_s": 1.5, "hard_cuts": 0, "length_over_voice_max_s": 1.8}
# which golden shot stands in as the "same material" reference for shot types golden doesn't have
GOLDEN_TWIN = {"PhotoHero": "HeroObject", "NumberStack": "SearchToChart"}


def targets():
    if TARGETS.exists():
        return json.loads(TARGETS.read_text())
    g = json.loads((ROOT / "golden/metrics.json").read_text())
    t = {"source": "golden/metrics.json (golden v3)", **HARD, "fonts": ["Inter"], "caption_fonts": ["Instrument Serif"], "max_weight": 650,
         "min_text_px": 20, "display_px": 140, "max_display_sizes_per_frame": 1,
         "golden": g["golden_v3"], "hard_limits": HARD,
         "notes": "min_text_px 20: golden itself sets the 'vs Nasdaq' toggle label at 20px (the golden reel wins over §8's 24px)."}
    TARGETS.write_text(json.dumps(t, indent=1) + "\n")
    return t


# ------------------------------------------------------------------ DOM scan
SCAN = """() => {
  const out = [];
  const vis = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
  for (const el of document.querySelectorAll('#stage *')) {
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    if (!own) continue;
    if (el.closest('#ghost')) continue;        // ghost words are background texture (≤30% alpha), not type
    const o = vis(el); if (o < 0.6) continue;
    const r = el.getBoundingClientRect(); if (r.bottom < 0 || r.top > 1920 || r.right < 0 || r.left > 1080 || !r.height) continue;
    const s = getComputedStyle(el), k = el.offsetHeight ? r.height / el.offsetHeight : 1;
    const f = parseFloat(s.filter.replace(/.*blur\\(([\\d.]+)px\\).*/, '$1')) || 0;
    if (f > 2) continue;                       // mid focus-pull: not a resting frame
    // words this element puts on screen (T23 word budget): ≥ 2-letter words and figures; a bare tick ("J", "2004", "₹6") counts 0
    const n = (!/[A-Za-z]{2}/.test(own) && own.length <= 4) ? 0 : own.split(/\\s+/).filter(w => /[A-Za-z]{2}/.test(w) || /\\d/.test(w)).length;
    out.push({ t: own.slice(0, 40), n, fam: s.fontFamily, w: +s.fontWeight, px: +(parseFloat(s.fontSize) * k).toFixed(1), o: +o.toFixed(2), cap: !!el.closest('#play,#caps'),
      x0: Math.round(r.left), x1: Math.round(r.right), y0: Math.round(r.top), y1: Math.round(r.bottom) });
  }
  return out;
}"""


# visual assets on screen (asset count + kinetic snaps, editor 2026-10-30 on the Sol launch reference): every visible <img> by
# file name, plus every element a shot tags data-asset="<name>" (drawn objects: a ₹ note, a mail badge, an ATM)
ASCAN = """() => {
  const vis = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
  const out = new Set();
  for (const el of document.querySelectorAll('img, [data-asset]')) {
    if (vis(el) < 0.35) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height || r.right < 0 || r.left > 1080 || r.bottom < 0 || r.top > 1920) continue;
    if (r.width * r.height < 3000) continue;                       // specks and glyph-size icons are texture, not an asset
    out.add(el.dataset.asset || (el.getAttribute('src') || '').split('/').pop().split('?')[0]);
  }
  return [...out].filter(Boolean);
}"""
TSCAN = """() => {                         // shot text only: no captions, ghost words or B-roll name tags
  const out = [];
  const vis = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
  for (const el of document.querySelectorAll('#stage *')) {
    if (el.closest('#ghost,#play,#caps,#broll')) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    if (!own || vis(el) < 0.6) continue;
    const r = el.getBoundingClientRect(); if (r.bottom < 0 || r.top > 1920 || r.right < 0 || r.left > 1080 || !r.height) continue;
    out.push(own);
  }
  return out;
}"""


FIGSCAN = """() => {                       // whole-element text (digits may be split into spans), captions excluded
  const out = [];
  for (const el of document.querySelectorAll('#stage *')) {
    if (el.closest('#caps,#play,#ghost')) continue;
    const t = el.textContent.trim(); if (!t || t.length > 24) continue;
    let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none') { o = 0; break } o *= +s.opacity }
    if (o > 0.6) out.push(t);
  }
  return out;
}"""


async def dom_scan(reel, times, figure_checks, dense=()):
    from playwright.async_api import async_playwright
    port = render.serve()
    async with async_playwright() as p:
        b, pg = await render.open_page(p, render.page_url(port, reel))
        events = await pg.evaluate("window.EVENTS")
        frames = {}
        for t in times:
            await pg.evaluate(f"window.render({t})")
            frames[round(t, 2)] = await pg.evaluate(SCAN)
        reads, assets = {}, {}
        for t in dense:
            await pg.evaluate(f"window.render({t})")
            reads[round(t, 2)] = await pg.evaluate(TSCAN)
            assets[round(t, 2)] = await pg.evaluate(ASCAN)
        figs = []
        for fc in figure_checks:
            await pg.evaluate(f"window.render({fc['t'] + 0.15})")
            texts = await pg.evaluate(FIGSCAN)
            fc["screen"] = next((x for x in texts if fc["digits"] in x.replace(",", "")), None)
            figs.append(fc)
        await b.close()
    return events, frames, figs, reads, assets


# ------------------------------------------------------------------ figures
def fig_digits(v):
    """what the screen must show for a figure: a price move's |%|, or an amount's value (no thousands separators)"""
    if "pct" in v:
        return f"{abs(v['pct']):.1f}"
    dp = v.get("dp", 0 if float(v["value"]).is_integer() or abs(v["value"]) >= 100 else 1)
    return f"{v['value']:.{dp}f}"


def figure_checks(tl):
    """Every figure with a landing time: what the screen must show, from prices.json / figures."""
    out = []
    for s in tl["shots"]:
        p, at = s["props"], s["at"]
        if s["type"] == "OpeningFigure":
            out.append({"shot": s["type"], "t": at["valueEnd"], "digits": fig_digits(p["value"])})
        if s["type"] == "StatCard" and s.get("in") != "morph":
            out.append({"shot": s["type"], "t": at["in"] + 1.1, "digits": fig_digits(p["value"])})
        if s["type"] == "SearchToChart":
            for k, ser in zip(("bar1End", "bar2End"), p["series"]):
                out.append({"shot": s["type"], "t": at[k], "digits": f"{abs(ser['pct']):.1f}"})
        if s["type"] == "FieldFigure":
            ends = at["valuesEnd"] if isinstance(at["valuesEnd"], list) else [at["valuesEnd"]]
            for st, te in zip(p["steps"], ends):
                out.append({"shot": s["type"], "t": te - 0.1, "digits": fig_digits(st["value"])})   # figures hand over fast here; check as each lands
        if s["type"] == "SplitFigure":
            f = p["total"]; dp = f.get("dp", 0 if float(f["value"]).is_integer() or abs(f["value"]) >= 100 else 1)
            out.append({"shot": s["type"], "t": at["totalEnd"], "digits": f"{f['value']:.{dp}f}"})
        if s["type"] == "NumberStack":
            for r, te in zip(p["rows"], at["valuesEnd"]):
                f = r["value"]; dp = f.get("dp", 0 if float(f["value"]).is_integer() or abs(f["value"]) >= 100 else 1)
                out.append({"shot": s["type"], "t": te, "digits": f"{f['value']:.{dp}f}"})
    return out


def spoken_number(clock, t, window=1.0):
    best = None
    for w in clock.words:
        if re.fullmatch(r"\d[\d,]*(\.\d+)?", w["w"]) and abs(w["end"] - t) <= window:
            if best is None or abs(w["end"] - t) < abs(best["end"] - t):
                best = w
    return best["w"].replace(",", "") if best else None


# ------------------------------------------------------------------ comparison sheet
def frame_at(video, t, w=270, h=480):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(__import__("io").BytesIO(b)).convert("RGB") if b else Image.new("RGB", (w, h), (40, 40, 40))


def shot_mid(tl, i):
    s, nxt = tl["shots"][i], (tl["shots"][i + 1]["at"]["in"] if i + 1 < len(tl["shots"]) else tl["duration"])
    return s["at"]["in"] + 0.6 * (nxt - s["at"]["in"])


def font(px):
    try:
        return ImageFont.truetype(str(FONT), px)
    except OSError:
        return ImageFont.load_default(px)


def comparison_sheet(tl, video, out):
    gtl = json.loads((GOLDEN_REEL / "build/timeline.json").read_text())
    ex = sorted(EXEMPLARS.glob("*/timeline.json"))[-1:] if EXEMPLARS.exists() else []
    etl = json.loads(ex[0].read_text()) if ex else None
    emp4 = ex[0].parent / "reel.mp4" if ex else None
    cols = 3 if etl and emp4.exists() else 2
    W, H, L = 270, 480, 34
    rows = []
    for i, s in enumerate(tl["shots"]):
        want = GOLDEN_TWIN.get(s["type"], s["type"])
        gi = next((k for k, g in enumerate(gtl["shots"]) if g["type"] == want), None)
        cells = [(frame_at(GOLDEN_MP4, shot_mid(gtl, gi)) if gi is not None else Image.new("RGB", (W, H), (40, 40, 40)), f"golden · {want}")]
        if cols == 3:
            ei = next((k for k, g in enumerate(etl["shots"]) if g["type"] == s["type"]), None)
            cells.append((frame_at(emp4, shot_mid(etl, ei)) if ei is not None else Image.new("RGB", (W, H), (40, 40, 40)), f"exemplar · {ex[0].parent.name}"))
        cells.append((frame_at(video, shot_mid(tl, i)), f"this · {s['type']} @{shot_mid(tl, i):.1f}s"))
        rows.append(cells)
    sheet = Image.new("RGB", (cols * W * 2 + 24, math.ceil(len(rows) / 2) * (H + L) + 8), (13, 18, 34))
    d = ImageDraw.Draw(sheet)
    for k, cells in enumerate(rows):
        x0, y0 = (k % 2) * (cols * W + 24), (k // 2) * (H + L)
        for j, (im, lab) in enumerate(cells):
            sheet.paste(im, (x0 + j * W, y0 + L))
            d.text((x0 + j * W + 6, y0 + 8), lab[:34], font=font(14), fill="white")
    sheet.save(out, quality=86)


# ------------------------------------------------------------------ audit
def audit(slug, video=None):
    T = targets()
    reel, tl = compiler.compile_reel(slug)
    clock = compiler.Clock(json.loads((reel / "timings.json").read_text()), json.loads((reel / "shotlist.json").read_text()).get("voiceCut"))
    video = Path(video) if video else reel / "renders" / f"{tl['slug']}.mp4"
    if not video.exists():
        sys.exit(f"✗ {video.relative_to(ROOT)} not found — run engine/render.py {slug} final first")
    print(f"measuring {video.name} …")
    m = ingest.measure(video)
    figs = figure_checks(tl)
    times = sorted(set([round(x * 0.5, 2) for x in range(int(tl["duration"] * 2))]))
    dense = [round(x * 0.1, 2) for x in range(int(tl["duration"] * 10))]
    events, frames, figs, reads, assets = asyncio.run(dom_scan(reel, times, figs, dense))

    rows, ok = [], True

    def check(name, good, observed, target):
        nonlocal ok
        ok &= bool(good)
        rows.append({"check": name, "pass": bool(good), "observed": observed, "target": target})

    check("Camera pan frames", m["pan_frames_pct"] <= T["pan_frames_pct_max"], f"{m['pan_frames_pct']}%", f"≤ {T['pan_frames_pct_max']}% (golden {T['golden']['pan_frames_pct']}%)")
    check("Direction reversals", m["direction_reversals_per_s"] <= T["direction_reversals_per_s_max"], f"{m['direction_reversals_per_s']}/s", f"≤ {T['direction_reversals_per_s_max']}/s (golden {T['golden']['direction_reversals_per_s']})")
    lo, hi = T["mean_motion_range"]
    check("Mean frame-to-frame motion", lo <= m["mean_motion"] <= hi, m["mean_motion"], f"{lo}–{hi} (golden {T['golden']['mean_motion']})")
    # kinetic beats (props.kinetic): a montage that snaps assets under one fixed anchor (Sol launch reference) may cut; the
    # seams between beats stay smooth — a hard cut outside a kinetic beat still fails
    kin = [(x["at"]["in"], (tl["shots"][i + 1]["at"]["in"] if i + 1 < len(tl["shots"]) else tl["duration"]))
           for i, x in enumerate(tl["shots"]) if (x.get("props") or {}).get("kinetic")]
    in_kin = lambda c: any(a - 0.05 <= c <= b + 0.05 for a, b in kin)
    stray = [c for c in m["cut_times_s"] if not in_kin(c)]
    check("Hard cuts", len(stray) <= T["hard_cuts"], f"{len(stray)}{' at ' + ', '.join(map(str, stray)) if stray else ''}" + (f" · {m['hard_cuts'] - len(stray)} inside kinetic beats" if m["hard_cuts"] - len(stray) else ""),
          f"{T['hard_cuts']} outside kinetic beats")
    end = next((s["at"]["in"] for s in tl["shots"] if s["type"] == "EndBrand"), tl["voiceEnd"])
    # subtitle play: an emphasised word landing large (serif) is a content event; plain caption words are not
    keys = [w["at"] for c in tl["captions"] for w in c.get("words", []) if tl.get("captionStyle") == "play" and w.get("k") and not any(ch.isdigit() for ch in w["t"])]
    if tl.get("camera") == "v2" and tl.get("captionStyle") == "play":   # v2 reveals sense groups: each group landing is a visible change
        keys += sorted({w["at"] for c in tl["captions"] for w in c.get("words", [])})
    ev = sorted(set([e for e in events if 0 <= e <= end] + [c["in"] for c in tl["captions"] if c["in"] <= end] + [k for k in keys if k <= end] + [0.0, end]))
    gaps = [(b - a, a) for a, b in zip(ev, ev[1:])]
    g, at = max(gaps)
    check("Longest gap between content events", g <= T["max_gap_between_content_events_s"] + 1e-6, f"{g:.2f}s (from {at:.2f}s)", f"≤ {T['max_gap_between_content_events_s']}s")

    allt = [x for fr in frames.values() for x in fr]
    # subtitle play may set its emphasised word in Instrument Serif italic — captions only, never a shot
    fam = lambda x: x["fam"].split(",")[0].strip("'\" ")
    bad_fam = sorted({fam(x) for x in allt if not (x.get("cap") and fam(x) in T.get("caption_fonts", []))} - set(T["fonts"]))
    used = sorted({fam(x) for x in allt})
    check("Fonts", not bad_fam, ", ".join(bad_fam) or " + ".join(used) + (" (captions)" if len(used) > 1 else " only"), " / ".join(T["fonts"]) + " · captions may add " + " / ".join(T.get("caption_fonts", [])))
    heavy = sorted({(x["w"], x["t"]) for x in allt if x["w"] > T["max_weight"] and len(x["t"]) > 2})
    check("Weights", not heavy, f"max {max([x['w'] for x in allt if len(x['t']) > 2] or [0])}" + (f" — {heavy[0][1]!r} at {heavy[0][0]}" if heavy else ""), f"≤ {T['max_weight']} (no Black/900; ✓-style glyphs exempt)")
    # P16 (editor 2026-11-18: "no letter spacing or caps letters, it's AI slop looking"): sentence case, zero tracking
    sys.path.insert(0, str(Path(__file__).parent))
    from carousel import allcaps
    shout = sorted({x["t"] for x in allt if not x.get("cap") and allcaps(x["t"])})
    tracked = []
    for js in sorted((reel / "shots").glob("*.js")) + sorted((Path(__file__).parent / "runtime/shots").glob("*.js")):
        tracked += [f"{js.name}: {h[:24]}" for h in re.findall(r"letter-spacing:\s*-?\.?\d[^;'\"`]*|toUpperCase\(\)|text-transform:\s*uppercase", js.read_text())
                    if not re.fullmatch(r"letter-spacing:\s*0(?:em|px)?", h.strip())]
    check("Type case", not shout and not tracked, "; ".join([repr(t[:30]) for t in shout[:3]] + tracked[:2]) or "sentence case, letter-spacing 0",
          "no ALL-CAPS words (acronyms/tickers ok), no letter-spacing (PLAYBOOK P16)")
    small = min(allt, key=lambda x: x["px"]) if allt else {"px": 0, "t": ""}
    check("Minimum text size", small["px"] >= T["min_text_px"] - 0.5, f"{small['px']}px ({small['t']!r})", f"≥ {T['min_text_px']}px on screen")
    multi = []
    for t, fr in frames.items():
        disp = sorted({round(x["px"] / 10) for x in fr if x["px"] >= T["display_px"] and x["o"] > 0.95})
        if len(disp) > T["max_display_sizes_per_frame"]:
            multi.append((t, [x["t"] for x in fr if x["px"] >= T["display_px"] and x["o"] > 0.95][:3]))
    check("One display size per frame", not multi, f"{len(multi)} frame(s)" + (f", first {multi[0][0]}s: {multi[0][1]}" if multi else ""), f"≤ {T['max_display_sizes_per_frame']} size ≥ {T['display_px']}px")

    # safe zone at the camera's real scale (varmora-granito-q2: a held zoom pushed cards and figures past x 0–985 and into
    # the caption band — only the critic's eye caught it). Bounding boxes include every transform, so this is what
    # the viewer sees. Shot text (not captions, not the end card) must stay in x 50–907 (20 px grace) and above the caption band
    # (y ≤ 1330); a violation counts only when the same text breaks it on two consecutive samples (not mid-slide).
    sz_l, sz_r, band = T.get("safe_left", 70) - 20, T.get("safe_right_x", 887) + 20, T.get("caption_band_top", 1320) + 10
    end_in = next((x["at"]["in"] for x in tl["shots"] if x["type"] == "EndBrand"), tl["duration"])
    hits, prev = [], set()
    for t in sorted(frames):
        if t >= end_in:
            break
        cur = {(x["t"], "left" if x["x0"] < sz_l else "right" if x["x1"] > sz_r else "band") for x in frames[t]
               if not x["cap"] and "x0" in x and not x["t"].startswith("PREVIEW") and (x["x0"] < sz_l or x["x1"] > sz_r or (x["y1"] > band and x["y0"] < 1500))}
        hits += [(t, a, b) for a, b in cur & prev]
        prev = cur
    if hits:
        print("    safe-zone hits:", sorted({(a, b) for _, a, b in hits})[:12])
    check("Safe zone (camera scale)", not hits, f"{len(hits)} hit(s)" + (f", first {hits[0][0]}s: {hits[0][1]!r} past the {hits[0][2]} edge" if hits else " · all shot text inside x 70–887, above the caption band"),
          "shot text inside the safe zone at the camera's real scale, out of the caption band")

    # text holds (T22, polymarket-india: two BigScreen quote cards read for 1.0 s and 0.8 s before a B-roll photo covered
    # them). Every shot string of ≥ 3 words must stay on screen, uncovered by a full B-roll, for ≥ max(1.2 s, 0.3 s +
    # words / 3.5) in one run. A string that grows into a longer one (typed on) is judged on the longer one.
    full = [(b["at"][0] + 0.15, b["out"]) for b in tl.get("broll", []) if b.get("kind", "full") == "full"]
    seen = {}
    for t in sorted(reads):
        if t >= end_in or any(a_ <= t <= b_ for a_, b_ in full):
            continue
        for x in set(reads[t]):
            if len(re.findall(r"[A-Za-z]{2,}", x)) >= 3:
                seen.setdefault(x, []).append(t)
    flashes = []
    for x, ts in seen.items():
        if any(y != x and y.startswith(x) for y in seen):
            continue
        need = max(T.get("min_text_hold_s", 1.2), 0.3 + len(x.split()) / T.get("read_words_per_s", 3.5))
        runs, a_ = [], ts[0]
        for p_, q_ in zip(ts, ts[1:] + [None]):
            if q_ is None or q_ - p_ > 0.25:
                runs.append((a_, p_ + 0.1)); a_ = q_
        best = max(runs, key=lambda r: r[1] - r[0])
        if best[1] - best[0] + 1e-6 < need and best[1] < end_in - 0.15:
            flashes.append((best[0], x, best[1] - best[0], need))
    flashes.sort()
    check("Text holds long enough to read", not flashes, f"{len(flashes)} flash(es)" + (f", first {flashes[0][0]:.1f}s: {flashes[0][1][:40]!r} {flashes[0][2]:.1f}s < {flashes[0][3]:.1f}s" if flashes else " · every shot line readable"),
          "each shot line of ≥ 3 words uncovered ≥ max(1.2 s, 0.3 s + words/3.5) (T22)")
    if flashes:
        print("    text flashes:", [(round(a, 1), t_[:30], round(d, 1)) for a, t_, d, _ in flashes][:8])

    # one number, one place (V10, fed-fomc-2027-schedule: hero "−12.2%" under the caption "12% since January" read as
    # the same figure twice). While a display-size figure is on screen, the caption carries what follows it, never
    # the figure again — compared on the integer part, so a rounded caption still counts.
    ints = lambda s: {m.split(".")[0] for m in re.findall(r"\d[\d,]*(?:\.\d+)?", s.replace(",", "")) if len(m.split(".")[0]) >= 2}
    dupes = []
    for c in tl["captions"]:
        nums = ints(re.sub(r"[*_^]", "", c["text"]))
        if not nums:
            continue
        for t in sorted(frames):
            if c["in"] <= t <= c.get("out", c["in"] + 1.5):
                hit = next((x["t"] for x in frames[t] if not x["cap"] and x["px"] >= T["display_px"] and x["o"] > 0.5 and nums & ints(x["t"])), None)
                if hit:
                    dupes.append((t, hit, c["text"]))
                    break
    # on-screen word budget (T23, editor 2026-10-30 on alphabet-q3-cash-burn: "too much text along with subtitles … fix how
    # many words can come on screen at once … explanation has to be made from visuals and subtitles"). Shot text = every DOM
    # text that is not the subtitle (name tags included, PREVIEW stamp and end card excluded); a breach counts only when it
    # holds on two consecutive 0.5 s samples (not a cross-dissolve).
    budget = T.get("max_screen_words", 6)
    wmax, wover, prev_over = (0, 0.0), [], False
    for t in sorted(frames):
        if t >= end_in:
            break
        fr = [x for x in frames[t] if not x["cap"] and not x["t"].startswith("PREVIEW")]
        n = sum(x.get("n", len(x["t"].split())) for x in fr)
        if n > wmax[0]:
            wmax = (n, t)
        over = n > budget
        if over and prev_over:
            wover.append((t, n, [x["t"][:24] for x in fr][:4]))
        prev_over = over
    check("On-screen words", not wover, f"max {wmax[0]} at {wmax[1]:.1f}s" + (f" · {len(wover)} sample(s) over, first {wover[0][0]:.1f}s: {wover[0][2]}" if wover else ""),
          f"≤ {budget} shot-text words at once, captions excluded (T23)")
    # ---- assets, kinetic energy, type harmony (editor 2026-10-30 on the Sol launch reference, PLAYBOOK T27–T29)
    end_a = next((x["at"]["in"] for x in tl["shots"] if x["type"] == "EndBrand"), tl["duration"])
    first, runs, prev_set = {}, {}, set()
    for t in sorted(assets):
        if t >= end_a:
            break
        cur = set(assets[t])
        for a_ in cur - prev_set:
            first.setdefault(a_, t)
            runs[a_] = runs.get(a_, 0) + 1
        prev_set = cur
    n_assets, dur_a = len(first), max(1.0, end_a)
    need = max(T.get("assets_min", 12), math.ceil(dur_a / T.get("assets_per_s_div", 4.0)))
    intro = sorted(first.values())
    igap = max([b - a for a, b in zip([0.0] + intro, intro + [end_a])] or [end_a])
    check("Asset count", n_assets >= need and igap <= T.get("new_asset_gap_max_s", 6.0),
          f"{n_assets} distinct · longest wait for a new one {igap:.1f}s", f"≥ {need} distinct assets (img or data-asset), a new one at least every {T.get('new_asset_gap_max_s', 6.0)}s (T27)")
    # pictures and clips at full size (editor 2026-12-01, studio/UPSCALE.md: "Upscale images and use"): every photo/frame/clip the
    # reel shows is ≥ 1080 px on its short side — a small one is upscaled with engine/upscale.py, never shown soft or swapped
    # for another online search (logos, icons and textures exempt)
    tl_txt, small_a = json.dumps(tl), []
    for f_ in sorted((reel / "assets").glob("*")) if (reel / "assets").exists() else []:
        if f_.name not in tl_txt or re.search(r"logo|icon|mark|texture|grain|mask", f_.name, re.I):
            continue
        try:
            if f_.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                from PIL import Image
                with Image.open(f_) as im_:
                    wh = im_.size
            elif f_.suffix.lower() in (".mp4", ".mov", ".webm", ".m4v"):
                import subprocess
                o_ = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(f_)],
                                    capture_output=True, text=True).stdout.strip().split(",")
                wh = (int(o_[0]), int(o_[1]))
            else:
                continue
        except Exception:  # noqa: BLE001
            continue
        if min(wh) < 1080:
            small_a.append(f"{f_.name} {wh[0]}×{wh[1]}")
    check("Picture resolution", not small_a, "; ".join(small_a[:3]) or "every photo and clip ≥ 1080 px short side",
          "≥ 1080 px short side — upscale small ones: python3 engine/upscale.py <file> --min-short 1080 (images and clips, studio/UPSCALE.md)")
    rep_a = max(runs.items(), key=lambda kv: kv[1]) if runs else ("—", 0)
    swaps, kin_rate = 0, []
    for (a, b) in kin:
        ts = [t for t in sorted(assets) if a <= t < b]
        n_ = sum(1 for u, v in zip(ts, ts[1:]) if set(assets[u]) != set(assets[v]))
        swaps += n_
        kin_rate.append((a, b, n_ / max(0.5, b - a)))      # measured snaps per second inside the flagged beat
    kin_s = sum(b - a for a, b in kin)
    check("Kinetic energy", bool(kin) and swaps >= T.get("kinetic_snaps_min", 8) and rep_a[1] >= T.get("repeat_runs_min", 3),
          f"{len(kin)} kinetic beat(s) · {swaps} snaps in {kin_s:.1f}s · most repeated asset {rep_a[0]!r} ×{rep_a[1]}",
          f"≥ 1 kinetic beat, ≥ {T.get('kinetic_snaps_min', 8)} asset snaps, one repeatable asset returning ≥ {T.get('repeat_runs_min', 3)}× (T28)")
    # type ladder: every size on screen (shot type + subtitle) falls on a few steps; sizes within 12% are one step
    sizes = sorted(x["px"] for fr in frames.values() for x in fr if not x["t"].startswith("PREVIEW") and x["px"] >= T["min_text_px"])
    steps = []
    for v in sizes:
        if not steps or v > steps[-1][-1] * 1.12:
            steps.append([v])
        else:
            steps[-1].append(v)
    ladder = [round(statistics.median(x)) for x in steps if len(x) >= 3]
    echo = []
    stop = {"the", "and", "for", "with", "its", "your", "you", "are", "was", "that", "this", "from", "into", "of", "a", "an", "to", "in", "on", "is"}
    wordset = lambda s_: {w for w in re.findall(r"[a-z']{3,}", s_.lower()) if w not in stop}
    for c in tl["captions"]:
        cw = wordset(re.sub(r"[*_^]", "", c["text"]))
        for t in sorted(frames):
            if c["in"] + 0.1 <= t <= c.get("out", c["in"] + 1.5) - 0.1:
                big = [x["t"] for x in frames[t] if not x["cap"] and x["px"] >= T.get("heading_px", 60) and wordset(x["t"]) & cw]
                if big:
                    echo.append((t, big[0], c["text"])); break
    check("Type ladder", len(ladder) <= T.get("type_steps_max", 5) and not echo,
          f"{len(ladder)} size steps {ladder}px" + (f" · echo at {echo[0][0]:.1f}s: heading {echo[0][1]!r} under caption {re.sub(r'[*_^]', '', echo[0][2])!r}" if echo else " · no heading/subtitle echo"),
          f"≤ {T.get('type_steps_max', 5)} size steps across shot type + subtitle; a heading hands off to the subtitle, never repeats it (T29)")
    # ---- editor 2026-10-31 on us-stocks-3-risks: "subtitle appearing is so bad, sometimes 4 words together, sometimes one",
    # "Meta/Nvidia slides do not follow any easy in-out patterns — childish edit", "rather using portion kinetic we are
    # still making videos the older way", "explain with graphics first, then B-roll" (PLAYBOOK T32–T35)
    lens, groups = [], []
    for c in tl["captions"][:-1] if len(tl["captions"]) > 1 else tl["captions"]:   # the CTA line may be short
        ws = c.get("words") or []
        lens.append(len(ws))
        g = []
        for w in ws:
            if g and abs(g[-1][0] - w["at"]) < 1e-6:
                g[-1][1] += 1
            else:
                g.append([w["at"], 1])
        groups += [n for _, n in g]
    lone = sum(1 for n in groups if n == 1)
    off = [n for n in lens if not 2 <= n <= T.get("cue_words_max", 5)]
    check("Subtitle rhythm", not off and lone <= T.get("lone_groups_max", 1) and max(groups or [0]) <= 3,
          f"lines {min(lens or [0])}–{max(lens or [0])} words · reveal groups {min(groups or [0])}–{max(groups or [0])} · {lone} single-word reveal(s)" + (f" · lines off-size: {off[:6]}" if off else ""),
          f"every line 2–{T.get('cue_words_max', 5)} words, revealed 2–3 at a time, ≤ {T.get('lone_groups_max', 1)} single-word reveal (shotlist captions.rhythm \"even\", T33)")
    # eased motion: count the render's single-frame pops (ingest hard_cuts: a frame that jumps ≥ 4× both neighbours) across
    # the WHOLE reel, kinetic beats included — a card that appears by display:none→block is a pop; a snap that is eased in
    # over 4–8 frames is not. Up to 3 are allowed, for deliberate hand-off cuts. Plus a lint for raw-linear lerp(…, P(…)).
    raw, where = 0, []
    for f in sorted((reel / "shots").glob("*.js")) if (reel / "shots").exists() else []:
        for ln_no, ln in enumerate(f.read_text().splitlines(), 1):
            n_ = len(re.findall(r"lerp\((?:[^(),]|\([^()]*\))+,(?:[^(),]|\([^()]*\))+,\s*(?:E\.)?P\(", ln))
            raw += n_
            where += [f"{f.name}:{ln_no}"] * n_
    pops = m["hard_cuts"]
    check("Eased motion", pops <= T.get("pops_max", 3) and raw <= T.get("linear_lerps_max", 2),
          f"{pops} single-frame pop(s){' at ' + ', '.join(map(str, m['cut_times_s'][:6])) if pops else ''} · {raw} linear lerp(…, P(…))" + (f" ({', '.join(where[:3])})" if where else ""),
          f"≤ {T.get('pops_max', 3)} pops (deliberate hand-off cuts only), ≤ {T.get('linear_lerps_max', 2)} linear moves — everything else enters and leaves on a curve (E.eOut / eIO / eBack / E.bez from the reference spec, T32)")
    end_k = next((x["at"]["in"] for x in tl["shots"] if x["type"] == "EndBrand"), tl["duration"])
    # editor 2026-11-10 on nvidia-huang-nasdaq-rebound: "this is again B-roll animations — where is the A-roll kinetic?"
    # Every shot carried props.kinetic, so the flag-based coverage passed a reel with no kinetic grammar on screen. A flagged
    # beat now counts only when the render shows it: assets swapping at ≥ kinetic_snap_rate_min per second (Sol ≈ 2/s).
    rate_min = T.get("kinetic_snap_rate_min", 0.8)
    real = [(a, b) for a, b, r in kin_rate if r >= rate_min]
    fake = [f"{a:.1f}–{b:.1f}s ({r:.1f}/s)" for a, b, r in kin_rate if r < rate_min]
    kin_cover = sum(min(b, end_k) - a for a, b in real if a < end_k) / max(1.0, end_k)
    check("Kinetic coverage", kin_cover >= T.get("kinetic_cover_min", 0.6),
          f"{kin_cover:.0%} of the runtime in measurably kinetic beats ({len(real)}/{len(kin)} flagged beats)" + (f" · flagged but not kinetic on screen: {', '.join(fake[:5])}" if fake else ""),
          f"≥ {int(T.get('kinetic_cover_min', 0.6) * 100)} % in beats that snap ≥ {rate_min} assets/s on screen — the flag alone doesn't count (T34)")
    # ---- A-roll (editor 2026-11-01, reference ig-DfKFK7RJdjl: "what we are making is only B-roll; we still lack the A-roll").
    # A reel lives on ONE continuous A-roll world (props.aroll shots: a canvas with a progress spine + a host travelling it,
    # chapter chips, a caption-headline and a diagram that accumulates); set pieces and photos are B-roll inserts that
    # cut away and come back. Measured: A-roll share of the runtime, the longest-present asset (the through-line), peak
    # assets on screen at once inside the A-roll (builds, not replaces), chapter chips (data-asset "chapter-…").
    arl = [(x["at"]["in"], (tl["shots"][i + 1]["at"]["in"] if i + 1 < len(tl["shots"]) else tl["duration"]))
           for i, x in enumerate(tl["shots"]) if (x.get("props") or {}).get("aroll")]
    a_share = sum(min(b_, end_k) - a_ for a_, b_ in arl if a_ < end_k) / max(1.0, end_k)
    ts_all = [t for t in sorted(assets) if t < end_k]
    pres = {}
    for t in ts_all:
        for a_ in assets[t]:
            pres[a_] = pres.get(a_, 0) + 1
    thru = max(pres.items(), key=lambda kv: kv[1]) if pres else ("—", 0)
    thru_share = thru[1] / max(1, len(ts_all))
    in_arl = lambda t: any(a_ <= t < b_ for a_, b_ in arl)
    peak = max([len(assets[t]) for t in ts_all if in_arl(t)] or [0])
    chapters = sorted({a_ for t in ts_all for a_ in assets[t] if a_.startswith("chapter")})
    check("A-roll spine", a_share >= T.get("aroll_share_min", 0.6) and thru_share >= T.get("throughline_min", 0.6)
          and peak >= T.get("aroll_peak_assets_min", 5) and len(chapters) >= T.get("chapters_min", 3),
          f"A-roll {a_share:.0%} of runtime · through-line {thru[0]!r} on screen {thru_share:.0%} · peak {peak} assets at once in the A-roll · {len(chapters)} chapter chip(s)",
          f"≥ {int(T.get('aroll_share_min', 0.6) * 100)} % on one continuous A-roll world (props.aroll), a through-line asset (spine / host) on screen ≥ {int(T.get('throughline_min', 0.6) * 100)} %, "
          f"the A-roll builds to ≥ {T.get('aroll_peak_assets_min', 5)} assets at once, ≥ {T.get('chapters_min', 3)} chapter chips (data-asset chapter-…) (T37–T38)")
    expl = [(x["at"]["in"], (tl["shots"][i + 1]["at"]["in"] if i + 1 < len(tl["shots"]) else tl["duration"]))
            for i, x in enumerate(tl["shots"]) if (x.get("props") or {}).get("explain")]
    over = [(round(a, 1), round(b, 1)) for a, b in expl for br in tl.get("broll", [])
            if br["at"] and br["at"][0] < b - 0.05 and (br.get("out") or br["at"][-1] + 2) > a + 0.05]
    check("Explain before B-roll", bool(expl) and not over, f"{len(expl)} explainer beat(s)" + (f" · B-roll over the explainer at {over[0]}" if over else " · none covered by B-roll"),
          "≥ 1 explainer graphic (props.explain) that runs uncovered; B-roll only after it has landed (T35)")
    # motion vs reference (reanimate, vendored): only when the shot list declares the beats it borrows (shotlist.motionRef)
    if json.loads((reel / "shotlist.json").read_text()).get("motionRef"):
        import motion_check
        mres = motion_check.check(tl["slug"])
        check("Motion vs reference", mres["pass"], " · ".join(motion_check.line(r) for r in mres["beats"]),
              "each motionRef beat: snap cadence ±0.08 s of the reference, ≥ 70 % of its snap rate, its still read kept (T30)")
    # never name or show the news source (editor 2026-11-01): on-screen text and captions, shot props, source-site assets
    import source_guard
    st = source_guard.terms(tl["slug"])
    seen = sorted({h for fr in frames.values() for x in fr for h in source_guard.find(x["t"], st)})
    src_hits = ([f"on screen: {', '.join(seen)}"] if seen else []) + source_guard.timeline_hits(tl["slug"], st)
    check("Source never shown", not src_hits, " · ".join(src_hits[:3]) or f"none of {st['names'] + st['domains']} on screen or in props",
          "the reel never names or shows its news source — publication, site, byline, headline crops (T36)")
    # the opening hook's words all have a job (editor 2026-11-05, T41–T42): run engine/hook_check.py when an opener is declared
    if json.loads((reel / "shotlist.json").read_text()).get("opener"):
        import hook_check
        hres = hook_check.check(tl["slug"])
        check("Hook text has purpose", hres["pass"], hook_check.line(hres),
              "the company on screen by 1.0 s; every hook word declared in opener.texts with a purpose (company · figure · tension · payoff · context) (T41–T42)")
    check("One number, one place", not dupes, f"{len(dupes)} repeat(s)" + (f", first {dupes[0][0]:.1f}s: hero {dupes[0][1]!r} + caption {re.sub(r'[*_^]', '', dupes[0][2])!r}" if dupes else " · no caption repeats an on-screen hero figure"),
          "while a hero figure shows, the caption continues after it (V10)")

    # freshness (P11): this reel's shot order vs every other reel's — a re-skin of an earlier reel fails
    import difflib
    mine = [x["type"] for x in tl["shots"]]
    based = (json.loads((reel / "shotlist.json").read_text()).get("basedOn") if (reel / "shotlist.json").exists() else None)
    sims = []
    for f in sorted((ROOT / "studio/reels").glob("*/build/timeline.json")):
        other = f.parent.parent.name
        if other in (tl["slug"], based) or other.startswith("_"):
            continue
        sims.append((round(difflib.SequenceMatcher(None, mine, [x["type"] for x in json.loads(f.read_text())["shots"]]).ratio(), 2), other))
    top = max(sims) if sims else (0, "—")
    own = len(tl.get("localShots", []))
    # B-roll share (P10): seconds covered by cutaways (B-roll items, faces lifted from a headline) over the reel's length
    cover = sorted([(b["at"][0], b["out"]) for b in tl.get("broll", [])] +
                   [(min(E_at), min(E_at) + 0.8) for s_ in tl["shots"] if s_["type"] == "HeadlineProof" and (E_at := [x for x in compiler.E_arr(s_["at"].get("faces"))])])
    covered, cur = 0.0, None
    for a_, b_ in cover:
        if cur and a_ <= cur[1]:
            cur = (cur[0], max(cur[1], b_))
        else:
            covered += (cur[1] - cur[0]) if cur else 0
            cur = (a_, b_)
    covered += (cur[1] - cur[0]) if cur else 0
    share = round(100 * covered / tl["duration"])
    lo_b, hi_b = T.get("min_broll_pct", 20), T.get("max_broll_pct", 28)
    # T35 (editor 2026-10-31): "leave the B-roll — graphics more explanatory, once explained then do B-roll". A reel that
    # explains with graphics needs fewer cutaways; the 20 % floor forced decorative photos over the very lines the
    # explainer graphics carry (us-stocks-3-risks). With ≥ 1 explainer beat the floor drops to min_broll_pct_explained.
    if any((x.get("props") or {}).get("explain") for x in tl["shots"]):
        lo_b = T.get("min_broll_pct_explained", 8)
    check("B-roll share", lo_b <= share <= hi_b, f"{share}% ({covered:.1f}s of {tl['duration']}s)", f"{lo_b}–{hi_b}% of the reel in cutaways (vodafone-idea-q2: 31% read as too much; floor {lo_b} % when the reel explains with graphics, T35)")
    imgs = [i for b in tl.get("broll", []) for i in b.get("images", [])]
    dup = sorted({i for i in imgs if imgs.count(i) > 1})
    check("B-roll photos unique", not dup and len(imgs) <= T.get("max_broll_photos", 4), f"{len(imgs)} photo(s)" + (f" · repeated: {', '.join(dup)}" if dup else ""),
          f"≤ {T.get('max_broll_photos', 4)} photos, none twice (T9: a mix, not a slideshow)")
    # asset orientation (crude-oil-sensex-nifty: the BSE tower rendered sideways — an EXIF orientation tag the browser
    # obeys and the contact sheet ignored). Every photo must carry its rotation in the pixels, not in a tag.
    from PIL import Image as _Im
    reel_dir = ROOT / "studio/reels" / tl["slug"]
    tagged = []
    for i in sorted(set(imgs)):
        try:
            o = _Im.open(reel_dir / i).getexif().get(274, 1)
        except Exception:
            continue
        if o != 1:
            tagged.append(f"{i.split('/')[-1]} (tag {o})")
    check("Photo orientation", not tagged, ", ".join(tagged) or f"{len(set(imgs))} photo(s) upright in pixels, no EXIF rotation",
          "no EXIF orientation tag ≠ 1 (re-fetch with engine/assets.py, which bakes it, then check contact.jpg)")
    # camera grammar (T11, editor 2026-10-22: "each image keeps getting in and out … robotic"): studio/CAMERA.md v2 —
    # one zoom direction per shot (phrase steps only creep in, reset under a cut), accents ≤ 4 and ≥ 5 s apart
    mv = tl.get("moves", [])
    st = [m for m in mv if m["kind"] == "step"]
    cuts_ = [x["at"]["in"] for x in tl["shots"]]
    backs = [m["at"] for p_, m in zip(st, st[1:]) if m["lvl"] < p_["lvl"] - 1e-6 and not any(abs(m["at"] - c) < 0.5 for c in cuts_)]
    acc = sorted(m["at"] for m in mv if m["kind"] in ("punch", "pull", "whip"))
    tight = [b - a for a, b in zip(acc, acc[1:]) if b - a < 5]
    okcam = tl.get("camera") == "v2" and not backs and len(acc) <= 4 and not tight
    check("Camera grammar", okcam, f"{'v2' if tl.get('camera') == 'v2' else 'v1 (set shotlist.camera: \"v2\")'} · {len(acc)} accent(s)" + (f" · zoom-outs mid-shot at {', '.join(f'{x:.1f}s' for x in backs)}" if backs else "") + (" · accents < 5 s apart" if tight else ""),
          "camera v2: one zoom direction per shot, ≤ 4 accents ≥ 5 s apart (studio/CAMERA.md)")
    # subtitle cadence (T12: word-by-word reveal "gives a nausea"): distinct reveal moments per second of voice
    if tl.get("captionStyle") == "play" and caps_ if (caps_ := tl.get("captions", [])) else False:
        reveals = len({round(w["at"], 2) for c in caps_ for w in c.get("words", [])})
        rate = reveals / max(1.0, tl["voiceEnd"])
        check("Subtitle cadence", rate <= T.get("max_reveals_per_s", 1.6), f"{rate:.2f} reveals/s ({reveals} over {tl['voiceEnd']:.1f}s)",
              f"≤ {T.get('max_reveals_per_s', 1.6)} reveals/s — sense groups, not word by word (T12)")
    # hook (T16, studio/HOOKS.md): frame 0 already moving (a stage move from ≤ 0.4 s, or the first shot's figure
    # counting from ≤ 0.4 s), and a pattern interrupt — a shot change, a B-roll start or a B-roll cut back — between 2.5 and 5 s
    first = tl["shots"][0]["at"] if tl["shots"] else {}
    moving = any(m["kind"] != "step" and m["at"] <= 0.4 for m in mv) or any(isinstance(v, (int, float)) and k != "in" and v <= 0.4 for k, v in first.items())
    if not moving:                         # a shot's own camera keys or a line drawing from frame 0: measure the pixels
        mp4 = ROOT / "studio/reels" / tl["slug"] / "renders" / f"{tl['slug']}.mp4"
        def gray(ts):
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ts), "-i", str(mp4), "-frames:v", "1", "-vf", "scale=108:192,format=gray",
                                  "-f", "rawvideo", "-"], capture_output=True).stdout
            return np.frombuffer(raw, np.uint8).astype(float) if len(raw) == 108 * 192 else None
        if mp4.exists():
            a_, b_ = gray(0.04), gray(0.4)
            moving = a_ is not None and b_ is not None and float(np.abs(a_ - b_).mean()) > 1.2
    inter = [x for x in [s_["at"]["in"] for s_ in tl["shots"][1:]] + [t for b in tl.get("broll", []) for t in list(b["at"]) + [b.get("out")] if t is not None] if 2.5 <= x <= 5.0]
    check("Hook", moving and bool(inter), ("moving from frame 0" if moving else "static open") + " · " + (f"re-hook at {min(inter):.2f}s" if inter else "no cut/B-roll in 2.5–5 s"),
          "frame 0 in motion (move or count ≤ 0.4 s) + a pattern interrupt at 2.5–5 s (T16)")
    # signature shot (T9, editor 2026-10-22): the reel's own signature returns — ≥2 appearances, not back to back, 4–9 s in all
    sig = tl.get("signature")
    sig = sig.get("id") if isinstance(sig, dict) else sig
    ins_ = [x["at"]["in"] for x in tl["shots"]] + [tl["duration"]]
    hits = [k for k, x in enumerate(tl["shots"]) if sig and (x["type"] == sig or (x.get("props") or {}).get("texture") == sig)]
    sig_s = sum(ins_[k + 1] - ins_[k] for k in hits)
    apart = all(b - a > 1 for a, b in zip(hits, hits[1:]))
    check("Signature returns", bool(sig) and len(hits) >= 2 and apart and T.get("signature_min_s", 4) <= sig_s <= T.get("signature_max_s", 9),
          f"{sig or 'no shotlist.signature'} · {len(hits)} appearance(s) · {sig_s:.1f}s" + ("" if apart else " · back to back"),
          f"shotlist.signature shown ≥ 2× (not adjacent), {T.get('signature_min_s', 4)}–{T.get('signature_max_s', 9)}s in all")
    # signature subtitle (T10): the reel's own caption style (E.capStyle in shots/) carries most cues; zig-zag chips at most once
    caps_ = tl.get("captions", [])
    if tl.get("captionStyle") == "play" and caps_:
        own_c = sum(c.get("style") not in compiler.CAP_STYLES for c in caps_) / len(caps_)
        chips = sum(c.get("style") == "chips" for c in caps_)
        check("Signature subtitle", own_c >= T.get("min_own_caption_share", 0.6) and chips <= 1, f"{own_c:.0%} of cues in the reel's own caption style · chips ×{chips}",
              f"≥ {T.get('min_own_caption_share', 0.6):.0%} of cues in a reel-own E.capStyle, chips ≤ 1")
    # novelty (P13): ≥1 device this studio has never shown, backed by the reel's own code; and no texture/background
    # repeated from the previous reel (the editor: "20 reels from the same studio, each with its own new thing")
    led_p = ROOT / "studio/novelty.json"
    led = json.loads(led_p.read_text()) if led_p.exists() else {"devices": []}
    taken = {d["id"]: d["reel"] for d in led["devices"]}
    nov = [n for n in tl.get("novelty", []) if taken.get(n.get("id"), tl["slug"]) == tl["slug"]]
    backed = bool(tl.get("localFiles"))
    check("Novelty", bool(nov) and backed, (", ".join(n["id"] for n in nov) or "none declared") + ("" if backed else " · no reel-own code"),
          "≥ 1 new device in shotlist.novelty, not in studio/novelty.json, built in this reel's shots/")
    def textures(t):
        out = {s_["props"].get("texture", "chip") for s_ in t["shots"] if s_["type"] in ("FieldFigure", "InsideObject")}
        return out | ({"bg:" + t["background"]} if t.get("background") else set())
    others = sorted((f for f in (ROOT / "studio/reels").glob("*/build/timeline.json") if f.parent.parent.name not in (tl["slug"], based) and not f.parent.parent.name.startswith("_")), key=lambda f: f.stat().st_mtime)
    prev = json.loads(others[-1].read_text()) if others else None
    rep = sorted(textures(tl) & textures(prev)) if prev else []
    check("No repeat from the last reel", not rep, ", ".join(rep) + f" also in {prev['slug']}" if rep else f"textures/background differ from {prev['slug'] if prev else '—'}", "no texture or background reused from the previous reel")
    if nov and backed:                                   # record this reel's devices in the ledger
        led["devices"] = [d for d in led["devices"] if d["reel"] != tl["slug"] or d["id"] in taken and taken[d["id"]] != tl["slug"]] + \
            [{"id": n["id"], "kind": n.get("kind", "shot"), "reel": tl["slug"], "what": n.get("what", "")} for n in nov]
        led_p.write_text(json.dumps(led, indent=1, ensure_ascii=False) + "\n")
    # Netflix vs Discovery (T17, studio/NETFLIX.md — editor 2026-10-23: "the beige background is similar to last time …
    # it didn't look like Netflix vs Discovery"). Measured on the rendered frames, 1 per second, 108×192:
    #   flat  = share of the frame within ±14 of its median colour (a canvas with cards floating on it)
    #   depth = p10–p90 luminance spread (deep shadow + light, not evenly lit)
    #   sat   = mean saturation (a graded palette, not paper)
    #   cinema = depth/90 + sat/0.45 + (1 − share of seconds that are > 55 % flat) — calibrated on the editor's verdicts:
    #   bajaj 3.2 · spacex 2.3 · crude 2.3 vs ai-credit-spreads (beige) 1.4 · jio-ipo ("discovery mode") 1.1
    def cine(path, t0=None, t1=None):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", "fps=1,scale=108:192", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        F = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108, 3).astype(float)[:, 8:]
        if t0 is not None:
            F = F[int(t0):max(int(t0) + 1, int(t1))]
        if not len(F):
            return None
        flat = np.array([(np.abs(f - np.median(f.reshape(-1, 3), 0)).max(2) < 14).mean() for f in F])
        L = F @ [0.299, 0.587, 0.114]
        depth = float(np.mean([np.percentile(x, 90) - np.percentile(x, 10) for x in L]))
        sat = float(np.mean((F.max(3) - F.min(3)) / (F.max(3) + 1e-3)))
        slide = float((flat > 0.55).mean())
        px = F.reshape(-1, 3) / 255; mx, mn = px.max(1), px.min(1); dd = mx - mn + 1e-6; r_, g_, b_ = px.T
        hue = np.where(mx == r_, ((g_ - b_) / dd) % 6, np.where(mx == g_, (b_ - r_) / dd + 2, (r_ - g_) / dd + 4)) / 6
        hh = np.histogram(hue, bins=12, range=(0, 1), weights=dd * mx)[0]
        return {"depth": depth, "sat": sat, "slide": slide, "cinema": depth / 90 + sat / 0.45 + (1 - slide), "col": F.reshape(-1, 3).mean(0),
                "hue": hh / max(hh.sum(), 1e-9), "lum": float(L.mean())}
    mp4_ = ROOT / "studio/reels" / tl["slug"] / "renders" / f"{tl['slug']}.mp4"
    cm = cine(mp4_) if mp4_.exists() else None
    if cm:
        check("Cinematic (Netflix, not Discovery)", cm["cinema"] >= T.get("min_cinema", 1.75) and cm["slide"] <= T.get("max_slide_share", 0.5),
              f"cinema {cm['cinema']:.2f} · depth {cm['depth']:.0f} · colour {cm['sat']:.2f} · {cm['slide']:.0%} of seconds are a flat canvas with cards",
              f"cinema ≥ {T.get('min_cinema', 1.75)} and ≤ {T.get('max_slide_share', 0.5):.0%} slide-like seconds (studio/NETFLIX.md)")
        prev3 = []
        for f in others[-3:]:
            m4 = f.parent.parent / "renders" / f"{f.parent.parent.name}.mp4"
            if m4.exists() and m4.stat().st_size > 10000:
                c3 = cine(m4)
                if c3:
                    # two dark reels share a near-black mean whatever their light: compare their hue mix instead
                    dark2 = cm["lum"] < 100 and c3["lum"] < 100
                    hd = float(1 - np.minimum(c3["hue"], cm["hue"]).sum())
                    prev3.append((f.parent.parent.name, float(np.linalg.norm(c3["col"] - cm["col"])), hd, dark2))
        same = [x for x in prev3 if (x[2] < T.get("min_hue_distance", 0.35) if x[3] else x[1] < T.get("min_ground_distance", 25))]
        check("Look differs from the last 3 reels", not same, ", ".join(f"{n} " + (f"hue {h:.2f}" if dk else f"Δ{d:.0f}") for n, d, h, dk in prev3) or "no earlier renders",
              f"each of the last 3 reels: mean colour Δ ≥ {T.get('min_ground_distance', 25)}, or for two dark reels a hue-mix distance ≥ {T.get('min_hue_distance', 0.35)} (beige after beige, or red-noir after red-noir, reads as one reel)")
        sg = tl.get("signature")
        sg = sg.get("id") if isinstance(sg, dict) else sg
        hs = [k for k, x in enumerate(tl["shots"]) if sg and (x["type"] == sg or (x.get("props") or {}).get("texture") == sg)]
        if hs:
            ins2 = [x["at"]["in"] for x in tl["shots"]] + [tl["duration"]]
            sc_ = [cine(mp4_, ins2[k] + 0.4, ins2[k + 1]) for k in hs]
            sc_ = [x for x in sc_ if x]
            sv = float(np.mean([x["cinema"] for x in sc_])) if sc_ else 0
            check("Signature is a set piece", sv >= T.get("min_signature_cinema", 2.2), f"signature cinema {sv:.2f} (reel {cm['cinema']:.2f})",
                  f"the signature's own frames score ≥ {T.get('min_signature_cinema', 2.2)} — a full-frame world with depth, not a diagram on paper")
    # creativity stagnation: how much of the reel is the studio's stock cards vs shots written for it, and which
    # stock cards keep coming back reel after reel (HeadlineProof / EndBrand are house staples and don't count)
    loc = set(tl.get("localShots", []))
    ins = [x["at"]["in"] for x in tl["shots"]] + [tl["duration"]]
    own_share = sum(ins[k + 1] - ins[k] for k, x in enumerate(tl["shots"]) if x["type"] in loc) / tl["duration"]
    STAPLE = {"HeadlineProof", "EndBrand"}
    recent = [json.loads(f.read_text()) for f in others[-3:]]
    mine_lib = {x["type"] for x in tl["shots"] if x["type"] not in loc and x["type"] not in STAPLE}
    stale = sorted(ty for ty in mine_lib if sum(ty in {y["type"] for y in r["shots"]} for r in recent) >= 2)
    okc = own_share >= T.get("min_own_share", 0.35) and len(stale) <= T.get("max_stale_cards", 2)
    check("Creativity (no stagnation)", okc, f"{own_share:.0%} of the runtime in shots written for this reel · stale cards: {', '.join(stale) or 'none'}",
          f"≥ {T.get('min_own_share', 0.35):.0%} own shots, ≤ {T.get('max_stale_cards', 2)} stock cards that ran in 2 of the last 3 reels")
    check("Freshness", top[0] <= T.get("max_sequence_similarity", 0.6), f"closest {top[1]} {top[0]} · {own} reel-own shot(s) · {len(tl.get('broll', []))} B-roll cutaway(s)", f"shot order ≤ {T.get('max_sequence_similarity', 0.6)} similar to any other reel")

    fig_rows = []
    for f in figs:
        sp = spoken_number(clock, f["t"])
        good = f["screen"] is not None and (sp is None or abs(float(sp) - float(f["digits"])) < 1e-9)
        fig_rows.append(f"{f['shot']} @{f['t']:.2f}s: screen {f['screen']!r} · data {f['digits']} · spoken {sp or '(not digits — check by ear)'}{'' if good else '  ✗'}")
        ok &= good
    rows.append({"check": "Figures = prices.json, spoken = screen", "pass": all('✗' not in r for r in fig_rows), "observed": f"{len(figs)} figures", "target": "all match", "detail": fig_rows})
    over = round(tl["duration"] - tl["voiceEnd"], 2)
    check("Length", over <= T["length_over_voice_max_s"] + 1e-6 and abs(m["duration_s"] - tl["duration"]) < 0.1, f"{tl['duration']}s (voice end + {over}s; video {m['duration_s']}s)", f"voice end + ≤ {T['length_over_voice_max_s']}s")

    out = reel / "audit"
    out.mkdir(exist_ok=True)
    comparison_sheet(tl, video, out / "style-sheet.jpg")
    rows.append({"check": "Visual comparison", "pass": None, "observed": "audit/style-sheet.jpg", "target": "critic judges: same material? same calm? one subject?"})
    res = {"slug": tl["slug"], "pass": bool(ok), "targets": T["source"], "checks": rows, "metrics": {k: v for k, v in m.items() if k != "per_second"}}
    (out / "style.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    lines = [f"STYLE AUDIT · {tl['slug']} · targets: {T['source']}",
             f"· Look: theme {tl.get('theme', {}).get('name', 'launch')} · captions {tl.get('captionStyle', 'plain')} · {len(tl.get('moves', []))} camera move(s) · {len(tl.get('ghosts', []))} ghost word(s)"]
    for r in rows:
        mark = "·" if r["pass"] is None else "✓" if r["pass"] else "✗"
        lines.append(f"{mark} {r['check']}: {r['observed']}  (target {r['target']})")
        lines += [f"    {d}" for d in r.get("detail", [])]
    nfail = sum(1 for r in rows if r["pass"] is False)
    lines.append("PASS — machine checks clean; the critic judges the sheet" if ok else f"FAIL — {nfail} check(s)")
    (out / "style.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return ok


def calibrate():
    """Refit targets from published exemplars: mean ± 2σ, never looser than the hard limits."""
    T = targets()
    ms = [json.loads(p.read_text()) for p in sorted(EXEMPLARS.glob("*/metrics.json"))] if EXEMPLARS.exists() else []
    if len(ms) < 3:
        print(f"only {len(ms)} exemplar(s) — need 3; targets unchanged ({T['source']})")
        return
    def fit(k):
        v = [m[k] for m in ms]
        return statistics.mean(v), (statistics.stdev(v) if len(v) > 1 else 0)
    mp, sp = fit("pan_frames_pct"); mr, sr = fit("direction_reversals_per_s"); mm, sm = fit("mean_motion")
    T.update({"source": f"studio/exemplars (n={len(ms)}), clipped to hard limits",
              "pan_frames_pct_max": round(min(HARD["pan_frames_pct_max"], mp + 2 * sp), 1),
              "direction_reversals_per_s_max": round(min(HARD["direction_reversals_per_s_max"], mr + 2 * sr), 2),
              "mean_motion_range": [round(max(HARD["mean_motion_range"][0], mm - 2 * sm), 2), round(min(HARD["mean_motion_range"][1], mm + 2 * sm), 2)]})
    TARGETS.write_text(json.dumps(T, indent=1) + "\n")
    print(json.dumps({k: T[k] for k in ("source", "pan_frames_pct_max", "direction_reversals_per_s_max", "mean_motion_range")}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--video")
    ap.add_argument("--calibrate", action="store_true")
    a = ap.parse_args()
    if a.calibrate:
        return calibrate()
    if not a.slug:
        sys.exit(__doc__)
    sys.exit(0 if audit(a.slug, a.video) else 1)


if __name__ == "__main__":
    main()
