"""Two companies of one story can begin with the same word; the name check must never ask for the other one's name."""
import carousel

PSU = ["Indian Oil Corporation", "Indian Railway Catering and Tourism Corporation"]


def bad(companies, line):
    return carousel.short_names(companies, [(4, line)], "")


def test_the_refused_lines_of_26_december_pass():
    for line in ("Indian Oil Corporation closes at ₹146.70", "Indian Oil Corporation buyers paid that price.", "Indian Oil’s record date is December 30",
                 "Indian Railway Catering sets a date", "Indian shareholders wait for the record date"):
        assert not bad(PSU, line), line


def test_a_sister_company_is_its_own_name():
    assert not bad(["Tata Motors", "Tata Steel"], "Tata Steel rose while Tata Motors fell")
    assert not bad(["Tata Motors"], "Tata Steel rose")
    assert not bad(["Lloyds Metals", "Lloyds Engineering"], "Lloyds Engineering wins an order")


def test_a_real_short_name_is_still_caught():
    assert bad(["Belrise Industries"], "Belrise margin rose")
    assert bad(["Tata Motors", "Tata Steel"], "Tata fell 4%")
    assert bad(["Tata Motors"], "Tata Q2 profit rose")
    assert bad(["Kalyan Jewellers"], "Kalyan sells more gold")
    assert bad(["Lloyds Metals", "Lloyds Engineering"], "Lloyds wins an order")
