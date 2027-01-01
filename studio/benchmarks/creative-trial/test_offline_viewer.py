import json
import pytest
from PIL import Image
from offline_viewer import render


def test_preserve_provenance_and_stale_scores(tmp_path):
    data = dict(title="<unsafe>",slug="trial",certification="Words by hand",
                scores={"reader":{"score":4,"of":5,"current":False},
                        "visual":{"rows":[dict(what="Contrast",mark="pass")]}})
    (tmp_path/"index.json").write_text(json.dumps({"trials":[data]}))
    (tmp_path/"trial").mkdir()
    Image.new("RGB",(1600,996)).save(tmp_path/"trial/grid.jpg")
    page = render(tmp_path)
    assert "<unsafe>" not in page and "Manual edits" in page
    assert "Earlier or unverified version · 4/5" in page and "Contrast" in page
    assert "Copy · No saved assessment" in page
    assert 'src="data:image/jpeg;base64,' in page


def test_rejects_cross_directory_input(tmp_path):
    t = {"title":"Demo","slug":"../outside"}
    (tmp_path/"index.json").write_text(json.dumps({"trials":[t]}))
    with pytest.raises(ValueError,match="unsafe slug"):
        render(tmp_path)


def test_slide_comparison_excludes_four_version_sheets(tmp_path):
    trials = []
    for slug, size, n in [("deck", (1600, 996), 8), ("variants", (2210, 695), 4),
                          ("unknown", (1600, 996), 4)]:
        trials.append(dict(title="Test", slug=slug, slides=[{}]*n))
        (tmp_path/slug).mkdir()
        Image.new("RGB", size).save(tmp_path/slug/"grid.jpg")
    (tmp_path/"index.json").write_text(json.dumps({"trials": trials}))
    page = render(tmp_path)
    assert page.count('class="complete"') == 1
    assert page.count('class="ineligible"') == 2
    assert page.count("data:image/jpeg;base64,") == 3
    assert '#s6:checked){--x:-25%;--y:-50%}' in page
    assert 'aria-label="Slide 8"' in page


def test_phone_crop_geometry(tmp_path):
    """Opt in on machines with a local Chromium. No remote content or downloads."""
    import os
    browser_path = os.environ.get("OFFLINE_CHROMIUM")
    if not browser_path:
        pytest.skip("set OFFLINE_CHROMIUM to a local browser for pixel geometry")
    from playwright.sync_api import sync_playwright
    trials = []
    for slug, size, count in [("post", (1600, 996), 8), ("versions", (2210, 695), 4)]:
        trials.append(dict(title=slug, slug=slug, slides=[{}]*count))
        (tmp_path/slug).mkdir()
        Image.new("RGB", size).save(tmp_path/slug/"grid.jpg")
    (tmp_path/"index.json").write_text(json.dumps({"trials": trials}))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=browser_path)
        page = browser.new_page(offline=True)
        page.set_content(render(tmp_path))
        for width in (320, 390, 1200):
            page.set_viewport_size({"width": width, "height": 850})
            page.locator("label:has(#swipe)").click()
            page.evaluate("document.querySelector('.sheet').scrollLeft = 800")
            for n in range(8):
                page.locator(f"label:has(#s{n+1})").click()
                assert page.evaluate("""n => {
                    const box = selector => document.querySelector(selector).getBoundingClientRect();
                    const s = box('#t1 .sheet'), i = box('#t1 img'), v = box('#t2 .sheet');
                    return document.documentElement.scrollWidth <= innerWidth &&
                        Math.abs(s.height*2-i.height)<1 && Math.abs(s.width*4-i.width)<1 &&
                        Math.abs(s.left-i.left-s.width*(n%4))<1 &&
                        Math.abs(s.top-i.top-s.height*Math.floor(n/4))<1 &&
                        v.height>0 && Math.abs(v.height-box('#t2 img').height)<1;
                }""", n)
        browser.close()
