import json
import os
import tempfile
import unittest
from unittest.mock import patch

import edition as E
import flash_agent
import grammar


class EditionTests(unittest.TestCase):
    def setUp(self):
        self.s = {
            "type": "clip",
            "heading": "What does a coupon pay?",
            "dek": "A coupon is interest on a loan. Lenders earn more at the higher rate.",
            "fact": "Example A ₹70 and Example B ₹80 in annual interest.",
            "cite": "example-1",
            "who": "lenders",
            "block": "rows",
            "comparison": "Same principal and period, different interest",
            "rows": [{"name": "Example A", "value": "₹70"}, {"name": "Example B", "value": "₹80"}],
        }
        self.spec = {
            "edition": "explained",
            "slides": [{"type": "cover", "title": "Interest on a loan"}, self.s, {"type": "end"}],
        }
        self.notes = "example-1: hypothetical arithmetic"
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = patch.dict(os.environ, RUNNER_TEMP=self.tmp.name, RM_FLASH_LOG=self.tmp.name + "/log")
        env.start()
        self.addCleanup(env.stop)

    def test_a_time_without_its_leading_zero_is_the_facts_time(self):
        # test 21, fourth try (2026-12-24): the cover said "at 6:33 am", the GIFT Nifty fact "06:33 IST" (E-187)
        s = dict(self.s, heading="GIFT Nifty up 0.29% at 6:33 am", fact="GIFT Nifty was at 25,781.00 at 18-Dec-2026 06:33 IST, up 0.29%",
                 dek="Futures pointed higher before the open for lenders.", rows=[])
        self.assertFalse([e for e in E.copy_errors(2, s) if "outside fact" in e])
        s["heading"] = "GIFT Nifty up 0.29% at 7:33 am"
        self.assertTrue([e for e in E.copy_errors(2, s) if "outside fact" in e])          # a wrong time still stops it

    def check(self, measured=None):
        return E.problems("x", self.spec, self.notes, measured)

    def test_one_tool_free_draft_and_resume(self):
        body = {
            "content": [{"text": json.dumps({"2": {"heading": self.s["heading"], "dek": self.s["dek"]}})}],
            "stop_reason": "end_turn",
        }
        with patch("urllib.request.urlopen") as url:
            url.return_value.__enter__.return_value.read.return_value = json.dumps(body).encode()
            for _ in range(2):
                result = E.draft("x", self.spec, self.notes)
                self.assertEqual(set(result["2"]), {"heading", "dek"})
            self.assertEqual(url.call_count, 1)
            request = json.loads(url.call_args.args[0].data)
            self.assertNotIn("tools", request)
            self.assertEqual(request["max_tokens"], 2400)
            self.assertNotIn("comparison", request["messages"][0]["content"])

    def test_bad_draft_does_not_change_script(self):
        for fields in [
            {"heading": "Oil", "dek": "Gas", "art": "red"},
            {"heading": "Interest", "dek": "Earn ₹900."},
        ]:
            with (
                patch.object(
                    flash_agent,
                    "call",
                    return_value={
                        "stop_reason": "end_turn",
                        "content": [{"text": json.dumps({"2": fields})}],
                    },
                ),
                self.assertRaises(ValueError),
            ):
                E.draft("x", self.spec, self.notes)
        self.assertNotIn("art", self.s)
        self.assertNotEqual(self.s["heading"], "Interest")

    def test_scope(self):
        self.assertFalse(E.applies("postmarket-2026-12-11", {}))
        self.assertTrue(E.applies("postmarket-2026-12-15", {}))
        self.assertFalse(E.applies("archive", {}))
        self.assertTrue(E.applies("stock", {"edition": "stock"}))
        self.assertEqual(E.format_for("premarket-2026-12-15", {}), "pre")
        self.assertEqual(E.format_for("postmarket-2026-12-15", {}), "post")

    def test_source_and_jargon(self):
        self.assertFalse(self.check())
        self.s["dek"] = "A coupon pays you more."
        self.assertIn("explain coupon", str(self.check()))
        self.notes = ""
        with patch.object(flash_agent, "call") as call:
            with self.assertRaises(ValueError):
                E.draft("x", self.spec, self.notes)
            call.assert_not_called()

    def test_bars_are_optional(self):
        self.s.pop("comparison")
        self.assertFalse(self.check())
        self.s["rows"][0]["value"] = "₹700"
        self.assertIn("numbers outside", str(self.check()))

    def test_chart_constraints(self):
        with self.assertRaises(ValueError):
            E.bars(self.s, 4)
        for val in ("-2", "NaN", "70%", "₹80", "₹75 crore"):
            self.s["rows"][0]["value"] = val
            with self.assertRaises(ValueError):
                E.bars(self.s, 2)

    @unittest.skipUnless(os.environ.get("STUDIO_CHROME"), "set STUDIO_CHROME for render test")
    def test_rendered_rows(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ["STUDIO_CHROME"])
            page = browser.new_page(viewport={"width": 1080, "height": 1350})
            page.set_content(
                f'<div class="g"><div class="g-text"><h1 class="g-title">{self.s["heading"]}</h1><p class="g-dek">{self.s["dek"]}</p>{E.bars(self.s, 2)}</div></div>'
            )
            page.add_style_tag(path=str(E.ROOT / "engine/runtime/grammar.css"))

            def measure():
                return {2: dict(page.evaluate(grammar.JS, None), source="example")}

            self.assertEqual(self.check(measure()), [])
            self.assertLess(page.locator(".g-comparison").bounding_box()["height"], 400)
            page.locator("i").first.evaluate("e=>e.style.width='10%'")
            self.assertIn("bar widths", str(self.check(measure())))
            browser.close()

    def test_impact_and_number_guard(self):
        self.s["dek"] = "A coupon is interest on a loan."
        self.assertIn("affected group", str(self.check()))
        self.s["dek"] = "Lenders earn ₹700 as interest."
        self.assertIn("numbers outside", str(self.check()))

    def test_usage_rolls_up_retries_without_media(self):
        import edition_usage

        def run(slug, status, phase, count, stage):
            return {
                "slug": slug,
                "status": status,
                "phase": phase,
                "at": "1",
                "measurements": [
                    {"model": "deepseek", "tokens": count, "per_stage": [{"stage": stage, "turns": 1}]},
                    {"model": "seedream", "tokens": 1000},
                    {"model": "codex-account", "tokens": None},
                ],
            }

        report = edition_usage.report(
            [
                run("premarket-a", "done", "first-build", 30, "copy-2-4"),
                run("premarket-b", "failed", "first-build", 10, "copy-v2"),
                run("premarket-b", "done", "continuation", 25, "fix"),
            ]
        )
        self.assertTrue(report["premarket-b"]["above_prior"])
        self.assertEqual(report["premarket-b"]["tokens"], 35)
        self.assertEqual(report["premarket-b"]["missing"], 2)
