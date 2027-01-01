"""A post that measures close to another must share a named thing with it: the same picture in the same place counts (E-203)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sameness

STRIP = "factory floor with robot arms in a shallow picture strip at the foot (slide 2)"
BAND = "bank counter with glass partition, clerk and customer in a top picture band (slide 5)"


def book(mine, theirs):
    return {"posts": {"a": {"elements": ["E1"], "phrases": mine}, "b": {"elements": ["E2"], "phrases": theirs}}}


def test_the_same_picture_place_is_a_shared_name():
    assert sameness.names_shared(book([STRIP], ["photo strip fading into the foot of the slide"]), "a", "b")
    assert sameness.names_shared(book([BAND], ["framed painted illustration card at the top of slides 2, 3, 6"]), "a", "b")


def test_a_review_that_missed_it_still_fails():
    assert not sameness.names_shared(book([STRIP], ["framed painted illustration card at the top of slides 2, 3, 6"]), "a", "b")
    assert not sameness.names_shared(book(["orange baseball glove with ball"], ["photo strip fading into the foot of the slide"]), "a", "b")
    assert not sameness.names_shared(book(["headline at the top of the slide"], ["photo strip across the top"]), "a", "b")


def test_an_upper_band_is_the_top_and_a_lower_strip_the_foot():
    """the review of midday-2026-12-20-v2 said "photo in an upper band" and the gate heard no place in it (E-319)"""
    card = book(["photo in an upper band, words below"], ["framed painted illustration card at the top of slides 2, 3, 6"])
    assert sameness.names_shared(card, "a", "b")
    assert sameness.placed("photo strip in the lower third") == {"foot"} and sameness.placed("photo of the upper deck of a bus") == set()


def test_slide_2_counts_beside_a_moving_cover(tmp_path, monkeypatch):
    """a moving cover leaves 01.mp4 and no 01.png: slide 2 was dropped in its place, in 67 of 109 saved posts (E-638)"""
    import numpy as np
    from PIL import Image
    import sameness
    monkeypatch.setattr(sameness, "CAR", tmp_path)
    monkeypatch.setattr(sameness, "recent", lambda slug, n: ["old"])
    rng = np.random.default_rng(1)
    same = rng.integers(0, 255, (27, 21), dtype="uint8")
    for post, cover in (("old", True), ("new", False)):
        out = tmp_path / post / "out"
        out.mkdir(parents=True)
        for n in range(1 if cover else 2, 6):
            px = same if n == 2 else rng.integers(0, 255, (27, 21), dtype="uint8")
            Image.fromarray(px).resize((216, 270), 0).save(out / f"{n:02d}.png")
    (_, _, best), = sameness.echo("new")
    assert best[1:] == ("02", "02") and best[0] > 0.99
    assert all("05" not in b for b in best[1:])                       # the end card stays out
