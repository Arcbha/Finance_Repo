"""a true fact with one word changed is refused, and every true wording passes (each figure stays right, so the figure checks see nothing)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import claims  # noqa: E402
import fact_pack  # noqa: E402
import meaning_words  # noqa: E402

# short made-up articles in the shape of saved ones
RESULTS = ("Honest Foods reports its quarter\n2026-12-18\n\nHonest Foods said revenue from operations rose 35.9% to ₹731.18 crore in the September quarter, up from ₹538.06 crore a year earlier. "
           "The board will consider a buyback of ₹965 crore on 4 January 2027.")
PRICES = "Retail inflation\n2026-12-14\n\nRetail inflation accelerated to 6.17% in November, above the 6% limit for a second straight month."
BANKS = "Banks\n2026-12-23\n\nThe cash shortfall of banks widened to ₹3.52 lakh crore on 22 December 2026. Funds could buy $320 million of the shares."


def status(text, article):
    row = fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": article}, single_source=True, dates=True)[0]
    return row["status"], row["reason"]


@pytest.mark.parametrize("true,wrong,article", [
    ("Honest Foods' revenue rose 35.9% to ₹731.18 crore in the September quarter.", "Honest Foods' net profit rose 35.9% to ₹731.18 crore in the September quarter.", RESULTS),
    ("Honest Foods' revenue was ₹731.18 crore, up 35.9% from a year earlier.", "Honest Foods' revenue was ₹731.18 crore, up 35.9% from the previous quarter.", RESULTS),
    ("Retail inflation accelerated to 6.17% in November.", "Wholesale inflation accelerated to 6.17% in November.", PRICES),
    ("Retail inflation accelerated to 6.17% in November.", "Retail inflation slowed to 6.17% in November.", PRICES),
    ("Retail inflation accelerated to 6.17% in November.", "Retail inflation accelerated to 6.17% in October.", PRICES),
    ("Retail inflation was 6.17%, above the limit for a second straight month.", "Retail inflation was 6.17%, above the limit for a third straight month.", PRICES),
    ("The cash shortfall of banks widened to ₹3.52 lakh crore on 22 December 2026.", "The cash shortfall of banks narrowed to ₹3.52 lakh crore on 22 December 2026.", BANKS),
    ("Funds could buy $320 million of the shares.", "Funds will buy $320 million of the shares.", BANKS),
])
def test_a_fact_with_one_word_changed_is_held(true, wrong, article):
    assert status(true, article)[0] == "OK"
    assert status(wrong, article) == ("HOLD", "word_not_in_source")


FACTS = {"F01": "Vedanta Aluminium Metal's board approved a ₹3,400 crore share buyback on Tue 22 Dec 2026.",
         "F02": "Gold on the MCX fell 1% to ₹1,26,006 per 10 grams on 16 December 2026.",
         "F03": "Sensex closed at 83537.32 on Wed 16 Dec 2026, down 922.59 points, its third straight losing session.",
         "F04": "Harbour Finance's profit in the half year was ₹201 crore, against a loss of ₹1,684 crore in the same period last year."}


def slide(fact, **s):
    rows = [{"id": fact, "text": FACTS[fact]}]
    return claims.slide({"cite": fact, **s}, rows, {k: {"id": k, "text": v} for k, v in FACTS.items()})


@pytest.mark.parametrize("fact,where,true,wrong", [
    ("F01", "heading", "Vedanta Aluminium approves ₹3,400 crore buyback", "Vedanta Aluminium approves ₹3,400 lakh buyback"),
    ("F01", "heading", "Vedanta Aluminium approves ₹3,400 crore buyback", "Vedanta Aluminium approves $3,400 crore buyback"),
    ("F01", "dek", "The board approved the ₹3,400 crore buyback on Tuesday.", "The board approved the ₹3,400 crore buyback on Monday."),
    ("F02", "heading", "MCX gold falls on the day", "MCX gold rises on the day"),
    ("F02", "dek", "Gold cost ₹1,26,006 per 10 grams on 16 December.", "Gold cost ₹1,26,006 per 10 grams on 16 November."),
    ("F03", "heading", "Sensex falls for a third straight session", "Sensex falls for a fourth straight session"),
])
def test_a_slide_with_one_word_changed_is_refused(fact, where, true, wrong):
    assert not slide(fact, **{where: true})
    assert slide(fact, **{where: wrong})


def test_true_lines_in_other_words_pass():
    for text, refs in (("The price of ₹90.82 million may change.", ["€90.82m", "₹90.82m in cash"]),                          # m is million
                       ("Oracle jumped 9.4% overnight.", ["Oracle +9.4% overnight; Nifty −0.3%"]),                          # a sign is a direction
                       ("The bond yield rose about 0.02 percentage points.", ["The yield was 0.02 percentage points higher; bonds were falling"]),
                       ("The buyback covers up to 8 crore shares.", ["8 crore shares; the stock closed lower"]),
                       ("Duty could fall from ₹110 to ₹10 on goods of ₹100.", ["duty falls from 110 % to 10 %"]),
                       ("The regulator's letter approves the purchase of 9.99%.", ["a letter approving the proposal to buy 9.99%"]),
                       ("Not all of the $103 billion of shares will come for sale.", ["a potential supply of $103 billion"]),
                       ("Its profit before interest and tax fell to ₹5.9 crore.", ["EBITDA fell to ₹5.9 crore; revenue ₹852.4 crore"]),
                       ("Gold prices in October to December.", ["gold in Q3 FY27"])):
        assert not meaning_words.swapped(text, refs, 2026, slide=True), text


def test_a_date_carries_its_own_weekday():
    assert not meaning_words.swapped("It is due on Tuesday, 29 December.", ["due on 29 December 2026"], 2026, slide=True)
    assert meaning_words.swapped("It is due on Monday, 29 December.", ["due on 29 December 2026"], 2026, slide=True)


def test_a_source_with_both_words_or_neither_is_left_to_the_reader():
    assert not meaning_words.swapped("Net profit rose 12%.", ["Revenue rose 12% and net profit was flat"])
    assert not meaning_words.swapped("Net profit rose 12%.", ["The figure rose 12%"])


def test_true_drafts_of_saved_posts_that_a_first_version_refused():
    for text, ref, head in (("Shareholders will learn whether the board approves a buyback.", "The board will meet on 22 December 2026 to consider a proposal to buy back shares.", False),
                            ("Aditya Infotech is up 552% from its IPO price", "Aditya Infotech is up 552% over its IPO price.", True),
                            ("Nifty slides before Thursday's market open", "Nifty 50 closed at 25666.70 on Wed 16 Dec 2026, down 233.90 points.", True),
                            ("Spot gold traded at $3,615.88 per ounce as bets on higher US rates gathered steam.", "Spot gold was down 0.2% at $3,615.88 per ounce.", False)):
        assert not meaning_words.swapped(text, [ref], 2026, slide=True, head=head), text
    assert meaning_words.swapped("Nifty slides before Friday's market open", ["Nifty 50 closed at 25666.70 on Wed 16 Dec 2026, down 233.90 points."], 2026, slide=True, head=True)
    assert meaning_words.swapped("Gold ended higher at $3,615.88.", ["Spot gold was down 0.2% at $3,615.88 per ounce."], 2026, slide=True)


def test_a_level_a_share_is_above_says_nothing_of_its_move():
    for text in ("The top lender's shares closed at ₹412.", "The share still trades above ₹400 at ₹412.", "It closed at ₹412, after rising over the past three weeks."):
        assert not [x for x in meaning_words.swapped(text, ["The share closed down 2% at ₹412, lower than its rivals, after it had risen for three weeks."], 2026, slide=True)], text
    assert meaning_words.swapped("Inflation of 6.17% is below the limit.", ["Inflation was 6.17%, above the limit."], 2026, slide=True)


def test_growth_may_itself_be_lower():
    """the replay of midday-2026-12-17-v2 (24 December): "lower" was refused because the fact speaks of growth"""
    fact = "JPMorgan expects gold loan growth to moderate to 3% in Q3 FY27 from 10% in the first half."
    assert not meaning_words.swapped("Gold loan growth could be lower at 3%", [fact], 2026, slide=True, head=True)
    assert meaning_words.swapped("Gold loans fell 3%", ["Gold loans grew 3% in November."], 2026, slide=True, head=True)


def test_a_sum_with_a_hyphen_keeps_its_unit():
    """evening-2026-12-19-v2: "₹965-crore share buyback" was read as ₹965"""
    fact = "Patanjali Foods has put its proposed ₹965-crore share buyback on hold."
    assert not meaning_words.swapped("Patanjali Foods set a ₹965 crore ceiling", [fact], 2026, slide=True, head=True)
    assert meaning_words.swapped("Patanjali Foods set a ₹965 lakh ceiling", [fact], 2026, slide=True, head=True)
