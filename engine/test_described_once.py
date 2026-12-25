"""Who stands behind a company is told once, not in every headline (E-408)."""
import claims


def post(*slides):
    return {"slides": [dict(s) for s in slides]}


def test_later_slides_print_the_name_alone():
    s = post({"title": "Who gets paid in the EQT-backed Straive IPO?"},
             {"heading": "EQT-backed Straive proposes an offer for sale", "dek": "EQT-backed Straive filed a draft."},
             {"heading": "EQT-backed Straive has managers", "lockedCopy": {"heading": "EQT-backed Straive has managers"},
              "who": "buyers of EQT-backed Straive shares", "copy": ["Buyers of EQT-backed Straive shares pay the sellers."]})
    assert len(claims.described_once(s)) == 3
    assert s["slides"][0]["title"] == "Who gets paid in the EQT-backed Straive IPO?"
    assert s["slides"][1] == {"heading": "EQT-backed Straive proposes an offer for sale", "dek": "Straive filed a draft."}
    assert s["slides"][2]["heading"] == s["slides"][2]["lockedCopy"]["heading"] == "Straive has managers"
    assert s["slides"][2]["copy"] == ["Buyers of Straive shares pay the sellers."]
    assert s["slides"][2]["who"] == "buyers of Straive shares"
    assert claims.described_once(s) == []


def test_a_possessive_is_the_same_company():
    s = post({"title": "x"}, {"heading": "EQT-backed Straive files"}, {"dek": "Investors judging EQT-backed Straive's growth wait."})
    claims.described_once(s)
    assert s["slides"][2]["dek"] == "Investors judging Straive's growth wait."


def test_a_company_ending_keeps_its_capitals():
    import preflight
    notes = "| F02 | In the IPO, SPI Global Content Holding and Starnmeer BV will sell shares worth ₹949 crore. | x |"
    assert "BV" in preflight.notes_acronyms(notes)
    assert preflight._decap("Starnmeer BV sells NOW", preflight.notes_acronyms(notes)) == "Starnmeer BV sells now"


def test_a_backer_is_not_backed_by_itself():
    s = post({"title": "x"}, {"copy": ["EQT-backed EQT affiliates sell the stock."]})
    claims.described_once(s)
    assert s["slides"][1]["copy"] == ["EQT affiliates sell the stock."]


def test_other_companies_and_plain_adjectives_stay():
    s = post({"title": "x"}, {"heading": "Tata-owned Air India orders jets"}, {"heading": "Walmart-owned PhonePe files", "dek": "A US-based investor sells."},
             {"dek": "An asset-backed loan and a Mumbai-based Straive team."})
    before = [dict(x) for x in s["slides"]]
    assert claims.described_once(s) == []
    assert s["slides"] == before


def test_a_slide_out_of_scope_is_read_but_not_changed():
    s = post({"title": "x"}, {"heading": "EQT-backed Straive files"}, {"heading": "EQT-backed Straive grows"}, {"heading": "EQT-backed Straive sells"})
    claims.described_once(s, [4])
    assert [x["heading"] for x in s["slides"][1:]] == ["EQT-backed Straive files", "EQT-backed Straive grows", "Straive sells"]
