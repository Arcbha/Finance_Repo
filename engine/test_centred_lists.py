"""A list on a centred slide keeps each line beside its dot or number (E-339, Account 2's finding on evening-2026-12-21-v5
slide 4: dots at the left edge, words centred 200-260 px away). Measured in Chromium on compose.py's own CSS and grammar.css."""
import unittest
from pathlib import Path

import assets
import compose

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = {
    "bullets": '<div class="g-bul"><p>Repo loans ran 14 and 28 days.</p><p>Banks want two- or three-month cash.</p>'
               '<p>Tax outflows shrank bank cash.</p></div>',
    "numbered": '<div class="g-num"><div><div><span class="f">5 trillion</span><p>Short loans.</p></div></div>'
                '<div><div><span class="f">14 days</span><p>Shortest term.</p></div></div></div>',
}


def page(block):
    css = compose.CSS % {"band": 124} if "%(band)" in compose.CSS else compose.CSS
    grammar = (ROOT / "engine/runtime/grammar.css").read_text()
    return (f"<html><head><style>{grammar}</style><style>{css}</style></head><body><div class=g style='width:1080px;position:relative'>"
            f"<div class='cz-text center'><div class=g-plate><h1 class=g-title>Heading</h1>{block}</div></div></div></body></html>")


class CentredLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise unittest.SkipTest("playwright not installed")
        cls.pw = sync_playwright().start()
        cls.browser = assets.launch(cls.pw)                  # the machine's Chromium when Playwright's own is missing

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop()

    def gaps(self, block, marker_js):
        p = self.browser.new_page(viewport={"width": 1080, "height": 1350})
        p.set_content(page(BLOCKS[block]))
        out = p.evaluate(marker_js)
        p.close()
        return out

    def test_bullet_words_start_beside_their_dot(self):
        gaps = self.gaps("bullets", """() => [...document.querySelectorAll('.g-bul>p')].map(el => {
            const dot = el.getBoundingClientRect().left, r = document.createRange(); r.selectNodeContents(el);
            return r.getClientRects()[0].left - dot; })""")
        self.assertEqual(len(gaps), 3)
        self.assertTrue(all(g < 60 for g in gaps), gaps)            # 30 px indent; centred text stood 200-260 px off

    def test_numbered_words_start_beside_their_number(self):
        gaps = self.gaps("numbered", """() => [...document.querySelectorAll('.g-num>div')].map(el => {
            const r = document.createRange(); r.selectNodeContents(el.querySelector('.f'));
            return r.getClientRects()[0].left - el.getBoundingClientRect().left; })""")
        self.assertEqual(len(gaps), 2)
        self.assertTrue(all(g < 120 for g in gaps), gaps)           # 56 px number + 20 px gap

    def test_heading_stays_centred(self):
        p = self.browser.new_page(viewport={"width": 1080, "height": 1350})
        p.set_content(page(BLOCKS["bullets"]))
        self.assertEqual(p.evaluate("getComputedStyle(document.querySelector('.g-title')).textAlign"), "center")
        p.close()


if __name__ == "__main__":
    unittest.main()
