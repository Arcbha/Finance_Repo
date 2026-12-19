#!/usr/bin/env python3
"""Screenshot a carousel's build/slides.html sections to build/slide-N.png.

Usage: python3 tools/render_slides.py postmarket-2026-12-11 [--only 2,3]
Original tooling for The Rupee Magazine; each <section class="page" id="sN">
is captured at 1080x1350 and written to studio/carousels/<slug>/build/.
Staged here for slides 2-5; pass --only 6,7,8 later once those pages exist.
"""
import sys, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit("usage: render_slides.py <slug> [--only 2,3]")
    slug = args[0]
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only"):
            only = {int(x) for x in a.split("=", 1)[-1].split(",") if x}
    build = ROOT / "studio/carousels" / slug / "build"
    src = build / "slides.html"
    if not src.exists():
        sys.exit(f"missing {src}")
    nums = only or [2, 3, 4, 5]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        pg.goto(src.as_uri())
        pg.evaluate("document.fonts.ready")
        for img in pg.query_selector_all("img"):
            img.evaluate("(el) => el.decode ? el.decode().catch(()=>{}) : 1")
        pg.wait_for_timeout(400)
        for n in nums:
            el = pg.query_selector(f"#s{n}")
            if not el:
                print(f"skip s{n}: no section")
                continue
            out = build / f"slide-{n}.png"
            el.screenshot(path=str(out))
            print(f"wrote {out.relative_to(ROOT)}")
        b.close()


if __name__ == "__main__":
    main()
