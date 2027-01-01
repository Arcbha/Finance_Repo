#!/usr/bin/env python3
"""engine/autofix.py <slug> [--no-audit] — the engine fixes the mechanical gates itself, then audits once.

Why (2026-12-17): the 2026-12-16 fix stages were workers looping render → audit → edit on gates a rule can settle (header contrast,
spacing, paragraphs, text over the picture, the follow footer): 1,606 calls, $2.53. Run this after the first render and before
any fix stage; it never touches words, facts or art, only layout and the colorist's approved inks:
  · Header contrast (pixels) / Text contrast on the chrome → chromeColors = the approved ink that reads best on the real pixels
    of that slide's header band and footer (engine-composed slides already sit on their own ground)
  · Spacing · Paragraphs · Text on clear ground · Picture sandwich · Header band · Whitespace on an engine-composed slide → that
    slide is recomposed full-width (`composition: "top"`: picture zone above, text on its solid ground below; its `layout` name
    is kept for rotation)
  · Follow accent / Follow visible on slide 3 → recomposed (the engine's follow footer: tag size, bottom quarter, approved accent)
Then: engine/compose.py for the touched slides, engine/carousel.py once, and only the gates still failing (audit_digest) — the
work list for ONE batched fix stage (words · art · editorial), never a gate-by-gate loop.
Nothing here is a cap or a stop: it only removes work.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import compose  # noqa: E402
from slide_fields import chrome_boxes  # noqa: E402

LAYOUT_GATES = ("Spacing", "Paragraphs", "Text on clear ground", "Picture sandwich", "Header band", "Whitespace", "Text fits its box",
                "Safe area")
FOLLOW_GATES = ("Follow accent", "Follow visible")


def failing(d):
    f = d / "audit.txt"
    out = {}
    if f.is_file():
        for line in f.read_text().splitlines():
            if line.startswith("✗"):
                name = line[1:].split(" · ")[0].strip()
                out[name] = line
    return out


def slides_in(line):
    """slide numbers a failing gate's line names: "slide 3: …", "slides 2, 5", or "2 “The Rupee…” …; 6 …" (header contrast)"""
    seen = line.split(" · want ")[0]
    nums = {int(x) for x in re.findall(r"slides? (\d+)", seen)}
    nums |= {int(x) for x in re.findall(r"(?:^|; |· )(\d{1,2}) “", seen)}
    nums |= {int(x) for x in re.findall(r"(?:^|[ ,;·])(\d{1,2}):", seen) if int(x) <= 12} if "slide" in seen else set()
    return sorted(nums)


def band_pixels(d, n, box):
    """the rendered slide's pixels inside box (x0, y0, x1, y1) as an RGB array"""
    import numpy as np
    from PIL import Image
    x0, y0, x1, y1 = box
    f = d / "out" / f"{n:02d}.png"
    if f.exists():
        frames = [Image.open(f)]
    else:          # a video slide (the cover loop): the band over its first, middle and last frames, the words sit on all of them
        v = d / "out" / f"{n:02d}.mp4"
        if not v.exists():
            return None
        import tempfile
        frames = []
        with tempfile.TemporaryDirectory() as t:
            dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                                 capture_output=True, text=True).stdout.strip()
            dur = float(dur) if dur else 0.0
            for i, at in enumerate((0.0, dur / 2, max(0.0, dur - 0.2))):
                png = Path(t) / f"{i}.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.2f}", "-i", str(v), "-frames:v", "1", str(png)],
                               capture_output=True)
                if png.exists():
                    frames.append(Image.open(png).convert("RGB").copy())
        if not frames:
            return None
    return np.concatenate([np.asarray(im.convert("RGB").resize((1080, 1350)))[y0:y1, x0:x1].reshape(-1, 3) for im in frames])


def around(d, n, box, pad=14):
    """the rendered pixels round the words in box, without the words themselves: the same ring gate "Header contrast (pixels)" reads"""
    import numpy as np
    x0, y0, x1, y1 = box
    px = band_pixels(d, n, box)
    if px is None:
        return None
    ring = np.ones((y1 - y0, x1 - x0), bool)
    ring[pad:-pad, pad:-pad] = False
    return px.reshape(-1, y1 - y0, x1 - x0, 3)[:, ring].reshape(-1, 3)


def best_ink(pixels, pool):
    """the approved ink with the best 10th-percentile contrast against these pixels, and the approved hex nearest their median"""
    import numpy as np

    def lin(a):
        a = a / 255.0
        return np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    L = lin(pixels.astype(float)) @ np.array([0.2126, 0.7152, 0.0722])
    best, score = None, -1
    for c in pool:
        lt = float(lin(np.array(compose.rgb(c), dtype=float)) @ np.array([0.2126, 0.7152, 0.0722]))
        r10 = float(np.percentile((np.maximum(lt, L) + 0.05) / (np.minimum(lt, L) + 0.05), 10))
        if r10 > score:
            best, score = c, r10
    med = np.median(pixels, axis=0)
    far = lambda c: compose.delta_e("#%02X%02X%02X" % tuple(int(v) for v in med), c)  # noqa: E731
    honest = sorted(pool, key=far)
    # a ground that describes the pixels AND reads with the ink, as slide_fields.fill_chrome picks it: the nearest alone was a dark green beside a
    # black "Swipe →" on pink, and the repair was taken back for the contrast it declared (E-730)
    near = next((c for c in honest if far(c) <= 30 and compose.contrast(best, c) >= 4.5), honest[0])
    return best, near, score


def lower_cover(slug):
    """the cover's page built again with its picture below the wordmark, when that is what fails and there is room. E-519 does
    it where a cover is first set; a post whose cover stood already went straight to the render and stopped there (midday-2026-12-25-v2)
    → was it moved?"""
    import cover_build
    d = ROOT / "studio/posters" / f"{slug}-cover"
    if not ((d / "cover-spec.json").is_file() and (d / "poster.json").is_file() and (d / "poster.html").is_file()):
        return False
    pick = json.loads((d / "poster.json").read_text()).get("chosenOption")
    was = (d / "poster.html").read_text()
    if not pick or not cover_build.can_lower(slug, pick):
        return False
    r = subprocess.run([sys.executable, str(ROOT / "engine/cover_build.py"), "finish", slug, pick, "--force"], cwd=ROOT, capture_output=True, text=True)
    return r.returncode == 0 and (d / "poster.html").read_text() != was


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--no-audit", action="store_true")
    a = ap.parse_args()
    d = ROOT / "studio/carousels" / a.slug
    cj = d / "carousel.json"
    spec = json.loads(cj.read_text())
    S, N = spec["slides"], len(spec["slides"])
    color = json.loads((d / "color.json").read_text())
    pool = compose.approved(color)
    bad = failing(d)
    if not bad:
        print("no audit.txt failures to fix (run engine/carousel.py first)")
    done, recompose = [], set()

    for gate in [g for g in bad if g.startswith(("Header contrast", "Text contrast"))]:
        for n in slides_in(bad[gate]) or []:
            if not 1 <= n <= N:      # the cover too (2026-12-18: premarket's slide-1 wordmark read 1.2:1 and nothing fixed it)
                continue
            s = S[n - 1]
            if compose.composable(s, n, N) and not (d / "build" / f"custom-{n}.html").exists():
                recompose.add(n)
                continue
            top, foot = band_pixels(d, n, (40, 40, 700, 124)), band_pixels(d, n, (40, 1240, 1040, 1320))
            if n == 1 and top is not None:                         # a picture differs from place to place: measure where the words stand (E-467)
                top, foot = around(d, n, chrome_boxes(s)["wm"]), around(d, n, chrome_boxes(s)["swipe"])
            if top is None:
                continue
            wm, wm_bg, score = best_ink(top, pool)
            if n == 1:
                cj.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")      # the cover's step reads and writes this file: what is mended so far stays
            if n == 1 and lower_cover(a.slug):                       # no ink reads on a head: the picture goes down, the ink is chosen on it
                done.append("slide 1: the picture stood under the wordmark, moved down")
                S[:] = json.loads(cj.read_text())["slides"]
                s = S[0]
                top, foot = around(d, n, chrome_boxes(s)["wm"]), around(d, n, chrome_boxes(s)["swipe"])
                wm, wm_bg, score = best_ink(top, pool)
            sw, sw_bg, seen = best_ink(foot, pool) if foot is not None else (wm, wm_bg, 0)
            if n == 1 and foot is not None and seen < 3.2:           # no ink reads on a busy foot, and a box there is refused (E-092): the
                s["swipe"] = False                                # picture goes without the cue (E-399)
            s["chromeColors"] = {"wm": wm, "brand": wm, "swipe": sw, "wmBg": wm_bg, "swipeBg": sw_bg}
            s.pop("chromeInk", None)
            done.append(f"slide {n}: chrome ink {wm} on the header band ({score:.1f}:1), footer {sw if s.get('swipe') is not False else 'left off: no ink reads on the picture there'}")

    for gate in [g for g in bad if g.startswith(LAYOUT_GATES + FOLLOW_GATES)]:
        nums = slides_in(bad[gate]) or ([3] if gate.startswith(FOLLOW_GATES) else [])
        for n in nums:
            if 1 < n <= N and compose.composable(S[n - 1], n, N) and not (d / "build" / f"custom-{n}.html").exists():
                if not gate.startswith(FOLLOW_GATES) and S[n - 1].get("composition") != "top":
                    S[n - 1]["composition"] = "top"
                    done.append(f"slide {n}: recomposed full-width for {gate}")
                recompose.add(n)

    cj.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    if recompose:
        r = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), a.slug, "--slides", ",".join(map(str, sorted(recompose)))],
                           cwd=ROOT, capture_output=True, text=True)
        done.append(f"recomposed slides {','.join(map(str, sorted(recompose)))}" + ("" if r.returncode == 0 else f" (compose failed: {r.stderr[-300:]})"))
    print("\n".join(done) or "nothing mechanical to fix")
    if a.no_audit:
        return
    f = d / "audit.txt"
    before = f.stat().st_mtime if f.exists() else 0
    r = subprocess.run([sys.executable, str(ROOT / "engine/carousel.py"), a.slug, "--no-preview"], cwd=ROOT, capture_output=True, text=True)
    if "Traceback (most recent call last)" in (r.stderr or "") or not f.exists() or f.stat().st_mtime <= before:
        last = ([l for l in (r.stderr or "").strip().splitlines() if l.strip()] or [f"exit {r.returncode}"])[-1]
        print(f"AUDIT FAILED: the audit did not finish ({last[:200]}) — its gate list is stale")
        sys.exit(1)
    left = failing(d)
    mech = [g for g in left if g.startswith(("Header contrast",) + LAYOUT_GATES + FOLLOW_GATES)]
    print(f"after autofix: {len(left)} failing gate(s)" + (f" · still mechanical: {', '.join(mech)} → a layout stage" if mech else ""))
    subprocess.run([sys.executable, str(ROOT / "engine/audit_digest.py"), a.slug], cwd=ROOT)


if __name__ == "__main__":
    main()
