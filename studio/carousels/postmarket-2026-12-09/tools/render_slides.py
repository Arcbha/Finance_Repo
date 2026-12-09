from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
post = Path(__file__).resolve().parents[1]
root = post.parents[2]
sys.path.insert(0, str(root / "engine"))
from spacing import serve
server = serve()
url = f"http://127.0.0.1:{server.server_address[1]}/{post.relative_to(root)}/build/slides.html"
only = [int(a) for a in sys.argv[1:]] or range(2, 9)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    page.goto(url)
    for n in only:
        page.evaluate("(n) => show(n)", n)
        page.wait_for_selector(f"#s{n}", state="visible")
        page.evaluate("async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); }")
        page.screenshot(path=str(post / "build" / f"slide-{n}.png"))
