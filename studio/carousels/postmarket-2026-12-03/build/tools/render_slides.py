#!/usr/bin/env python3
"""Render build/slides.html sections #s2…#s8 to build/slide-N.png at 2160×2700 (2× supersample, the carousel's size).
The page is served from the repo root so /engine/runtime/fonts/library.css and build/assets/* resolve; each section is
screenshotted at device_scale_factor 2 and sized back to 1080×1350 CSS. The carousel engine then downsamples the PNG with
Lanczos and lays its chrome (wordmark, Swipe →) on top — so the sections carry no chrome."""
import asyncio, functools, http.server, sys, threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
D = Path(__file__).resolve().parents[2]
PAGE = D / "build/slides.html"
SLIDES = list(range(2, 9))


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


async def main():
    from playwright.async_api import async_playwright
    port = serve()
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:  # noqa: BLE001 — cloud sessions ship their own Chromium
            import glob
            exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None)
            b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/{PAGE.relative_to(ROOT).as_posix()}")
        await pg.wait_for_load_state("networkidle")
        await pg.evaluate("async () => { await document.fonts.ready; }")
        if errs:
            raise SystemExit(f"page error: {errs[0]}")
        for n in SLIDES:
            await pg.evaluate(f"window.show({n})")
            await pg.wait_for_timeout(120)
            el = await pg.query_selector(f"#s{n}")
            out = D / f"build/slide-{n}.png"
            await el.screenshot(path=str(out))
            print("·", out.relative_to(ROOT))
        # overflow report (nothing may run past its box or the frame)
        over = await pg.evaluate("""() => { const out=[]; for (const n of [2,3,4,5,6,7,8]) { show(n);
            const sec=document.getElementById('s'+n);
            for (const e of sec.querySelectorAll('*')) { const r=e.getBoundingClientRect(), b=sec.getBoundingClientRect();
              if (![...e.childNodes].some(k=>k.nodeType===3&&k.textContent.trim())) continue;
              if (e.scrollWidth > e.clientWidth+2) out.push(n+': overflow '+e.textContent.trim().slice(0,28));
              if (r.right > b.right+1 || r.left < b.left-1 || r.bottom > b.bottom+1) out.push(n+': out of frame '+e.textContent.trim().slice(0,24)); } }
            return out }""")
        if over:
            print("⚠", *over, sep="\n  ")
        else:
            print("✓ no text overflows its box or the frame")
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
