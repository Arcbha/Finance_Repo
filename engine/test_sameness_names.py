"""A post that measures close to another must share a named thing with it: the same picture in the same place counts (E-203)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sameness

STRIP = "factory floor with robot arms in a shallow picture strip at the foot (slide 2)"
BAND = "bank counter with glass partition, clerk and customer in a top picture band (slide 5)"


def book(mine, theirs):
    return {"posts": {"a": {"elements": ["E1"], "phrases": mine}, "b": {"elements": ["E2"], "phrases": theirs}}}


def test_the_same_picture_place_is_a_shared_name():
    assert sameness.names_shared(book([STRIP], ["photo strip fading into the foot of the slide"]), "a", "b")
    assert sameness.names_shared(book([BAND], ["framed painted illustration card at the top of slides 2, 3, 6"]), "a", "b")


def test_a_review_that_missed_it_still_fails():
    assert not sameness.names_shared(book([STRIP], ["framed painted illustration card at the top of slides 2, 3, 6"]), "a", "b")
    assert not sameness.names_shared(book(["orange baseball glove with ball"], ["photo strip fading into the foot of the slide"]), "a", "b")
    assert not sameness.names_shared(book(["headline at the top of the slide"], ["photo strip across the top"]), "a", "b")


def test_an_upper_band_is_the_top_and_a_lower_strip_the_foot():
    """the review of midday-2026-12-20-v2 said "photo in an upper band" and the gate heard no place in it (E-319)"""
    card = book(["photo in an upper band, words below"], ["framed painted illustration card at the top of slides 2, 3, 6"])
    assert sameness.names_shared(card, "a", "b")
    assert sameness.placed("photo strip in the lower third") == {"foot"} and sameness.placed("photo of the upper deck of a bus") == set()
