"""What the fresh trial of 30 December found (evening-2026-12-30-v2): E-650 to E-652. Offline, no model."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "studio/benchmarks/creative-trial")]
import carousel  # noqa: E402
import inner_slides as I  # noqa: E402
import memory as M  # noqa: E402
import open_pages as P  # noqa: E402

STAKE = [{"id": "F01", "status": "OK", "text": "The bank's board on Wednesday approved a proposal for the group to raise its stake from 24.9% to 62% through a ₹53,180 crore capital infusion."}]
COLOR = {"accent": "#FFC02E", "accent_text": "#7A1277", "base": "#CDEFF2", "type": "#1C1233", "slides": {"2": {"palette": {"ground": "#FFC83D", "accent": "#7A1277"}}}}
SLIDE = {"heading": "The board will have a nominee majority", "dek": "The new owner's appointees will hold most seats, including executive positions.", "block": "para",
         "copy": ["The board may go up to 15 directors.", "The owner's nominees are set to be the majority."]}


def test_one_thing_at_two_times_can_be_drawn_and_never_swapped():
    assert I.stands(STAKE, "stake", 24.9, "%") == "F01"
    assert I.stands(STAKE, "stake under the proposal", 62.0, "%") == "F01"
    assert I.stands(STAKE, "proposed stake", 62.0, "%") == "F01"
    for label, n in (("stake under the proposal", 24.9), ("stake", 62.0), ("infusion", 24.9), ("deposits after the deal", 62.0), ("stake now planned by rivals", 62.0)):
        with pytest.raises(ValueError):
            I.stands(STAKE, label, n, "%")


def test_a_range_of_two_different_things_is_not_a_change():
    f = [{"id": "F1", "status": "OK", "text": "The stake is 24.9% and the offer covers 26% of the capital."}]
    with pytest.raises(ValueError):
        I.stands(f, "stake under the proposal", 26.0, "%")


def chairs(tmp_path, top):
    """a plain field, with what the slide is about from `top` down"""
    im = Image.new("RGB", (1280, 1600), "#F9A825")
    dr = ImageDraw.Draw(im)
    for k, c in enumerate(("#5A2A9C", "#5A2A9C", "#5A2A9C", "#7FD6DE", "#7FD6DE")):
        dr.rectangle((140 + 220 * k, top, 280 + 220 * k, top + 270), fill=c)
    dr.rectangle((140, top + 270, 1280, top + 650), fill="#EDE6E6")
    at = tmp_path / f"p{top}.png"
    im.save(at)
    return str(at)


def test_words_that_end_above_the_subject_need_no_veil(tmp_path):
    page, why = P.make("bleed", 2, [{}, SLIDE, {}], COLOR, tmp_path, chairs(tmp_path, 690))
    assert page and "data-veil" not in page, why


def test_a_veil_never_washes_out_what_the_picture_is_about(tmp_path):
    at = chairs(tmp_path, 330)
    im = Image.open(at).resize((1080, 1350))
    assert P.erased(im, "#FFC83D", .94, "head", 724) > P.LOST
    page, why = P.make("bleed", 2, [{}, SLIDE, {}], COLOR, tmp_path, at)
    assert page is None or "data-veil" not in page or "0deg" in page
    assert P.erased(Image.new("RGB", (1080, 1350), "#F9A825"), "#FFC83D", .94, "head", 724) == 0


def test_a_trial_laid_out_for_comparison_is_no_post_of_the_feed(tmp_path, monkeypatch):
    box = tmp_path / "history/evening-2026-12-29-v3"
    box.mkdir(parents=True)
    for n in range(1, 4):
        Image.new("RGB", (108, 135), "white").save(box / f"0{n}.jpg")
    (box / "keep.json").write_text(json.dumps({"at": "2026-12-29", "urls": [], "palette": [], "elements": [], "cover": {}, "shortlist": []}))
    monkeypatch.setattr(carousel, "ROOT", tmp_path)
    assert M.restore("x", history=tmp_path / "history", root=tmp_path) == ["evening-2026-12-29-v3"]
    carousel.TESTS_READ.clear()
    assert carousel.unpublished_tests() == {"evening-2026-12-29-v3"}
    carousel.TESTS_READ.clear()
    assert M.restored("studio/schedule/build/build-trial-evening-2026-12-29-v3.json")


def test_a_slide_s_own_type_colours_are_the_colorist_s_too():
    c = {"slides": {"2": {"palette": {"ground": "#3B1763", "accent": "#FFC83D"}, "type": "#FFFFFF", "type_soft": "#E3D6F5", "note": "never #123456"}}}
    assert carousel.slide_colours(c) == {"#3B1763", "#FFC83D", "#FFFFFF", "#E3D6F5"}


def test_the_quieter_bar_is_never_a_brown_made_by_mixing():
    assert P.step({"ground": "#3B1763", "accent": "#FFC83D", "ink": "#FFFFFF"}) == P.mix("#3B1763", "#FFFFFF", .38)
    assert P.step({"ground": "#F8F8FB", "accent": "#1F5C7A", "ink": "#16202E"}) == P.mix("#F8F8FB", "#1F5C7A", .5)
