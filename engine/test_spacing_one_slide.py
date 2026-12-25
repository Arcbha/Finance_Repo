"""E-296: "the same gap on every slide" is judged between slides, never inside one"""
import spacing


def page(n, *gaps):
    return {"slide": n, "layout": "annotated-object", "blocks": [], "gaps": [{"from": "a", "to": "b", "pair": "tag→body", "same": False, "gap": g, "art": False} for g in gaps]}


def test_one_slide_with_two_gaps_is_no_drift():
    assert spacing.problems([page(3, 56, 77, 77)]) == []


def test_two_slides_that_differ_still_are():
    assert any("gaps differ" in x for x in spacing.problems([page(3, 40), page(5, 90)]))
