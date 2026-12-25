"""E-399: a repaired slide may have carried the rehook, a crowded cover foot takes no cue, and the stand-in reviewer names what a pair shares."""
import json
import subprocess
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import autofix  # noqa: E402
import cold_read  # noqa: E402
import preflight  # noqa: E402
import rehearse  # noqa: E402
import repair_round  # noqa: E402

NOTES = "## Structure\n\nHOOK: Banks run short of cash\nREHOOK 1: Next comes how the RBI checked those plans.\nBODY 2 — insight: x\n"


def spec(dek, last="Banks have asked the RBI for more of them."):
    return {"plannedBy": "editorial-coordinator", "structure": {"BODY 1": [2]}, "slides": [
        {"type": "cover", "title": "Banks run short of cash"},
        {"heading": "Deposits come due", "dek": dek, "copy": [last]}]}


@pytest.fixture
def post(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    monkeypatch.setattr(preflight, "ROOT", tmp_path)
    (d / "notes.md").write_text(NOTES)
    return d


def test_the_map_follows_a_repaired_slide_before_the_rounds_render(post, monkeypatch):
    (post / "carousel.json").write_text(json.dumps(spec("Bank teams must repay these certificates.")))
    seen = []
    render = lambda slug: (seen.append((post / "notes.md").read_text()), (0, ""))[1]  # noqa: E731
    render.started = 0
    monkeypatch.setitem(sys.modules, "produce_end", types.SimpleNamespace(render=render, failing=lambda *a, **k: [], crashed=lambda *a: []))
    assert repair_round.render("x") == []
    assert "REHOOK 1: Banks have asked the RBI for more of them." in seen[0] and "HOOK: Banks run short of cash" in seen[0]


def test_a_rehook_still_printed_is_left_alone(post):
    assert preflight.structure_lines("x", spec("Money to repay. Next comes how the RBI checked those plans.")) == []
    assert (post / "notes.md").read_text() == NOTES


def test_a_hook_no_slide_prints_stays_refused(post):
    s = spec("Bank teams must repay these certificates.")
    s["slides"][0]["title"] = "Gold hits a record"
    preflight.structure_lines("x", s)
    assert "HOOK: Banks run short of cash" in (post / "notes.md").read_text()


def cover(tmp_path, monkeypatch, busy):
    """a cover whose foot is flat or a crowd of black and white, refused on contrast → its slide after autofix"""
    from PIL import Image
    import numpy as np
    d = tmp_path / "studio/carousels/x"
    (d / "out").mkdir(parents=True)
    im = np.full((1350, 1080, 3), 255, np.uint8)
    if busy:
        im[1200:] = np.random.default_rng(1).choice([0, 128, 255], (150, 1080, 1))
    Image.fromarray(im).save(d / "out/01.png")
    (d / "color.json").write_text(json.dumps({"approved": ["#101010", "#808080"]}))
    (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover", "poster": "x-cover"}, {"type": "end"}]}))
    monkeypatch.setattr(autofix, "ROOT", tmp_path)
    monkeypatch.setattr(autofix, "failing", lambda _: {"Header contrast (pixels)": "1 “Swipe →” 1.4:1"})
    monkeypatch.setattr(autofix, "slides_in", lambda _: [1])
    monkeypatch.setattr(sys, "argv", ["autofix.py", "x", "--no-audit"])
    autofix.main()
    return json.loads((d / "carousel.json").read_text())["slides"][0]


def test_no_cue_on_a_crowded_foot(tmp_path, monkeypatch):
    assert cover(tmp_path, monkeypatch, True).get("swipe") is False


def test_a_quiet_foot_keeps_its_cue(tmp_path, monkeypatch):
    s = cover(tmp_path, monkeypatch, False)
    assert "swipe" not in s and s["chromeColors"]["swipe"]


def test_the_stand_in_names_what_a_measured_pair_shares(monkeypatch):
    review = rehearse.review_answer("x", True)
    parts, whole = rehearse.named(review, ["photo band across the top"])
    for got in (json.loads(parts[1]), json.loads(whole)):
        assert got["freshness"]["elements"][-1] == "photo band across the top" and got["desk"]["verdict"] == "PASS"
    assert rehearse.named(review, []) == review
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: types.SimpleNamespace(stdout="", returncode=1))
    assert rehearse.shared_names(ROOT, "x") == []


WORSE = ["'yields' unexplained ('Bond yields rise') — say on this slide what it does", "explain Yields at first use, in the sentence that uses it"]


def test_the_reviews_line_keeps_the_meaning_it_took_off():
    old = "A bond is a loan; its yield is the return. Yields rise when prices fall."
    new = "A bond is a loan; this one is repaid in 2036. Yields rise when prices fall."
    assert repair_round.with_meaning(old, new, WORSE) == [
        "A bond is a loan. This one is repaid in 2036; its yield is the return. Yields rise when prices fall."]


def test_the_reviews_own_sentence_stays_when_the_meaning_runs_over():
    """slide 4 of postmarket-2026-12-16-v2, its saved words: two words over, the line that answered the reader was cut and the slide
    contradicted its own headline"""
    s = {"type": "slide", "block": "para", "kicker": "Bond yields rise", "who": "Indian bondholders", "cite": "F11", "component": "BODY 1", "layout": "magazine-columns", "medium": "chart",
         "heading": "Indian bondholders lose value as 2036 bond yield rises", "dek": "A bond is a loan; its yield is the return. Yields rise when prices fall.",
         "copy": ["Oil and US bond yields rebounded, ending recent bond gains. The yield rose about 0.02 percentage points to 7.2115% on 16 December."]}
    fact = "India's benchmark 6.94% 2036 bond yield ended at 7.2115% on 16 December 2026, about 0.02 percentage points higher than Tuesday's close"
    s["fact"] = "F11 | " + fact
    spec = {"slug": "postmarket-2026-12-16-v2", "slides": [{"type": "cover"}, {}, {}, s]}
    theirs = "This bond is a loan to India's government, repaid in 2036. Higher yields mean lower prices."
    found = [repair_round.finding("copy", "desk: replace the dek", 4, set())]
    note, why = repair_round.one_answer(spec, 4, found, {"dek": theirs}, {"F11": {"id": "F11", "text": fact}}, None, True)
    got = spec["slides"][3]
    assert not why and "dek" in note
    assert got["dek"] == "This bond is a loan to India's government, repaid in 2036; its yield is the return. Higher yields mean lower prices."
    assert got["copy"] == ["The yield rose about 0.02 percentage points to 7.2115% on 16 December."]


def test_nothing_is_added_for_another_fault_or_without_a_meaning():
    old, new = "A bond is a loan; its yield is the return.", "This one is repaid in 2036. Yields rise."
    assert repair_round.with_meaning(old, new, [*WORSE, "41 words on the slide (≤ 38)"]) == []
    assert repair_round.with_meaning("Bond yields rose on Tuesday.", new, WORSE) == []


def review_of(tmp_path, monkeypatch, slides):
    d = tmp_path / "x"
    d.mkdir()
    s = {"type": "slide", "block": "para", "heading": "Foods closed at ₹311.40", "dek": "Shares fell 0.51% from the close of ₹313.", "copy": ["The fall is measured against Thursday."]}
    (d / "cold-read.json").write_text(json.dumps({"what": "a", "why": "b", "soWhat": "c", "export": "e", "score": 3, "confusions": [], "repeats": [{"slides": slides, "figure": "close of ₹313", "why": "again"}], "desk": {}}))
    monkeypatch.setattr(repair_round, "words_owner", lambda *_: "copy")
    monkeypatch.setattr(cold_read, "money_gate", lambda _: [])
    return repair_round.review_findings(d, {"slides": [{"type": "cover"}, dict(s), dict(s)]}, "e")


def test_a_repeat_inside_one_slide_leaves_the_figure_there_once(tmp_path, monkeypatch):
    got = [f for f in review_of(tmp_path, monkeypatch, [3, 3]) if "twice" in f["what"]]
    assert [(f["slide"], f["drop"]) for f in got] == [(3, [])] and "say it once" in got[0]["what"]


def test_a_repeat_across_slides_still_goes_from_one(tmp_path, monkeypatch):
    got = [f for f in review_of(tmp_path, monkeypatch, [2, 3]) if "twice" in f["what"]]
    assert got[0]["slide"] == 3 and "313" in got[0]["drop"]
