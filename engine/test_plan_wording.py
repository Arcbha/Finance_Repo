"""A first plan whose only faults are one line's wording buys no second planner call (E-310). Nothing paid."""
import json

import pytest

import codex_lean
import editorial_coordinator as ec
import post_budget
import slide_build

DEF = "slide 3: ‘Margin is profit as a share of sales.’ is a standalone definition — explain margin by what it did in this story, or write the plain words instead"
LONG = "slide 2: a dek sentence of 18 words (≤ 16: a child reads it in one breath)"


@pytest.fixture(autouse=True)
def lean(monkeypatch):
    monkeypatch.setattr(codex_lean, "on", lambda slug: True)
    monkeypatch.setattr(post_budget, "phase_on", lambda phase, slug: True)


def plan():
    return {"slides": [{"n": 1, "heading": "Belrise buys", "dek": "One line."},
                       {"n": 2, "cite": "F01", "heading": "Belrise Industries buys AE Group", "dek": "A long line."},
                       {"n": 3, "cite": "F02", "heading": "AE Group shows a higher margin", "dek": "It earns more. Margin is profit as a share of sales."},
                       {"n": 4, "dek": "What comes next."}]}


def test_wording_faults_go_to_the_slide_words_call():
    got = ec.left_to_words(plan(), [DEF, LONG, "clarity: slide 3: says it again", "slide 2: the headline names nothing a reader can check — say who"], "x", 4)
    assert {k: sorted(v) for k, v in got.items()} == {2: ["dek", "heading"], 3: ["dek"]}


@pytest.mark.parametrize("fault", [
    "slide 3: F01 is already slide 2's fact, and F05 has no slide: tell one of those",            # another story: the planner's
    "slide 2: numbers not in fact `F01`: ['₹222'] — print only numbers that fact holds",
    "slide 2: picture plan needs subject and kind",
    "slide 1: a headline of 14 words (≤ 10)",                                                     # the cover's claim starts from it
    "slide 4 and follow.last (the last slide prints follow.last and slide 4's dek): head echoes a line",
    "deep: lens must be stock, sector or macro"])
def test_any_other_fault_still_goes_back_to_the_planner(fault):
    assert ec.left_to_words(plan(), [DEF, fault], "x", 4) is None


def test_an_unexplained_word_buys_no_second_plan():
    """E-521: the slide words call explains it, held to the same check"""
    word = "slide 2: 'bond yield' unexplained ('Bond yield up') — say on this slide what it does"
    assert list(ec.left_to_words(plan(), [LONG, word], "x", 4)) == [2]
    assert ec.still_open([{}, {"reword": {"dek": ["x"]}}, {}, {}], ["Jargon explained: " + word]) == []
    cover = LONG.replace("slide 2", "slide 1")                    # the cover call writes the printed dek (cover_dek found no shorter one)
    assert ec.left_to_words(plan(), [cover], "x", 4) == {} and ec.still_open([{}, {}, {}, {}], ["Edition copy: " + cover]) == []


def test_the_rule_is_off_where_the_words_call_is_off(monkeypatch):
    monkeypatch.setattr(post_budget, "phase_on", lambda phase, slug: phase != "2_slide_build")
    assert ec.left_to_words(plan(), [DEF], "x", 4) is None


def test_the_preflight_does_not_bring_the_same_fault_back():
    slides = [{}, {"reword": {"dek": ["long"]}}, {}, {}]
    assert ec.still_open(slides, ["Edition copy: " + LONG]) == []
    other = ["Edition copy: " + LONG.replace("slide 2", "slide 3"), "Figures: slide 2: numbers not in fact `F01`: ['5']"]
    assert ec.still_open(slides, other) == other


def test_only_the_named_line_is_open_to_the_words_call():
    spec = {"slug": "x", "plannedBy": "editorial-coordinator", "slides": [{"type": "cover"}, {
        "type": "clip", "cite": "F01", "heading": "Belrise buys AE Group", "dek": "A long line.", "block": "para", "reword": {"dek": ["too long"]}}, {"type": "end"}]}
    assert slide_build.prepared(spec) and spec["slides"][1]["lockedCopy"] == {"heading": "Belrise buys AE Group"}
    pack = {"F01": {"id": "F01", "text": "Belrise Industries agreed to buy AE Group."}}
    msg = slide_build.request(spec, [2], pack, slide_build.layouts(), {}, None, "x")
    assert '"write_this_line_again": {"dek": {"now": "A long line.","wrong": ["too long"]}}' in msg.replace("\n", "") and "One exception" in msg
    slide_build.merge(spec, [2], {"2": {"heading": "Another headline", "dek": "Shareholders get a new business.", "copy": ["It makes aircraft parts."]}})
    assert (spec["slides"][1]["heading"], spec["slides"][1]["dek"]) == ("Belrise buys AE Group", "Shareholders get a new business.")
    spec["slides"][1].pop("reword")
    assert "One exception" not in slide_build.request(spec, [2], pack, slide_build.layouts(), {}, None, "x")


def test_a_slide_with_a_line_left_open_is_never_taken_for_finished():
    s = {"type": "clip", "cite": "F01", "heading": "h", "dek": "d", "block": "para", "copy": ["c"], "layout": "stack-bottom", "art": "a"}
    spec = {"plannedBy": "editorial-coordinator", "slides": [{"type": "cover"}, s, {"type": "end"}]}
    assert slide_build.open_slides(spec) == []
    s["reword"] = {"dek": ["too long"]}
    assert slide_build.open_slides(spec) == [2]
