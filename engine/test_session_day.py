"""a price can only close or move on a day the market traded (error-log E-324)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest  # noqa: E402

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


SUNDAY = "2026-12-20T10:00:00+05:30"
NEWS = ("Kaveri Foods said on Saturday that its quarterly profit rose 9% to ₹310 crore.", "The company gained approval on Sunday for a ₹90 crore plant.",
        "The government said on Saturday that GST collections rose 8% to ₹1.9 lakh crore.", "Profit rose 9% to ₹310 crore, the company said on Saturday.",
        "On Saturday, the company said its shares rose 40% this year.", "The bank opened 40 branches on Sunday at a cost of ₹12 crore.",
        "Shares rose 3% last week after the drugmaker gained approval on Saturday.", "Its market share rose to 12%, the firm said on Sunday.",
        "The company announced on Saturday, 19 December 2026 that it would buy back shares at ₹425 each.", "Kaveri Foods acquired the plant on Sunday for ₹90 crore, and profit rose.",
        "The regulator approved the merger on Saturday, 19 December, and the shares gained approval for listing.", "The IPO opened on Saturday for shares at ₹425 each, the company said.",
        "Dubai's stock market rose 1% on Sunday.", "Wall Street futures opened largely flat on Sunday evening, December 20.", "Bitcoin fell 4% on Saturday.",
        "Gold prices rose 2% on Saturday in Delhi's retail market.", "The stock fell close to its 52-week low of ₹160 recorded on 13 December last year.", "The board met on Sunday and its loss widened to ₹40 crore; revenue fell.")


@pytest.mark.parametrize("x", NEWS)
def test_the_day_of_the_news_is_never_moved(monkeypatch, x):
    """my first fix moved "said on Saturday" to Friday: any "rose" beside a ₹ was read as a price (Account 2, E-366)"""
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    assert day(x, f"# X\n{SUNDAY}\n\n{x}") == (x, "")


def test_a_price_of_a_closed_day_is_still_put_right(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    for x, right in (("Kaveri Foods shares rose 9% to ₹310 on Saturday.", "Kaveri Foods shares rose 9% to ₹310 on Friday."),
                     ("On Saturday, the Nifty closed at 25,488.", "On Friday, the Nifty closed at 25,488."),
                     ("The stock opened at ₹300, and fell 2% on Saturday.", "The stock opened at ₹300, and fell 2% on Friday."),
                     ("The company said its shares rose 5% on Saturday.", "The company said its shares rose 5% on Friday.")):
        assert day(x, f"# X\n{SUNDAY}\n\n{x}") == (right, ""), x


def test_last_friday_is_that_friday(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    source = "# Rupee\n2026-12-24T18:13:00+05:30\n\nThe rupee closed at 92.28 per dollar last Friday."
    for x in ("The rupee closed at 92.28 per dollar on Friday, 18 December 2026.", "The rupee closed at 92.28 per dollar on Friday."):
        assert day(x, source) == (x, "")


def test_a_special_session_on_a_weekend_was_a_session(monkeypatch):
    monkeypatch.setattr(market_gate, "holidays", lambda: HOLIDAYS)
    x = "The Sensex closed 200 points higher on Saturday."
    assert day(x, f"# X\n{SUNDAY}\n\nNSE held a special live trading session. {x}") == (x, "")
