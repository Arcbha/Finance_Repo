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
            rows = fact_pack.check(ec.read(ec.CASES / slug / "answers/facts.json")["facts"], texts, single_source=True, dates=bool(ef.deep(slug)))
            if {"post", "paid"} & set(ec.read(ec.CASES / slug / "case.json")):         # a paid answer has its own mistakes: enough must be right
                self.assertGreaterEqual(sum(r["status"] == "OK" for r in rows), 10, slug)
                continue
            for row in rows:
                self.assertEqual(row["status"], "OK", f"{slug}: {row['text']}")

    def test_the_lock_in_article_backs_its_own_facts_and_no_others(self):
        """paid midday test of 2026-12-23: three of six facts refused though the article printed them (E-175)"""
        art = {"S01": (ec.CASES / "articles/ipo-lock-in.md").read_text()}

        def status(*texts):
            return [r["status"] for r in fact_pack.check([{"id": f"F{n}", "text": t, "sources": ["S01"]} for n, t in enumerate(texts)], art, True, dates=True)]
        right = status(
            "Pre-listing shareholder lock-ins worth $103 billion across 142 recently listed companies are scheduled to expire by 31 March 2027",
            "Based on NSE's share price of Rs 2,629 as of 17 December 2026, the 222.04 crore unlocking shares are valued at about Rs 5.84 lakh crore",
            "Around 222.04 crore NSE shares worth ₹5.84 lakh crore unlock on 24 March 2027",
            "SBI Funds Management shares were trading 7% below the IPO price of Rs 574 on 17 December 2026",
            "Jio Platforms' three-month lock-in on 3.62 crore shares, 0.4% of its equity, ends on 25 January 2027",
            "Shiprocket's six-month lock-in on 48.79 crore shares, 67% of its equity, expires on 19 February 2027",
            "Aditya Infotech has gained 552% over its IPO price, and 2.36 crore shares unlock on 4 February 2027",
            "Nuvama says not all of the $103 billion of shares will come for sale, because promoters hold a sizable portion")
        self.assertEqual(right, ["OK"] * 8)
        wrong = status("SBI Funds Management shares were trading 47% above their IPO price", "Shiprocket's lock-in covers 70% of its equity",
                       "Moneyview shares worth Rs 5,513 crore unlock")
        self.assertNotIn("OK", wrong)
        plain = status("Nuvama said that not all locked-in shares will come for sale, as a sizable portion is held by Promoter & Group.",     # no figure (E-186)
                       "Nuvama said all locked-in shares will come for sale, as a sizable portion is held by Promoter & Group.")
        self.assertEqual(plain, ["OK", "HOLD"])

    def test_a_company_keeps_its_figures_past_a_person_and_a_place(self):
        """test 21 (2026-12-24): "the company" became the manager named before it, and "Consulting revenue" a company"""
        art = (ec.CASES / "articles/accenture-q1.md").read_text()
        for fact in ("Accenture reported first-quarter revenue of $19.44 billion, beating analysts' average estimate of $19.33 billion.",
                     "Accenture's consulting revenue rose 5% to $9.82 billion, topping the $9.63 billion analyst estimate."):
            self.assertTrue(fm.backs(fact, art, fact_pack.NOT_FIGURES), fact)
        self.assertFalse(fm.backs("Infosys reported first-quarter revenue of $19.44 billion.", art, fact_pack.NOT_FIGURES))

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

    def test_a_term_may_be_explained_by_the_next_sentence_of_the_slide(self):
        import editorial
        said = lambda *copy: editorial.jargon_issues([(2, "Lock-ins on $103 billion of shares end by 31 March")] + list(copy))  # noqa: E731
        self.assertEqual(said((2, "A lock-in bars early investors from selling. Who is biggest?")), [])
        self.assertEqual(len(said((2, "Who is biggest?"))), 1)
        own = lambda x: editorial.jargon_issues([(2, x)])  # noqa: E731
        self.assertEqual(own("Lock-ins temporarily prevent shareholders selling after an IPO."), [])       # E-190
        self.assertEqual(len(own("Lock-ins end on Friday.")), 1)
        self.assertEqual(len(said((3, "A lock-in bars early investors from selling."))), 1)      # a slide later is too late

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
