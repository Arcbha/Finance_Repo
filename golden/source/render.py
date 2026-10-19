import sys, os, io, asyncio, threading, http.server, functools
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

ROOT, OUT, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
PORT = int(os.environ.get("PORT", "8765"))
FPS, DUR = 30, 37.566
SHUTTER = 0.55 / FPS  # ~200-degree shutter

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), h).serve_forever()

async def frame(pg, t, blur=True):
    n = int(await pg.evaluate(f"window.mb({t})")) if blur else 1
    if n <= 1:
        await pg.evaluate(f"window.render({t})")
        return Image.open(io.BytesIO(await pg.screenshot(type="png"))).convert("RGB")
    acc = None
    for i in range(n):
        ts = t + (i / (n - 1) - 0.5) * SHUTTER
        await pg.evaluate(f"window.render({ts})")
        a = np.asarray(Image.open(io.BytesIO(await pg.screenshot(type="png"))).convert("RGB"), dtype=np.float32)
        acc = a if acc is None else acc + a
    return Image.fromarray((acc / n).clip(0, 255).astype(np.uint8))

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto(f"http://127.0.0.1:{PORT}/index.html")
        await pg.evaluate("window.ready")
        if MODE == "stills":
            for t in [float(x) for x in sys.argv[4].split(",")]:
                (await frame(pg, t)).save(f"{OUT}/s_{t:05.2f}.png")
        else:
            start, end = int(sys.argv[4]), int(sys.argv[5])
            for f in range(start, end):
                (await frame(pg, f / FPS)).save(f"{OUT}/f_{f:05d}.jpg", quality=93)
        await b.close()

http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
threading.Thread(target=serve, daemon=True).start()
asyncio.run(main())
