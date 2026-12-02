#!/usr/bin/env python3
"""python3 tools/render_slides.py 4,5,7 -> build/slide-N.png (2x); `video` -> build/slide-6.mp4 (25 fps, setT(p) per frame)."""
import functools, glob, http.server, subprocess, sys, threading
from pathlib import Path
D = Path(__file__).resolve().parents[1]
ROOT = D.parents[2]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def main():
    from playwright.sync_api import sync_playwright
    a = sys.argv[1:] or ["4,5,7"]
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/studio/carousels/{D.name}/build/slides.html"
    color = (D / "color.json").read_text()
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(args=["--ignore-gpu-blocklist"])
        except Exception:
            exe = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0]
            b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        if a[0] == "video":
            pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
            pg.on("pageerror", lambda e: print("  pageerror:", e))
            pg.add_init_script("window.C=" + color + ";")
            pg.goto(url); pg.evaluate("document.fonts.ready"); pg.evaluate("show(6)"); pg.wait_for_timeout(500)
            fr = D / "build" / "frames6"; fr.mkdir(exist_ok=True)
            for f in fr.glob("*.png"): f.unlink()
            N = 150  # 6 s: 0-0.5 s hold, 0.5-4.5 s climb, 4.5-6 s hold + chip
            for i in range(N):
                t = i / 25
                u = min(max((t - 0.5) / 4.0, 0), 1)
                e = u * u * (3 - 2 * u) * 0.35 + u * 0.65
                ca = min(max((t - 4.5) / 0.4, 0), 1)
                pg.evaluate(f"setT({e}); chipAlpha({ca})")
                pg.locator("#s6").screenshot(path=str(fr / f"{i:04d}.png"))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "25", "-i", str(fr / "%04d.png"),
                            "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "16", str(D / "build" / "slide-6.mp4")], check=True)
            print(D / "build" / "slide-6.mp4")
        else:
            for n in [int(x) for x in a[0].split(",")]:
                pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
                pg.on("pageerror", lambda e: print("  pageerror:", e))
                pg.add_init_script("window.C=" + color + ";")
                pg.goto(url); pg.evaluate("document.fonts.ready"); pg.evaluate(f"show({n})"); pg.wait_for_timeout(500)
                if n == 6:
                    pg.evaluate("setT(1); chipAlpha(1)")
                out = D / "build" / f"slide-{n}.png"
                pg.locator(f"#s{n}").screenshot(path=str(out)); print(out); pg.close()
        b.close()
    srv.shutdown()


main()
