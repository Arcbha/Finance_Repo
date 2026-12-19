"""Render the seven editorial pages for the 8 December pre-market edition."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

POST = Path(__file__).resolve().parents[1]
ROOT = POST.parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from spacing import serve


def main():
    server = serve()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
            path = (POST / 'build/slides.html').relative_to(ROOT)
            page.goto(f'http://127.0.0.1:{server.server_address[1]}/{path}')
            page.evaluate('document.fonts.ready')
            for number in range(2, 9):
                page.evaluate('show', number)
                image = page.locator('.active .art')
                image.evaluate('image => image.decode()')
                page.screenshot(path=POST / f'build/slide-{number}.png')
            browser.close()
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
