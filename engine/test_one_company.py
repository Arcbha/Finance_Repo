"""E-295: a name inside a longer one is another company. Its price never corrects, proves or carries the other's figure (Account 2, B1)"""
import pytest

import claims
import fact_pack

METAL = "Vedanta Aluminium Metal shares closed at ₹349.80 on Friday."
PARENT = "Vedanta shares are 12% below their 52-week high of ₹526."
WRONG = "Vedanta Aluminium Metal shares are around 30% below their 52-week high of ₹538."


def after(line, *facts):
    return fact_pack.own_prices([{"text": t, "status": "OK", "figures": []} for t in (*facts, line)])[-1]["text"]


def refused(line, *facts, head=""):
    return [why for _, why, bad in claims.distance(line, facts, head) if bad]


@pytest.mark.parametrize("line, close", [
    (PARENT, METAL),
    ("Tata Motors shares are 10% below their high of ₹1,000.", "Tata Motors Passenger Vehicles shares closed at ₹600 on Friday."),
    ("HDFC Life shares are 5% below their high of ₹800.", "HDFC Bank shares closed at ₹400 on Friday."),
    ("Reliance Industries shares are 9% below their peak of ₹1,600.", "Reliance Power shares closed at ₹40 on Friday."),
    ("Vedanta, which owns Vedanta Aluminium Metal, is 12% below its high of ₹526.", METAL),                 # two names: nobody's price is taken
    ("Shares of Bajaj Finance are 10% below their high of ₹1,000.", "Bajaj Finserv closed at ₹2,000 on Friday."),
])
def test_another_companys_close_changes_nothing(line, close):
    for facts in ([close], [close, line]):
        assert after(line, *facts) == line and not refused(line, *facts)
        s = {"heading": line, "fact": line, "lockedCopy": {"heading": line}}
        assert not claims.set_right(s, {str(i): {"text": t} for i, t in enumerate(facts)}) and s["heading"] == line


def test_the_line_speaks_for_itself_before_its_heading():
    assert not refused("Vedanta is 12% below its high of ₹526.", METAL, head="Vedanta Aluminium Metal lists")
    assert not refused("The stock is 12% below its high of ₹526.", METAL, head="Vedanta slips")
    assert not refused("Infosys is 10% below its high of ₹1,900.", METAL, head="Vedanta Aluminium Metal lists")
    assert "35%" in refused("The stock is 30% below its June high of ₹538.", METAL, head="Vedanta Aluminium Metal falls below its June peak")[0]
    both = f"Vedanta closed at ₹460 while {METAL}"
    assert not refused("Vedanta is 13% below its high of ₹526.", both) and "35%" in refused(WRONG, both)[0]


def test_a_wrong_one_still_gets_its_own_two_prices():
    assert "about 35% below" in after(WRONG, METAL) and "35% below" in refused(WRONG, METAL)[0]
    assert not refused("Vedanta Aluminium shares are 30% below their ₹538 high.", METAL)          # a short form may be another company: left alone
    assert "20%" in refused("Belrise shares are 10% below their high of ₹300.", "Belrise Industries closed at ₹240 on Friday.")[0]


def test_more_than_is_true_when_it_is_more():
    more = WRONG.replace("around", "more than")
    assert after(more, METAL) == more and not refused(more, METAL)
    assert "35%" in refused(more.replace("30%", "40%"), METAL)[0] and "35%" in after(more.replace("30%", "40%"), METAL)


def test_two_closes_give_no_new_percentage():
    old = METAL.replace("349.80", "410").replace("Friday", "Monday")
    assert "about" not in refused(WRONG.replace("30%", "12%"), METAL, old)[0]
    assert after(WRONG.replace("30%", "12%"), METAL, old) == "Vedanta Aluminium Metal shares are below their 52-week high of ₹538."


def test_a_figure_does_not_pass_to_the_company_with_the_shorter_name():
    profit = "Vedanta Aluminium Metal reported a profit of ₹5,120 crore in the second quarter."
    pack = [profit, "Vedanta Aluminium Metal listed in June, after Vedanta's demerger."]
    assert claims.owner("Vedanta earned a profit of ₹5,120 crore.", [profit], pack)
    assert not claims.owner("Vedanta Aluminium Metal earned a profit of ₹5,120 crore.", [profit], pack)
    assert not claims.owner("Vedanta Aluminium earned a profit of ₹5,120 crore.", [profit], pack)
    assert not claims.owner("It earned a profit of ₹5,120 crore.", [profit], pack, "Vedanta Aluminium Metal posts a profit")
    fact = "Patanjali Foods allocated ₹965 crore for the buyback."
    assert not claims.owner("Patanjali allocated ₹965 crore.", [fact], [fact, "Patanjali fixed 24 December as the record date."])       # a short form
