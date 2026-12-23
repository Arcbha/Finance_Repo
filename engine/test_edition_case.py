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
            for row in fact_pack.check(ec.read(ec.CASES / slug / "answers/facts.json")["facts"], texts, single_source=True):
                self.assertEqual(row["status"], "OK", f"{slug}: {row['text']}")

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


if __name__ == "__main__":
    unittest.main()
