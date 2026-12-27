"""Two growth rates for one thing are named before a paid look (E-592). The slides are evening-2026-12-26-v2's as saved in 5c8b93dd."""
import clear_copy as cc
import pytest

COVER = {"type": "cover", "title": "Retail gold loan growth slows to about 67%", "dek": "That was October, against 101% in March."}
SIZE = {"block": "para", "heading": "Gold loan portfolio grew 61% from a year ago", "dek": "This is for the September quarter, against a year earlier. Gold loans were 13% of retail credit.",
        "copy": ["Jefferies tracks the overall gold loan portfolio."]}
AGAIN = {"block": "para", "heading": "Retail gold loan growth eased to around 67%", "dek": "October 2026 was slower than March’s 101%."}
AHEAD = {"block": "para", "heading": "RBI weighs gold loan relief", "dek": "After gold’s price fall, Jefferies sees gold loan growth easing to 25% to 30%."}
END = {"type": "end"}
F04 = "According to Jefferies, India's gold loan portfolio grew 61% year-on-year to around ₹23 trillion in the September quarter, accounting for 13% of overall retail credit."
F05 = "Retail gold loan growth across banks and NBFCs eased to around 67% in October 2026, compared with 101% in March."


def line(heading, dek=""):
    return {"block": "para", "heading": heading, "dek": dek}


def test_the_gold_loan_pair_is_named_with_both_slides_and_both_figures():
    got = cc.rival_rates([COVER, SIZE, AGAIN, AHEAD])
    assert set(got) == {2, 3} and "61%" in got[2][0] and "slide 1" in got[2][0] and "67%" in got[2][0]
    assert cc.rival_rates([COVER, AGAIN, AHEAD]) == {}                        # the same rate again, and a forecast


def test_the_planner_hears_of_it_before_it_chooses():
    note = cc.rates_note([("F04", F04), ("F05", F05)])
    assert note.startswith("F04 and F05 ") and "September" in note and "October" in note
    assert cc.rates_note([("F05", F05), ("F06", "Jefferies estimates that gold loan growth could moderate to 25% to 30%.")]) == ""


def test_the_words_call_is_told_only_about_a_line_it_may_change():
    slides = [COVER, {**SIZE, "lockedCopy": {"heading": SIZE["heading"], "dek": SIZE["dek"]}}, END]
    assert "growth rates" not in str(cc.read(slides))
    assert "growth rates" in str(cc.read([COVER, SIZE, END])[2])
    assert any("clarity: slide 2" in x and "growth rates" in x for x in cc.plan_problems({"slides": [line(COVER["title"]), line(SIZE["heading"]), {}]}, "x"))


@pytest.mark.parametrize("a,b", [
    ("Retail gold loan growth eased to 67% in October", "All gold loan growth was 61% in the September quarter"),     # each line says when and for whom
    ("Vedanta revenue grew 12% from a year ago", "Hindalco revenue grew 9% from a year ago"),                         # two companies
    ("Straive’s revenue grew 20.34% in FY26", "Its AI business revenue grew 9.96% a year"),                          # a company and its part
    ("NSE’s investor base grew 24.3% a year", "The value of NSE-listed companies grew 14.7% a year"),
    ("Gold loan growth slowed to 67%", "Gold loans were 13% of retail credit"),                                       # a share
    ("Gold loan growth slowed to 67%", "Gold loan rates rose to 12%"),                                                # a level
    ("Titan shares rose 3% on Friday", "Titan profit grew 18% from a year ago"),                                      # a price and a profit
    ("Exports grew 8% from a year ago", "Imports fell 4% from a year ago"),
    ("US economic output grew 4.3%", "The US economy grew 4.3% as expected"),
])
def test_what_is_no_clash(a, b):
    assert cc.rival_rates([line(a), line(b)]) == {}


def test_a_second_date_for_the_same_count_is_a_clash_until_a_line_says_so():
    assert cc.rival_rates([line("Titan profit grew 18% from a year ago"), line("Titan profit was up 11% from a year ago")])
