#!/usr/bin/env python3
"""Render this post's bespoke slide stills: one PNG per <section id="sN"> in build/slides.html.

usage:
  python3 studio/carousels/midday-2026-12-10/tools/render_slides.py            # write build/slide-N.png
  python3 studio/carousels/midday-2026-12-10/tools/render_slides.py measure    # print block rects + overflow

The page is plain HTML/CSS at exactly 1080x1350 per section; Playwright screenshots each
section element at 2x so the engine can downsample to 1080x1350 (4:5).
"""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

SLUG = "midday-2026-12-10"
ROOT = Path(__file__).resolve().parents[4]
HERE = ROOT / "studio" / "carousels" / SLUG
HTML = HERE / "build" / "slides.html"
OUT = HERE / "build"
W, H, DSF = 1080, 1350, 2


def measure(page, ids):
    js = """(ids) => ids.map(id => {
      const s = document.getElementById(id);
      const box = s.getBoundingClientRect();
      const out = {id, boxes: []};
      s.querySelectorAll('[data-m]').forEach(e => {
        const r = e.getBoundingClientRect();
        const cs = getComputedStyle(e);
        out.boxes.push({name: e.dataset.m, x: Math.round(r.x), y: Math.round(r.y - box.y),
                        w: Math.round(r.width), h: Math.round(r.height),
                        over: e.scrollWidth - e.clientWidth, txt: (e.innerText||'').slice(0, 40)});
      });
      return out;
    })"""
    return page.evaluate(js, ids)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "render"
    with sync_playwright() as p:
        import glob; b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
        page = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=DSF)
        page.goto(HTML.as_uri())
        page.wait_for_timeout(600)
        try:
            page.evaluate("document.fonts.ready")
        except Exception:
            pass
        page.wait_for_timeout(400)
        ids = page.evaluate("Array.from(document.querySelectorAll('section[id^=s]')).map(s=>s.id)")
        if mode == "measure":
            print(json.dumps(measure(page, ids), indent=0))
        else:
            for sid in ids:
                el = page.query_selector(f"#{sid}")
                fn = OUT / f"slide-{sid[1:]}.png"
                el.screenshot(path=str(fn))
                print("wrote", fn.relative_to(ROOT))
        b.close()


if __name__ == "__main__":
    main()
