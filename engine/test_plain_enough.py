"""An explanation in front of its term counts, and a fixed everyday term is nobody's phrase (E-450)."""
import editorial
import voice


def test_called_ebitda_is_an_explanation():
    ok = "Its shareholders get a measure of profit before interest, tax and depreciation, called EBITDA."
    assert editorial.jargon_issues([(1, "Cover"), (6, ok), (8, "Follow")]) == []
    assert editorial.jargon_issues([(1, "Cover"), (6, "Its EBITDA rose sharply in the year"), (8, "Follow")])
    assert editorial.jargon_issues([(1, "Cover"), (6, "Analysts called EBITDA strong in the year"), (8, "Follow")])


def test_day_to_day_operations_is_no_lifted_phrase():
    page = {"p1": voice.words("The money will fund day-to-day operations at the bank's branches this winter")}
    assert voice.copied("The company also has to fund its day-to-day operations.", page) == []
    assert voice.copied("It opened the bank's branches this winter.", page)
