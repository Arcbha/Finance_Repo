"""What the review writes for a slide is printed whole: its explanation of a term (E-433), its row labels; and what code settles
by itself never keeps a post from its next look (E-432)."""
import editorial
import repair
import repair_round as rr

GLOSS = "EBITDA is profit before interest, tax and asset wear costs."
ASKED = [rr.finding("copy", "desk: Explain EBITDA and repair the broken row labels.", 5)]


def deck(**slide):
    s = {"heading": "Straive reports a higher margin", "dek": GLOSS + " Investors see it higher.", "copy": ["Straive sold more."], **slide}
    return {"slides": [{"type": "cover", "title": "Straive files"}, s, {"heading": "Straive grows"}, {"type": "end", "heading": "Follow"}]}


def test_the_reviews_own_explanation_is_no_textbook_line():
    glosses = rr.explained({"dek": GLOSS + " Investors see it higher."}, ASKED)
    assert glosses == [GLOSS]
    assert any("standalone definition" in x for x in editorial.writing_issues(deck()))
    assert not any("standalone definition" in x for x in editorial.writing_issues(deck(explains=glosses)))


def test_a_writers_own_definition_stays_refused():
    assert rr.explained({"dek": GLOSS}, [rr.finding("copy", "desk: Make the dek shorter.", 5)]) == []
    assert any("standalone definition" in x for x in editorial.writing_issues(deck(explains=["Margin is profit as a share of sales."])))


def rows(change, value="25.11%"):
    return [{"name": "Adjusted", "value": value, "change": change}]


def test_the_words_under_a_figure_may_be_said_better():
    s = {"block": "rows", "rows": rows("above reported FY26")}
    clean, why = repair.check_patch(s, {"rows": rows("EBITDA margin, FY26", "99%")}, ["EBITDA margin 25.11% in FY26"])
    assert not why and clean["rows"] == rows("EBITDA margin, FY26")                 # the figure itself stays the fact's


def test_a_figure_under_a_figure_is_never_lost():
    s = {"block": "rows", "rows": rows("up 20.34% from last year")}
    clean, _ = repair.check_patch(s, {"rows": rows("up from last year")}, ["up 20.34%"])
    assert clean["rows"] == s["rows"]


def test_a_plan_told_as_sure_is_codes_to_settle():
    f = rr.finding("facts", "slide 2: says more than its fact: copy: “The RBI will favour” where its source says “RBI plans to”", None)
    spec = {"slides": [{}, {"copy": ["The RBI will favour these loans."], "fact": "F1 | The RBI plans to favour these loans over its other tools."}]}
    assert rr.told_as_sure(f, spec)
    spec["slides"][1]["fact"] = "F1 | The RBI held a meeting."
    assert not rr.told_as_sure(f, spec)
    assert not rr.told_as_sure({**f, "what": "slide 2: says more than its fact: copy: “₹900 crore” where its source says “₹90 crore”"}, spec)


def test_tidied_changes_later_slides_only():
    spec = {"slides": [{"title": "x"}, {"heading": "EQT-backed Straive files"}, {"heading": "EQT-backed Straive grows"},
                       {"copy": ["The RBI will favour these loans."], "fact": "F1 | The RBI plans to favour these loans."}, {"type": "end"}]}
    got = rr.tidied(spec)
    assert set(got) == {3, 4} and spec["slides"][2]["heading"] == "Straive grows" and "plans to favour" in spec["slides"][3]["copy"][0]
