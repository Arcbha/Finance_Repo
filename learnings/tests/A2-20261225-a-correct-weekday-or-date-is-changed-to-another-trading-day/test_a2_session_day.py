"""Account 2: only the day of a price is a trading day. All inputs here are synthetic. Copy into engine/ to run."""
import pytest
import fact_pack as f


def day(text, source, at="2026-12-20T10:00:00+05:30"):
    return f.session_day(text, f"# X\n{at}\n\n{source}")


@pytest.mark.parametrize("x", (
    "Lupin said on Saturday that its quarterly profit rose 12% to ₹500 crore.",
    "The government said on Saturday that GST collections rose 8% to ₹1.9 lakh crore.",
    "The company gained approval on Sunday for a ₹200 crore plant.",
    "Gold prices rose 2% on Saturday in Delhi's retail market.",
    "Dubai's stock market rose 1% on Sunday.",
    "Wall Street futures opened largely flat on Sunday evening, December 20."))
def test_a_day_that_dates_no_indian_price_stays(x):
    assert day(x, x) == (x, "")


def test_last_friday_is_that_friday():
    x = "The rupee closed at 92.28 per dollar on Friday, 11 December 2026."
    assert day(x, "The rupee closed at 92.28 per dollar last Friday.", "2026-12-15T10:00:00+05:30") == (x, "")


def test_a_close_on_a_holiday_is_still_put_right():
    x = "The rupee closed at 92.93 per dollar on Friday."
    assert day(x, x, "2026-12-24T19:00:00+05:30")[0] == "The rupee closed at 92.93 per dollar on Thursday."
