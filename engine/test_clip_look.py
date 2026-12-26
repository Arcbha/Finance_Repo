"""A finished post whose cover clip is set again: the clip is looked at, the words that passed are not opened again (evening-2026-12-24-v2).
Nothing paid: the reviewer is a fake that keeps what it was sent."""
import json

import pytest

import carousel
import cold_read
import post_state
import recheck
import repair_round as rr
from test_post_state import case, draw  # noqa: F401 — fixtures
from test_recheck import GOOD, SLUG, post, run  # noqa: F401

PASS = "pass: the hands tilt the phone and the liquid leans with it"
ACTION = 'PART 4 — the COVER LOOP. Read studio/carousels/%s/cold-read/loop-strip.jpg: frames. Add one more key to the same JSON object:\n"motion": {"review": "pass: …"}' % SLUG


@pytest.fixture
def clip(case, monkeypatch):  # noqa: F811
    """the case with a cover clip that passed, and a cover the engine built"""
    case.pdir = case.d.parents[1] / "posters" / f"{SLUG}-cover"
    case.pdir.mkdir(parents=True)
    (case.d / "cold-read").mkdir()
    case.words = ["PhonePe swings to a profit"]
    monkeypatch.setattr(cold_read, "motion_part", lambda slug: (case.pdir, ACTION))
    monkeypatch.setattr(cold_read, "frames", lambda d: sorted((d / "out").glob("*.png")))
    monkeypatch.setattr(rr, "cover_of", lambda d, spec: {"option": {"claim": {"lines": case.words}}})
    set_clip(case, b"first cut")
    motion(case, review=PASS, reviewed=cold_read.clip_seen(case.pdir))
    case.answer = {**GOOD, "motion": {"review": PASS}}
    assert run() == 0
    case.request("later")
    return case


def set_clip(case, data):  # noqa: F811
    for f in (case.pdir / "loop-strip.jpg", case.d / "cold-read/loop-strip.jpg"):
        f.write_bytes(data)


def motion(case, **kw):  # noqa: F811
    (case.pdir / "poster.json").write_text(json.dumps({"motion": kw}))


def again(case):  # noqa: F811
    draw(case, 1, b"slide 1 with the new cut")
    set_clip(case, b"second cut")


def test_only_the_clip_is_asked_about_and_the_approval_stands(clip):
    again(clip)
    clip.answer = {"motion": {"review": PASS}}
    assert run() == 0 and len(clip.full) == 1
    brief, = clip.sent
    assert "loop-strip.jpg" in brief and "out/01.png" in brief and "F05" not in brief and "FRESH READER" not in brief and "02.png" not in brief
    rec = json.loads((clip.d / "cold-read.json").read_text())
    assert rec["score"] == 5 and rec["export"] == cold_read.export_hash(clip.d) and rec["recheck"]["clip"] and not cold_read.problems(clip.d)
    assert json.loads((clip.pdir / "poster.json").read_text())["motion"]["reviewed"] == cold_read.clip_seen(clip.pdir)
    clip.request("third")
    assert run() == 0 and len(clip.sent) == 1                      # seen once, never again


def test_a_bad_clip_still_stops_the_post(clip):
    again(clip)
    clip.answer = {"motion": {"review": "fail: the sleeve covers the date label"}}
    assert run() == 1
    found = rr.review_findings(clip.d, json.loads((clip.d / "carousel.json").read_text()))
    assert [(f["slide"], f["owner"]) for f in found] == [(1, "animation")]


def test_other_words_another_fact_or_an_open_post_get_the_whole_look(clip):
    again(clip)
    assert post_state.decide(SLUG)["clip"]
    clip.words = ["PhonePe makes a profit"]
    assert not post_state.decide(SLUG)["clip"]
    clip.words = ["PhonePe swings to a profit"]
    draw(clip, 4, b"another slide too")
    got = post_state.decide(SLUG)
    assert not got["clip"] and got["changed"] == [1, 4]
    draw(clip, 4, b"slide 4")
    rec = json.loads((clip.d / "cold-read.json").read_text())
    (clip.d / "cold-read.json").write_text(json.dumps({k: v for k, v in rec.items() if k != "cover"}))
    assert not post_state.decide(SLUG)["clip"]                     # a record that cannot prove the words


def test_the_desk_is_told_that_the_words_passed(clip):
    again(clip)
    draw(clip, 4, b"another slide too")
    job = recheck.due(SLUG)
    assert "slide 1's clip, under the same words" in recheck.since(SLUG, job)
    clip.words = ["PhonePe makes a profit"]
    assert recheck.since(SLUG, job) == ""


def test_a_pass_of_an_earlier_cut_is_no_pass(clip):
    assert cold_read.motion_passed(clip.pdir)
    set_clip(clip, b"second cut")
    assert not cold_read.motion_passed(clip.pdir) and recheck.motion_open(SLUG)
    got = post_state.decide(SLUG)                                  # the slides are the reviewed ones, the clip had no look
    assert got["action"] == "changed" and got["clip"]
    assert carousel.end_stage_pending("Cover motion reviewed", "no motion.review of this clip: the pass was given to an earlier cut")
    motion(clip, review=PASS)                                      # a record from before the clip was kept with it
    assert cold_read.motion_passed(clip.pdir)
    motion(clip, review="fail: torn", reviewed="x")
    assert not cold_read.motion_passed(clip.pdir)


def test_an_answer_without_a_word_on_the_clip_is_no_answer(clip):
    with pytest.raises(ValueError):
        recheck.answer({"result": '{"what": "PhonePe"}'}, True)
    assert recheck.answer({"results": ['{"motion": {"review": "pass: tilts"}}']}, True) == {"motion": {"review": "pass: tilts"}}


def test_a_refused_clip_is_not_paid_for_twice(clip):
    """the same cut on the same slides: its refusal stands, and the next request asks nobody"""
    again(clip)
    clip.answer = {"motion": {"review": "fail: the sleeve covers the date label"}}
    assert run() == 1 and len(clip.sent) == 1
    clip.request("third")
    assert post_state.decide(SLUG)["action"] == "reuse"
    run()
    assert len(clip.sent) == 1
