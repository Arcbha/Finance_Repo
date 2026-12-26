"""what floats on a cover rocks from the cover's own pixels, whole, and the water around it gives way (E-580)"""
import json
from pathlib import Path

import cv2
import numpy as np
import pytest

import poster
import soft_motion
import still_cover

HERE = Path(__file__).parent
PLATE = HERE / "fixtures/covers/bangle-plate.jpg"      # evening-2026-12-26-v2: its bought clip lifted the bangle out of the water and bent it
ACTION = ("The giant gold bangle, with the woman seated in it, rocks gently a few degrees to the left and back to the right where it floats, in one "
          "slow, steady repeating movement.")


@pytest.mark.parametrize("action, how, word", [
    (ACTION, "float", "giant gold bangle"),
    ("A paper boat with a red sail bobs on the water.", "float", "paper boat"),
    ("The kraft parcel box rocks side to side in the bottom of the glossy seat.", None, None),
    ("The gilded slices float upward in the air, tilting a few degrees.", None, None),
    ("The small boat on the water sinks as it tilts and falls.", None, None),
    ("The balloon floats and sways.", None, None),
    ("The rupee note floats down and tilts.", None, None),
    ("The market floats a new idea and shares dip.", None, None),
    ("Gentle small ripples drift across the calm dark water.", None, None)])
def test_only_what_rocks_where_it_floats(action, how, word):
    assert soft_motion.kind(action) == (how, word) if how else soft_motion.kind(action)[0] != "float"


def test_it_rocks_whole_and_the_rest_of_the_picture_stays(tmp_path):
    out = tmp_path / "loop.mp4"
    made = soft_motion.make(PLATE, ACTION, out)
    assert made.get("action", "").startswith("The giant gold bangle rocks"), made
    clip, got = cv2.VideoCapture(str(out)), []
    while (frame := clip.read())[0]:
        got.append(frame[1])
    small = [cv2.cvtColor(cv2.resize(f, (216, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in got]
    peak, mean = poster.loop_motion(small)
    assert peak >= poster.LOOP_PEAK and mean >= poster.LOOP_MEAN and poster.loop_alive(small) >= .9
    assert not poster.loop_is_push_in(small) and poster.loop_band_slide(small)[0] < 0.35
    assert poster.loop_unit([f.astype(np.float32) for f in got], "whole")[1] <= poster.SEAM_MAX
    moved = np.max([np.abs(f.astype(int) - got[0]).mean(2) for f in got[::6]], axis=0) > 24
    assert moved[380:640].any() and not moved[:300].any()                   # the headline's ground
    img = cv2.imread(str(PLATE))
    mask, hold = soft_motion.afloat(img, None)
    dx, dy = soft_motion.bend("float", mask, hold, .25, 2)
    ys, xs = np.nonzero(mask)
    a = np.stack([xs, ys, np.ones(len(xs))], 1)
    for v in (dx, dy):                                                      # one turn and one shift for the whole of it: its shape never changes
        fit = np.linalg.lstsq(a, v[mask > 0], rcond=None)
        assert np.abs(a @ fit[0] - v[mask > 0]).max() < .05


def page(tmp_path, img, y=None):
    cv2.imwrite(str(tmp_path / "loop-plate.png"), img)
    shown = img.copy()
    if y:
        cv2.putText(shown, "RBI weighs relief", (120, y), cv2.FONT_HERSHEY_DUPLEX, 1.2, (20, 20, 20), 4)
    cv2.imwrite(str(tmp_path / "poster.png"), shown)
    return soft_motion.make(tmp_path / "loop-plate.png", ACTION, None)


def test_a_cover_it_would_spoil_is_left_to_a_bought_clip(tmp_path):
    img = cv2.imread(str(PLATE))
    assert page(tmp_path, img, 200)["action"] == "giant gold bangle"
    assert "too little water" in page(tmp_path, img, 380)["why"]
    assert "behind the words" in page(tmp_path, img, 520)["why"]
    beside = img.copy()
    cv2.rectangle(beside, (60, 300), (150, 400), (20, 20, 160), -1)
    assert "beside it" in page(tmp_path, beside)["why"]
    assert "runs out" in page(tmp_path, img[:, 70:])["why"]


@pytest.mark.parametrize("name", ["balloon", "drapes"])
def test_a_picture_with_no_water(name):
    assert soft_motion.make(HERE / f"fixtures/covers/{name}-plate.jpg", ACTION, None).get("why")


@pytest.mark.parametrize("model, action, free", [("seedance-1-0-pro-fast-251015", ACTION, True), (soft_motion.MODEL, ACTION, False),
                                                 ("seedance-1-0-pro-fast-251015", "The clock's hands turn once.", False)])
def test_asked_again_the_refused_clip_does_not_come_back(tmp_path, monkeypatch, model, action, free):
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    page(tmp_path, cv2.imread(str(PLATE)))
    (tmp_path / "loop.json").write_text(json.dumps({"engine": "seedance", "model": model, "ok": True}))
    (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": action, "refusals": ["it changes shape"]}}))
    still_cover.forget(tmp_path)
    m = still_cover.motion(tmp_path)
    assert bool(m.get("free")) is free and "refusals" not in m


def test_a_free_loop_that_passed_stays_free(tmp_path, monkeypatch):
    """E-585: the cover's words changed after the review passed the free loop, and the refused bought clip came back"""
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    page(tmp_path, cv2.imread(str(PLATE)))
    (tmp_path / "loop.json").write_text(json.dumps({"engine": "seedance", "model": soft_motion.MODEL, "ok": True}))
    for motion, free in (({"free": True, "review": "pass: it rocks"}, True), ({"free": True, "refusals": ["it covers the words"]}, False)):
        (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": ACTION, **motion}}))
        still_cover.forget(tmp_path)
        assert bool(still_cover.motion(tmp_path).get("free")) is free
