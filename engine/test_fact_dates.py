"""fact_pack.dated_as: the figures of a fact were compared with the article, its day and fiscal year were not"""
import pytest

import fact_pack

SRC = ("# Vedanta Aluminium Metal falls 4%\n2026-12-19T10:33:28+05:30\n\nShares of Vedanta Aluminium Metal closed at ₹349.80 on Friday, down 4.19%. "
       "The company listed on June 15. Its board meets between 22 and 24 December. Vedanta Aluminium Metal earned a net profit of ₹73 crore in the September quarter of FY27.")


def verdict(text, texts=None, cite=("S01",)):
    r = fact_pack.check([{"id": "F01", "text": text, "sources": list(cite)}], texts or {"S01": SRC}, True)[0]
    return r["status"], r["reason"]


@pytest.mark.parametrize("text", [
    "Vedanta Aluminium Metal closed at ₹349.80 on Friday, 18 December 2026, down 4.19%.",          # "Friday", read from the day of publication
    "Vedanta Aluminium Metal closed at ₹349.80, down 4.19%, after listing on 15 June 2026.",        # "June 15"
    "Vedanta Aluminium Metal closed at ₹349.80, down 4.19%, before a board meeting on 22 December.",      # "between 22 and 24 December"
    "Vedanta Aluminium Metal reported net profit of ₹73 crore in Q2 FY27.",
    "Vedanta Aluminium Metal reported net profit of ₹73 crore in the September quarter of FY2026-27."])
def test_the_articles_own_day_passes(text):
    assert verdict(text) == ("OK", "article")


@pytest.mark.parametrize("text", [
    "Vedanta Aluminium Metal closed at ₹349.80 on 9 December 2026, down 4.19%.",
    "Vedanta Aluminium Metal closed at ₹349.80 on Friday, 19 December 2026, down 4.19%.",           # that day is a Saturday
    "Vedanta Aluminium Metal closed at ₹349.80, down 4.19%, after listing on 16 June 2026.",
    "Vedanta Aluminium Metal reported net profit of ₹73 crore in Q2 FY26."])
def test_another_day_or_year_is_held(text):
    assert verdict(text) == ("HOLD", "date_not_in_source")


def test_a_second_cited_article_may_carry_the_day():
    a = "# Belrise buys AE Group\n2026-12-21T11:00:00+05:30\n\nBelrise Industries agreed to pay €90.82 million for AE Group."
    b = "# Belrise jumps\n2026-12-21T12:00:00+05:30\n\nBelrise Industries told the exchanges on Friday that it had signed the deal for the Spanish firm."
    fact = "On 18 December 2026, Belrise Industries agreed to pay €90.82 million for AE Group."
    assert verdict(fact, {"S01": a, "S02": b}, ("S01", "S02"))[0] == "OK"
    assert verdict(fact, {"S01": a, "S02": b}, ("S01",)) == ("HOLD", "date_not_in_source")


def test_a_source_without_its_own_date_judges_what_it_prints():
    assert fact_pack.dated_as("It closed at ₹10 on 18 December.", "It closed at ₹10 on 18 December.")
    assert not fact_pack.dated_as("It closed at ₹10 on 17 December.", "It closed at ₹10 on 18 December.")
