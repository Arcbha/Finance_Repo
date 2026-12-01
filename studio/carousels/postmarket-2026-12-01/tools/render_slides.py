"""Render build/slides.html sections #s2..#s8 to build/slide-N.png (2160x2700, 2x). Own script for postmarket-2026-12-01."""
import functools, glob, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
D = Path(__file__).resolve().parents[1]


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
    pg.goto(base + "studio/carousels/postmarket-2026-12-01/build/slides.html")
    pg.evaluate("async () => { await document.fonts.ready; await window.ready; }")
    for n in range(2, 9):   # redo 2026-12-01: slides 2–3 only (editor: "Render only first 3 slides to check")
        pg.evaluate(f"show({n})")
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(D / f"build/slide-{n}.png"))
    b.close()
print("ok")
