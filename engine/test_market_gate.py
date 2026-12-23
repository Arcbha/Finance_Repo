"""P0-B task 2: market data is checked by plain HTTP before any model; post-market ladder 16:00/16:30/17:30/19:00 IST."""
from datetime import date, datetime, time
from pathlib import Path

import market_gate as mg

IST = mg.IST
FULL = {"Nifty 50": {"close": "25900.60", "change": "+0.10%", "date": "x"},
        "Sensex": {"close": "84459.91", "change": "+0.05%", "date": "x"}}


def at(d, h, m):
    return datetime.combine(date.fromisoformat(d), time(h, m), IST)


def test_postmarket_waits_for_16_00_without_fetching():
    called = []
    r = mg.check("postmarket", at("2026-12-22", 15, 20), fetch=lambda d: called.append(d) or FULL, hol=set())
    assert not r["ok"] and r["retry_at"].startswith("2026-12-22T16:00") and not called and r["model_calls"] == 0


def test_postmarket_ladder_rungs():
    nothing = lambda d: {}
    for (h, m), want in {(16, 0): "16:30", (16, 31): "17:30", (17, 30): "19:00"}.items():
        r = mg.check("postmarket", at("2026-12-22", h, m), fetch=nothing, hol=set())
        assert not r["ok"] and r["retry_at"][11:16] == want, (h, m, r)
    r = mg.check("postmarket", at("2026-12-22", 19, 0), fetch=nothing, hol=set())
    assert not r["ok"] and "retry_at" not in r            # last rung: block, no rerun


def test_postmarket_passes_with_todays_closes():
    seen = []
    r = mg.check("postmarket", at("2026-12-22", 16, 0), fetch=lambda d: seen.append(d) or FULL, hol=set())
    assert r["ok"] and seen == [date(2026, 12, 22)]


def test_premarket_reads_the_previous_market_day_over_a_holiday_and_weekend():
    seen = []
    mg.check("premarket", at("2026-12-28", 6, 45), fetch=lambda d: seen.append(d) or FULL, hol={"2026-12-25"})
    assert seen == [date(2026, 12, 24)]


def test_gate_parks_postmarket_and_observes_premarket(tmp_path, monkeypatch):
    monkeypatch.setattr(mg, "record", lambda slug, res: None)
    monkeypatch.setattr(mg, "ROOT", tmp_path)
    monkeypatch.setattr(mg, "Path", lambda p: tmp_path / Path(p).name)
    monkeypatch.setattr(mg, "modes", lambda: {"postmarket": "enforce", "premarket": "observe"})
    assert mg.gate("postmarket", "postmarket-2026-12-22", at("2026-12-22", 16, 0), fetch=lambda d: {}) == 75
    assert (tmp_path / "codex_studio_reset").read_text().startswith("2026-12-22T16:30")
    assert (tmp_path / "market_wait").exists() and (tmp_path / "planner_parked").exists()
    assert mg.gate("premarket", "premarket-2026-12-22", at("2026-12-22", 7, 0), fetch=lambda d: {}) == 0
    assert mg.gate("carousel", "x", at("2026-12-22", 7, 0), fetch=lambda d: {}) == 0


def test_fetch_errors_are_a_miss_not_a_crash():
    def boom(d):
        raise OSError("refused")
    r = mg.check("postmarket", at("2026-12-22", 16, 0), fetch=boom, hol=set())
    assert not r["ok"] and "refused" in r["error"]


def chart(rows, meta_extra=None, sym="^NSEI"):
    import json as j
    ts = [int(datetime.combine(date.fromisoformat(d), time(9, 15), IST).timestamp()) for d, _ in rows]
    return j.dumps({"chart": {"result": [{"meta": {"symbol": sym, **(meta_extra or {})}, "timestamp": ts,
                                          "indicators": {"quote": [{"close": [c for _, c in rows]}]}}]}})


def test_read_close_daily_row():
    q = mg.read_close("Nifty 50", date(2026, 12, 21), fetch=lambda u: chart([("2026-12-18", 100.0), ("2026-12-21", 101.0)]))
    assert q["close"] == "101.00" and q["change"] == "+1.00%" and q["how"] == "daily row"


def test_read_close_null_row_uses_meta_only_after_the_close():
    t = int(datetime.combine(date(2026, 12, 21), time(15, 31), IST).timestamp())
    rows = [("2026-12-18", 100.0), ("2026-12-21", None)]
    q = mg.read_close("Nifty 50", date(2026, 12, 21),
                      fetch=lambda u: chart(rows, {"regularMarketTime": t, "regularMarketPrice": 102.0}))
    assert q["close"] == "102.00" and "meta" in q["how"]
    early = int(datetime.combine(date(2026, 12, 21), time(11, 0), IST).timestamp())
    try:
        mg.read_close("Nifty 50", date(2026, 12, 21), fetch=lambda u: chart(rows, {"regularMarketTime": early,
                                                                                   "regularMarketPrice": 99.0}))
        assert False
    except ValueError as exc:
        assert "21 Dec=null" in str(exc)


def test_read_close_names_a_wrong_symbol():
    try:
        mg.read_close("Nifty 50", date(2026, 12, 21), fetch=lambda u: chart([("2026-12-21", 1.0)], sym="NSEI"))
        assert False
    except ValueError as exc:
        assert "not ^NSEI" in str(exc)


def test_fetch_errors_name_their_cause(monkeypatch):
    def boom(name, day, fetch=None):
        raise OSError("HTTP Error 429: Too Many Requests")
    monkeypatch.setattr(mg, "read_close", boom)
    r = mg.check("premarket", at("2026-12-22", 6, 45), hol=set())
    assert not r["ok"] and "429" in r["error"]


def test_an_earlier_days_post_leaves_out_live_blogs(tmp_path, monkeypatch):
    """a live blog read tonight carries 18 Dec's session and later (E-167)"""
    import fact_pack
    monkeypatch.setattr(fact_pack, "ROOT", tmp_path)
    for day in ("2026-12-18", "2099-01-01"):
        (tmp_path / "news/morning" / day).mkdir(parents=True)
        (tmp_path / "news/morning" / day / "candidates.json").write_text(
            '{"candidates": [{"links": ["https://economictimes.indiatimes.com/markets/stocks/live-blog/x/136806568.cms", '
            '"https://www.livemint.com/market/a.html"]}]}')
    assert fact_pack.candidate_urls("premarket-2026-12-18-v2", 8) == ["https://www.livemint.com/market/a.html"]
    assert len(fact_pack.candidate_urls("premarket-2099-01-01", 8)) == 2              # today's or a later post keeps them
