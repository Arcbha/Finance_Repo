"""Renders build/slides.html sections #s2..#s8 to build/slide-N.png at 2x (2160x2700). Own script for midday-2026-12-02.
Usage: python3 studio/carousels/midday-2026-12-02/tools/render_slides.py [n ...]   (no args = 2..8; previews to /tmp/sN.jpg)"""
import functools, glob, http.server, sys, threading
from pathlib import Path
from PIL import Image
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
    pg.goto(base + "studio/carousels/midday-2026-12-02/build/slides.html")
    pg.evaluate("async () => { await document.fonts.ready; await window.ready; }")
    for n in nums:
        pg.evaluate(f"show({n})")
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(D / f"build/slide-{n}.png"))
        Image.open(D / f"build/slide-{n}.png").convert("RGB").resize((540, 675)).save(f"/tmp/s{n}.jpg", quality=85)
        print("slide", n)
    b.close()
