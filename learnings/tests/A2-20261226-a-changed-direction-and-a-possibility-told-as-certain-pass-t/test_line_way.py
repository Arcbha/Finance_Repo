"""a line held to the way its fact went, and to how sure the fact is (E-512). Facts and true lines are saved ones; the altered lines are made up"""
import claims
import line_way
import pytest

BOSCH = "Bosch shares opened with a downside gap at ₹3,075 on 24 December 2026 and touched an intraday low of ₹2,955 per share, over 9% below the previous day's close of ₹3,270."
WHY = "profit-booking after a post-adjustment rally on the bonus and split record date"
YIELD = "On 17 December 2026, India's benchmark 6.94% 2036 bond yield was at 7.2355% as of 0950 IST, after ending Wednesday at 7.2115%."
NSE = "Total client codes registered with NSE crossed 28 crore as of December 17, 2026, compared with 27 crore in September 2026."
PAY = ["Morgan Stanley estimates the Centre's salary and pension bill could rise by up to 1% of GDP under the Eighth Pay Commission.",
       "the Eighth Pay Commission will revise government pay and pensions, with arrears largely driving the cost"]
TURNED = [
    ("Bosch Limited shares open higher at ₹3,075", [BOSCH, WHY]),                         # the fact's reason says "rally": both ways passed
    ("Profit-booking pushed the price over 9% higher.", [BOSCH, WHY]),
    ("For bond investors, the yield fell above Wednesday's close.", [YIELD]),
    ("The yield on government bonds fell in morning trade.", [YIELD]),                    # two figures and no word of direction
    ("They fell from 27 crore in September 2026 to 28 crore by December 17, 2026.", [NSE]),
    ("That is the biggest single-day loss since Belrise Industries listed.", ["Belrise Industries shares closed at ₹279, up 15.6%, the stock's biggest single-day gain since its listing."]),
    ("Nasdaq 23,448.50, a loss of 1.48%.", ["Sensex 83,537.32 fell 1.09%; Nasdaq 23,448.50 rose 1.48%."]),
]
TRUE = [
    ("Bosch Limited shares open lower at ₹3,075", [BOSCH, WHY]),
    ("Profit-booking after the bonus rally pushed the price over 9% below the previous close of ₹3,270.", [BOSCH, WHY]),
    ("This 2036 bond is a loan to India's government. Its price falls when yields rise.", [YIELD, "a rebound in crude oil prices sapped the momentum"]),
    ("Gold is down about 15% this year", ["Spot gold rose 0.1% to $3,662.08 an ounce on 21 December 2026."]),
    ("Loan balances could grow 3% versus the previous quarter", ["Gold AUM growth is seen moderating to 3% quarter-on-quarter.", "JPMorgan expects weak gold prices to weigh on loan growth"]),
    ("Line up registered NSE investors by age and the person in the middle is younger.", ["The median age of NSE's registered investors declined to 33 years from 38 years in FY20."]),
    ("A loss on the books, a gain on the screen.", ["Close ₹103.24, a rise of 4.75%; the stock ran up 12% the day before; net loss ₹26.3 crore"]),
    ("Bad-loan cost is the share of loans lost to non-payment.", ["JPMorgan expects credit costs to rise to 1.5% in the second half of FY27."]),
    ("The rupee gained from 92.79 to 92.71 a dollar.", ["The rupee gained 8 paise to 92.71 against the US dollar."]),
]


@pytest.mark.parametrize("line, facts", TURNED)
def test_the_opposite_way_is_named(line, facts):
    assert line_way.turned(line, facts), line


@pytest.mark.parametrize("line, facts", TRUE)
def test_a_true_line_passes(line, facts):
    assert not line_way.turned(line, facts), line


def test_another_line_of_the_slide_speaks_where_the_fact_is_silent():
    assert line_way.turned("Module offers fell for FY28 delivery", ["JM Financial checked quotes"], ["Module offers rose for FY28 delivery"])
    assert not line_way.turned("Bond investors faced lower prices", ["JM Financial checked quotes"], ["India's benchmark bond yield rises to 7.2355%"])


def test_a_possibility_is_not_told_as_certain():
    assert "could" in line_way.promised("The extra salary and pension costs will reach 1% of GDP.", PAY)[0]        # its reason says "will" of something else
    assert line_way.promised("Trouble in the Americas will hit most sales.", ["Straive earned 77% of its revenue in the Americas"])
    assert line_way.promised("Index funds will buy about $320 million.", ["Funds could buy approximately $320 million of shares"], ["The board will meet on 22 December 2026"])


@pytest.mark.parametrize("line, facts", [
    ("The pay panel will revise government pay.", PAY), ("The price band will show what each share costs.", ["The draft papers give no price"]),
    ("The board will weigh a buyback.", ["The board will meet on 22 December 2026 to consider a proposal to buy back shares"]),
    ("Which stocks will gain?", ["Nothing is said"]), ("Watch whether lenders will keep adding loans.", ["Growth is seen moderating"]), ("The deal will not change prices.", ["It could"])])
def test_a_will_that_is_told_or_asked_passes(line, facts):
    assert not line_way.promised(line, facts), line


def test_the_slide_check_names_it_once():
    pack = {"F01": {"text": BOSCH, "why": WHY}}
    said = [x for x in claims.slide({"heading": "Bosch Limited shares open higher at ₹3,075", "dek": "Sellers led the day."}, [pack["F01"]], pack) if x.startswith("heading: “")]
    assert len(said) == 1, said
    assert not [x for x in claims.slide({"heading": "Bosch Limited shares open lower at ₹3,075"}, [pack["F01"]], pack) if x.startswith("heading: “")]
