"""E-423: a sentence comma is not part of a figure; a filing tells an event."""
import cover_build, poster, creative_director as cd


def test_comma_after_figure():
    for rx in (cover_build.FIG, poster.NUM):
        assert rx.findall("rebounds to ₹3,000, still down over 6%") == ["₹3,000", "6%"]
        assert rx.findall("₹30,000,") == ["₹30,000"]


def test_same_regex_in_both_files():
    assert cover_build.FIG.pattern == poster.NUM.pattern


def test_filing_is_an_event():
    assert cd.says_what_changed("Scripbox Wealth Managers privately files to go public")
    assert not cd.says_what_changed("Bank keeps a file on every loan")
