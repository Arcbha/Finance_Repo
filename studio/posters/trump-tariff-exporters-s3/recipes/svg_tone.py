"""svg-tone — draw props as vector TONE MAPS (greys only: black = deepest ink, white = bare paper) in an HTML/SVG page, and
shoot each z-group to its own grey+alpha PNG at device scale. `ink-art` then inks every group in its colour, so drawn hands,
bars and a globe share the posterised, hatched language of the photo figure.

The page must define window.groups (names of <g data-group>) and may set window.anchors (any JSON, written to anchors_out).
params: out (the first group's file, for the cache), page (relative to the poster folder), groups [{name, out}], anchors_out, rev
"""
import json
from pathlib import Path


def _browser(p):
    try:
        return p.chromium.launch()
    except Exception:  # noqa: BLE001 — cloud sessions ship their own Chromium
        import glob
        exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None)
        return p.chromium.launch(executable_path=exe, args=["--no-sandbox"])


def build(p, ctx):
    import poster                                   # engine/poster.py: the same static server the render uses
    from playwright.sync_api import sync_playwright
    port = poster.serve()
    root = Path(poster.ROOT)
    url = f"http://127.0.0.1:{port}/{(ctx.dir / p['page']).relative_to(root).as_posix()}"
    with sync_playwright() as pw:
        b = _browser(pw)
        pg = b.new_page(viewport={"width": ctx.W // ctx.scale, "height": ctx.H // ctx.scale}, device_scale_factor=ctx.scale)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("async () => { if (window.ready) await window.ready(); }")
        if errs:
            raise RuntimeError(f"{p['page']}: {errs[0]}")
        for g in p["groups"]:
            pg.evaluate("n => { for (const e of document.querySelectorAll('[data-group]')) e.style.display = e.dataset.group === n ? '' : 'none'; }", g["name"])
            pg.screenshot(path=str(ctx.out(g["out"])), omit_background=True)
        if p.get("anchors_out"):
            (ctx.out(p["anchors_out"])).write_text(json.dumps(pg.evaluate("() => window.anchors || {}"), indent=1) + "\n")
        b.close()
