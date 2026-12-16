import unittest
from editorial import copy_issues, market_issues


class EditorialTests(unittest.TestCase):
    def test_cover(self):
        self.assertTrue(copy_issues(["The Sensex fell 861.", "The Sensex lost 861 points on Wednesday."]))
        self.assertTrue(copy_issues(["Heat leaves the chip"]))
        self.assertTrue(copy_issues(["The chip is cooling."]))
        self.assertFalse(copy_issues(["US tech shares fall after inflation report"]))

    def test_table(self):
        body = "Nifty 50 closed at 25,900.60 and Sensex at 84,459.91."
        self.assertEqual(len(copy_issues([body, "25900.6", "Sensex 84,459.91"])), 2)
        self.assertFalse(copy_issues(["The Nifty 50 ended the session flat.", "Nifty 50 close 25,900.60"]))

    def test_context(self):
        self.assertTrue(copy_issues(["Investors sold tech. The Fed is the US central bank."]))
        self.assertFalse(copy_issues(["Investors sold tech shares as inflation raised doubts about a US rate cut."]))

    def test_premarket(self):
        slide = {"marketMoves":{"GIFT Nifty":{"previousClose":26000,"value":25885,"cite":"F1"}}}
        check = lambda line: market_issues("premarket-16-12-2026", slide, [line])
        self.assertFalse(check("GIFT Nifty 25,885 −0.44% vs previous close"))
        for line in ["GIFT Nifty 25,885", "GIFT Nifty 25,885 -0.44% vs open", "GIFT Nifty 25,885 +0.44% vs previous close"]:
            self.assertTrue(check(line))

    def test_session(self):
        names = ["Nifty 50","Sensex","Bank Nifty"]
        slide = {"marketMoves":{name:{"open":20000,"value":20125,"cite":"F2"} for name in names}}
        lines = [name + " 20,125 +0.63% vs open" for name in names]
        self.assertFalse(copy_issues(lines))
        self.assertFalse(market_issues("postmarket-2026-12-16", slide, lines))
        self.assertTrue(market_issues("postmarket-2026-12-16", slide, lines[:-1]))


class CoverContrastTests(unittest.IsolatedAsyncioTestCase):
    async def test_local_white_on_white(self):
        import os
        import tempfile
        from pathlib import Path
        from editorial import inspect_cover
        from poster import MEASURE_JS

        if not os.environ.get("CAROUSEL_CHROME"):
            self.skipTest("set CAROUSEL_CHROME to run the Chromium cover regression")
        from playwright.async_api import async_playwright
        with tempfile.TemporaryDirectory() as tmp:
            async with async_playwright() as pw:
                browser = await pw.chromium.launch(executable_path=os.environ["CAROUSEL_CHROME"])
                page = await browser.new_page(viewport={"width":1080,"height":1350})
                for left in (340, 870):
                    await page.set_content(f"""<style>
                      body{{background:#8b0910;color:white}}
                      p{{position:absolute;top:560px;left:60px;width:670px;font:36px Arial}}
                      aside{{position:absolute;left:{left}px;top:500px;height:520px;width:170px;background:white}}
                      </style><aside></aside><p data-t="copy">The investment talks ended without a deal.
                      Indian shares fell for a second day.</p>""")
                    measured = await page.evaluate(MEASURE_JS)
                    out = Path(tmp)/"cover.png"
                    await page.screenshot(path=str(out))
                    issues = await inspect_cover(page, measured, out, 1)
                    self.assertEqual(bool(issues), left == 340, issues)
                await browser.close()
