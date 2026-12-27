"""the facts of evening-2026-12-27-v3 that the check lost: a moved record date, and what "the stock" did in an article about one company (E-597).
The article below is written for the test in the shape of the real one."""
import fact_pack
import fig_meaning

ART = """# Stock split: Meera Rao's Alpha portfolio stock to split into 5 shares, up 40% in 1 yr - Check record date

Stock split alert: Bharat Panels shares will remain in focus. The board of directors has revised stock split record date to Friday, January 8, 2027. Earlier, the board had fixed December 28 as the record date to determine the eligibility of shareholders.

Bharat Panels share price trend

The stock has surged 40% in one year, 32% in two years, and 83% in three years.

Shares of Bharat Panels touched their 52-week high level of ₹4,160.25 per share on July 22, 2026. The stock dipped to its 52-week low level of ₹2,118.55 per share on December 26, 2025.
"""


def state(text):
    return fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": ART}, single_source=True, dates=True)[0]["status"]


def test_a_moved_day_told_in_two_sentences_is_kept():
    assert state("Bharat Panels' board revised the stock split record date to Friday, January 8, 2027, from an earlier fixed date of December 28.") == "OK"
    assert state("The stock split record date, earlier fixed for December 28, was revised by the board to January 8.") == "OK"


def test_the_two_days_are_never_swapped_or_replaced():
    for wrong in ("Bharat Panels' board revised the stock split record date to December 28, from an earlier fixed date of January 8, 2027.",
                  "Bharat Panels' board revised the stock split record date to January 9, 2027, from an earlier fixed date of December 28.",
                  "Bharat Panels' board revised the stock split record date to January 8, 2027, from an earlier fixed date of December 26.",
                  "Bharat Panels' board fixed the stock split record date for January 8 and December 28."):
        assert state(wrong) != "OK", wrong


def test_a_day_that_was_not_moved_stays_out():
    art = ART.replace("has revised", "has not revised")
    assert not fact_pack.moved_day("The board revised the stock split record date to January 8, from December 28.", art)


def test_the_stock_is_the_company_s_own():
    assert state("Bharat Panels shares have surged 40% in one year and 32% in two years.") == "OK"
    assert state("Bharat Panels shares touched a 52-week high of ₹4,160.25 on July 22, 2026, and a 52-week low of ₹2,118.55 on December 26, 2025.") == "OK"
    for wrong in ("Bharat Panels shares have fallen 40% in one year.", "Bharat Panels shares have surged 41% in one year.",
                  "Zenith Steel shares have surged 40% in one year and 32% in two years."):
        assert state(wrong) != "OK", wrong


def test_gold_is_still_a_thing_of_its_own():
    art = "# Gold slips as traders wait\n\nKitco Metals said buyers were cautious. The price of gold has declined 14% since June.\n"
    assert not fig_meaning.backs("Kitco Metals has declined 14% since June.", art)
