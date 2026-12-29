"""parts and totals: reports, never blocks"""
import pytest

import totals_check as T

WEEK = "in the week ended 18 December 2026"
RBI = [("F01", f"India's foreign exchange reserves fell by $1.17 billion to $700.87 billion {WEEK}", "OK"),
       ("F02", f"India's gold reserves declined by $2.089 billion to $93.289 billion {WEEK}. Gold is a component of the reserves", "OK"),
       ("F03", f"Foreign currency assets, the largest share of India's forex reserves, increased by $920 million to $584.629 billion {WEEK}", "OK"),
       ("F04", f"India's Special Drawing Rights fell by $133 million to $18.224 billion {WEEK}, adding to the fall in reserves", "OK"),
       ("F05", f"India's reserve position with the IMF rose by $129 million to $4.726 billion {WEEK}. It is part of the reserves", "DROPPED")]


def facts(rows=RBI, **change):
    return [{"id": i, "text": change.get(i, t), "status": s} for i, t, s in rows]


def test_the_real_reserves_story_names_the_dropped_part():
    assert T.check(facts()) == [{"total": "F01", "parts": ["F02", "F03", "F04", "F05"], "says": "a part was dropped", "dropped": ["F05"], "gap": 3e6}]


def test_all_parts_kept_adds_up():
    assert T.check([{**f, "status": "OK"} for f in facts()])[0]["says"] == "adds up"


def test_a_wrong_move_is_reported():
    got = T.check(facts(F02=RBI[1][1].replace("$2.089", "$2.980")))
    assert got[0]["says"] == "moves differ"


def test_unrelated_facts_are_left_alone():
    assert T.check(facts(RBI[:3])) == []
    assert T.check([{"id": "a", "text": "Profit rose by ₹10 crore to ₹90 crore", "status": "OK"},
                    {"id": "b", "text": "Exports rose by $10 million to $90 million", "status": "OK"}]) == []
    assert T.check([]) == [] and T.check([{"id": "a"}]) == []


Q = "in the quarter ended 30 September 2026"
SALES = [("a", f"Acme's total revenue rose by ₹30 crore to ₹1,000 crore {Q}", "OK"), ("b", f"Acme's retail revenue rose by ₹50 crore to ₹700 crore {Q}", "OK"),
         ("c", f"Acme's export revenue fell by ₹20 crore to ₹300 crore {Q}", "OK")]


def test_named_slices_of_a_total():
    assert T.check(facts(SALES)) == [{"total": "a", "parts": ["b", "c"], "says": "adds up", "dropped": [], "gap": 0.0}]


@pytest.mark.parametrize("why, old, new", [
    ("another company", "Acme's export", "Zenith's export"), ("no company named", "Acme's export", "Export"),
    ("another measure", "export revenue", "export profit"), ("another basis", "export revenue", "net export revenue"),
    ("another period", "30 September 2026", "30 June 2026"), ("no period", f" {Q}", ""),
    ("another currency", "₹", "$"), ("two currencies in one fact", "by ₹20", "by $20")])
def test_numbers_that_fit_by_chance_are_not_a_total(why, old, new):
    rows = [SALES[0], SALES[1], ("c", SALES[2][1].replace(old, new), "OK")]
    assert rows[2][1] != SALES[2][1]
    assert T.check(facts(rows)) == [], why


def test_two_companies_do_not_add_up_to_a_country():
    """the numbers fit and nothing in the facts says they belong together: Codex's case"""
    rows = [("a", f"India's exports rose by $30 million to $1,000 million {Q}", "OK"), ("b", f"Acme's profit rose by $50 million to $700 million {Q}", "OK"),
            ("c", f"Zenith's debt fell by $20 million to $300 million {Q}", "OK")]
    assert T.check(facts(rows)) == []


def test_the_same_period_written_two_ways():
    assert T.period("in the week ended December 18, 2026") == T.period("in the week ended 18 Dec 2026") != T.period("in the week ended 11 December 2026")
    assert T.period("Revenue rose") is None
