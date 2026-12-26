"""E-449: a measure ("paise", "points") owns no figure; a real owner still does"""
import editorial_coordinator as ec


def problems(heading, fact):
    return [p for p in ec.figure_problems(4, {"heading": heading}, fact, "F03") if "keeps its owner" in p]


RUPEE = "On 17 December 2026, the rupee fell 28 paise to 92.41 against the US dollar in early trade."


def test_the_level_after_a_move_in_paise_is_the_rupees():
    assert problems("Rupee 92.41 per dollar in early trade", RUPEE) == []


def test_the_level_after_a_move_in_points_is_the_indexs():
    assert problems("Nifty 25,660 at the close", "The Nifty rose 64 points to 25,660 on Friday.") == []


def test_a_figure_of_another_line_is_still_refused():
    assert problems("Profit 33%", "Profit rose 10% while revenue fell 33%.")
