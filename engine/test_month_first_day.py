"""A weekday with its date is one day: code never changes the weekday and leaves the date. Synthetic lines; the calendar is the real one."""
import pytest
import fact_pack as f

LOWER = "The rupee and the Nifty closed lower."


@pytest.mark.parametrize("at,said,source,want", [
    ("2026-12-24T19:00:00+05:30", "The rupee closed at 92.93 per dollar on Friday, December 25.", LOWER, "The rupee closed at 92.93 per dollar on Thursday, December 24."),
    ("2026-12-20T21:00:00+05:30", "The Nifty fell 0.4% on Sunday, December 20, 2026.", LOWER, "The Nifty fell 0.4% on Friday, December 18, 2026."),
    ("2026-12-19T09:00:00+05:30", "Lupin shares rose 3% on Friday, December 18.", LOWER, "Lupin shares rose 3% on Friday, December 18."),
    ("2026-12-20T21:00:00+05:30", "The Nifty fell 0.4% on Sunday, 20 December 2026.", LOWER, "The Nifty fell 0.4% on Friday, 18 December 2026.")])
def test_the_weekday_and_the_date_move_together(at, said, source, want):
    assert f.session_day(said, f"# X\n{at}\n\n{source}") == (want, "")


def test_a_date_the_article_prints_is_held_and_not_half_changed():
    said = "The rupee closed at 92.93 per dollar on Friday, December 25."
    text, why = f.session_day(said, f"# X\n2026-12-24T19:00:00+05:30\n\n{said}")
    assert text == said and "did not trade" in why
