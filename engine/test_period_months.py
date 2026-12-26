"""a period in months, only where the fact's own article dates it (E-524)"""
import period_months as pm


def noted(text, article="", **row):
    return pm.note([{"status": "OK", "text": text, "cited": ["S01"], **row}], {"S01": article, "S02": "The year ended March 31, 2026."})[0]["text"]


def test_the_article_dates_the_code():
    assert "in H1FY27 (April to September 2026)," in noted("Profit was ₹201 crore in H1FY27, a rise.", "It included its September 2026 half-year results.")
    assert "Q3 FY27 (October to December 2026)" in noted("Loans of NBFCs grew 3% in Q3 FY27.")
    assert "H2 FY27 (October 2026 to March 2027)" in noted("Sales rose in H2 FY27.", "The financial year ends on 31 March.")
    assert "FY26 (year to March 2026)" in noted("Sales rose in FY26.", "In the year ended March 31, 2026 sales rose.")


def test_a_year_that_may_end_elsewhere_keeps_its_code():
    for text, article in (("Exports were 13% of Siemens' revenue in FY26.", "For the year ended September 30, 2026 revenue rose."),
                          ("Profit rose in Q4 FY26.", "For the quarter ended September 30, 2026 profit rose. Q4 FY26 was strong."),
                          ("Sales rose in FY26.", "The accounts cover the six months ended September 30, 2026."),      # a September year has such a half too
                          ("The US ran a fiscal deficit of 6% in FY26.", ""), ("Sales rose in H1FY27.", "Sales rose."),
                          ("Costs of NBFCs rise in the second half of FY27.", "")):
        assert noted(text, article) == text


def test_only_a_confirmed_fact_once():
    assert noted("NBFCs grew in FY26.", status="HOLD") == "NBFCs grew in FY26."
    once = noted("NBFCs grew in FY26.")
    assert noted(once) == once and pm.bare(once) == "NBFCs grew in FY26."


def slide(**x):
    fact = noted("NBFCs grew 3% in FY26 and 2% in H1FY27.")
    return {"slides": [{"fact": f"F01 | {fact}", "heading": "Loans grew in FY26", **x}]}


def test_the_slide_takes_its_facts_months():
    spec = slide(dek="Loans grew 3% in FY26.", rows=[{"name": "Growth, H1FY27", "value": "2%"}], copy=["FY26 profit rose."], lockedCopy={"dek": "Loans grew 3% in FY26."})
    assert len(pm.on_slides(spec, [1], lambda n: [])) == 2
    s = spec["slides"][0]
    assert s["dek"] == s["lockedCopy"]["dek"] == "Loans grew 3% in the year to March 2026."
    assert s["rows"][0]["name"] == "Growth, April to September 2026" and s["heading"] == "Loans grew in FY26" and s["copy"] == ["FY26 profit rose."]


def test_no_room_keeps_the_code():
    spec = slide(copy=["Loans grew 3% in FY26."])
    assert not pm.on_slides(spec, [1], lambda n: ["27 words on the slide (≤ 25)"] if "March" in spec["slides"][0]["copy"][0] else [])
    assert spec["slides"][0]["copy"] == ["Loans grew 3% in FY26."]
