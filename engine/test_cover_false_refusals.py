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


def test_a_pledge_made_is_an_event_and_pledged_shares_are_not():
    """creative trial, 28 December 2026: the India-EU cover was refused, though its fact says the EU has agreed to give the access"""
    assert cd.says_what_changed("EU pledges steadier access for Indian service firms")
    for head in ("Promoter pledges worry lenders", "Share pledges remain with lenders", "Why EU pledges matter for Indian firms", "Pledges are common at small firms",
                 "Manappuram Finance lends against a moving gold price", "Belrise Industries looks beyond car parts"):
        assert not cd.says_what_changed(head), head
