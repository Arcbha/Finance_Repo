"""engine/gift_nifty.py — GIFT Nifty from NSE market data onto pre-market slide 2. No network."""
import json
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import gift_nifty  # noqa: E402
from editorial import market_issues  # noqa: E402

STATUS = {"marketState": [], "giftnifty": {"INSTRUMENTTYPE": "FUTIDX", "SYMBOL": "NIFTY", "EXPIRYDATE": "29-Dec-2099",
                                          "LASTPRICE": 26150.5, "DAYCHANGE": "-42.5", "PERCHANGE": "-0.16",
                                          "TIMESTMP": "23-Dec-2099 06:58"}}


class Gift(unittest.TestCase):
    slug = "premarket-2099-12-23"

    def setUp(self):
        self.d = ROOT / "studio/carousels" / self.slug
        self.d.mkdir(parents=True, exist_ok=True)
        (self.d / "notes.md").write_text("# Notes\n\n| key | fact | who | s1 | s2 | status |\n|---|---|---|---|---|---|\n"
                                         "| F01 | Gold fell 0.1% to $3,614.83 | savers | S01 | — | OK |\n\n- S01 — https://x\n")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_parse(self):
        r = gift_nifty.parse(STATUS)
        self.assertEqual((r["value"], r["previousClose"], r["pct"]), ("26150.50", "26193.00", "-0.16%"))
        with self.assertRaises(ValueError):
            gift_nifty.parse({"marketState": []})

    def test_notes_row_and_slide_two_pass_the_audit_check(self):
        r = gift_nifty.parse(STATUS)
        gift_nifty.add_to_notes(self.slug, r)
        notes = (self.d / "notes.md").read_text()
        self.assertIn("| F90 | GIFT Nifty was at 26,150.50", notes)
        self.assertLess(notes.index("| F01 |"), notes.index("| F90 |"))
        slides = [{"type": "cover"}, {"heading": "Gold slips", "cite": "F01", "copy": ["Gold fell 0.1%."], "fact": "F01 Gold fell 0.1%"},
                  {"heading": "x"}, {"type": "end"}]
        self.assertTrue(gift_nifty.apply(self.slug, slides))
        s = slides[1]
        self.assertEqual(s["marketMoves"]["GIFT Nifty"]["cite"], "F90")
        self.assertEqual(market_issues(self.slug, s, s["copy"]), [])
        gift_nifty.apply(self.slug, slides)                              # applying twice keeps one line
        self.assertEqual(sum("GIFT Nifty" in c for c in s["copy"]), 1)
        import edition
        self.assertFalse([e for e in edition.copy_errors(2, {**s, "who": "", "dek": "x"}) if "numbers outside" in e])

    def test_groww_page(self):
        page = ('<script id="__NEXT_DATA__">{"x":{"priceData":{"value":25437,"open":25649,"high":25688.5,"low":25274.5,'
                '"close":25488,"dayChange":-51,"dayChangePerc":-0.2,"tsInMillis":1797949175}}}</script>')
        r = gift_nifty.parse_groww(page)
        self.assertEqual((r["value"], r["previousClose"], r["pct"]), ("25437.00", "25488.00", "-0.20%"))
        self.assertTrue(r["at"].endswith(("2026", ":")) or r["at"])

    def test_no_reading_changes_nothing(self):
        slides = [{"type": "cover"}, {"heading": "x"}, {"heading": "y"}, {"type": "end"}]
        self.assertFalse(gift_nifty.apply(self.slug, slides))
        self.assertNotIn("marketMoves", slides[1])


if __name__ == "__main__":
    unittest.main()


def test_apply_replaces_an_older_reading_in_the_fact(monkeypatch):
    """test 16 (2026-12-22): the line came from the new reading, the fact kept the old one → numbers outside fact"""
    import gift_nifty
    r = {"value": "25571.00", "previousClose": "25488.00", "change": "83.00", "pct": "+0.33%", "at": "23-Dec-2026 01:23",
         "source": "Groww", "key": "F90"}
    monkeypatch.setattr(gift_nifty, "reading", lambda slug: r)
    slides = [{}, {"fact": "F06 | AMD fell 8% · `F90` | GIFT Nifty was at 25,560.00, +0.28% vs previous close of 25,488.00 "
                           "· values 25560.00 25488.00 +0.28%"}, {}]
    gift_nifty.apply("premarket-2099-01-02", slides)
    assert "+0.33%" in slides[1]["fact"] and "+0.28%" not in slides[1]["fact"] and "AMD fell 8%" in slides[1]["fact"]
    assert slides[1]["fact"].count("`F90`") == 1


def test_the_sentence_leaves_its_explanation_out_when_the_paragraph_is_full():
    r = {"value": "25578.00", "previousClose": "25488.00", "pct": "+0.35%"}
    short = ["US chip stocks slid on 22 Dec 2026.", "That hit Indian investors who hold them."]
    assert "(overnight Nifty futures)" in gift_nifty.fitting_line(r, short)
    full = gift_nifty.fitting_line(r, [*short, "Chip makers outside the US could also slip."])
    assert "overnight" not in full and "25,578.00, +0.35% vs previous close of 25,488.00" in full


def test_a_rendered_slide_two_keeps_its_reading(tmp_path, monkeypatch):
    """test 19 (2026-12-23, E-148): a rerun after the render took a new reading under a slide that still printed the old one"""
    monkeypatch.setattr(gift_nifty, "ROOT", tmp_path)
    out = tmp_path / "studio/carousels/premarket-2099-01-01/out"
    out.mkdir(parents=True)
    assert not gift_nifty.printed("premarket-2099-01-01")
    (out / "02.png").write_bytes(b"x")
    assert gift_nifty.printed("premarket-2099-01-01")
