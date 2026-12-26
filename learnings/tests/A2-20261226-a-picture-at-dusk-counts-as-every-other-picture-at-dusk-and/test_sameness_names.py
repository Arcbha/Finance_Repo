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


def test_a_time_of_day_after_the_thing_does_not_define_it():
    """a bank's finished post was held for "empty fuel station forecourt at dusk": it had "office tower at dusk" (midday-2026-12-26-v7, E-549)"""
    station = "empty fuel station forecourt at dusk"
    assert sameness.anchor(station) is None and sameness.anchor("lit factory hall at night") is None
    assert sameness.anchor("office tower at dusk, slide 2") == "skyline"
    L = {"elements": {"E001": {"name": station}}, "posts": {"p": {"elements": ["E001"], "phrases": ["office tower at dusk, slide 2"]}}}
    assert sameness.match(L, "small shop at dusk") == (None, "new") and sameness.window_ids(L, ["p"]) == {"p": []}
    assert sameness.match(L, "a fuel station forecourt at dusk, slide 4")[0] == "E001"          # the same thing again still counts


def test_a_world_made_of_its_hour_still_rests():
    """the editor on 30 November: no dawn or dusk worlds on every post (E-077)"""
    world = "time-of-day light world (dawn, dusk, night sky)"
    assert sameness.anchor(world) == "time" and sameness.anchor("night starfield ground of white dots on navy") == "time"
    L = {"elements": {"E002": {"name": world}, "E003": {"name": "harbour cranes at dawn"}},
         "posts": {"p": {"elements": ["E002"], "phrases": [world]}, "q": {"elements": ["E003", "E002"], "phrases": ["harbour cranes at dawn"]}}}
    assert "E002" in sameness.window_ids(L, ["p", "q"])["q"]
