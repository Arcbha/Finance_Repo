from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

post = Path(__file__).resolve().parents[1]
root = post.parents[2]
sys.path.insert(0, str(root / "engine"))
from spacing import serve

server = serve()
url = f"http://127.0.0.1:{server.server_address[1]}/{post.relative_to(root)}/build/slides.html"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    page.goto(url)
    for slide in range(2, 9):
        page.evaluate("(n) => show(n)", slide)
        page.wait_for_selector(f"#s{slide}", state="visible")
        page.evaluate("async () => { await document.fonts.ready; await Promise.all([...document.images].map(image => image.decode())); }")
        page.screenshot(path=str(post / "build" / f"slide-{slide}.png"))
