"""lines that point at something the slide never gives: the first review of evening-2026-12-27-v4 read twelve unclear lines (E-604)"""
import clear_copy
import slide_build

RANGE = "That range is the amount each share received."


def test_a_pointer_needs_what_it_points_at():
    assert clear_copy.points_at_nothing(RANGE, "The refiner has a 10-year dividend streak.") == "That range"
    assert not clear_copy.points_at_nothing(RANGE, "Crisil paid ₹25-₹60 per share a year.")
    assert not clear_copy.points_at_nothing(RANGE, "It paid ₹10 to ₹30 a share.")
    assert clear_copy.points_at_nothing("The price fell while the yearly payout stayed inside this band.", "Crisil paid ₹25-₹60 per share.") == "The price fell while"
    assert not clear_copy.points_at_nothing("The price fell while the payout held.", "The shares are down 10% in a year.")
    assert not clear_copy.points_at_nothing("This drop follows a weak quarter.", "Shares closed 2% lower.")
    assert not clear_copy.points_at_nothing("That intraday gain helped fund investors.", "Nifty closed +0.25% vs open.")
    assert not clear_copy.points_at_nothing("These shares already exist.", "The offer is for sale.")


def two(first, then):
    return [{}, {"block": "para", "heading": "Power Grid paid twice a year", **first}, {"block": "para", **then}, {}]


def test_a_company_the_reader_has_not_met_is_named():
    sl = two({"dek": "The same distinction matters for a refiner.", "copy": ["It paid in every year."], "openLine": "The same distinction matters for a refiner."},
             {"heading": "Indian Oil kept paying dividends", "dek": "The state-run refiner's streak goes on.", "copy": ["x"]})
    slide_build.to_the_story(sl, 2, lambda: [])
    assert sl[1]["dek"] == sl[1]["openLine"] == "The same distinction matters for Indian Oil."
    met = two({"dek": "Indian Oil is a refiner. It pays less than a refiner should."}, {"heading": "Indian Oil kept paying", "dek": "The refiner pays."})
    assert not clear_copy.named_next(met, 2)
    other = two({"dek": "The bank says a lender must wait."}, {"heading": "Gold rises to a record", "dek": "Prices rose."})
    assert not clear_copy.named_next(other, 2)


def test_a_sentence_that_points_at_nothing_goes_when_another_is_left():
    sl = two({"dek": "It moves power.", "copy": ["Power Grid paid at least twice in every year. Its pattern shows this next."]}, {"heading": "x"})
    slide_build.to_the_story(sl, 2, lambda: [])
    assert sl[1]["copy"] == ["Power Grid paid at least twice in every year."]
    alone = two({"dek": "It moves power.", "copy": [RANGE]}, {"heading": "x"})
    slide_build.to_the_story(alone, 2, lambda: [])
    assert alone[1]["copy"] == [RANGE]


def test_shortening_keeps_the_figure_and_never_strands_a_pointer():
    figure = "Its payout swung from ₹15-₹30 per share in 2017, 2018 and 2021 to single-digit payouts in 2019, 2020 and 2022-2026."
    s = {"block": "para", "heading": "Indian Oil kept paying dividends",
         "dek": "The state-run refiner's streak tells you cash was paid, not how much. The amount starts with what each share receives.",
         "copy": ["The state-run refiner has a 10-year dividend streak. " + figure, RANGE]}
    assert slide_build.shorten({"slides": [{}, s, {}]}, 2, lambda: [])
    text = " ".join(s["copy"])
    assert "₹15-₹30" in text and slide_build.visible_words(s) <= slide_build.copy_limit(s)
