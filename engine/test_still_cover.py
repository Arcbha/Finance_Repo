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


def test_words_on_the_motion_in_every_cut_finish_with_the_still(cover, monkeypatch):
    """no other cut is clear and the clip is not bought again: the post finishes as needs-repair instead of stopping (E-223)"""
    cover.d.joinpath("audit.txt").write_text(CLEAN)
    (cover.p / "loop.json").write_text(json.dumps({**LOOP, "seam": 0.3, "model": "seedance-1-0", "cuts_left": [], "type_over_motion": 0.4}))
    monkeypatch.setattr(rr, "render", lambda slug: [])
    rr.after_failure(SLUG, "loop", cover.d)
    assert not cover.ran and "words sit over the moving part" in still_cover.finish(SLUG, cover.d)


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


# ---- the review refuses the clips (premarket-2026-12-24, E-202): two are bought, never a third

def motion_of(cover):
    return json.loads((cover.p / "poster.json").read_text())["motion"]


def set_motion(cover, **m):
    (cover.p / "poster.json").write_text(json.dumps({"motion": {"action": "pages turn", **m}}))


def review_round(cover, monkeypatch, why):
    found = [rr.finding("animation", f"cover loop: fail: {why}", 1)]
    monkeypatch.setattr(rr, "review_findings", lambda *a, **k: found)
    (cover.d / ".repair-round.json").unlink(missing_ok=True)
    set_motion(cover, **{**{k: v for k, v in motion_of(cover).items() if k == "refusals"}, "review": f"fail: {why}"})
    return rr.after_failure(SLUG, "review", cover.d)


def test_the_reviews_second_refusal_takes_the_still_and_buys_nothing(cover, monkeypatch):
    got = review_round(cover, monkeypatch, "see-through fingers")
    assert cover.ran == [("poster.py", "loop")] and got["retry"] and motion_of(cover)["refusals"] == ["see-through fingers"]
    got = review_round(cover, monkeypatch, "the mitt turns round")
    assert len(cover.ran) == 1 and got["retry"] and not got["left"]
    assert "clip" not in spec_of(cover)["slides"][0] and "the mitt turns round" in still_cover.issue(cover.d)
    assert still_cover.spent(cover.p)


def test_a_later_run_does_not_buy_a_third_clip_for_the_loop_stage(cover, monkeypatch):
    import produce_end
    set_motion(cover, refusals=["see-through fingers"], review="fail: the mitt turns round")
    monkeypatch.setattr(produce_end, "ROOT", cover.d.parents[2])
    monkeypatch.setattr(produce_end, "cover_slug", lambda slug: cover.p.name)
    monkeypatch.setattr(produce_end.subprocess, "run", lambda *a, **k: pytest.fail("a third clip"))
    render = lambda slug: (0, [])  # noqa: E731
    render.started = 0
    monkeypatch.setattr(produce_end, "render", render)
    monkeypatch.setattr(produce_end, "failing", lambda *a, **k: [])
    monkeypatch.setattr(produce_end, "crashed", lambda *a: [])
    assert produce_end.loop(SLUG) == 0 and "the mitt turns round" in still_cover.issue(cover.d)
    assert produce_end.loop(SLUG) == 0                                     # run again: still the still
    still_cover.forget(cover.p)
    assert not still_cover.spent(cover.p)                                  # asked for by name: a clip may be bought again


def test_the_same_refusal_after_a_crash_is_still_the_first(cover):
    set_motion(cover, refusals=["see-through fingers"])
    assert not still_cover.refusals(cover.p, "see-through  fingers") and not still_cover.spent(cover.p)
    assert rr.new_take(cover.p, "see-through fingers") == ""
    assert "two loops" in rr.new_take(cover.p, "something else")


def test_a_desk_order_about_the_covers_clip_is_the_clips(cover):
    say = "Make a new take of the loop: the mitt stays facing front. It must not turn to show its back."
    assert rr.desk_orders(cover.d, spec_of(cover), 1, say) == [("animation", say)]


def test_a_wing_moves_for_free_before_the_still(cover, monkeypatch):
    """test 37's bought wing swung over the words in two cuts: code moves it from the cover's pixels, once, then the still (E-233)"""
    import soft_motion
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    (cover.p / "loop.json").write_text(json.dumps({"engine": "seedance", "model": "seedance-1-0", "cuts_left": []}))
    wing = {"action": "The long white aircraft wing slowly flexes and settles.", "refusals": ["an extra wing sprouts"]}
    set_motion(cover, **wing, review="fail: the wing covers the words")
    assert still_cover.free_left(cover.p) and not still_cover.spent(cover.p)
    assert rr.new_take(cover.p, "the wing covers the words") == ""
    m = motion_of(cover)
    assert m["free"] and len(m["refusals"]) == 2 and "avoid" not in m and "review" not in m and not still_cover.spent(cover.p)
    (cover.p / "loop.json").write_text(json.dumps({"engine": "seedance", "model": "soft-motion"}))
    (cover.p / "poster.json").write_text(json.dumps({"motion": {**m, "review": "fail: the car wobbles"}}))
    assert not still_cover.free_left(cover.p) and still_cover.spent(cover.p)


def test_a_free_loop_asked_for_never_films(tmp_path, monkeypatch):
    import poster
    import soft_motion
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    monkeypatch.setattr(soft_motion, "make", lambda *a: {"why": "too small"})
    with pytest.raises(SystemExit, match="no free loop"):
        poster.free_clip(tmp_path, "a-cover", {"action": "The wing flexes", "loop": poster.LOOP_MODES[0] if not isinstance(poster.LOOP_MODES, dict) else next(iter(poster.LOOP_MODES)), "free": True}, "p", tmp_path / "s")


def test_no_free_loop_is_promised_that_code_cannot_make(cover, monkeypatch):
    """test 56's ribbon had to bend too far to be seen: the still cover stands at once, no repair round is spent on it (E-311)"""
    import cv2
    import numpy as np
    import soft_motion
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    (cover.p / "loop.json").write_text(json.dumps({"engine": "seedance", "model": "seedance-1-0", "cuts_left": []}))
    set_motion(cover, action="The broad ribbon slowly swells and sinks.", refusals=["it curls"], review="fail: it covers the headline")
    speck = np.full((1350, 1080, 3), 200, "uint8")
    cv2.circle(speck, (540, 700), 40, (40, 20, 160), -1)                       # far too small to be seen moving
    cv2.imwrite(str(cover.p / "loop-plate.png"), speck)
    assert soft_motion.kind("The broad ribbon slowly swells and sinks.")[0] == "cloth"
    assert not still_cover.free_left(cover.p) and still_cover.spent(cover.p)
    monkeypatch.setattr(soft_motion, "make", lambda plate, action, out: {"action": "ribbon"})
    assert still_cover.free_left(cover.p) and not still_cover.spent(cover.p)   # one that can be made still comes first


def test_a_still_nobody_approved_for_motion_ends_as_a_still_cover(tmp_path, monkeypatch):
    """E-670: the refusal comes before anything is asked, and the post goes on instead of stopping there"""
    import json
    import types
    import cover_assess
    import cover_build
    import produce_end
    import still_cover
    d = tmp_path / "studio/carousels/p"
    (tmp_path / "studio/posters/p-cover").mkdir(parents=True)
    d.mkdir(parents=True)
    (d / "carousel.json").write_text(json.dumps({"slides": [{"clip": {"src": "old"}}]}))
    monkeypatch.setattr(produce_end, "ROOT", tmp_path)
    monkeypatch.setattr(produce_end, "folder", lambda s: d)
    monkeypatch.setattr(produce_end, "still_for_spent_clips", lambda s: False)
    monkeypatch.setattr(cover_build, "calm_places", lambda s: False)
    monkeypatch.setattr(still_cover, "free_first", lambda p: False)
    said = types.SimpleNamespace(returncode=2, stdout="", stderr=f"the rendered still has not been reviewed: {cover_assess.KEPT}")
    monkeypatch.setattr(produce_end.subprocess, "run", lambda *a, **k: said)

    def render(slug, *a):
        return 0, []
    render.started = 0
    monkeypatch.setattr(produce_end, "render", render)
    monkeypatch.setattr(produce_end, "failing", lambda *a, **k: [])
    monkeypatch.setattr(produce_end, "crashed", lambda *a: [])
    assert produce_end.loop("p") == 0
    spec = json.loads((d / "carousel.json").read_text())
    assert "clip" not in spec["slides"][0] and spec["editorOverrides"]["stillCover"] == still_cover.UNAPPROVED and "does not move" in still_cover.issue(d)
    said.stderr = "Seedance: no answer"                                      # anything else stops the post as before
    assert produce_end.loop("p") == 1


def test_a_first_run_without_a_clip_counts_as_done_only_when_the_cover_says_why(tmp_path):
    """no loop.mp4 has ever existed: the stage asked for it all the same, after seven pictures were bought (E-674)"""
    import json

    import produce
    import still_cover
    d = tmp_path / "studio/carousels/evening-2099-01-05"
    d.mkdir(parents=True)
    spec = {"slides": [{"type": "cover"}], "editorOverrides": {"stillCover": still_cover.UNAPPROVED}}
    outs = [tmp_path / "studio/posters/evening-2099-01-05-cover/loop.mp4", d / "audit.txt", d / "carousel.json"]
    (d / "audit.txt").write_text("PASS")

    def go(name="loop"):
        (d / "carousel.json").write_text(json.dumps(spec))
        (d / f".produce-{name}.json").unlink(missing_ok=True)
        return produce.checkpoint(d, name, [d / "carousel.json"], outs, lambda: produce.StepResult(name, "done"))
    assert go().status == "done"
    assert produce.checkpoint(d, "loop", [d / "carousel.json"], outs, lambda: 1 / 0).status == "skipped"
    assert go("render").status == "failed"
    (d / "audit.txt").unlink()
    assert go().status == "failed"
    (d / "audit.txt").write_text("PASS")
    spec["editorOverrides"] = {}
    assert go().status == "failed"
