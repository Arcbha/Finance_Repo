"""A figure the desk refuses and removes in its own new lines is settled by them (E-409)."""
import repair_round as rr

S = {"heading": "NSE registrations grow", "dek": "The latest milestone is part of a long rise.", "copy": ["A crore now takes six to eight months to add."]}
FIX = [{"slide": 6, "change": "Remove it.", "set": {"dek": "The count has climbed for years.", "body": ["Registrations grew 24.3% a year."]}}]


def test_the_desks_own_lines_settle_it():
    assert rr.gone_with_its_fix(S, 6, "six to eight months", FIX)


def test_a_fix_that_leaves_the_line_settles_nothing():
    assert not rr.gone_with_its_fix(S, 6, "six to eight months", [{"slide": 6, "set": {"dek": "The count has climbed for years."}}])
    assert not rr.gone_with_its_fix(S, 6, "six to eight months", [{"slide": 6, "set": {"body": ["It takes six to eight months."]}}])


def test_no_fix_or_another_slides_fix_settles_nothing():
    assert not rr.gone_with_its_fix(S, 6, "six to eight months", [])
    assert not rr.gone_with_its_fix(S, 6, "six to eight months", [{**FIX[0], "slide": 5}])
    assert not rr.gone_with_its_fix(S, 6, "", FIX)


def test_a_figure_that_is_nowhere_on_the_slide_is_not_hidden():
    assert not rr.gone_with_its_fix(S, 6, "nine weeks", FIX)
