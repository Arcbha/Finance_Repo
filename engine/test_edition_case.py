"""engine/edition_case.py and what its saved stories taught the fact check (2026-12-23). The whole build of a case takes minutes, so
here only the parts that need no render: the saved web, the facts stage's verdict on every case, and the plan's name check."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402
import edition_case as ec  # noqa: E402
import edition_flow as ef  # noqa: E402
import fact_pack  # noqa: E402
import fig_meaning as fm  # noqa: E402


class SavedStories(unittest.TestCase):
    def test_every_fact_of_a_saved_story_is_found_in_its_articles(self):
        self.assertGreaterEqual(len(ec.names()), 3)
        for slug in ec.names():
            pages = ec.read(ec.CASES / slug / "web.json")["read"].values()
            texts = {f"S{n:02}": f"# {p['headline']}\n{p['published']}\n\n" + "\n\n".join(p["paragraphs"]) for n, p in enumerate(pages, 1)}
            rows = fact_pack.check(ec.read(ec.CASES / slug / "answers/facts.json")["facts"], texts, single_source=True)
            if "post" in ec.read(ec.CASES / slug / "case.json"):         # a paid answer has its own mistakes: enough must be right
                self.assertGreaterEqual(sum(r["status"] == "OK" for r in rows), 10, slug)
                continue
            for row in rows:
                self.assertEqual(row["status"], "OK", f"{slug}: {row['text']}")

    def test_answers_of_a_stage_come_in_order_and_the_last_one_stays(self):
        got = ec.replies(ec.CASES / "premarket-2026-12-23-v8/answers", "plan")
        self.assertEqual(len(got), 2)
        first, second = got
        self.assertEqual([ec.take(got), ec.take(got), ec.take(got)], [first, second, second])

    def test_a_case_answers_only_what_it_saved(self):
        case = ec.CASES / "postmarket-2026-12-21-v2"
        with patch.dict(os.environ, {"RM_CASE": str(case)}):
            fetch = ec.saved_web("fetch", lambda url: self.fail("the real web was asked"))
            got = ef.session("Bank Nifty", ef.parse(case.name)[1], fetch)
            self.assertEqual((got["open"], got["value"]), ("63796.15", "62923.50"))
            with self.assertRaises(OSError):
                fetch("https://example.invalid/other")

    def test_no_case_leaves_the_real_reader_alone(self):
        with patch.dict(os.environ):
            os.environ.pop("RM_CASE", None)
            self.assertIs(ec.saved_web("read", print), print)


class SaidInAnArticle(unittest.TestCase):
    PAGE = ("# Patanjali Foods shares hit a low\n2026-12-21\n\nPatanjali Foods fell on Monday after it paused a buyback. The stock declined "
            "as much as 5.34% to hit a low of Rs 294.60 on the BSE.\n\nTata Steel gained in the same session. Its volume rose 40%.")

    def test_the_stock_is_the_company_named_before_it(self):
        self.assertTrue(fm.backs("Patanjali Foods declined as much as 5.34% to a low of ₹294.60", self.PAGE))
        self.assertTrue(fm.backs("Tata Steel volume rose 40%", self.PAGE))

    def test_another_company_or_direction_is_still_refused(self):
        self.assertFalse(fm.backs("Tata Steel declined as much as 5.34%", self.PAGE))
        self.assertFalse(fm.backs("Patanjali Foods volume rose 40%", self.PAGE))
        self.assertFalse(fm.backs("Patanjali Foods rose 5.34%", self.PAGE))
        self.assertFalse(fm.backs("Patanjali Foods fell to $294.60", self.PAGE))

    def test_fallen_is_a_fall(self):
        page = "Gold has fallen about 17% so far in 2026."
        self.assertTrue(fm.backs("Gold fell about 17% so far in 2026", page))
        self.assertFalse(fm.backs("Gold rose about 17% so far in 2026", page))

    def test_a_common_word_is_not_a_short_name(self):
        names = lambda line: carousel.short_names(["Battery Smart"], [(3, line)], "")  # noqa: E731
        self.assertEqual(names("Drivers rent the battery from Battery Smart"), [])
        self.assertTrue(names("Now Battery wants more money"))
        self.assertTrue(names("BATTERY WANTS MORE"))


class WritingRulesBeforePictures(unittest.TestCase):
    """E-169: the audit's writing gate stopped three stories at the render, after every picture was bought"""
    def spec(self, line):
        return {"slides": [{"type": "cover", "heading": "Belrise Industries hit a record"},
                           {"heading": "Belrise Industries earns 13.5%", "dek": "AE Group keeps more of each sale.", "block": "para", "copy": [line]},
                           {"type": "end"}]}

    def found(self, line, nums=(2,)):
        import slide_build
        with patch.object(slide_build, "problems", return_value=[]):
            return slide_build.check_all(self.spec(line), list(nums), {}, set())

    def test_the_words_call_is_told(self):
        self.assertIn("standalone definition", str(self.found("Margin is what is left of each sale after running costs.")))
        self.assertIn("ends on", str(self.found("Mk1A jets have waited two years for this.")))
        self.assertIn("unexplained", str(self.found("The margin doubled last year.")))
        self.assertEqual(self.found("Costs eat most of a sale in bike frames."), {})

    def test_only_the_slides_asked_about(self):
        self.assertEqual(self.found("Mk1A jets have waited two years for this.", nums=()), {})

    def test_a_locked_headline_that_opens_on_it_is_the_plans_to_fix(self):
        import editorial_coordinator
        plan = ec.read(ec.CASES / "midday-2026-12-21-v3/answers/plan.json")
        said = lambda p: [x for x in editorial_coordinator.validate(p, 8, "", "midday-2026-12-21-v3") if "opens on" in x]  # noqa: E731
        self.assertEqual(said(plan), [])
        plan["slides"][5]["heading"] = "It had to put out over 3 lakh batteries"
        self.assertEqual(len(said(plan)), 1)


if __name__ == "__main__":
    unittest.main()
