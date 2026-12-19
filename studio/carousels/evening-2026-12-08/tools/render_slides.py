"""Render the editable 4:5 slide designs for composition by carousel.py."""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

POST = Path(__file__).resolve().parents[1]
ROOT = POST.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from carousel import launch
from spacing import serve

async def render():
    server = serve()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        async with async_playwright() as playwright:
            browser = await launch(playwright)
            page = await browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
            await page.goto(f"{origin}/{POST.relative_to(ROOT)}/build/slides.html")
            await page.evaluate("document.fonts.ready")
            for number in range(2, 9):
                slide = page.locator(f"#s{number}")
                for img in await slide.locator("img").all():
                    await img.evaluate("(image) => image.decode()")
                await slide.screenshot(path=POST / "build" / f"slide-{number}.png")
            await browser.close()
    finally:
        server.shutdown()

if __name__ == "__main__":
    asyncio.run(render())
