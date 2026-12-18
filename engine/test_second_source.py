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
        self.assertEqual([r["status"] for r in rows], ["OK","HOLD","HOLD","HOLD"])

    def test_keep_required_items(self):
        s = dict(heading="Big move", block="bullets", bullets=["Big move","Profit fell 5%", "other "*36,"Details"])
        slide_build.fit_body(s)
        self.assertEqual(s["bullets"][0], "Profit fell 5%")
        self.assertEqual(len(s["bullets"]), 3)
        s.update(blockFixed=True, bullets=["Big move"] + s["bullets"])
        slide_build.fit_body(s)
        self.assertEqual(len(s["bullets"]), 4)
