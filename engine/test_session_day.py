"""a price can only close or move on a day the market traded (error-log E-324)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fact_pack  # noqa: E402
import market_gate  # noqa: E402

HOLIDAYS = {"2026-12-25"}
RUPEE = "# Rupee ends higher\n2026-12-24T18:13:00+05:30\n\nThe rupee closed at 92.93 per dollar on Friday, up 12 paise from its previous close."


def day(text, source=RUPEE):
    return fact_pack.session_day(text, source)


def test_a_close_on_a_holiday_gets_the_session_that_was_meant(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    for said, right in (("on Friday.", "on Thursday."), ("on Friday, 25 December 2026.", "on Thursday, 24 December 2026."),
                        ("on 25 December 2026, up 12 paise from its previous close.", "on 24 December 2026, up 12 paise from its previous close."),
                        ("on Friday, 18 December 2026.", "on Thursday, 24 December 2026.")):
        assert day(f"The rupee closed at 92.93 per dollar {said}") == (f"The rupee closed at 92.93 per dollar {right}", "")


def test_a_day_the_calendar_cannot_settle_is_held(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    noon = "# Markets\n2026-12-23T12:13:00+05:30\n\nThe Sensex fell 100 points on Sunday."
    assert day("The Sensex fell 100 points on Sunday, 20 December.", noon)[1]                       # written while a session ran: which one?
    row = {"id": "F01", "text": "The Sensex fell 100 points on Sunday.", "sources": ["S01"]}
    got = fact_pack.check([row], {"S01": noon}, single_source=True)[0]
    assert (got["status"], got["reason"]) == ("HOLD", "market_shut")


def test_the_fact_table_prints_the_right_day(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    row = {"id": "F01", "text": "The rupee closed at 92.93 per dollar on Friday.", "sources": ["S01"]}
    got = fact_pack.check([row], {"S01": RUPEE}, single_source=True)[0]
    assert got["status"] == "OK" and got["text"].endswith("on Thursday.") and got["asked"] == row["text"]


def test_a_true_day_and_any_other_date_stay(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    for x in ("The rupee closed at 92.93 per dollar on Thursday.", "The rupee closed at 92.93 last Friday.", "US markets will be closed on Friday for Christmas.",
              "The lock-in lifts on 29 December 2026, after the stock gained 420% over its IPO price.", "Shares rose as traders await Friday's inflation report.",
              "Shares rose 2% after profit grew in the quarter ended 31 October 2026.", "Gold traded near ₹1.26 lakh on Friday last week.",
              "The RBI meets on Saturday, 26 December."):
        assert day(x) == (x, ""), x
