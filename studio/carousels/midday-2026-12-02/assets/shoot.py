import asyncio, subprocess, sys, time, os, shutil
from playwright.async_api import async_playwright

D = 'studio/carousels/midday-2026-12-02/assets'

async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    try:
        async with async_playwright() as p:
            try:
                b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
            except Exception:
                exe = shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome')
                b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox', '--use-gl=swiftshader'])
            for k in ['kitchen', 'bedroom', 'house']:
                pg = await b.new_page(viewport={'width': 1600, 'height': 1600}, device_scale_factor=2)
                pg.on('console', lambda m: print(m.text))
                pg.on('pageerror', lambda e: print('ERR', e))
                await pg.goto('http://localhost:8765/' + D + '/scene.html?k=' + k)
                await pg.wait_for_function('window.posterReady', timeout=60000)
                await pg.evaluate('window.posterReady()')
                await pg.wait_for_timeout(500)
                await pg.screenshot(path=D + '/' + k + '-raw.png', omit_background=True)
                print('ok', k)
            await b.close()
    finally:
        srv.terminate()

asyncio.run(main())
