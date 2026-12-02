"""Renders build/slide-N.html (own pages for midday-2026-12-02) to build/slide-N.png at 2x (2160x2700).
Usage: python3 studio/carousels/midday-2026-12-02/tools/render_slides.py 4 5 6   (no args = 2..8)"""
import functools, glob, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
D = Path(__file__).resolve().parents[1]
nums = [int(a) for a in sys.argv[1:]] or list(range(2, 9))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}/"
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    for n in nums:
        pg.goto(base + f"studio/carousels/midday-2026-12-02/build/slide-{n}.html")
        pg.wait_for_load_state("networkidle")
        pg.evaluate("async () => { await document.fonts.ready; if (window.pageReady) await window.pageReady(); if (window.posterReady) await window.posterReady(); }")
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(D / f"build/slide-{n}.png"))
        from PIL import Image
        Image.open(D / f"build/slide-{n}.png").convert("RGB").resize((540, 675)).save(f"/tmp/s{n}.jpg", quality=85)
        print("slide", n)
    b.close()
