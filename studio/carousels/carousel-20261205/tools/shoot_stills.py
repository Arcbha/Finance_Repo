from pathlib import Path
from playwright.sync_api import sync_playwright
from spacing import serve
d = Path('studio/carousels/carousel-20261205/build')
srv = serve()
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':1080,'height':1350})
    page.goto(f'http://127.0.0.1:{srv.server_address[1]}/{d}/slides.html')
    for n in range(2, 7):
        page.evaluate(f'show({n})')
        page.evaluate('document.fonts.ready.then(() => true)')
        page.screenshot(path=d / f'slide-{n}.png')
    browser.close()
