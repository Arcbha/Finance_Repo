"""E-515: a plan that tells one fact on two slides while another has none is settled without a second planner call"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codex_lean  # noqa: E402
import edition_plan  # noqa: E402
import editorial_coordinator as ec  # noqa: E402
import post_budget  # noqa: E402
import slide_build  # noqa: E402

NOTES = """## Facts

| key | fact (as it goes on screen) | who | source 1 | source 2 | status |
|---|---|---|---|---|---|
| F01 | Acme Steel paused its ₹965-crore share buyback and will look at its terms again. | Acme Steel shareholders | S01 | — | OK |
| F02 | Acme Steel shares closed at ₹311.40 on 18 December 2026. | Acme Steel shareholders | S01 | — | OK |
| F03 | Acme Steel will tell the exchanges the new buyback terms after its board meets. | people who hold the shares | S01 | — | OK |
| F04 | Acme Steel had to spend at least ₹723.75 crore. | Acme Steel shareholders | S01 | — | OK |
"""
TWICE = "slide 4: F01 is already slide 2's fact, and F03, F04 have no slide: tell one of those"
SLUG = "midday-2099-01-01"


@pytest.fixture(autouse=True)
def on(monkeypatch):
    monkeypatch.setattr(codex_lean, "on", lambda slug: True)
    monkeypatch.setattr(post_budget, "phase_on", lambda *a, **k: True)
    monkeypatch.setattr(edition_plan, "asks", lambda slug: True)


def plan():
    rows = [(1, "F01", "Cover"), (2, "F01", "Acme Steel pauses its buyback"), (3, "F02", "Shares close at ₹311.40"),
            (4, "F01", "Acme Steel will look at the buyback terms again"), (5, "F01", "Follow")]
    return {"picks": [{"key": "F01"}, {"key": "F09"}], "slides": [{"n": n, "cite": c, "heading": h, "dek": f"Holders wait, line {n}.", "block": "bullets",
            "bullets": ["a", "b", "c"], "picture": {"subject": "x"}} for n, c, h in rows]}


def settle(problems, after=(), notes=NOTES):
    return ec.own_facts(plan(), list(problems), 5, lambda _: list(after), SLUG, notes)


def test_the_later_slide_takes_the_nearest_untold_fact():
    got, left, moved = settle([TWICE])
    s = got["slides"][3]
    assert s["cite"] == "F03" and s["who"] == "people who hold the shares" and left == []
    assert set(moved) == {4} and set(moved[4]) == {"heading", "dek"} and s["block"] == "para" and not {"bullets", "picture"} & set(s)
    assert [x["key"] for x in got["picks"]] == ["F01"] and got["slides"][1] == plan()["slides"][1]


def test_what_only_the_planner_settles_still_goes_back():
    other = "slide 3: \"cost 0.3%\" — fact `F02` gives cost 0.5%; a figure keeps its owner"
    assert settle([TWICE, other], [other])[2] == {}
    assert settle([TWICE], ["structure: CLOSING must stand on a slide"])[2] == {}
    assert settle([TWICE], [TWICE])[2] == {}
    assert settle([other], [other])[2] == {}
    few = "\n".join(x for x in NOTES.splitlines() if not x.startswith(("| F03", "| F04")))
    assert settle([TWICE], notes=few)[2] == {}


def test_a_held_fact_is_never_given():
    held = NOTES.replace("hold the shares | S01 | — | OK", "hold the shares | S01 | — | HOLD")
    assert held != NOTES
    got, _, moved = settle([TWICE], notes=held)
    assert not moved or got["slides"][3]["cite"] == "F04"


def test_the_writer_writes_the_lines_new_and_the_old_ones_are_refused():
    got, _, moved = settle([TWICE])
    s = {**got["slides"][3], "reword": moved[4], "copy": ["x"]}
    spec = {"slug": SLUG, "slides": [{}, {}, {}, s, {}], "plannedBy": "editorial-coordinator"}
    pack = {"F03": {"id": "F03", "text": "Acme Steel will tell the exchanges the new buyback terms after its board meets.", "status": "OK"}}
    ask = slide_build.request(spec, [4], pack, ["stack-bottom"], {}, None, SLUG)
    assert '"write_new_from_this_slides_fact"' in ask and "look at the buyback terms again" not in ask
    old = lambda: [x for x in slide_build.problems(4, s, None, None, pack, ["stack-bottom"]) if "still tells the fact" in x]  # noqa: E731
    assert len(old()) == 2
    s["heading"], s["dek"] = "Acme Steel will name its new terms", "Holders hear them after the board meets."
    assert old() == []
    assert ec.still_open([{}, {}, {}, {"reword": moved[4]}], ["Edition copy: slide 4: name the subject"]) == []


def test_a_deep_dive_hears_one_rule_about_its_group(monkeypatch):
    monkeypatch.setattr(ec, "notes_text", lambda d: NOTES)
    deep, roundup = ec.prompt_for(SLUG), ec.prompt_for("postmarket-2099-01-01")
    assert "WORD FOR WORD inside its heading or dek" not in deep and ec.ONE_WHO in deep and "- A dek is 1-2 sentences" in deep
    assert "WORD FOR WORD inside its heading or dek" in roundup and ec.ONE_WHO not in roundup


def test_a_group_left_empty_is_filled_for_the_checks_and_kept_from_the_writer():
    import edition
    import reviewer_words
    monkey = [{"n": 1}] + [{"n": n, "who": "", "heading": "Acme Steel pauses its buyback", "dek": "It gave no date."} for n in range(2, 6)]
    monkey[2].update(who="Acme Steel shareholders", dek="Acme Steel shareholders wait for the new terms.")
    edition.group_told_once(SLUG, monkey)
    assert [s["who"] for s in monkey[1:]] == ["Acme Steel shareholders"] * 4 and [bool(s.get("whoTold")) for s in monkey[1:]] == [True, False, True, True]
    said = [any("who:" in x for x in reviewer_words.pack_words(s, SLUG)) for s in monkey[1:]]
    assert not said[0] and not said[2]


def test_the_slide_keeps_its_kind_and_the_effect_moves_to_whom_the_story_hits():
    """Jakson Powergen's first plan: the retold slide lost its kind and the effect stood on it, so a second plan was bought and refused (E-550)"""
    deep = {"lens": "sector", "companies": ["Acme Steel"], "effect": {"slide": 4, "text": "Holders wait, line 4."}}
    p = {**plan(), "deep": deep}
    for s in p["slides"]:
        s["kind"] = f"k{s['n']}"
    p["slides"][2]["who"] = "Acme Steel shareholders"
    got = ec.own_facts(p, [TWICE], 5, lambda _: ["slide 3: numbered with 0 items — 3-5 items on a story slide"] if "bullets" not in _["slides"][2] else [], SLUG, NOTES)[0]
    assert got["slides"][3]["kind"] == "k4" and got["deep"]["effect"] == {"slide": 3, "text": "Holders wait, line 3."}


def test_an_effect_that_still_stands_is_left_alone():
    p = {**plan(), "deep": {"effect": {"slide": 3, "text": "Holders wait, line 3."}}}
    edition_plan.effect_stands(p)
    assert p["deep"]["effect"]["slide"] == 3


@pytest.mark.parametrize("line, fact, year", [
    ("The final 2026 tally", "₹1.93 lakh crore this calendar year", ["2026"]), ("The final 2025 tally", "₹1.93 lakh crore this calendar year", []),
    ("The final 2026 tally", "₹1.93 lakh crore this financial year", []), ("It raised ₹2026 crore", "₹1.93 lakh crore this year", [])])
def test_this_year_is_the_posts_own_year(line, fact, year, monkeypatch):
    monkeypatch.setattr(ec.edition_clock, "saved", lambda slug: {"publication_date": "2026-12-26"})
    assert ec.own_year(SLUG, line, fact) == year


def test_the_covers_date_label_needs_no_fact():
    import cold_read
    rows = [{"slide": 1, "figure": "24 December · Evening", "fact": "none", "ok": False}, {"slide": 1, "figure": "24 December", "fact": "none", "ok": False}]
    assert cold_read.without_label({"figures": rows})["figures"] == rows[1:]
    assert cold_read.without_label(None) is None


@pytest.mark.parametrize("figure, slide, dek, kept", [
    ("26 December", 1, "Investors cannot read it yet.", False),               # midday-2026-12-26-v6: a desk PASS, and the post stopped
    ("26 December 2026", 1, "Investors cannot read it yet.", False),
    ("26 December", 1, "The issue opens on 26 December.", True),              # the cover's own words say it: that needs a fact
    ("27 December", 1, "Investors cannot read it yet.", True),
    ("26 December", 4, "Investors cannot read it yet.", True)])
def test_the_labels_date_alone_needs_no_fact(figure, slide, dek, kept, tmp_path):
    import cold_read
    d = tmp_path / "midday-2026-12-26-v6"
    d.mkdir()
    (d / "carousel.json").write_text(json.dumps({"slides": [{"title": "Jakson files IPO papers privately", "dek": dek}]}))
    row = {"slide": slide, "figure": figure, "fact": "none", "ok": True}
    assert cold_read.without_label({"figures": [row]}, d)["figures"] == ([row] if kept else [])
    assert cold_read.without_label({"figures": [row]})["figures"] == [row]
