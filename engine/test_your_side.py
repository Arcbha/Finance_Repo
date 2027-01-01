"""E-735: what an article says of the reader reaches the plan. Lines of several subjects, written before the first run of the final rules."""
import pytest

import your_side as Y

OK = lambda i, t: {"id": i, "text": t, "status": "OK"}  # noqa: E731
BANK = """# Zen Group to own 62% of Acme Bank
Acme Bank's board approved a proposal for Zen Group to raise its stake from 24.9% to 62%. Zen will make an open offer to eligible public shareholders of Acme Bank for up to 26% of the capital.
However, Zen's stake in Acme Bank could rise to 71.42% if the entire 26% of the shares are tendered in the open offer managed by J. P. Example. The stock rose 2%."""


@pytest.mark.parametrize("line,held", [
    ("Customers can’t be forced to switch platforms only for the industry to meet the cap.", True), ("Depositors will be able to withdraw up to ₹25,000 a month.", True),
    ("Borrowers may need to pledge additional gold or repay part of the loan.", True), ("The airline will refund passengers whose flights were cancelled in December.", True),
    ("Eligible shareholders will receive one Beta share for every ten Acme shares held.", True), ("Policyholders no longer need to send paper forms to their insurer.", True),
    ("Investors will now look to Wednesday’s retail sales data for clues on spending.", False), ("Analysts say investors should avoid the stock until the results.", False),
    ("The company serves customers in forty countries across three continents.", False), ("Securing a shareholder nod will not be easy for the two trusts.", False),
    ("Borrowers with weak balance sheets could face greater pressure, Fitch warned that week.", False), ("We have expanded what we can offer our customers this year.", False),
    ("Will customers have to pay more for each transfer next year?", False)])
def test_what_says_something_of_the_reader(line, held):
    assert bool(Y.for_you("# T\n" + line)) is held, Y.for_you(line)


def test_the_condition_of_a_figure_in_use_is_kept_whole():
    rows = Y.keep([OK("F01", "Acme Bank's board approved a proposal for Zen Group to raise its stake from 24.9% to 62%."), OK("F02", "The stock rose 2%.")], {"S01": BANK})
    rests = next(r for r in rows if r.get("rests"))
    assert rests["id"] == "F01" and rests["text"].endswith("are tendered in the open offer.") and "71.42%" in rests["text"] and "24.9%" in rests["text"]          # a slide cites one fact: figure and condition in one row
    you = next(r for r in rows if r.get("you"))
    assert "open offer" in you["text"] and len(rows) == 3 and len({r["id"] for r in rows}) == 3
    assert "F01 ends with" in Y.note(rows) and "F03" in Y.note(rows)


def test_a_silent_article_adds_nothing():
    rows = [OK("F01", "Exports rose 4% in November.")]
    assert Y.keep(rows, {"S01": "# Exports rise\nExports rose 4% in November. The ministry published the figures on Monday."}) == [OK("F01", "Exports rose 4% in November.")] and Y.note(rows) == ""


def test_a_held_fact_comes_back_and_none_is_doubled():
    line = "Customers can’t be forced to switch platforms only for the industry to meet the cap."
    rows = Y.keep([OK("F01", "The cap is 30%."), {"id": "F02", "text": line, "status": "HOLD", "reason": "no_checkable_figure"}], {"S01": line})
    assert len(rows) == 2 and rows[1]["status"] == "OK" and rows[1]["you"]


def test_told_once_it_is_asked_no_more():
    rows = Y.keep([OK("F01", "Acme Bank's board approved a proposal for Zen Group to raise its stake from 24.9% to 62%.")], {"S01": BANK})
    s = [{"cite": "F01"}, {"cite": "F01", "heading": "Zen would hold 62% of Acme Bank"}, {"heading": "x", "cite": "F01"}, {"type": "end"}]
    assert set(Y.missing(s, rows)) == {0, 3}
    s[1]["dek"] = "It could be 71.42% if everybody sells."
    s[2]["cite"] = "F02"
    assert not Y.missing(s, rows)


def test_a_condition_of_another_company_is_not_this_ones():
    other = "# T\nMega Steel's stake in Iron Works could rise to 80% if the lenders convert their loans."
    assert not Y.hinges(other, [OK("F01", "Acme Bank's board approved a proposal for Zen Group to raise its stake from 24.9% to 62%.")])


RULE = "RBI rules generally cap one foreign investor's stake in a private bank at 15%. The regulator has made exceptions while retaining the 26% ceiling on voting rights. "


def test_the_rule_that_limits_an_owner_is_kept_with_what_it_leans_on():
    have = [OK("F01", "Zen Group will raise its stake in Acme Bank to 62%.")]
    got = Y.held("# T\n" + RULE, have)
    assert got[0].startswith("RBI rules") and "26% ceiling on voting rights" in got[0]
    rows = Y.keep(list(have), {"S01": RULE})
    assert next(r for r in rows if r.get("held"))["id"] == "F02" and "F02 is the rule" in Y.note(rows)
    assert "F02" in Y.missing([{"cite": "F01"}, {"cite": "F01", "heading": "x"}, {"type": "end"}], rows)[0]


@pytest.mark.parametrize("fact,line", [
    ("Exports rose 4% in November.", RULE),                                                                                      # no stake in the news
    ("Zen will raise its stake in Acme to 62%.", "The small-cap stock has a stake of 12% in Beta under Sebi rules."),             # "small-cap" caps nothing
    ("Zen will raise its stake in Acme to 62%.", "The government may cap a foreign owner's stake in insurers at 49%, people said."),          # asked for, not in force
    ("Zen will raise its stake in Acme to 62%.", "RBI kept the ceiling of 6% on inflation under the law."),                      # limits no owner
    ("Two apps must fall to a 30% cap.", "NPCI rules cap each app at 30% of the payments.")])
def test_no_rule_is_made_up(fact, line):
    assert Y.held("# T\n" + line, [OK("F01", fact)]) == []
