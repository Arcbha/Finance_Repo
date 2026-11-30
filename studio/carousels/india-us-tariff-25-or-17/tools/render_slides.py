#!/usr/bin/env python3
"""python3 studio/carousels/india-us-tariff-25-or-17/tools/render_slides.py [2,3,..] -> build/slide-N.png (2x). Colours + prices injected."""
import asyncio, glob, sys
from pathlib import Path
D = Path(__file__).resolve().parents[1]
SLIDES = [2, 3, 4, 5, 6, 7, 8]


async def browser(p):
    try:
        return await p.chromium.launch()
    except Exception:
        exe = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0]
        return await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])


async def render(p, n):
    b = await browser(p)
    pg = await b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    await pg.add_init_script("window.C=" + (D / "color.json").read_text() + ";window.P=" + (D / "prices.json").read_text() + ";")
    await pg.goto((D / "build/slides.html").as_uri())
    await pg.evaluate("document.fonts.ready")
    await pg.evaluate(f"show({n})")
    await pg.wait_for_timeout(300)
    out = D / "build" / f"slide-{n}.png"
    await pg.locator(f"#s{n}").screenshot(path=str(out))
    await b.close()
    print(out)


async def main():
    from playwright.async_api import async_playwright
    a = sys.argv[1:]
    sl = [int(x) for x in a[0].split(",")] if a else SLIDES
    async with async_playwright() as p:
        for n in sl:
            await render(p, n)

asyncio.run(main())
