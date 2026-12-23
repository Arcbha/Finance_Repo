"""GIFT Nifty on slide 2 is a pre-open reading: one taken after 09:15 of the post's day never replaces it (E-146)"""
import gift_nifty


def test_an_afternoon_reading_is_no_pre_open_reading():
    late = lambda at, slug="premarket-2026-12-23": gift_nifty.after_open(slug, {"at": at})  # noqa: E731
    assert late("23-Dec-2026 17:41") and late("23-Dec-2026 09:15", "premarket-2026-12-23-v9")
    assert not late("23-Dec-2026 08:05") and not late("22-Dec-2026 23:59") and not late("")


def test_a_reading_that_stays_is_written_back_into_the_notes(tmp_path, monkeypatch):
    slug = "premarket-2026-12-23"
    d = tmp_path / "studio/carousels" / slug
    d.mkdir(parents=True)
    monkeypatch.setattr(gift_nifty, "ROOT", tmp_path)
    row = lambda v, at: {"value": v, "previousClose": "25488.00", "change": "-10.00", "pct": "-0.04%", "at": at, "source": "Groww"}  # noqa: E731
    gift_nifty.add_to_notes(slug, row("25478.00", "23-Dec-2026 07:38"))
    for fetched in ((row("25486.50", "23-Dec-2026 17:41"), ""), (None, "HTTP 503")):
        (d / "notes.md").write_text("| F01 | Oil climbed. | you | a | b | OK |\n")          # the facts were written again
        monkeypatch.setattr(gift_nifty, "fetch", lambda f=fetched: f)
        assert gift_nifty.notes(slug) == 0
        assert "25,478.00" in (d / "notes.md").read_text() and gift_nifty.reading(slug)["at"].endswith("07:38")
