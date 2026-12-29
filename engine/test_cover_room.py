"""E-618: a cover whose words stand above and below its picture says so when the picture is ordered; a figure "in the previous fiscal" is tied to it"""
import pytest

import art_direction as ad
import inner_slides
import picture_orders as orders


def cover(claim_y=216, dek_y=1190, claim=("Basmati export", "revenue may", "*rise* 18% to 20%")):
    return {"id": "c", "label": {"text": "29 December · Evening", "x": 60, "y": 150, "size": 28},
            "claim": {"lines": list(claim), "x": 60, "y": claim_y, "w": 972, "size": 118},
            "dek": {"lines": ["Crisil Ratings' forecast for this fiscal"], "x": 60, "y": dek_y, "w": 972, "size": 44}}


def test_words_at_both_ends_reserve_both():
    side, top, foot = ad.empty_side(cover())
    assert side == "both" and 40 <= top <= 48 and 10 <= foot <= 18
    said = orders.words_space((side, top, foot))
    assert f"upper {top} percent" in said and f"lowest {foot} percent" in said and f"{100 - top - foot} percent between" in said


def test_words_on_one_side_are_as_before():
    assert ad.empty_side(cover(dek_y=640))[0] == "top"
    low = cover(claim_y=800, dek_y=1190)
    low["label"]["y"] = 740
    assert ad.empty_side(low)[0] == "bottom"


def test_no_room_is_said_not_hidden():
    crowded = cover(claim_y=216, dek_y=900, claim=("One", "two", "three", "four"))
    assert ad.empty_side(crowded) is None and orders.words_space(None) == ""


FACT = [{"id": "F03", "status": "OK", "text": "The basmati rice industry recorded export sales of ₹50,138 crore in the previous fiscal, marginally lower than "
         "₹50,312 crore in FY25, as weaker realisations weighed on revenues."}]


def test_the_previous_fiscal():
    assert inner_slides.stands(FACT, "previous fiscal", 50138.0, "₹ crore") == "F03"
    assert inner_slides.stands(FACT, "FY25", 50312.0, "₹ crore") == "F03"
    for label, number in (("FY25", 50138.0), ("previous fiscal", 50312.0)):       # swapped years are still refused
        with pytest.raises(ValueError):
            inner_slides.stands(FACT, label, number, "₹ crore")
