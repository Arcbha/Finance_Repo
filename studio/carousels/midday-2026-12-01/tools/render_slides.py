#!/usr/bin/env python3
"""python3 studio/carousels/midday-2026-12-01/tools/render_slides.py [2,3,..] -> build/slide-N.png (2x). Colours injected from color.json."""
import functools, glob, http.server, json, sys, threading
from pathlib import Path
D = Path(__file__).resolve().parents[1]
ROOT = D.parents[2]
SLIDES = [2, 3, 4, 5, 6, 7, 8]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def main():
    from playwright.sync_api import sync_playwright
    a = sys.argv[1:]
    sl = [int(x) for x in a[0].split(",")] if a else SLIDES
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/studio/carousels/{D.name}/build/slides.html"
    color = (D / "color.json").read_text()
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        except Exception:
            exe = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0]
            b = p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for n in sl:
            pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
            pg.on("console", lambda m: print("  console:", m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: print("  pageerror:", e))
            pg.add_init_script("window.C=" + color + ";")
            pg.goto(url)
            pg.evaluate("document.fonts.ready")
            pg.evaluate(f"show({n})")
            if n == 4:
                pg.evaluate("init4()")
                pg.wait_for_function("window.ready4 === true", timeout=60000)
            pg.wait_for_timeout(400)
            out = D / "build" / f"slide-{n}.png"
            pg.locator(f"#s{n}").screenshot(path=str(out))
            print(out)
            pg.close()
        b.close()
    srv.shutdown()


main()
