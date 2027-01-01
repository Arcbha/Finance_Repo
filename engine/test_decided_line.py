"""E-728: the page "Decided / Still open" copied the cover's headline, so a figure stood there as a decision ("Decided: Two apps handled three in four UPI payments")."""
import copy

import pytest

import told_pages as T
from test_told_pages import FACTS, post, switched_on  # noqa: F401

STATED = ["Two apps handled three in four UPI payments", "PhonePe and Google Pay stand above the 30% limit", "UPI handled 24.7 billion payments in November", "A 30% UPI cap waits for PhonePe and Google Pay",
          "PhonePe and Google Pay will get another year", "Each app has extended its deadline to 2027"]
DECIDED = ["PhonePe and Google Pay get another year", "NPCI has extended the PhonePe deadline", "NPCI gives PhonePe and Google Pay one more year", "NPCI extends the UPI deadline by a year"]


def told(cover, end="", three=None):
    p = post()
    p["slides"][0]["heading"], p["slides"][0]["dek"], p["slides"][-1]["dek"] = cover, "The 30% UPI share limit waits.", end
    if three is not None:
        p["slides"][2].update(heading=three, dek="", copy=[])
    return p["slides"]


@pytest.mark.parametrize("head", DECIDED)
def test_a_decision_on_the_cover_is_the_settled_line(head):
    assert T.job(7, told(head), FACTS)["settled"] == head


@pytest.mark.parametrize("head", STATED)
def test_a_figure_or_a_plan_is_never_called_decided(head):
    assert T.job(7, told(head, "NPCI has extended the deadline. It has yet to say more.", "The extra year keeps payments running"), FACTS)["settled"] == "NPCI has extended the deadline."
    assert T.job(7, told(head, "", "The extra year keeps payments running"), FACTS) is None          # nothing in the post says the decision: no such page


def test_a_cover_headline_chosen_later_does_not_change_the_page():
    slides = told(DECIDED[0])
    g = {**T.job(7, slides, FACTS), "reason": "x", "moved": ()}
    T.settle(slides[6], g, FACTS)
    later = copy.deepcopy(slides)
    later[0]["heading"] = STATED[0]
    assert T.job(7, later, FACTS)["settled"] == DECIDED[0]
