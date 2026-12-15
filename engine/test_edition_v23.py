"""Offline browser checks and production regression tests for V2.2 and V2.3."""

import json
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import edition
import edition_budget
import flash_agent
import grammar
from edition_graphic import bars, check_render

EXAMPLES = {
    "before-after": [("Before", "₹70"), ("After", "₹80")],
    "markets": [("Banks", "+1.2%"), ("IT", "−0.6%"), ("Auto", "0%")],
    "allocation": [("Materials", "₹62"), ("Pay", "₹30"), ("Profit", "₹8")],
    "revenue": [("Services", "72%"), ("Products", "28%")],
    "margin": [("Prior quarter", "-5%"), ("This quarter", "10%")],
    "timeline": [("12 Dec", "Board meets"), ("15 Dec", "Results due")],
    "rates": [("Policy rate", "Borrowing may cost less"), ("Home loans", "Check your reset date")],
    "business": [("Sales", "Customers pay for delivery"), ("Costs", "Drivers receive a fee")],
}


def slide(kind):
    return {
        "block": "rows",
        "graphic": kind,
        "comparison": "Example",
        "cite": "EX-01",
        "rows": [{"name": k, "value": v} for k, v in EXAMPLES[kind]],
    }


class Graphics(unittest.TestCase):
    @unittest.skipUnless(os.getenv("STUDIO_CHROME"), "needs Chromium")
    def test_all_graphics(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ["STUDIO_CHROME"])
            page = browser.new_page(viewport={"width": 1080, "height": 1350})
            for kind in EXAMPLES:
                with self.subTest(kind=kind):
                    s = slide(kind)
                    page.set_content(
                        '<style>body{margin:0}</style><div class="g"><div class="g-text"><h1 class="g-title">Where does the money go?</h1><p class="g-dek">See how the figures compare.</p>'
                        + bars(s, 3)
                        + "</div></div>"
                    )
                    page.add_style_tag(path=str(edition.ROOT / "engine/runtime/grammar.css"))
                    measured = page.evaluate(grammar.JS, None)["comparisons"]
                    self.assertTrue(check_render(s, 3, measured), measured)
                    if kind == "markets":
                        page.locator("i").nth(1).evaluate("e=>e.style.left='50%'")
                    else:
                        page.locator("strong").first.evaluate("e=>e.style.opacity=0")
                    self.assertFalse(check_render(s, 3, page.evaluate(grammar.JS, None)["comparisons"]))
            browser.close()

    def test_bad_totals(self):
        for kind in ("revenue", "allocation"):
            s = slide(kind)
            s["rows"].pop()
            with self.assertRaises(ValueError):
                bars(s, 2)

    def test_escaped(self):
        s = slide("rates")
        s["rows"][0]["value"] = "<script>bad</script>"
        self.assertNotIn("<script>", bars(s, 2))


class Production(unittest.TestCase):
    def test_source_key_is_not_prefix(self):
        self.assertFalse(edition.source_ok({"cite": "EX-01"}, "EX-010"))
        self.assertTrue(edition.source_ok({"cite": "EX-01"}, "[EX-01] dated filing"))

    def test_no_reasoning_field_falls_back_once(self):
        # an API that refuses the `thinking` field is asked again at once without it, never treated as an outage
        sent = []

        class R:
            headers = {}
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b'{"content": [], "stop_reason": "end_turn"}'

        def fake(req, timeout=0):
            body = json.loads(req.data)
            sent.append("thinking" in body)
            if "thinking" in body:
                raise HTTPError("url", 400, "unknown field thinking", {}, None)
            return R()
        flash_agent.THINK_PARAM[0] = True
        with patch("urllib.request.urlopen", side_effect=fake):
            flash_agent.call([], "s", think=False)
        self.assertEqual(sent, [True, False])
        flash_agent.THINK_PARAM[0] = True

    def test_economics_measure_never_stop(self):
        self.assertEqual(edition_budget.family("premarket-new", "resume"), "pre")
        self.assertIsNone(edition_budget.family("flow-2026-12-15", "flowviz"))
        self.assertEqual(
            edition_budget.total({"input": 20, "cache_read": 50, "output": 10, "requests": 99}), 80
        )
        self.assertAlmostEqual(edition_budget.cost({"input": 100_000, "cache_read": 600_000, "output": 20_000}), 0.038)
        self.assertEqual(edition_budget.target(), 0.20)
        for gone in ("segment", "post_cap", "day_cap", "stage_limit"):
            self.assertFalse(hasattr(edition_budget, gone))

    def test_history_keeps_the_brief_and_ten_turns(self):
        messages = [{"role": "user", "content": "brief"}]
        for i in range(15):
            messages.extend(
                [
                    {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "name": "write",
                                "input": {"content": "x" * 12000, "path": str(i)},
                            }
                        ],
                    },
                    {"role": "user", "content": "done"},
                ]
            )
        before = json.dumps(messages[-20:])
        self.assertGreater(edition_budget.compact(messages), 50000)
        self.assertEqual(messages[0]["content"], "brief")
        self.assertEqual(json.dumps(messages[-20:]), before)

    def test_concurrent_draft_resumes_after_paragraph_conversion(self):
        spec = {
            "edition": "stock",
            "slides": [
                {"type": "cover"},
                {"block": "para", "fact": "Service fees may rise.", "cite": "DOC-1", "who": "customers"},
                {"type": "end"},
            ],
        }
        answer = {
            "2": {
                "heading": "Fees may rise",
                "dek": "Customers could pay more for delivery.",
                "copy": "The fee depends on distance.",
            }
        }
        with (
            tempfile.TemporaryDirectory() as d,
            patch.dict(os.environ, RUNNER_TEMP=d, RM_FLASH_LOG=d + "/log"),
            patch.object(
                flash_agent,
                "call",
                return_value={"content": [{"text": json.dumps(answer)}], "stop_reason": "end_turn"},
            ) as model,
        ):
            with ThreadPoolExecutor(max_workers=3) as pool:
                outputs = list(pool.map(lambda _: edition.draft("stock-example", spec, "DOC-1"), range(3)))
            self.assertEqual(model.call_count, 1)
            self.assertEqual(outputs[0], outputs[2])
            self.assertEqual(len(Path(d, "log").read_text().splitlines()), 1)

    def test_same_day_research_requires_consent_and_reference(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            source = folder / "premarket-2026-12-15"
            source.mkdir()
            (source / "notes.md").write_text("DOC-1: filing")
            fact = {"fact": "Fee income comes from deliveries.", "cite": "DOC-1", "reuseBackground": True}
            (source / "carousel.json").write_text(
                json.dumps({"slides": [fact, {**fact, "cite": "DOC-2"}, {**fact, "reuseBackground": False}]})
            )
            self.assertEqual(len(edition.shared_facts(folder, "2026-12-15", "other")), 1)
            self.assertEqual(edition.shared_facts(folder, "2026-12-14", "other"), [])
            self.assertEqual(edition.shared_facts(folder, "2026-12-15", source.name), [])

    def test_bad_graphic_holds_before_provider(self):
        spec = {
            "edition": "post",
            "slides": [
                {"type": "cover"},
                dict(slide("markets"), who="banks", fact="Example"),
                {"type": "end"},
            ],
        }
        spec["slides"][1]["rows"][0]["value"] = "₹9"
        with patch.object(flash_agent, "call") as call, self.assertRaises(ValueError):
            edition.draft("postmarket-2026-12-15", spec, "EX-01")
        call.assert_not_called()
