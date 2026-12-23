"""test 20 (premarket-2026-12-23-v9, 2026-12-23): a ruled rows table with a two-line name was measured 12 px between names (cell
boxes baseline-aligned to a taller value) while 60 px were seen. Cells of .g-rows are measured by their lines of text (E-155)."""
import pytest

import spacing

PAGE = """<html><body style="margin:0;width:1080px;font-family:sans-serif">
<style>%s</style>
<div class="g-body g-rows" style="width:880px;margin:40px 72px">
<div><span>Sagar Defence price-to-earnings ratio at the band</span><span class="v">246 times</span><span class="c">at upper band</span></div>
<div><span>Listed defence average P/E</span><span class="v">128 times</span><span class="c"></span></div>
</div></body></html>"""


def test_two_line_row_names_are_measured_by_their_text(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    css = spacing.ROOT / "engine/runtime/grammar.css"
    with pw.sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:  # noqa: BLE001 — the studio's own browser, as spacing.measure
            import glob
            found = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))
            if not found:
                pytest.skip("no browser here")
            b = p.chromium.launch(executable_path=found[0], args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(PAGE % css.read_text())
        bl = pg.evaluate(spacing.JS, None)
        b.close()
    names = [x for x in bl if x["text"].startswith(("Sagar", "Listed"))]
    gaps = [g for g in spacing.blocks_to_gaps(names) if g["from"].startswith("Sagar")]
    assert gaps and gaps[0]["gap"] >= 24, gaps
