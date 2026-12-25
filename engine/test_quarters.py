"""E-298: a figure keeps its quarter from the article to the slide"""
import claims
import fact_pack

BELRISE = ("# Belrise Industries results\n\nBelrise Industries reported a net profit of ₹120 crore in the second quarter of FY27, up 18% from a year ago. "
           "In the first quarter it had earned ₹105 crore.")
TCS = "# TCS results\n\nTCS posted a net profit of ₹12,800 crore in the quarter ended 30 September 2026. Revenue was ₹65,000 crore in the December 2025 quarter."


def status(text, source):
    r = fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": source}, single_source=True)[0]
    return r["status"], r["reason"]


def test_a_right_quarter_in_any_wording():
    for when in ("the second quarter of FY27", "Q2 FY27", "Q2FY27", "Q2 FY2026-27", "the September 2026 quarter", "the July to September 2026 quarter", "the September quarter"):
        assert status(f"Belrise Industries reported a net profit of ₹120 crore in {when}.", BELRISE)[0] == "OK", when
        assert not claims.quarter(f"Profit was ₹120 crore in {when}.", [BELRISE]), when
    for when in ("Q2 FY27", "the September 2026 quarter", "the second quarter"):
        assert status(f"TCS posted a net profit of ₹12,800 crore in {when}.", TCS)[0] == "OK", when


def test_a_wrong_quarter_or_year_is_held():
    for when in ("the third quarter of FY27", "Q3 FY27", "Q2 FY26", "the December quarter", "the first quarter", "the September 2025 quarter"):
        assert status(f"Belrise Industries reported a net profit of ₹120 crore in {when}.", BELRISE)[0] == "HOLD", when
        assert claims.quarter(f"Profit was ₹120 crore in {when}.", [BELRISE]), when
    assert status("Belrise Industries reported a net profit of ₹120 crore in Q3 FY27.", BELRISE)[1] == "quarter_not_in_source"
    assert status("TCS posted a net profit of ₹12,800 crore in the December 2025 quarter.", TCS)[0] == "HOLD"


def test_what_is_not_judged():
    for fine in ("Profit was ₹120 crore.", "Profit grew 18% from a year ago.", "Results for Q3 FY27 come next.", "It earned ₹105 crore in the first quarter."):
        assert not claims.quarter(fine, [BELRISE]), fine
    loss = "PhonePe reported a net profit of ₹201 crore in H1FY27, compared with a ₹1,684 crore loss in the same period of the previous financial year."
    assert not claims.quarter("PhonePe lost ₹1,684 crore in H1FY26.", [loss]) and claims.quarter("PhonePe earned ₹201 crore in H1FY26.", [loss])
    gold = "JPMorgan estimates gold prices could decline around 10% quarter-on-quarter during the December quarter."
    assert not claims.quarter("Gold could fall around 10% from September quarter levels", [gold]) and claims.quarter("Gold could fall 10% in the March quarter", [gold])
    us = "The US economy grew 4.3% in the third quarter of 2026, matching expectations."
    assert not claims.quarter("US growth was 4.3% in the September quarter.", [us]) and claims.quarter("US growth was 4.3% in the second quarter.", [us])


def test_a_slide_is_refused_for_it():
    row = {"text": "Belrise Industries reported a net profit of ₹120 crore in the second quarter of FY27."}
    s = {"heading": "Belrise Industries earns more", "copy": ["Profit was ₹120 crore in the third quarter."], "fact": row["text"]}
    assert any("another quarter" in x for x in claims.slide(s, [row], {"F01": row}))
