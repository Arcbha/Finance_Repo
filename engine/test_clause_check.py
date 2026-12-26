"""a line held to the clause of its fact (E-522), a move told with its base (E-523). Facts and true lines are saved ones, the wrong lines are made up"""
import pytest

import claims
import clause_check as cc
import clear_copy
import meaning_words

BOSCH = "Bosch shares opened with a downside gap at ₹3,075 on 24 December 2026 and touched an intraday low of ₹2,955 per share, over 9% below the previous day's close of ₹3,270."
WHY = "profit-booking after a post-adjustment rally on the bonus and split record date"
NSE = "Total client codes registered with NSE crossed 28 crore as of December 17, 2026, compared with 27 crore in September 2026."
PHONEPE = "PhonePe reported a ₹201 crore net profit in H1FY27 (compare: A loss of ₹1,684 crore in the same period of the previous financial year)."
RUPEE = "The rupee closed at 92.93 per dollar on Thursday, 24 December 2026, down 0.1% from its previous close and 0.7% week-on-week."
PAY = "Morgan Stanley estimates the salary and pension bill could rise by up to 1% of GDP under the Eighth Pay Commission."


@pytest.mark.parametrize("line, refs", [
    ("Bosch Limited shares open higher at ₹3,075", [BOSCH, WHY]),                    # "rally" of the reason let it pass
    ("The price went over 9% higher.", [BOSCH, WHY]),
    ("It gained ₹1,684 crore a year earlier.", [PHONEPE]),
    ("They fell from 27 crore in September 2026 to 28 crore by December 17, 2026.", [NSE]),
])
def test_the_other_way_at_the_same_figure_is_refused(line, refs):
    assert cc.opposite(line, refs)


@pytest.mark.parametrize("line, refs", [
    ("Bosch Limited shares open lower at ₹3,075", [BOSCH, WHY]),
    ("Profit-booking after the rally left the price over 9% below ₹3,270.", [BOSCH, WHY]),
    ("Gold is down about 15% this year", ["Spot gold rose 0.1% to $3,662.08 an ounce on 21 December 2026."]),
    ("The rupee gained from 92.79 to 92.71 a dollar.", ["The rupee gained 8 paise to 92.71 against the US dollar."]),
    ("Nifty 50 holders saw a Friday gain", ["Nifty 50 closed at 25,728 on Friday against 25,666.70", "Nifty 50 weekly down 0.75%"]),      # its 50 is a name
    ("They rose from 27 crore in September 2026 to 28 crore.", [NSE]),
])
def test_a_true_line_passes(line, refs):
    assert not cc.opposite(line, refs)


@pytest.mark.parametrize("line, fact, right", [
    ("Rupee rises to 92.41", "The rupee fell 0.3% to 92.41 against the dollar.", False),          # the word before "to" was skipped (E-528)
    ("Rupee falls to 92.41", "The rupee fell 0.3% to 92.41 against the dollar.", True),
    ("Spot gold drops to $3,706.70", "Spot gold was up 0.4% at $3,706.70 an ounce.", False),
    ("Duty of up to 17%", "The duty was lowered to 17%.", True),
])
def test_a_move_to_a_level_has_a_direction_too(line, fact, right):
    assert (not cc.opposite(line, [fact])) is right


def test_the_word_of_unnamed_people_is_not_told_as_settled():
    """evening-2026-12-21-v5 slides 3 and 7 (E-529)"""
    fact = "The RBI plans to prioritise VRRs of varying maturities over other tools, a person familiar with the central bank's thinking said."
    assert "a person familiar with" in cc.unnamed("The RBI plans to favour these VRR loans.", [fact])[0]
    assert cc.unnamed("The RBI met lenders.", ["The RBI has held talks with lenders, three treasury officials said on Monday."])
    assert not cc.unnamed("The RBI reportedly plans to favour these loans.", [fact])
    assert not cc.unnamed("A person familiar with the RBI's thinking said it plans to use these loans first.", [fact])
    assert not cc.unnamed("The RBI plans to favour these loans.", ["The RBI plans to prioritise VRRs, Governor Sanjay Malhotra said."])


def test_a_hedged_figure_is_not_promised():
    assert "could" in cc.promised("The bill will reach 1% of GDP.", [PAY])[0]
    assert not cc.promised("The bill could reach 1% of GDP.", [PAY])
    assert not cc.promised("The fee will fall 10%.", ["The fee will fall 10%; analysts could see 10% more trades."])


def test_a_will_without_a_figure_is_advice_only():
    line, fact = "Trouble in the Americas will hit most sales.", "The Americas accounted for 66.99% of Straive's revenue."
    assert cc.unbacked(line, [fact]) and not cc.promised(line, [fact])
    assert not cc.unbacked("The board will weigh a buyback.", ["The board meets on 22 December"])
    s = {"heading": "Straive sells mostly in the Americas", "dek": line, "fact": f"F01 | {fact}"}
    pack = {"F01": {"id": "F01", "text": fact, "status": "OK"}}
    assert any("told as certain" in x for x in clear_copy.one(4, {**s, "cite": "F01"}, pack))
    assert not any("certain" in x for x in claims.slide(s, [pack["F01"]], pack))


def test_the_slide_check_refuses_it_once():
    pack = {"F01": {"text": BOSCH, "why": WHY}}
    said = [x for x in claims.slide({"heading": "Bosch Limited shares open higher at ₹3,075"}, [pack["F01"]], pack) if "₹3,075" in x]
    assert len(said) == 1 and "its source says" in said[0], said


OPEN = ["Bosch Limited shares open lower at ₹3,075", "Sellers pushed the price down to ₹2,955 during the day."]


def test_a_move_names_the_base_its_fact_gives():
    assert "3270" in cc.baseless(OPEN, [BOSCH])[0]                                   # midday-2026-12-24-v2 slide 6
    assert not cc.baseless([*OPEN, "The previous close was ₹3,270."], [BOSCH])
    assert not cc.baseless(["AMD shares sink 8%"], ["AMD shares plunged 8% on Tue 22 Dec 2026."])        # no base to give
    assert not cc.baseless(["The yield was higher, ending at 7.2115%."], ["The yield ended at 7.2115%, higher than Tuesday's close"])


def test_the_covers_move_gets_its_base_on_a_later_slide():
    two = ["The rupee closes at 92.93 per dollar", "Importers needed more rupees than a week earlier."]
    assert "its previous close" in cc.cover_base([["Why did the rupee close 0.1% lower?"], two], [RUPEE])[0]        # evening-2026-12-24-v4
    assert not cc.cover_base([["Why did the rupee close 0.1% lower?"], [*two, "It ended Thursday 0.1% below its previous close."]], [RUPEE])


UP, DOWN = "India's benchmark bond yield ended at 7.2115%, about 0.02 percentage points higher than Tuesday's close", "India's 10-year bond yield fell to 7.10%."


@pytest.mark.parametrize("line, fact, right", [
    ("Indian bondholders lose value as government bond prices fall", UP, True),
    ("Indian bond prices rise", UP, False),
    ("Indian bond prices rise", DOWN, True),
    ("Indian bond prices fall", DOWN, False),
    ("Indian bond yields fall", UP, False),
])
def test_a_bond_price_goes_against_its_yield(line, fact, right):
    assert (not meaning_words.swapped(line, [fact], slide=True, head=True)) is right


def test_an_amount_and_its_share_stay_in_one_clause():
    fact = "February gold futures on the Multi Commodity Exchange jumped ₹1,997, or 1.61%, to ₹1,26,400 per 10 grams."
    assert cc.opposite("February gold fell 1.61% to ₹1,26,400 per 10 grams.", [fact])
    assert not cc.opposite("February gold rose 1.61% to ₹1,26,400 per 10 grams.", [fact])
