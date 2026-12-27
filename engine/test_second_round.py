"""What stopped four of the five builds of 27 December's second round (E-610 to E-614)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import cover_build
import poster
import sameness
import slide_build as sb

SAVED = json.loads((Path(__file__).parent / "fixtures/own_field.json").read_text())


def test_the_covers_date_line_is_no_look():
    assert not sameness.shows("dateline plate over a headline stacked at the cover's foot")
    assert not sameness.shows("dateline and headline stacked at the cover's top over the art")
    assert sameness.shows("tiger lying in a slung hammock on gold bars, between palm trunks, filling the cover")


def frames(sides):
    """a striped band that shifts 6 px and back; sides: its outer columns stay where they are"""
    rng = np.random.default_rng(3)
    F = np.full((25, 270, 216), 120, np.uint8)
    F[:, 180:] = (rng.random((90, 72)) > 0.5).repeat(3, 1).astype(np.uint8) * 200 + 20
    for k in range(1, 25):
        moved = np.roll(F[0, 180:], 6 if 5 < k < 20 else 0, 1)
        if sides:
            moved[:, :30], moved[:, -30:] = F[0, 180:, :30], F[0, 180:, -30:]
        F[k, 180:] = moved
    return F


def test_a_swing_between_two_still_sides_is_no_sliding_band():
    assert poster.loop_band_slide(frames(False))[0] > 0.35
    assert poster.loop_band_slide(frames(True))[0] < 0.35


def dek(*lines):
    o = {"id": "a", "dek": {"lines": list(lines)}}
    return (cover_build.two_breaths({"options": [o]}), o["dek"]["lines"])


def test_a_second_line_a_word_too_long_becomes_two_sentences():
    assert dek("A longer trade truce helped US shares,", "while markets largely expect a", "quarter-point rate hike in January.") == (
        ["a"], ["A longer trade truce helped US shares.", "Markets largely expect a", "quarter-point rate hike in January."])
    assert dek("A longer trade truce", "helped US shares, while", "markets largely expect a quarter-point rate hike", "in January.")[1][1:3] == [
        "helped US shares.", "Markets largely expect a quarter-point rate hike"]


def test_it_stays_when_short_or_when_a_half_cannot_stand():
    for lines in (["Shares rose this week, while bonds fell."],
                  ["The company raised its profit forecast for the whole year, and cut the dividend it pays to every shareholder."],
                  ["Shares of the airline fell for a third day in Mumbai, while waiting for the regulator's word on its accounts."]):
        assert dek(*lines) == ([], lines)


def test_a_body_in_the_wrong_field_takes_its_own_and_leaves_no_other():
    s = {"block": "para", "items": ["An old list."]}
    first, second = SAVED["3"][0], SAVED["3"][1]
    s.update(items=first["items"])
    sb.own_field(s, first)
    assert s["copy"] == first["items"] and "items" not in s
    s.update(copy=second["copy"], items=["left over"])
    sb.own_field(s, second)
    assert s["copy"] == second["copy"] and "items" not in s
    listed = {"block": "bullets", "copy": ["One thing. Two things. Three things."]}
    sb.own_field(listed, {"copy": listed["copy"]})
    assert listed["bullets"] == ["One thing.", "Two things.", "Three things."] and "copy" not in listed
    kept = {"block": "para", "copy": ["Stays."], "heading": "New"}
    sb.own_field(kept, {"heading": "New"})
    assert kept["copy"] == ["Stays."]


def test_whole_sentences_and_a_short_headline_from_the_answers():
    answers = [{k: a.get(k) if k != "copy" else a.get("copy") or a.get("items") for k in ("heading", "dek", "copy")} for a in SAVED["4"]]
    s = {"type": "clip", "block": "para", **json.loads(json.dumps(answers[-1]))}

    def faults():
        return [1] if sb.words(s["heading"]) > sb.HEAD_WORDS or len(s["dek"].split()) > 16 or "10 years" in s["dek"] else []
    assert sb.from_answers(s, answers, faults, lambda: [])
    assert s["heading"] == "Power Grid paid dividends at least twice a year for a decade"


def test_a_headline_never_loses_its_at_least():
    s = {"type": "clip", "block": "para", "heading": "The company has now paid out at least two separate dividends in every single year", "dek": "x", "copy": ["y"]}
    sb.from_answers(s, [{"heading": "It paid two dividends", "dek": "A dividend is paid.", "copy": ["It is cash."]}], lambda: [], lambda: [])
    assert "at least" in s["heading"]


def test_a_follow_line_right_under_a_photo_is_read(tmp_path):
    import shutil
    import pytest
    pytest.importorskip("pytesseract")
    if not shutil.which("tesseract"):
        pytest.skip("no tesseract here")
    import carousel
    d = tmp_path / "evening-2026-12-27-v3"
    (d / "out").mkdir(parents=True)
    shutil.copy(Path(__file__).parent / "fixtures/follow_under_photo.png", d / "out/03.png")
    assert carousel.follow_accent(d) == []
