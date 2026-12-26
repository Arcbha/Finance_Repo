"""A financial year keeps its capitals however it is written (E-454)."""
import carousel
import preflight


def test_a_year_written_in_full_keeps_its_capitals():
    for x in ("over FY2028-29.", "in FY28 and CY2027", "the current FY ends"):
        assert preflight._decap(x, ()) == x and not carousel.allcaps(x)


def test_a_saved_small_one_is_put_right():
    assert preflight._decap("0.5% of GDP over fy2028-29. Back pay", ("GDP",)) == "0.5% of GDP over FY2028-29. Back pay"


def test_shouting_still_goes():
    assert preflight._decap("Shares SOARED2028 in FY20281", ()) != "Shares SOARED2028 in FY20281"
    assert carousel.allcaps("Shares SOARED")
