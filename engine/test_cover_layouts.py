"""three cover layouts: what is refused before a page is made, and what the page holds"""
import copy

import pytest

import cover_build as cb
import cover_layouts as L

COLOR = {"base": "#FAFBFA", "type": "#14211F", "ground": "#0B4F7D", "paper": "#EDF3F6", "accent2": "#F4B92F"}
FACTS = [{"id": "F01", "status": "OK", "text": "CII asked the government to reduce the existing 37 TDS rates to two rates of 1% and 5%."},
         {"id": "F02", "status": "OK", "text": "Standard Chartered projects gold at $5,100 by the fourth quarter of 2027."},
         {"id": "F03", "status": "DROPPED", "text": "Another bank sees $6,000."}]
TYPE = {"id": "a", "layout": "type-only", "split": 2, "claim": {"lines": ["37 tax", "rates now.", "Just two", "next?"]}, "grounds": ["paper", "ground"],
        "inks": ["type", "paper"], "notes": ["TDS is tax cut before you are paid.", "Nothing is approved."]}
WORD = {"id": "a", "layout": "word-picture", "word": "GOLD", "fall": True, "art": {"src": "studio/x.jpg"}, "claim": {"lines": ["Gold is falling"], "x": 72, "y": 202, "size": 80}}
SCENE = {"id": "a", "layout": "scene-labels", "art": {"src": "studio/x.jpg"}, "labels": [{"text": "$5,100", "who": "Standard Chartered", "at": [815, 545], "size": "l"}],
         "claim": {"lines": ["Banks see more"], "x": 72, "y": 202, "w": 900, "size": 90}, "label_ground": "paper"}


def but(o, **change):
    return {**copy.deepcopy(o), **change}


def test_off_unless_asked(monkeypatch):
    monkeypatch.delenv("RM_COVER_LAYOUTS", raising=False)
    assert not L.on()
    monkeypatch.setenv("RM_COVER_LAYOUTS", "1")
    assert L.on()


@pytest.mark.parametrize("o", [TYPE, WORD, SCENE])
def test_the_three_pass(o):
    assert L.problems(o, COLOR, FACTS) == []


@pytest.mark.parametrize("o, says", [
    (but(TYPE, notes=["48 rates", ""]), "no confirmed fact holds 48"),
    (but(TYPE, notes=["37% tax", ""]), "no confirmed fact holds 37%"),
    (but(TYPE, inks=["type", "type"]), "ground 2"),
    (but(TYPE, inks=["nobody", "paper"]), "not a color.json token"),
    (but(TYPE, split=4), "both grounds"),
    (but(TYPE, split=None, grounds=["paper", "ground"]), "1 ground(s)"),
    (but(TYPE, claim={"lines": ["A line that is far too long to be large", "x"]}, split=1), "too long"),
    (but(WORD, word="SILVER"), "word:"),
    (but(WORD, art={}), "needs a picture"),
    (but(SCENE, labels=[{"text": "$6,000", "at": [815, 545]}]), "$6,000" [1:]),
    (but(SCENE, labels=[{"text": "$5,100", "who": "Standard Chartered", "at": [815, 230]}]), "covers claim"),
    (but(SCENE, labels=[{"text": "$5,100", "who": "Standard Chartered", "at": [1040, 700]}]), "leaves the frame"),
    (but(SCENE, labels=[{"text": "$5,100", "who": "Standard Chartered", "at": [500, 700]}, {"text": "$5,100", "who": "Standard Chartered", "at": [560, 760]}]), "covers"),
    (but(SCENE, labels=[{"text": "$5,100", "at": [815, 545]}]), "needs `who`"),
    (but(SCENE, labels=[{"text": "$5,100", "who": "Goldman Sachs", "at": [815, 545]}]), "does not say"),
    (but(SCENE, turn=12), "6 degrees"),
    (but(SCENE, layout="poster"), "not one of")])
def test_refused(o, says):
    assert says in "; ".join(L.problems(o, COLOR, FACTS))


def test_discs_may_stand_corner_to_corner():
    near = but(SCENE, labels=[{"text": "$5,100", "who": "Standard Chartered", "at": [815, 545], "size": "l"}, {"text": "$5,100", "who": "Standard Chartered", "at": [600, 770], "size": "m"}])
    assert L.problems(near, COLOR, FACTS) == [] and L.problems(but(near, shape="tag"), COLOR, FACTS) == []


def test_pages():
    page = L.page(TYPE, COLOR, "t")
    assert "<img" not in page and "#0B4F7D" in page and page.count('data-t="headline"') == 4
    page = L.page(WORD, COLOR, "t")
    assert page.count("background-clip:text") == 2 * 4 and 'aria-label="GOLD"' in page
    assert "Standard Chartered</span></div></main>" in L.page(SCENE, COLOR, "t")


def test_words_are_escaped():
    assert "<script>" not in L.page(but(SCENE, labels=[{"text": "<script>", "at": [500, 700]}]), COLOR, "t")


def test_a_cover_without_a_layout_is_not_ours():
    o = {k: v for k, v in SCENE.items() if k != "layout"}
    assert "not one of" in L.problems(o, COLOR, FACTS)[0] and cb.CLAIM_WORDS == 9


MORE = FACTS + [{"id": "F04", "status": "OK", "text": "Gold was on track for its biggest annual decline since 2013, having lost over 16% so far in 2026."},
                {"id": "F05", "status": "OK", "text": "The bank said Karur Vysya shares closed 0.61% at 308.40 rupees on Thursday, December 24."},
                {"id": "F06", "status": "OK", "text": "Analysts at Goldman expect gold to rise to $4,650 by the end of 2027."}]


@pytest.mark.parametrize("line, says", [
    ("Down more than 16% so far in 2026", ""), ("Gold gained 16% this year", "opposite"), ("Goldman sees gold falling to $4,650", "opposite"),
    ("Goldman sees gold at $4,650", ""), ("Karur Vysya sees $4,650", "does not name"), ("Standard Chartered projects $5,100", ""), ("No figure here", ""), ("Karur Vysya slips, gold sinks 16%", "")])
def test_a_figure_keeps_its_owner_and_direction(line, says):
    got = L.misread(line, MORE)
    assert says in got and bool(says) == bool(got)
