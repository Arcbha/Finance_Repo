"""Decision card 2026-12-23 ("Yes, finish as needs-repair"): both cover clips refused and nothing else open → the post finishes with
its still cover, never as ready (engine/still_cover.py)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import produce
import repair_round as rr
import still_cover
from test_repair_round import CLEAN, LOOP, SLUG, controller, cover, post  # noqa: F401 — fixtures

SMALL = {**LOOP, "seam": 0.3, "rect_window": 0.0, "peak": 0.045}


def refuse(cover, monkeypatch, verdict=SMALL, says="✗ visible on a phone"):
    """the first take was refused; the new one gets this verdict (None: the provider never delivered)"""
    cover.d.joinpath("audit.txt").write_text(CLEAN)
    (cover.p / "loop.json").write_text(json.dumps(SMALL))

    def engine(*argv):
        if verdict:
            (cover.p / "loop.json").write_text(json.dumps(verdict))
        return says
    monkeypatch.setattr(rr, "run_engine", engine)
    monkeypatch.setattr(rr, "render", lambda slug: [])
    return rr.after_failure(SLUG, "loop", cover.d)


def spec_of(cover):
    return json.loads((cover.d / "carousel.json").read_text())


def test_two_refused_clips_finish_with_the_still(cover, monkeypatch):
    assert not refuse(cover, monkeypatch)["retry"]
    line = still_cover.finish(SLUG, cover.d)
    assert "too small to see on a phone" in line and "does not move" in line
    assert "clip" not in spec_of(cover)["slides"][0] and still_cover.issue(cover.d) == line


def test_a_clip_that_never_came_still_stops_the_post(cover, monkeypatch):
    refuse(cover, monkeypatch, verdict=None, says="Seedance: HTTP 503")
    before = (cover.d / "carousel.json").read_text()
    assert still_cover.finish(SLUG, cover.d) == "" and (cover.d / "carousel.json").read_text() == before


def test_words_on_the_motion_bought_no_second_clip_so_the_post_stops(cover, monkeypatch):
    cover.d.joinpath("audit.txt").write_text(CLEAN)
    (cover.p / "loop.json").write_text(json.dumps({**SMALL, "type_over_motion": 0.4}))
    rr.after_failure(SLUG, "loop", cover.d)
    assert still_cover.finish(SLUG, cover.d) == ""


def test_another_open_gate_takes_the_still_back(cover, monkeypatch):
    refuse(cover, monkeypatch)
    monkeypatch.setattr(rr, "render", lambda slug: ["✗ Spacing"])
    before = (cover.d / "carousel.json").read_text()
    assert still_cover.finish(SLUG, cover.d) == "" and (cover.d / "carousel.json").read_text() == before


def test_the_next_clip_takes_the_waiver_off_and_the_editors_own_stays():
    mine = {"editorOverrides": {"stillCover": still_cover.RULE + " · x", "other": "y"}}
    assert still_cover.clear(mine) == {"editorOverrides": {"other": "y"}}
    theirs = {"editorOverrides": {"stillCover": "Archit: a still, please"}}
    assert still_cover.clear(json.loads(json.dumps(theirs))) == theirs


@pytest.mark.parametrize("line, last", [("the cover does not move: x", "done"), ("", "repair")])
def test_the_controller_goes_on_only_when_the_rule_applies(tmp_path, monkeypatch, line, last):
    d, log, runner, _ = controller(tmp_path, monkeypatch, {"retry": False, "fixed": [], "left": [
        rr.finding("animation", "too small", 1)]}, "loop", times=9)
    monkeypatch.setattr(produce, "repair_round", lambda *a: (produce.StepResult("repair", "failed", ["animation: too small"]), False))
    monkeypatch.setattr(rr, "resume", lambda dd: None)
    monkeypatch.setattr(rr, "loop_again", lambda *a: "")
    monkeypatch.setattr(rr, "settled", lambda *a: None)
    monkeypatch.setattr(still_cover, "finish", lambda slug, dd: line)
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert rows[-1].step == last, rows[-1]
    assert log.count("loop") == 1


def test_a_cover_that_plays_has_no_line(cover, monkeypatch):
    refuse(cover, monkeypatch)
    still_cover.finish(SLUG, cover.d)
    spec = spec_of(cover)
    spec["slides"][0]["clip"] = {"src": "studio/posters/x/loop.mp4"}
    (cover.d / "carousel.json").write_text(json.dumps(spec))
    assert still_cover.issue(cover.d) == ""               # a clip that plays needs no line
