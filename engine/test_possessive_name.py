"""a name in the possessive is still a name (E-518, midday-2026-12-25-v2)"""
import editorial


def test_a_possessive_name_anchors_a_headline():
    assert not editorial.headline_issues([(4, "Sebi’s proposal blocks trades in the affected security")], [])
    assert not editorial.headline_issues([(4, "Jakson's papers stay private")], ["The filing of Jakson's papers is confidential."])
    assert editorial.headline_issues([(4, "The proposal’s pause blocks trades")], ["It is the proposal’s aim."])


def test_a_name_with_a_capital_inside_anchors_a_headline_it_opens():
    """E-544, evening-2026-12-24-v2"""
    line = "PhonePe’s fintech business reverses its net loss"
    assert not editorial.headline_issues([(2, line)], [line])
    assert editorial.headline_issues([(2, "Profits reverse the loss")], ["Profits reverse the loss"])
