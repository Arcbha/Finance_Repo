"""Render the coordinator's editorial stills for this edition."""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

POST = Path(__file__).resolve().parents[1]
ROOT = POST.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from spacing import serve

palette = json.loads((POST / "color.json").read_text())
build = POST / "build"
server = serve()
url = f"http://127.0.0.1:{server.server_address[1]}/{(build / 'slides.html').relative_to(ROOT)}"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    page.add_init_script(f"window.C = {json.dumps(palette)}")
    page.goto(url)
    for number in (int(arg) for arg in sys.argv[1:] or range(4, 9)):
        page.evaluate("show", number)
        page.evaluate("document.fonts.ready")
        page.screenshot(path=build / f"slide-{number}.png")
    browser.close()

server.shutdown()
