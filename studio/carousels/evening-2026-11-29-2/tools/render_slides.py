#!/usr/bin/env python3
"""Render the bespoke slides of the evening-2026-11-29-2 carousel (build/slides.html) to stills.

  python3 studio/carousels/evening-2026-11-29-2/tools/render_slides.py [2,4,5]   → build/slide-N.png (finished frame, 2×)

Colour is injected from color.json (iron gate: the page never types a colour).
Frames are drawn at 2× (2160×2700) and scaled down by carousel.py (supersampling).
Slide 3: the poster-artist's art (studio/posters/evening-2026-11-29-2-s3/poster.png) under the slide's text + follow footer (#s3),
as evening-2026-11-28 did; re-render the poster first (python3 engine/poster.py render evening-2026-11-29-2-s3).
"""
import asyncio, glob, json, sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
SLIDES = [2, 3, 4, 5, 6, 7, 8]
HF = json.loads((D / "carousel-font.json").read_text())["head"] if (D / "carousel-font.json").exists() else "Zodiak"


async def browser(p):
    try:
        return await p.chromium.launch()
    except Exception:  # noqa: BLE001 — cloud machine with a different browser revision
        exe = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0]
        return await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])


async def render(n):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await browser(p)
        pg = await b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        await pg.add_init_script(f"window.C={json.dumps(json.loads((D / 'color.json').read_text()))}; window.HF={json.dumps(HF)};")
        await pg.goto((D / "build/slides.html").as_uri())
        await pg.evaluate("document.fonts.ready")
        await pg.evaluate(f"show({n})")
        out = D / "build" / f"slide-{n}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        await pg.locator(f"#s{n}").screenshot(path=str(out))
        await b.close()
        print(out)


async def main():
    args = sys.argv[1:]
    slides = [int(x) for x in (args[0].split(",") if args and not args[0].startswith("--") else SLIDES)]
    await asyncio.gather(*(render(n) for n in slides))


if __name__ == "__main__":
    asyncio.run(main())
