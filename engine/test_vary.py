"""A slide that would look like a recent post gets its picture moved before a review is paid for (engine/vary.py, E-205)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel
import compose
import produce_end
import vary

START = {2: "top", 3: "bottom", 4: "statement", 5: "top"}


def alike(loud):
    """every pair is 0.6 alike, the named (slide, arrangement) ones 0.9"""
    return {(n, c, "old"): [0.9 if (n, c) in loud else 0.6] * 3 for n in START for c in ("now", "top", "bottom")}


def test_a_post_that_stands_apart_is_left_alone():
    assert vary.choose(START, [2, 4, 5], alike(set()), ["old"])[0] == {}


def test_only_the_loud_slide_moves():
    moves, was, now = vary.choose(START, [2, 4, 5], alike({(4, "now")}), ["old"])
    assert list(moves) == [4] and was > 0.85 and now < 0.65


def test_nothing_moves_when_no_move_helps():
    loud = {(3, "now")}                                  # slide 3 is the signature slide: it stays
    assert vary.choose(START, [2, 4, 5], alike(loud), ["old"])[0] == {}


def test_the_new_layout_names_pass_the_rotation_check():
    slides = [{"layout": x} for x in ("full-bleed-caption", "stack-bottom", "stack-top-left", "statement", "cards-grid", "centered-poster")]
    names = vary.names_for(slides, {2: "bottom", 4: "bottom", 5: "bottom"})
    for n, x in names.items():
        assert compose.COMPOSITION[x] == "bottom"
        slides[n - 1]["layout"] = x
    layouts = [s["layout"] for s in slides]
    assert set(layouts) <= carousel.LAYOUTS and all(a != b for a, b in zip(layouts, layouts[1:])) and max(map(layouts.count, layouts)) <= 2


def test_too_many_of_one_kind_has_no_names():
    slides = [{"layout": "stack-bottom"} for _ in range(7)]
    assert vary.names_for(slides, {n: "bottom" for n in range(2, 7)}) is None


def test_a_reviewed_post_is_never_rearranged(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/x"
    (d / "build").mkdir(parents=True)
    (d / "build/slides.html").write_text("x")
    (d / "cold-read.json").write_text("{}")
    (d / "carousel.json").write_text(json.dumps({"slides": [{}, {}, {}]}))
    monkeypatch.setattr(vary, "ROOT", tmp_path)
    assert vary.run("x") == ""


@pytest.mark.parametrize("first, kept", [(["✗ Spacing"], "old"), ([], "new")])
def test_a_moved_picture_is_never_why_a_post_stops(tmp_path, monkeypatch, first, kept):
    d = tmp_path / "x"
    d.mkdir()
    (d / "carousel.json").write_text("old")
    answers = [first, []]

    def render(slug):
        return 0, []
    render.started = 0
    monkeypatch.setattr(produce_end, "folder", lambda slug: d)
    for name, value in {"still_for_spent_clips": lambda s: False, "words_on_slides": lambda s: [], "crashed": lambda *a: [], "render": render,
                        "failing": lambda *a, **k: answers.pop(0), "moved_apart": lambda s: bool((d / "carousel.json").write_text("new"))}.items():
        monkeypatch.setattr(produce_end, name, value)
    monkeypatch.setattr(produce_end.subprocess, "run", lambda *a, **k: None)
    import gift_nifty
    monkeypatch.setattr(gift_nifty, "keep", lambda s: False)
    assert produce_end.draft("x") == 0 and (d / "carousel.json").read_text() == kept
