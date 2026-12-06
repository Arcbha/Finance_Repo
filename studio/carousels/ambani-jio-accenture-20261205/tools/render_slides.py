import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path.cwd() / 'engine'))
from spacing import serve, ROOT
build = ROOT / 'studio/carousels/ambani-jio-accenture-20261205/build'
srv = serve()
try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2)
        page.goto(f'http://127.0.0.1:{srv.server_port}/' + str((build / 'slides.html').relative_to(ROOT)))
        for number in map(int, sys.argv[1:] or range(2,9)):
            page.evaluate('n => show(n)',number)
            page.evaluate('document.fonts.ready')
            page.evaluate('Promise.all([...document.querySelectorAll(".active img")].map(img => img.decode()))')
            page.screenshot(path=build / f'slide-{number}.png')
        browser.close()
finally:
    srv.shutdown()
