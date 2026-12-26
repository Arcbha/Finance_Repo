"""a road barrier's bar lifts on its post from the cover's own pixels, for nothing (E-574)"""
from pathlib import Path

import cv2
import numpy as np
import pytest

import poster
import soft_motion

HERE = Path(__file__).parent
PLATE = HERE / "fixtures/covers/barrier-plate.jpg"      # midday-2026-12-25-v2: its bought clip broke the bar and dropped it over the headline
ACTION = "The giant striped boom sways gently on its post, its free end rising a few degrees and settling back, in one slow, steady repeating cycle."


@pytest.mark.parametrize("action, how", [
    (ACTION, "boom"),
    ("The long orange and white boom barrier lifts a few degrees on its hinge and settles back to level.", "boom"),
    ("The barrier falls across the road and rises again.", None),
    ("The barrier stands across the road in the evening light.", None),
    ("Trade is booming as the ship rises and dips.", None),
    ("The scale's long beam slowly tilts a few degrees and back in the steady hand.", None),
])
def test_only_a_barrier_that_turns_on_its_post_is_lifted(action, how):
    assert soft_motion.kind(action)[0] == how


def test_the_bar_lifts_straight_and_nothing_else_moves(tmp_path):
    out = tmp_path / "loop.mp4"
    made = soft_motion.make(PLATE, ACTION, out)
    assert made.get("action", "").startswith("The barrier's bar lifts"), made
    assert soft_motion.kind(made["action"])[0] == "boom" and made["returns"]
    clip, got = cv2.VideoCapture(str(out)), []
    while (frame := clip.read())[0]:
        got.append(frame[1])
    small = [cv2.cvtColor(cv2.resize(f, (216, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in got]
    peak, mean = poster.loop_motion(small)
    assert peak >= poster.LOOP_PEAK and mean >= poster.LOOP_MEAN and poster.loop_alive(small) >= .9
    assert not poster.loop_is_push_in(small) and poster.loop_rect_window(small)[0] < 0.92 and poster.loop_band_slide(small)[0] < 0.35
    assert poster.loop_unit([f.astype(np.float32) for f in got], "whole")[1] <= poster.SEAM_MAX
    top = np.abs(got[len(got) // 2].astype(int) - got[0]).mean(2) > 24
    assert top[190:300, :270].mean() > .2                                   # the free end
    assert not top[:125].any() and not top[:180, :150].any()                # the faces
    assert not top[330:].any() and not top[:, 535:].any()                   # the words' ground and the post


def test_a_bar_that_would_rise_behind_the_words_is_left_alone(tmp_path):
    img = cv2.imread(str(PLATE))
    cv2.imwrite(str(tmp_path / "loop-plate.png"), img)
    for y, why in ((560, None), (222, "the barrier would rise behind the words")):
        page = img.copy()
        cv2.putText(page, "Sebi seeks", (4, y), cv2.FONT_HERSHEY_DUPLEX, 1.4, (20, 20, 20), 4)
        cv2.imwrite(str(tmp_path / "poster.png"), page)
        assert soft_motion.make(tmp_path / "loop-plate.png", ACTION, None).get("why") == why


@pytest.mark.parametrize("name", ["balloon", "drapes"])
def test_a_picture_without_a_striped_bar_is_left_to_a_bought_clip(name):
    assert "bar" in soft_motion.make(HERE / f"fixtures/covers/{name}-plate.jpg", ACTION, None)["why"]
