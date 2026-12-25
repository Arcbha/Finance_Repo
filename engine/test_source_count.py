"""carousel.named_sources: the audit said "each with two named sources" of facts that rest on one article"""
from carousel import named_sources

PACK = "| key | fact (as it goes on screen) | who | source 1 | source 2 | status |\n|---|---|---|---|---|---|\n"
OLD = "| key | fact | source 1 | source 2 |\n|---|---|---|---|\n"


def test_one_article_is_said_to_be_one():
    assert named_sources("| F02 | Shares closed at ₹349.80. | shareholders | S01 | — | OK |", PACK) == (["S01", "—"], True)


def test_two_articles_are_two():
    assert named_sources("| F02 | Shares closed at ₹349.80. | shareholders | S01 | S03 | OK |", PACK) == (["S01", "S03"], False)


def test_a_held_fact_is_not_excused():
    assert named_sources("| F02 | Completion is expected in six months. | shareholders | S01 | — | HOLD |", PACK)[1] is False


def test_a_table_without_who_is_read_as_before():
    assert named_sources("| F1 | Shares closed at ₹349.80. | ET | Mint |", OLD) == (["ET", "Mint"], False)


def test_the_engines_market_rows_stand_on_exchange_data():
    for src in ("NSE market data", "Groww market data", "exchange session data (Yahoo Finance)"):
        assert named_sources(f"| F90 | GIFT Nifty was at 25,472.50. | traders | {src} | — | OK |", PACK)[1]
    assert not named_sources("| F07 | A rumour. | traders | a blog (via search) | — | OK |", PACK)[1]
