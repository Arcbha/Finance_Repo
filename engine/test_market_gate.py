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


def test_fetch_errors_name_their_cause(monkeypatch):
    import second_source

    def closes(name, symbol, day, fetch=None):
        raise OSError("HTTP Error 429: Too Many Requests")
    monkeypatch.setattr(second_source, "closes", closes)
    r = mg.check("premarket", at("2026-12-22", 6, 45), hol=set())
    assert not r["ok"] and "429" in r["error"]
