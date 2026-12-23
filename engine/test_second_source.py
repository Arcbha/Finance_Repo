from datetime import datetime
import json
import unittest

import second_source as src
import slide_build


class Discovery(unittest.TestCase):
    def test_filter(self):
        item = dict(title="Micron profit growth", summary="", outlet="ET", published="2026-12-18T06:00+05:30")
        snap = dict(since="2026-12-17T15:30+05:30", gathered="2026-12-18T07:00+05:30",
                    candidates=[dict(headline=item["title"], summary="", links=["https://mint/a"])])
        links = src.related(snap, [dict(item, link="https://mint/b"), dict(item, link="https://et/a"),
                                   dict(item, link="https://et/b", published="2026-12-18T08:00+05:30")])
        self.assertEqual(links, ["https://et/a"])

    def test_market(self):
        day = datetime.fromisoformat("2026-12-17T15:30+05:30")
        data = dict(meta=dict(symbol="^IXIC", exchangeTimezoneName="America/New_York"),
                    timestamp=[day.timestamp()-86400, day.timestamp()], indicators=dict(quote=[dict(close=[100,105])]))
        def fetch(url):
            return json.dumps({"chart":{"result":[data]}})
        q = src.closes("Nasdaq", "^IXIC", day, fetch)
        self.assertIsNone(src.closes("Nasdaq", "^IXIC", day.replace(day=18), fetch))
        rows = [dict(status="HOLD", text=f"Nasdaq {v}", verified_in=["S01"]) for v in
                ["closed at 105 on 17 Dec", "closed at 105 on 16 Dec", "futures closed at 105 on 17 Dec",
                 "closed at 106 on 17 Dec"]]
        src.corroborate(rows, [q])
        self.assertEqual([r["status"] for r in rows], ["OK","HOLD","HOLD","DROPPED"])

    def test_close_overrides_news(self):
        # 2026-12-18: two outlets printed the mid-session Nasdaq; the close was 24,420.18, +4.14%
        q = dict(name="Nasdaq", date="2026-12-17", close="24420.18", change="+4.14%")
        rows = [dict(status="OK", text=t, verified_in=["S01", "S02"]) for t in (
            "Nasdaq Composite rose 3.86% to 24,353.43 on 17 Dec",
            "Nasdaq Composite rose 4.1% to 24,420 on 17 Dec",
            "Nasdaq jumped 4.14% on 17 Dec; GIFT Nifty at 25,781",
            "Nasdaq fell 4.14% on 17 Dec",
            "Nasdaq futures rose 0.5%")]
        src.corroborate(rows, [q])
        self.assertEqual([r["status"] for r in rows], ["DROPPED", "OK", "OK", "DROPPED", "OK"])
        self.assertIn("M01", rows[1]["verified_in"])
        self.assertIn("close: +4.14%", rows[0]["reason"])

    def test_wrong_cash_close_next_to_futures(self):
        q = dict(name="Nasdaq", date="2026-12-17", close="24420.18", change="+4.14%")
        row = dict(status="OK", text="GIFT Nifty 25,781 on 18 Dec; Nasdaq 24,353.43, +3.86% on 17 Dec")
        src.corroborate([row], [q])
        self.assertEqual(row["status"], "DROPPED")

    def test_keep_required_items(self):
        s = dict(heading="Big move", block="bullets", bullets=["Big move","Profit fell 5%", "other "*36,"Details"])
        slide_build.fit_body(s)
        self.assertEqual(s["bullets"][0], "Profit fell 5%")
        self.assertEqual(len(s["bullets"]), 3)
        s.update(blockFixed=True, bullets=["Big move"] + s["bullets"])
        slide_build.fit_body(s)
        self.assertEqual(len(s["bullets"]), 4)

    def test_displayed_close(self):
        from unittest.mock import patch
        quote = dict(name="Nasdaq", date="2026-12-17", close="24420.18", change="+4.14%")
        row = dict(name="Nasdaq vs prior close, 17 Dec", value="24,353.43", change="+3.86%")
        def issues():
            return src.check_rows("premarket-2026-12-18", [{"rows":[row]}])
        with patch.object(src, "saved_quotes", return_value=[quote]):
            self.assertTrue(issues())
            row.update(value="24,420", change="+4.1%")
            self.assertFalse(issues())
            row.update(change="−4.1%")
            self.assertTrue(issues())
            row.update(name="GIFT Nifty vs prior close, 17 Dec")
            self.assertFalse(issues())

    def test_no_undated_or_mixed_claim_promotion(self):
        q = dict(name="Nasdaq", date="2026-12-17", close="24420.18", change="+4.14%")
        rows = [dict(text="Nasdaq closed at 24,420" + suffix, status="HOLD") for suffix in
                ("", " on 17 Dec 2025", " on 17 Dec after a surprise rate cut")]
        src.corroborate(rows, [q])
        self.assertEqual([x["status"] for x in rows], ["HOLD"]*3)

    def test_a_close_says_how_the_day_went(self):
        """test 21 (premarket-2026-12-18-v2): four slides printed a bare level, and a correct Nifty close was dropped for the range in its
        own comparison"""
        quotes = [dict(name="S&P 500", date="2026-12-17", close="7196.60", change="+3.19%"),
                  dict(name="Nifty 50", date="2026-12-17", close="25660.25", change="-0.03%")]
        rows = [dict(text=x, status="OK", reason="article") for x in (
            "S&P 500 closed at 7196.60 on Thu 17 Dec 2026.",
            "Nifty 50 closed at 25660.25 on Thu 17 Dec 2026 (compare: Within a 25,500–26,000 range).",
            "Nifty 50 closed at 25,812.40 on Thu 17 Dec 2026.",
            "S&P 500 closed at 7196.60 on Thu 17 Dec 2026, up 3.19%.",
            "The Nifty 50 closed at 25660.25 on Thu 17 Dec 2026, ending largely flat in a volatile session.")]
        src.corroborate(rows, quotes)
        self.assertEqual([r["status"] for r in rows], ["OK", "OK", "DROPPED", "OK", "OK"])
        self.assertEqual(rows[0]["text"], "S&P 500 closed at 7,196.60 on Thu 17 Dec 2026, up 3.19% from the previous close.")
        self.assertIn("25,660.25 on Thu 17 Dec 2026, down 0.03% from the previous close", rows[1]["text"])
        self.assertIn("3.19%", rows[0]["figures"])
        self.assertTrue(rows[3]["text"].endswith("up 3.19%."))
        self.assertEqual(rows[4]["text"], "The Nifty 50 closed at 25,660.25 on Thu 17 Dec 2026, down 0.03% from the previous close, "
                                          "ending largely flat in a volatile session.")
