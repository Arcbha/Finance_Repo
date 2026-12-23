"""GIFT Nifty on slide 2 is a pre-open reading: one taken after 09:15 of the post's day never replaces it (E-146)"""
import gift_nifty


def test_an_afternoon_reading_is_no_pre_open_reading():
    late = lambda at, slug="premarket-2026-12-23": gift_nifty.after_open(slug, {"at": at})  # noqa: E731
    assert late("23-Dec-2026 17:41") and late("23-Dec-2026 09:15", "premarket-2026-12-23-v9")
    assert not late("23-Dec-2026 08:05") and not late("22-Dec-2026 23:59") and not late("")
