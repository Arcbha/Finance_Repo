"""A price below its last close has fallen, though the fact holds no word like "fell" (Bosch, 24 December 2026; the fact is the saved one)."""
from meaning_words import swapped

FACT = ("Bosch shares opened with a downside gap at ₹3,075 on 24 December 2026 and touched an intraday low of ₹2,955 per share, over 9% below the "
        "previous day's close of ₹3,270.")
WHY = "profit-booking after a post-adjustment rally on the bonus and split record date"


def says(line, *refs):
    return swapped(line, refs, slide=True, head=True)


def test_lower_is_what_the_fact_says():
    for line in ("Bosch shares opened lower after the record date", "Bosch shares fell after the record date", "Bosch shares slipped on Thursday"):
        assert not says(line, FACT, WHY), line


def test_the_other_way_round_is_still_refused():
    assert says("Bosch shares rose after the record date", FACT)
    assert says("Bosch shares fell on Thursday", "Bosch shares opened 2% above the previous day's close of ₹3,270.")
    assert says("Bosch shares fell on Thursday", "Bosch shares rose 2% to ₹3,335.")
    assert says("Bosch shares opened lower", WHY.replace("profit-booking after", "Bosch shares saw"))


def test_a_level_that_is_no_close_tells_no_direction():
    assert says("Bosch shares fell on Thursday", "Bosch shares rose 2% but stayed below ₹3,400.")
