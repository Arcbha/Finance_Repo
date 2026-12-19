#!/usr/bin/env python3
"""python3 shoot_page.py <repo-relative html> <out.jpg> : 1080x1350 page -> jpg at 1x (slide stills 2/3 from the chosen option)."""
import functools, glob, http.server, sys, threading
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def main():
    from playwright.sync_api import sync_playwright
    html, out = sys.argv[1], sys.argv[2]
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{html}")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
        pg.screenshot(path=out, type="jpeg", quality=93)
        b.close()
    srv.shutdown()


main()
