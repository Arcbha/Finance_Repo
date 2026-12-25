"""E-361 to E-363: what still sent a first plan back for a second paid Sol call although code could settle it (the saved plans of 25 December)"""
import pytest

import edition
import edition_clock
import edition_plan
import editorial_coordinator as ec
import fig_meaning

BAND = "F04 | Carlsberg India's IPO closed on 21 December 2026 at a price band of ₹404-425 per share. | Retail investors | S01 | — | OK |"


def test_the_upper_end_of_a_price_band_is_a_figure_of_its_fact():
    s = {"heading": "Carlsberg India closes its IPO", "dek": "Applicants bid for existing shares.", "who": "applicants",
         "copy": ["At the top of the price range, a share was offered at ₹425."], "fact": ec.fact_with_values(BAND)}
    assert not [x for x in edition.copy_errors(6, s) if "numbers outside" in x]
    assert [x for x in edition.copy_errors(6, {**s, "copy": ["A share was offered at ₹452."]}) if "₹452" in x]


def test_only_a_range_of_prices_is_read_as_one():
    assert fig_meaning.ranges("a band of ₹404-425 per share") == "a band of ₹404 to ₹425 per share"
    assert fig_meaning.ranges("₹1.5-2 lakh") == "₹1.5 lakh to ₹2 lakh"
    for as_is in ("₹500-10-2026", "in 2026-27", "₹10-15k"):
        assert fig_meaning.ranges(as_is) == as_is


def test_the_posts_own_week_may_be_named(monkeypatch):
    monkeypatch.setattr(edition_clock, "saved", lambda slug: {"publication_date": "2026-12-23"})
    for text in ("In the week starting 21 December, approval is next.", "Offers in the week of 21 December 2026.", "The week of December 23, 2026", "in the week from 28 December"):
        assert ec.own_week("x", text), text
    for text in ("In the week starting 14 December", "The offer closed on 21 December 2026.", "The week of 21 December 2025", "week of 21 crore shares"):
        assert not ec.own_week("x", text), text


def test_a_company_with_no_share_is_told_as_its_sector(monkeypatch):
    monkeypatch.setattr(edition_plan, "subject", lambda slug: {"ticker": "", "lens": ""})
    monkeypatch.setattr(edition_plan, "waiting", lambda slug, plan: [])
    plan = {"deep": {"lens": "stock", "companies": ["Pernod Ricard India"]}, "slides": [{"n": 1, "heading": "Who gets the money?"}]}
    assert not [x for x in edition_plan.blocking("evening-2026-12-21-v4", plan) if "lens" in x] and plan["deep"]["lens"] == "sector"
    monkeypatch.setattr(edition_plan, "subject", lambda slug: {"ticker": "LUPIN", "lens": ""})
    plan["deep"]["lens"] = "stock"
    edition_plan.blocking("midday-2026-12-20-v2", plan)
    assert plan["deep"]["lens"] == "stock"


def test_a_slide_without_its_block_gets_one(monkeypatch):
    """the slide words call writes the body, so a plan that forgot the block's name bought a second call for nothing (E-364)"""
    monkeypatch.setattr(ec.post_budget, "phase_on", lambda phase, slug=None: phase == "2_slide_build")
    slides = [{"n": 1}, {"n": 2, "cite": "F01", "heading": "Lupin sells its unit"}, {"n": 3, "cite": "F01", "items": ["a", "b", "c"]},
              {"n": 4, "cite": "F01", "block": "table"}, {"n": 5}]
    found = ec.validate({"slides": slides}, 5, "- `F01` Lupin Ltd agreed to sell its Brazilian subsidiary.", "x")
    assert [s.get("block") for s in slides[1:4]] == ["para", "bullets", "table"]
    assert [x for x in found if "block must be" in x] == [x for x in found if x.startswith("slide 4: block must be")]


@pytest.fixture
def words_call(monkeypatch):
    import codex_lean
    import post_budget
    monkeypatch.setattr(codex_lean, "on", lambda slug: True)
    monkeypatch.setattr(post_budget, "phase_on", lambda phase, slug: True)


def three(**over):
    return {"slides": [{"n": 1, "heading": "h", "dek": "d"}, {"n": 2, "cite": "F04", "heading": "Carlsberg closes its IPO", "dek": "It closed on Monday.",
                                                              "block": "para", "copy": ["At the top a share was offered at ₹425."], **over}, {"n": 3, "dek": "end"}]}


def test_a_fault_in_the_body_alone_goes_to_the_slide_words_call(words_call):
    wrong = "slide 2: numbers not in fact `F04`: ['₹425']"
    rule = lambda p: [wrong] if p["slides"][1].get("copy") else ["slide 2: a dek sentence of 17 words (≤ 16)", "slide 2: para with 0 items", "house style: x"]
    p, left = ec.body_to_words(three(), [wrong], 3, rule, "x")
    assert "copy" not in p["slides"][1] and left == ["slide 2: a dek sentence of 17 words (≤ 16)", "house style: x"]


def test_a_body_stays_when_leaving_it_out_opens_or_closes_nothing_else(words_call, monkeypatch):
    wrong, story = "slide 2: numbers not in fact `F04`: ['₹425']", "slide 2: F04 is already slide 3's fact"
    assert ec.body_to_words(three(), [wrong], 3, lambda p: [wrong] if p["slides"][1].get("copy") else [story], "x") == (three(), [wrong])
    assert ec.body_to_words(three(), [story], 3, lambda p: [story], "x") == (three(), [story])          # the fault is the heading's or the story's
    import post_budget
    monkeypatch.setattr(post_budget, "phase_on", lambda phase, slug: False)                               # nobody would write the body again
    assert ec.body_to_words(three(), [wrong], 3, lambda p: [], "x") == (three(), [wrong])


def test_a_trade_word_to_explain_opens_that_dek_and_only_that_dek(words_call):
    p = three(dek="A bond yield is the return on a government bond.")
    ec.terms_to_words(p, "postmarket-2026-12-16-v2", 3)
    assert list(p["slides"][1]["reword"]) == ["dek"] and p["slides"][1]["reword"]["dek"][0].startswith("explain bond at first use")
    said = [f"Edition copy: slide {k}: explain bond at first use" for k in (1, 2)] + ["Edition copy: slide 2: another story"]
    assert ec.still_open(p["slides"], said) == [said[0], said[2]]


@pytest.mark.parametrize("before", ["second", "reused"])
def test_wording_left_after_a_second_or_a_reused_answer_passes_the_merged_plan_too(words_call, monkeypatch, tmp_path, before):
    """PR 683 leaves wording to the slide words call after any answer; read only after a first one, evening-2026-12-21-v5 would have been bought again"""
    import json
    import preflight
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    monkeypatch.setattr(ec, "ROOT", tmp_path)
    monkeypatch.setattr(ec, "config", lambda: {"order": ["sol"], "max_calls": 2})
    monkeypatch.setattr(ec, "slide_count", lambda slug, spec: 3)
    monkeypatch.setattr(ec, "prompt_for", lambda *a: "")
    monkeypatch.setattr(ec, "record", lambda *a, **k: None)
    monkeypatch.setattr(ec, "merge", lambda *a: None)
    story, dek = "slide 2: F04 is already slide 3's fact", "slide 2: a dek sentence of 18 words (≤ 16: a child reads it in one breath)"
    monkeypatch.setattr(ec, "validate", lambda p, *a, **k: [story] if p["slides"][1]["heading"] == "twice" else [dek])
    monkeypatch.setattr(preflight, "fix", lambda slug: [])
    monkeypatch.setattr(preflight, "check", lambda slug: {"Edition copy": [dek]})
    first, second = json.dumps(three(heading="twice")), json.dumps(three())
    if before == "second":
        plan, problems, calls, _ = ec.plan_post("x", context="replay", replies=[first, second])
        assert calls == 2
    else:
        monkeypatch.setattr(ec, "refused_yet_fine", lambda *a: [("k1", first), ("k2", second)])
        monkeypatch.setattr(ec.paid_calls, "restore", lambda d, key: key)
        monkeypatch.setattr(ec.paid_calls, "ask", lambda *a: pytest.fail("bought again"))
        monkeypatch.setattr(ec.paid_calls, "settle", lambda *a: None)
        plan, problems, calls, _ = ec.plan_post("x")
        assert calls == 0
    assert not problems and list(plan["slides"][1]["reword"]) == ["dek"]
