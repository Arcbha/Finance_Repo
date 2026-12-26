"""E-462: a page's heading run into the next sentence is no fact, and what a reader should own is advice (saved text of midday-2026-12-26-v3)"""
import pytest

import fact_pack


def test_a_heading_glued_after_a_percentage_is_seen():
    assert fact_pack.GLUED.search("MCX gold price down nearly 30%Notably, Gold has witnessed significant volatility in 2026.")


@pytest.mark.parametrize("line", ["RVNL's share price has declined by 2.34% over two weeks and 46.89% over one year.", "PhonePe’s share rose to 18.45% From April."])
def test_a_plain_sentence_stands(line):
    assert not fact_pack.GLUED.search(line)


@pytest.mark.parametrize("line", [
    "Gold should be part of a diversified portfolio with an allocation of approximately 5% to 10%, said an analyst.",
    "Short to medium term investors should consider buying gold in three or four tranches.",
    "Investors with a long-term perspective should consider accumulating gold gradually.",
    "A holding horizon of at least three to five years would be preferable."])
def test_what_to_own_is_advice(line):
    assert fact_pack.ADVICE.search(line)


@pytest.mark.parametrize("line", [
    "Foreign portfolio investors had utilised about 26.6% of their corporate bond investment limit.",
    "The fund house raised gold to 10% of its portfolio in November 2026.",
    "SEBI said investors should receive the refund within three days.",
    "Medquimica's portfolio spans over-the-counter medicines and branded generics."])
def test_a_report_about_holdings_is_none(line):
    assert not fact_pack.ADVICE.search(line)


def test_advice_is_held_even_when_its_figures_are_printed():
    text = "Gold should be part of a diversified portfolio with an allocation of 5% to 10%, said Kotak Neo."
    row = fact_pack.check([{"id": "F01", "text": text, "sources": ["S1"]}], {"S1": "# Gold\n\n" + text}, single_source=True)[0]
    assert (row["status"], row["reason"]) == ("HOLD", "advice")
