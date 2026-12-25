"""the plan a deep dive or post-market edition gets (engine/edition_plan.py): asked for, checked and saved. Offline."""
import copy
import json
import re
from pathlib import Path

import pytest

import edition_flow as ef
import edition_plan as ep
import editorial_coordinator as ec

REPO = Path(__file__).resolve().parents[1]
DAY = "2026-12-21"
MID, POST, PRE = f"midday-{DAY}", f"postmarket-{DAY}", f"premarket-{DAY}"
FACTS = {
    "F01": "Belrise Industries fell 6.2% to ₹142 on 21 December after a block deal of 2.1 crore shares",
    "F02": "Belrise Industries sold 2.1 crore shares worth ₹298 crore in one block deal on 21 December",
    "F03": "Belrise Industries earns 81% of its revenue from two-wheeler parts",
    "F04": "Belrise Industries profit rose 18% to ₹112 crore in the September quarter",
    "F05": "A ₹10,000 holding in Belrise Industries lost ₹620 on 21 December",
    "F06": "Belrise Industries reports December quarter results on 5 February 2027",
}


def notes(facts):
    rows = "".join(f"| {k} | {v} | Belrise Industries shareholders | S0{i} | — | OK |\n" for i, (k, v) in enumerate(facts.items(), 1))
    return "# Notes\n| Key | Fact | Who | Source 1 | Source 2 | Status |\n|---|---|---|---|---|---|\n" + rows


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(ef, "ROOT", tmp_path)
    monkeypatch.setattr(ep, "ROOT", tmp_path)
    ef.write(tmp_path / "studio/model-routing.json", {"controller": {"editions": list(ef.EDITIONS)}})
    (tmp_path / "studio/shapes.json").write_text((REPO / "studio/shapes.json").read_text())
    ef.write(ef.folder(MID) / "subject.json", {"slug": MID, "lens": "stock", "subject": "Belrise Industries", "angle": "Who sold.",
                                               "ticker": "BELRISE", "note": "", "session": {"session": "2026-12-18", "market_open": True}})
    (ef.folder(MID) / "notes.md").write_text(notes(FACTS))
    return tmp_path


def slide(n, comp, cite, heading, dek, kind, items=None, open_line="", pays="x"):
    s = {"n": n, "component": comp, "cite": cite, "heading": heading, "dek": dek, "who": "Belrise Industries",
         "block": "bullets" if items else "para", "kind": kind, "pays": pays,
         "picture": {"subject": f"a motorcycle frame, view {n}", "kind": "product", "why": "Belrise Industries makes it"}}
    s["items" if items else "copy"] = items or []
    return {**s, "openLine": open_line} if open_line else s


def deep_plan():
    pic = {"subject": "a motorcycle chassis", "kind": "product", "why": "the product"}
    return {"slides": [
        {"n": 1, "component": "HOOK", "heading": "Belrise Industries fell 6.2% in a day", "dek": "One seller moved it.", "picture": pic},
        slide(2, "LOCK-IN", "F01", "Belrise Industries fell 6.2% to ₹142", "2.1 crore shares changed hands. Who sold them?", "number",
              open_line="Who sold them?"),
        slide(3, "BODY 1", "F02", "One block deal, ₹298 crore", "A big Belrise Industries holder left in one trade. Did the business change?", "quote",
              open_line="Did the business change?"),
        slide(4, "REHOOK 1", "F03", "Two-wheeler parts bring 81% of revenue", "Bike sales decide Belrise Industries. Are profits slipping?",
              "photo", open_line="Are profits slipping?"),
        slide(5, "BODY 2", "F04", "Quarterly profit rose 18% to ₹112 crore", "Belrise Industries earned more while its price fell. What did owners lose?",
              "chart", open_line="What did owners lose?"),
        slide(6, "BODY 3", "F05", "A ₹10,000 holding lost ₹620", "That is one day in Belrise Industries.", "versus"),
        slide(7, "CLOSING", "F06", "Results land on 5 February 2027", "Belrise Industries then shows if parts demand held up.", "sentence"),
        {"n": 8, "component": "CTA", "dek": "Follow The Rupee Magazine to learn who takes the other side in Belrise Industries."}],
        "structure": {"HOOK": "Belrise Industries fell 6.2% in a day",
                      "LOCK-IN": {"type": ec.LOCKIN[0], "text": "Belrise Industries fell 6.2% to ₹142"},
                      "BODY 1": {"slides": [3], "insight": "The seller left, the business did not change"},
                      "REHOOK 1": "Two-wheeler parts bring 81% of revenue",
                      "BODY 2": {"slides": [5, 6], "insight": "Profit rose while the price fell"},
                      "CLOSING": "Results land on 5 February 2027", "CTA": "Next: who buys a block"},
        "picks": [{"key": k} for k in FACTS], "caption": "Belrise Industries fell 6.2% after a block deal.",
        "follow": {"slide3": "Follow The Rupee Magazine for the seller's side", "last": "Next: who buys a block"},
        "deep": {"lens": "stock", "shape": "case-file", "shapeWhy": "a seller to find", "companies": ["Belrise Industries Limited"],
                 "effect": {"slide": 5, "text": "Quarterly profit rose 18% to ₹112 crore"},
                 "insight": {"line": "The price fell on a seller, not on the business", "slide": 3},
                 "dinnerNumber": {"text": "₹298 crore", "slide": 3}, "rupeeMaths": {"text": "A ₹10,000 holding lost ₹620", "slide": 6},
                 "screenshot": {"slide": 6, "why": "the loss in one line"}}}


def test_other_editions_and_the_switch_off_change_nothing(root):
    assert ep.rules(PRE) == ep.format_note(PRE) == "" and ep.check(PRE, {}, ["a"]) == ["a"] and ep.cover_brief(PRE) == []
    ef.write(root / "studio/model-routing.json", {})
    spec = {"slides": [{}, {}]}
    ep.apply(MID, deep_plan(), spec)
    assert ep.rules(MID) == "" and ep.check(MID, {}, ["a"]) == ["a"] and spec == {"slides": [{}, {}]}


def test_the_prompt_names_the_subject_the_day_and_the_free_shapes(root):
    text = ep.rules(MID)
    assert "ONE SUBJECT: Belrise Industries" in text and "still open" in text and "case-file" in text and "{" in text
    assert not re.search(r"\{[a-z]+\}", text)


def test_a_good_plan_passes_the_whole_validation(root):
    assert ec.validate(deep_plan(), 8, notes(FACTS), MID) == []


def test_taste_never_buys_a_call_but_rides_along(root):
    p = deep_plan()
    p["deep"]["shape"] = "nope"
    del p["slides"][2]["openLine"]
    assert ep.check(MID, p, []) == []
    got = ep.check(MID, p, ["slide 4: who is missing"])
    assert got[0] == "slide 4: who is missing" and len(got) == 3 and all(ec.SOFT.search(x) for x in got[1:])


@pytest.mark.parametrize("change,say", [
    (lambda p: p.pop("deep"), "deep-dive part is missing"),
    (lambda p: p["deep"].update(companies=[]), "full listed name"),
    (lambda p: p["slides"][3].update(heading="Belrise earns 81% from bikes"), "slide 4: 'Belrise' alone"),
    (lambda p: p.update(caption="Belrise fell."), "caption: 'Belrise' alone"),
    (lambda p: p["slides"][5].update(heading="The twist"), "outline label")])
def test_what_would_block_the_audit_is_sent_back(root, change, say):
    p = deep_plan()
    change(p)
    assert say in " | ".join(ep.check(MID, p, []))


def test_the_lens_the_subject_was_filed_with_is_set_by_code(root):
    p = deep_plan()
    p["deep"]["lens"] = "Two-wheeler parts makers"            # test 50 (E-269): "Gold-loan lenders" sent the whole plan back
    assert ep.check(MID, p, []) == [] and p["deep"]["lens"] == "stock"


def test_a_repair_can_replace_the_deep_part():
    p = deep_plan()
    assert ec.patch_plan(p, {"deep": {"lens": "macro"}})["deep"] == {"lens": "macro"}


def test_the_shapes_of_the_last_deep_dives_rest(root):
    for i, shape in enumerate(("case-file", "versus", "zoom", "panorama")):
        ef.write(ef.folder(f"evening-2026-12-{20 - i}") / "carousel.json", {"shape": shape, "slides": [{"heading": "Three reasons to wait"}]})
    assert ep.resting(MID) == {"case-file", "versus", "zoom"}
    p = deep_plan()
    p["slides"][5]["heading"] = "Two dates to watch"
    pats = [r["pattern"] for r in ep.shapes()["headlineRest"]]
    want = any(re.search(x, "Two dates to watch", re.I) and re.search(x, "Three reasons to wait", re.I) for x in pats)
    assert ("counting headline" in " ".join(ep.check(MID, p, []))) == want


def test_the_plan_lands_on_the_carousel_as_the_audit_reads_it(root, monkeypatch):
    import gift_nifty
    monkeypatch.setattr(ec, "ROOT", root)
    monkeypatch.setattr(gift_nifty, "apply", lambda *a: None)
    d = ef.folder(MID)
    p = deep_plan()
    p["slides"][0].update(block="para", copy=["The stock doesn't stand still."])          # a cover prints no body (E-300)
    ec.merge(MID, p, d)
    assert not {"block", "copy"} & set(json.loads((d / "carousel.json").read_text())["slides"][0])
    spec = json.loads((d / "carousel.json").read_text())
    assert (spec["edition"], spec["lens"], spec["shape"], spec["postDate"]) == ("stock", "stock", "case-file", DAY)
    assert spec["dinnerNumber"]["cite"] == "F02" and spec["practical"]["effectSlide"] == 5
    assert spec["slides"][1]["openLine"] == "Who sold them?" and spec["slides"][2]["pays"] == "x"
    assert all(s["artFact"] for s in spec["slides"][1:-1])
    assert ep.cover_brief(MID) and "NSE: BELRISE" in ep.cover_brief(MID)[0]
    reply = {"cover_spec": {"options": [{"id": "a", "label": {"text": "BSE", "x": 5}}, {"id": "c"}]}}
    assert len(ep.cover_label(MID, reply)) == 2 and ep.cover_label(MID, copy.deepcopy(reply)) == []
    assert reply["cover_spec"]["options"][0]["label"]["text"] == "NSE: BELRISE"


def test_the_covers_company_name_is_checked_before_a_picture_is_bought(root, monkeypatch):
    from carousel import short_names
    monkeypatch.setattr(ep, "companies", lambda slug: ["Belrise Industries Limited"])
    said = lambda *claim: {"cover_spec": {"options": [{"id": "a", "claim": {"lines": list(claim)}, "dek": {"lines": ["One seller."]}}]}}  # noqa: E731
    assert ep.cover_names(MID, said("Belrise *Industries*", "fell 6.2%")) == []
    assert "alone" in ep.cover_names(MID, said("Belrise", "fell 6.2%"))[0]
    # the rendered page is read line by line: the ticker tag and a name set over two lines are not short names
    rendered = [(1, "NSE: BELRISE"), (1, "Belrise"), (1, "Industries fell"), (1, "6.2%")]
    assert short_names(["Belrise Industries"], rendered, "") == []
    assert short_names(["Belrise Industries"], [(1, "Belrise"), (2, "Industries fell")], "")


def test_post_market_slide_two_is_the_close(root):
    ef.write(ef.folder(POST) / "session.json", {n: {"open": "25000.00", "value": "25100.00"} for n in ef.INDICES})
    assert "cite F91" in ep.rules(POST) and "rows" in ep.format_note(POST)
    p = {"slides": [{"n": 1}, {"n": 2, "cite": "F01", "heading": "x", "dek": "word " * 40}]}
    got = ep.check(POST, p, [])
    assert "cite F91" in got[0] and "at most" in got[1]
    p["slides"][1].update(cite="F91", dek="Banks led the day")
    assert ep.check(POST, p, []) == []


def test_what_the_slide_words_settle_never_buys_a_second_planner_call(root):
    plan = {"slides": [{"n": 1}, {"n": 2}, {"n": 3}, {"n": 4, "heading": "NSE lock-in lifts on 24 Mar 2027", "dek": "Early owners can sell."},
                       {"n": 5}, {"n": 6}, {"n": 7, "heading": "w " * 10, "dek": "w " * 24}]}
    term = "slide 4: 'lock-in' unexplained ('NSE lock-in lifts') — say on this slide what it does, in plain words"
    assert ep.left_to_words(plan, term)
    assert ep.left_to_words(plan, "slide 4: 43 words on the slide (≤ 38) — shorten the dek or the items")
    assert not ep.left_to_words(plan, "slide 7: 43 words on the slide (≤ 38) — shorten the dek or the items")       # the locked lines fill it
    assert not ep.left_to_words(plan, term.replace("slide 4", "slide 1")) and not ep.left_to_words(plan, "slide 4: dek 2 sentences / 27 words")


def test_the_draft_bodys_faults_ride_along_with_a_real_one(root, monkeypatch):
    term = "slide 4: 'lock-in' unexplained ('NSE lock-in lifts') — say on this slide what it does, in plain words"
    monkeypatch.setattr(ep, "blocking", lambda slug, plan: [])
    monkeypatch.setattr(ep, "taste", lambda slug, plan: [])
    plan = {"slides": [{"n": 1}, {"n": 4}], "deep": {}}
    monkeypatch.setattr(ep, "asks", lambda slug: True)
    monkeypatch.setattr(ep, "closing", lambda slug: False)
    assert ep.check("x", plan, [term]) == []
    assert ep.check("x", plan, [term, "slide 3: numbers not in fact"]) == [term, "slide 3: numbers not in fact"]


@pytest.mark.parametrize("line,bad", [
    ("Aditya Infotech, the CP Plus maker, is up 552%", True), ("Aditya Infotech is up 552% over its IPO price", False),
    ("The shares rose 5% on Friday.", False), ("In the quarter, revenue rose 5%.", False), ("Shares were below their IPO price.", True),
    ("On 17 Dec, shares were 7% below their IPO price.", False), ("About 90% of equity becomes saleable.", False)])
def test_a_move_says_from_what_and_a_level_says_how_far(line, bad):
    assert bool(ep.unsized(line)) == bad


# test 34, the first paid Belrise run, 2026-12-24 (E-227)

def test_another_companys_name_is_no_short_form():
    import carousel
    say = lambda x: carousel.short_names(["Belrise Industries"], [(3, x)], "")  # noqa: E731
    assert not say("Buyer: Belrise UK Holdings") and say("Belrise signs") and say("Belrise bought UK plants")


def test_a_two_letter_name_keeps_its_capitals():
    import preflight
    assert "AE" in preflight.notes_acronyms("| F01 | Belrise Industries agreed to buy the owner of AE Group for cash. | x | S01 |")


def test_the_group_may_be_named_across_the_slide():
    import edition
    s = {"heading": "Belrise Industries agrees to pay €90.82 million", "dek": "Shareholders could see the final bill change.", "who": "Belrise Industries shareholders", "fact": "€90.82 million"}
    named = lambda x: not any("affected group" in e for e in edition.copy_errors(2, x))  # noqa: E731
    assert named(s) and not named({**s, "dek": "The final bill could change."})


def test_the_group_is_not_repeated_under_a_heading_that_names_it():
    slides = [{}, *({"heading": f"Belrise Industries does {i}", "dek": d} for i, d in enumerate(
        ["Belrise Industries shareholders could see it change.", "For Belrise Industries shareholders, it is indirect.", "Belrise Industries shareholders saw a rise."]))]
    slides.append({"heading": "AE Group earns more", "dek": "Belrise Industries shareholders gain."})
    ep.plain_who(slides, ["Belrise Industries Ltd"])
    assert [s["dek"] for s in slides[1:]] == ["Belrise Industries shareholders could see it change.", "For shareholders, it is indirect.",
                                              "Shareholders saw a rise.", "Belrise Industries shareholders gain."]


def test_a_row_note_reaches_a_printed_cell():
    import editorial_coordinator as ec
    assert ec.printed_rows([{"name": "A", "value": "EBITDA is profit.", "note": "Margin means profit as a share of sales."}, {"name": "B", "value": "₹279", "note": "up 15.6%"},
                            {"name": "C", "value": "x", "note": ""}]) == [
        {"name": "A", "value": "EBITDA is profit. Margin means profit as a share of sales."}, {"name": "B", "value": "₹279", "change": "up 15.6%"}, {"name": "C", "value": "x"}]


def test_a_trade_word_in_a_locked_dek_gets_its_bracket():
    import editorial
    import slide_build as sb
    dek = "Shareholders saw a 13.5% manufacturing margin in the second quarter."
    spec = {"slides": [{}, {"dek": dek, "lockedCopy": {"dek": dek}}, {}]}
    bad = lambda n: [x.split(": ", 1)[1] for x in editorial.jargon_issues([(2, spec["slides"][1]["dek"])])]  # noqa: E731
    assert sb.bracket_jargon(spec, bad) and bad(2) == []
    assert "margin (profit as a share of sales) in" in spec["slides"][1]["dek"] == spec["slides"][1]["lockedCopy"]["dek"]


def test_code_writes_the_whole_name_and_whose_shareholders():
    """test 35 (E-229)"""
    import slide_build as sb
    dek = "AE Group keeps more of its sales as profit on paper. Its shareholders cannot assume the gap will last."
    s = {"heading": "AE Group’s estimated profit share is higher", "dek": dek, "lockedCopy": {"dek": dek},
         "rows": [{"name": "Belrise manufacturing profit margin", "value": "13.5%"}, {"name": "Buyer", "value": "Belrise UK Holdings"}]}
    spec = {"practical": {"companies": ["Belrise Industries Ltd"]}, "slides": [{}, s, {}]}
    assert sb.whole_names(spec) and [r["name"] for r in s["rows"]] == ["Belrise Industries manufacturing profit margin", "Buyer"]
    assert s["rows"][1]["value"] == "Belrise UK Holdings" and "paper. Belrise Industries shareholders cannot" in s["dek"] == s["lockedCopy"]["dek"]
    assert sb.whole_names(spec) == []
    for name, line in (("State Bank of India", "State governments borrow"), ("Adani Ports", "The Adani group owns it"), ("Vedanta Aluminium", "Vedanta Oil and Gas rose"),
                       ("Belrise Industries", "the Belrise group"), ("Belrise Industries", "Belrise UK Holdings signed")):
        assert sb.whole_names({"practical": {"companies": [name]}, "slides": [{}, {"dek": line}, {}]}) == []


def test_a_margin_said_in_plain_words_later_on_the_slide_is_explained():
    """test 37, slide 6: the reviewer's own dek explained EBITDA margin and was refused as unexplained (E-233)"""
    import editorial
    head = "AE Group's estimated margin tops Belrise's"
    said = lambda dek: editorial.jargon_issues([(6, head), (6, dek)])  # noqa: E731
    assert not said("EBITDA margin is the sales share left after running costs, before interest and tax.")
    assert said("Belrise's margin is 13.5%.") and said("The margin is the news.")


def test_no_fact_is_told_twice_while_another_waits(root):
    """the deal stood on slides 2 and 4 of the Belrise post, and three reviews stopped on it (E-236)"""
    p = deep_plan()
    assert not ep.waiting(MID, p)
    p["slides"][3]["cite"] = "F01"
    assert ep.waiting(MID, p) == ["slide 4: F01 is already slide 2's fact, and F03 has no slide: tell one of those"]
    assert any("F03 has no slide" in x for x in ep.check(MID, p, []))
    (ef.folder(MID) / "notes.md").write_text(notes({k: v for k, v in FACTS.items() if k != "F03"}))
    assert not ep.waiting(MID, p)                                    # a thin story may use one twice


def test_yields_are_explained_by_the_sentence_that_explains_a_bond_yield():
    """postmarket-2026-12-16-v2, slide 4: the locked dek explained it, the check did not see it and three rewrites could not help (E-348)"""
    import editorial
    said = lambda *x: [i for i in editorial.jargon_issues([(4, line) for line in x] + [(8, "Follow for more")]) if i.startswith("slide 4")]  # noqa: E731
    assert not said("A bond yield is the return on a government bond (loans to a government or company). Yields rise when prices fall.")
    assert not said("Margins fell on Friday.", "A net interest margin is what a bank keeps after paying its depositors.")
    for bare in (["Yields rise when prices fall."], ["The bond yield is 7.2% now. Yields rose."],
                 ["The bond yield is the highest since last May. Yields rose again."], ["Margins fell on Friday.", "A bond yield is the return on a government bond."]):
        assert said(*bare), bare


def test_a_post_planned_now_is_judged_by_the_rules_of_now():
    """postmarket-2026-12-16-v2 was planned on 25 December and read by the rules of 16 December (E-371)"""
    import carousel
    import cold_read
    import grammar
    now, then = {"plannedBy": "editorial-coordinator"}, {}
    slug = "postmarket-2026-12-16-v2"
    assert carousel.writing_rules(slug, now) and cold_read.applies(slug, now)
    assert not carousel.writing_rules("postmarket-2026-12-16", then) and not cold_read.applies("postmarket-2026-12-16", then)
    assert grammar.post_date(slug, now) == "2026-12-16" and grammar.rules_date("premarket-2026-12-24", now) == "2026-12-24"


def test_the_reviews_own_short_explanation_of_a_yield_is_accepted():
    """"A bond is a loan; its yield is the return. Yields rise when prices fall." was refused under the label "Bond yields rise" (E-373)"""
    import editorial
    said = lambda *x: [i for i in editorial.jargon_issues([(4, line) for line in x] + [(8, "Follow for more")]) if i.startswith("slide 4")]  # noqa: E731
    assert not said("Bond yields rise", "A bond is a loan; its yield is the return. Yields rise when prices fall.")
    assert said("Bond yields rise", "A bond is a loan; its yield is the highest since May. Yields rise when prices fall.")
    assert said("Bond yields rise", "A bond is a loan. Yields rise when prices fall.")


def test_a_lending_rate_needs_no_of_what():
    import carousel
    of = lambda t: [x for x in carousel.english_problems({"type": "clip", "slot": "signature-follow"}, [t]) if "of what" in x]  # noqa: E731
    assert not of("The new target for overnight US lending rates is 4% to 4.25%.")
    assert of("The new target for the bank was 4% to 4.25%.")
