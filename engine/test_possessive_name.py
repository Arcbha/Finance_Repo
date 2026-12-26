"""a name in the possessive is still a name (E-518, midday-2026-12-25-v2)"""
import editorial


def test_a_possessive_name_anchors_a_headline():
    assert not editorial.headline_issues([(4, "Sebi’s proposal blocks trades in the affected security")], [])
    assert not editorial.headline_issues([(4, "Jakson's papers stay private")], ["The filing of Jakson's papers is confidential."])
    assert editorial.headline_issues([(4, "The proposal’s pause blocks trades")], ["It is the proposal’s aim."])
