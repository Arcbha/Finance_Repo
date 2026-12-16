#!/usr/bin/env python3
"""Shoot build/slides.html sections #s2..#s8 to build/slide-N.png (1080×1350) with the page's own --g tokens."""
import glob, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
POST = ROOT / "studio/carousels/premarket-2026-12-16"
sys.path.insert(0, str(ROOT / "engine"))
from spacing import serve  # noqa: E402

srv = serve()
base = f"http://127.0.0.1:{srv.server_address[1]}/"
rel = "studio/carousels/premarket-2026-12-16/build/slides.html"
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto(base + rel)
    pg.evaluate("async () => { await document.fonts.ready; }")
    for n in range(2, 8):
        pg.evaluate("""(n) => { document.querySelectorAll('section.page').forEach(e => { e.hidden = e.id !== 's' + n; });
                      window.scrollTo(0, 0); }""", n)
        pg.wait_for_timeout(120)
        el = pg.query_selector(f"#s{n}")
        out = POST / f"build/slide-{n}.png"
        el.screenshot(path=str(out))
        print("wrote", out.relative_to(ROOT))
    b.close()
