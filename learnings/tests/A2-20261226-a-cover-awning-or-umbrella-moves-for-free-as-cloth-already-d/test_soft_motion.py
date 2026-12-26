"""a soft cover subject moves from its own pixels, for nothing; anything else still goes to a bought clip (E-172)"""
import json
from hashlib import sha256

import cv2
import numpy as np
import pytest

import poster
import seedance
import soft_motion

BALLOON = "The slack coral balloon cloth slowly swells with the breeze and sinks back into its soft dent, while the grass ripples."


@pytest.mark.parametrize("action, how", [
    (BALLOON, "sway"),
    ("The two silk drapes ripple slowly in a soft breeze around the scale, in a steady cycle.", "cloth"),
    ("The apple tree sways gently in the wind from its trunk, in a steady cycle.", "sway"),
    ("Microchips slide one after another down the ramp and knock against the foot of the shutter.", None),
    ("The balloon lifts off the grass and drifts back in a steady cycle.", None),
    ("The curtain falls over the counter and rises again in a cycle.", None),
    ("A thin smoke curls from the exhaust while the flag hangs still.", None),
    ("The giant striped awning swells gently upward with the breeze and settles back where it hangs.", "awning"),
    ("The umbrella flies up from the counter.", None),
])
def test_only_a_soft_thing_that_stays_put_is_moved_for_free(action, how):
    assert soft_motion.kind(action)[0] == how


def picture(radius=270):
    """a ribbed ball on a plain ground, a hard box beside it"""
    img = np.full((1350, 1080, 3), (215, 190, 200), np.uint8)
    for i in range(9):
        shade = (40, 60 + 14 * (i % 2) * 6, 215 - 16 * (i % 3))
        cv2.ellipse(img, (540, 850), (round(radius * (1 - i / 9)), radius), 0, 0, 360, shade, -1)
    return img


COVERS = __import__("pathlib").Path(__file__).parent / "fixtures/covers"


@pytest.mark.parametrize("name, action, still", [
    ("balloon", BALLOON, (slice(0, 250), slice(None))),                                  # the sky the words stand on
    ("drapes", "The two silk drapes ripple slowly in a soft breeze.", (slice(250, 380), slice(225, 330))),      # the marble pedestal
])
def test_the_loop_is_visible_seamless_and_leaves_the_rest_alone(tmp_path, name, action, still):
    """two real covers at half size; the balloon's had three bought clips, $0.26, before one stood"""
    out = tmp_path / "loop.mp4"
    made = soft_motion.make(COVERS / f"{name}-plate.jpg", action, out)
    assert made.get("action"), made
    clip, got = cv2.VideoCapture(str(out)), []
    while (frame := clip.read())[0]:
        got.append(frame[1])
    assert len(got) == soft_motion.FRAMES and got[0].shape[:2] == (675, 540)
    small = [cv2.cvtColor(cv2.resize(f, (216, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in got]
    peak, mean = poster.loop_motion(small)
    assert peak >= poster.LOOP_PEAK and mean >= poster.LOOP_MEAN and poster.loop_alive(small) >= poster.LOOP_ALIVE
    assert not poster.loop_is_push_in(small) and poster.loop_rect_window(small)[0] < 0.92
    rest = np.stack([f[still] for f in got[::8]]).astype(int)
    assert np.abs(rest - rest[0]).mean() <= 1.5
    unit, seam = poster.loop_unit([f.astype(np.float32) for f in got], "whole")
    assert len(unit) == soft_motion.FRAMES and seam <= poster.SEAM_MAX


def test_a_subject_nobody_would_see_move_is_left_to_a_bought_clip(tmp_path):
    cv2.imwrite(str(tmp_path / "p.png"), picture(radius=90))
    made = soft_motion.make(tmp_path / "p.png", BALLOON, tmp_path / "loop.mp4")
    assert "of the picture" in made["why"] and not (tmp_path / "loop.mp4").exists()


def test_a_bought_clip_is_never_replaced_and_a_refused_loop_gets_a_real_take(tmp_path, monkeypatch):
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    monkeypatch.setattr(soft_motion, "make", lambda *a: {"action": "x", "seconds": 3.0})
    sent = tmp_path / "sent.png"
    sent.write_bytes(b"plate")
    m = {"action": BALLOON, "loop": "cycle"}
    assert poster.free_clip(tmp_path, "a-cover", m, sent, sent)
    assert poster.free_clip(tmp_path, "a-cover", {**m, "avoid": "too small"}, sent, sent) is None
    clip = tmp_path / "assets/seedance/loop.mp4"
    clip.parent.mkdir(parents=True)
    clip.write_bytes(b"clip")
    clip.with_suffix(".seedance.json").write_text(json.dumps({
        "model": seedance.FAST, "sha256": sha256(b"clip").hexdigest(), "plate_sha256": sha256(b"plate").hexdigest(),
        "prompt_sha256": sha256(seedance.video_prompt(BALLOON).encode()).hexdigest()}))
    assert poster.free_clip(tmp_path, "a-cover", m, sent, sent) is None


def test_a_take_refused_in_every_cut_is_not_judged_again(tmp_path, monkeypatch):
    import still_cover
    monkeypatch.setattr(soft_motion, "on", lambda slug: True)
    monkeypatch.setattr(soft_motion, "possible", lambda *a: True)
    judged = {"engine": "seedance", "model": seedance.FAST}
    for more, free in (({"ok": False, "cuts_left": [1]}, False), ({"ok": True, "cuts_left": []}, False), ({"ok": False, "cuts_left": []}, True)):
        (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": BALLOON}}))
        (tmp_path / "loop.json").write_text(json.dumps({**judged, **more}))
        assert still_cover.free_first(tmp_path) is free and bool(still_cover.motion(tmp_path).get("free")) is free
    monkeypatch.setattr(soft_motion, "possible", lambda *a: False)               # nothing code can move: the loop stage goes on as before
    (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": BALLOON}}))
    assert still_cover.free_first(tmp_path) is False


def test_the_short_take_asks_for_half_the_frames_and_one_cycle():
    assert seedance.payload(seedance.FAST, "p", "uri", seedance.SHORT)["frames"] == 49 and seedance.payload(seedance.FAST, "p", "uri")["frames"] == 97
    short = seedance.video_prompt(BALLOON, short=True)
    assert "one full cycle in two seconds" in short and "two full cycles" not in short


def covered(tmp_path, box):
    """the balloon's real cover with a words box laid over part of it"""
    plate = cv2.imread(str(COVERS / "balloon-plate.jpg"))
    full = plate.copy()
    full[box] = 255
    cv2.imwrite(str(tmp_path / "plate.png"), plate)
    cv2.imwrite(str(tmp_path / "poster.png"), full)
    return plate


def test_the_part_behind_the_words_stays_still(tmp_path):
    """the lupins of midday-2026-12-20-v2 reached up behind the dek's box: every cut of the bought clip moved them there (E-319)"""
    box = (slice(0, 250), slice(None))
    plate = covered(tmp_path, box)
    out = tmp_path / "loop.mp4"
    made = soft_motion.make(tmp_path / "plate.png", BALLOON, out)
    assert made.get("action"), made
    clip, got = cv2.VideoCapture(str(out)), []
    while (frame := clip.read())[0]:
        got.append(frame[1].astype(int))
    moved = np.stack([np.abs(f - got[0]).max(2) for f in got[::8]]).sum(0)
    assert got[0].shape[:2] == plate.shape[:2] and moved[box].sum() <= 0.03 * moved.sum()


def test_flowers_may_sway_and_an_arm_that_leaves_the_picture_is_held_there():
    assert soft_motion.kind("The large bunch of violet lupin spires sways slowly left and right.")[0] == "sway"
    assert soft_motion.kind("The flowers fall from the hand.")[0] is None
    mask = np.zeros((soft_motion.H, soft_motion.W), "uint8")
    mask[150:250, 80:200] = 1
    assert soft_motion.from_edge(mask).min() == 1
    mask[200:220, :100] = 1
    held = soft_motion.from_edge(mask)
    assert held[:, 0].max() == 0 and held[0, soft_motion.W // 2] == 1


def test_a_strip_of_ground_at_the_side_holds_nothing():
    """the wing cover, passed by a real review, stood still since a strip of its horizon counted as an arm (E-397)"""
    import numpy as np
    import soft_motion
    wing = np.zeros((soft_motion.H, soft_motion.W), np.uint8)
    wing[180:290, 40:230] = 1
    wing[272:290, :] = 1
    assert soft_motion.from_edge(wing).min() == 1
    wing[200:270, 230:] = 1                                                 # the subject itself runs out of the picture
    assert soft_motion.from_edge(wing)[:, -1].max() == 0


def test_the_saved_wing_cover_moves_without_a_bought_clip():
    import json
    import soft_motion
    d = soft_motion.Path(__file__).resolve().parents[1] / "studio/posters/evening-2026-12-21-v3-cover"
    assert soft_motion.possible(d, json.loads((d / "poster.json").read_text())["motion"]["action"])


def test_a_spring_is_pressed_down_and_the_ledge_beside_it_stands(tmp_path):
    """the bought clip threw the rider up through the headline (midday-2026-12-24-v2, E-501)"""
    assert soft_motion.kind("The giant cobalt spring slowly presses down a little and rises back with the mechanic seated on it.")[0] == "press"
    assert soft_motion.kind("In spring the river runs slowly to the sea.")[0] is None
    img = np.full((1350, 1080, 3), (180, 140, 235), np.uint8)
    for k in range(6):
        cv2.ellipse(img, (400, 1220 - 90 * k), (190, 45), 0, 0, 360, (190, 80, 30), 34)
    cv2.circle(img, (400, 690), 60, (40, 180, 240), -1)
    img[640:1250, 800:] = (40, 50, 215)
    cv2.imwrite(str(tmp_path / "loop-plate.png"), img)
    out = tmp_path / "x.mp4"
    got = soft_motion.make(tmp_path / "loop-plate.png", "The spring slowly presses down and rises back.", out)
    assert got.get("action", "").startswith("The spring presses down"), got
    cap, fs = cv2.VideoCapture(str(out)), []
    while (f := cap.read())[0]:
        fs.append(f[1].astype(np.float32))
    far = np.abs(fs[len(fs) // 2] - fs[0]).mean(2) > 24
    assert far[600:1250, 200:600].mean() > .1 and not far[:, 830:].any() and not far[:560].any()


def test_an_awning_billows_and_the_seller_under_it_keeps_his_face(tmp_path):
    """midday-2026-12-26-v5 passed everything but its bought clip, whose awning rose through the headline: code did not know the word
    (E-553). What hangs under the cloth is covered a little by its hem, never bent"""
    plate = COVERS / "awning-plate.jpg"
    img, out = cv2.imread(str(plate)), tmp_path / "loop.mp4"
    cloth = soft_motion.roof(img, soft_motion.subject(img))
    assert cloth[415:470, 60:480].mean() > .8 and cloth[562:].max() == 0 and cloth[:395].max() == 0      # the stripes; no face, parcel or sky
    made = soft_motion.make(plate, "The giant striped awning swells gently upward with the breeze and settles back where it hangs.", out)
    assert made.get("returns") and "awning" in made["action"]
    clip, got = cv2.VideoCapture(str(out)), []
    while (frame := clip.read())[0]:
        got.append(frame[1].astype(int))
    small = [cv2.cvtColor(cv2.resize(f.astype("uint8"), (216, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in got]
    peak, mean = poster.loop_motion(small)
    assert peak >= poster.LOOP_PEAK and mean >= poster.LOOP_MEAN and poster.loop_alive(small) >= poster.LOOP_ALIVE
    moved = np.stack([np.abs(f - got[0]).max(2) for f in got[::8]]).max(0)
    assert np.percentile(moved[575:], 99) <= 12 and np.percentile(moved[:390], 99) <= 12                 # the seller, his goods and the words' space
    mask = (cv2.resize(cloth.astype(np.float32), (soft_motion.W, soft_motion.H), interpolation=cv2.INTER_AREA) > .5).astype("uint8")
    for t in range(12):
        dx, dy = soft_motion.bend("awning", mask, np.ones(mask.shape, np.float32), t / 12, soft_motion.STEPS["awning"][-1])
        assert np.gradient(dx, axis=1).max() < 1.05 and dy.min() >= 0       # no stripe folds over the next; the hem never uncovers what it hid


def test_a_fall_below_a_named_days_close_says_of_what():
    import carousel
    s = {"type": "clip", "component": "BODY 1"}
    said = lambda t: [x for x in carousel.english_problems(s, [t]) if "of what" in x]
    assert not said("That low was over 9% below Wednesday's ₹3,270 close.")
    assert said("That low was over 9% below Wednesday.")
