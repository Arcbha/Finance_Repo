"""Render the premarket carousel's seven editorial stills."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

build = Path(__file__).resolve().parents[1] / "build"
slides = [int(arg) for arg in sys.argv[1:]] or range(2, 9)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(args=["--allow-file-access-from-files"])
    page = browser.new_page(viewport={"width": 1080, "height": 1350})
    for number in slides:
        page.goto((build / "slides.html").as_uri() + f"#s{number}")
        page.evaluate("document.fonts.ready")
        page.locator(f"#s{number} img").evaluate_all("(images) => Promise.all(images.map(image => image.decode()))")
        page.locator(f"#s{number}").screenshot(path=build / f"slide-{number}.png")
    browser.close()
