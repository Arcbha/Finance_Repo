"""The review's body line under its own headline's level is printed, and the line its reader could not follow never stays (E-582)."""
import repair_round as rr

OLD = {"heading": "Fixing next year’s dollar price costs under 4% extra", "dek": "Indian companies buying dollars later can fix the price now.",
       "copy": ["It slipped below that level on Thursday, after over a month above."]}
NEW = {"heading": "Dollars a year ahead cost under 4% extra", "dek": "Indian companies needing dollars in one year can fix the rate today.",
       "copy": ["That extra over today's rate fell below 4% Thursday, a first in over a month."]}


def body(line, **top):
    return rr.that_level({**OLD, **top}, {"copy": [line]})["copy"][0]


def test_the_level_its_headline_prints_is_pointed_at():
    assert rr.that_level(OLD, NEW)["copy"] == ["That extra over today's rate fell below that level Thursday, a first in over a month."]
    assert body("The rate went above 4 per cent on Friday.") == "The rate went above that level on Friday."


def test_other_figures_and_other_verbs_stay():
    for line in ("The rate rose 4% on Friday.",                       # no level crossed
                 "The rate fell below 5% on Friday.",                 # not told above
                 "It holds over 4% of the bank’s shares.",            # a share of something, not a level
                 "The rate fell from 4% to below 4% on Friday.",      # told twice in the line itself
                 "Below 4% is rare."):                                # nothing stands before it to point from
        assert body(line) == line


def test_a_list_of_rows_is_left_alone():
    patch = {"bullets": ["The rate fell below 4%."]}
    assert rr.that_level({**OLD, "block": "bullets"}, patch) == patch


def test_the_line_a_finding_names_is_not_settled_by_leaving_it():
    asked = [rr.finding("copy", "reader: “It slipped below that level on Thursday, after over a month above.”: “It” has no clear subject", 7)]
    assert rr.asked_about(OLD, "copy", asked)
    assert not rr.asked_about(OLD, "dek", asked)
    assert not rr.asked_about(OLD, "copy", [])


def test_a_refused_figure_with_the_reviews_own_note_is_gone_with_its_fix():
    fix = [{"slide": 7, "set": {"headline": NEW["heading"], "dek": NEW["dek"], "body": NEW["copy"]}}]
    assert rr.gone_with_its_fix(OLD, 7, "next year (one year ahead)", fix)
    assert not rr.gone_with_its_fix(OLD, 7, "next year (one year ahead)", [{"slide": 7, "set": {"dek": NEW["dek"]}}])
    assert not rr.gone_with_its_fix(OLD, 7, "(one year ahead)", fix)


def test_two_percentages_above_it_leave_no_one_level():
    line = "That extra fell below 4% on Thursday."
    assert body(line, dek="The bank pays 7% a year.") == line
