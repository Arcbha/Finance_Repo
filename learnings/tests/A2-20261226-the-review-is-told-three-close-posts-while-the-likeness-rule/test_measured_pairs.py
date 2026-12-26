"""E-332: the review is told which slides code measured close to a recent post, and shown them, so its one paid call can name what
they share. Asked blind, it named nothing and the review failed after it was paid for (21 audits of 7 real posts, Account 2)."""
from PIL import Image

import cold_read
import sameness


def test_asked_uses_the_same_line_as_the_review_rule(monkeypatch):
    monkeypatch.setattr(sameness, "echo", lambda s: [("a", sameness.ECHO_ASK, (0.8, "03", "06")), ("b", sameness.ECHO_ASK - 0.01, (0.9, "04", "04"))])
    assert sameness.asked("x") == [("a", sameness.ECHO_ASK, "03", "06", 0.8)]


def test_pair_sheet_puts_this_post_left(tmp_path, monkeypatch):
    monkeypatch.setattr(sameness, "CAR", tmp_path)
    for slug, n, colour in (("mine", "03", "red"), ("theirs", "06", "blue")):
        (tmp_path / slug / "out").mkdir(parents=True)
        Image.new("RGB", (1080, 1350), colour).save(tmp_path / slug / "out" / f"{n}.png")
    out = sameness.pair_sheet("mine", [("theirs", 0.8, "03", "06", 0.81)], tmp_path / "pairs.jpg")
    im = Image.open(out).convert("RGB")
    left, right = im.getpixel((200, 300)), im.getpixel((im.width - 200, 300))
    assert left[0] > 200 > left[2] and right[2] > 200 > right[0]
    assert sameness.pair_sheet("mine", [("gone", 0.8, "03", "06", 0.81)], tmp_path / "none.jpg") is None


def test_the_review_names_the_pairs_and_shows_them(tmp_path, monkeypatch):
    sheet = tmp_path / "studio/carousels/p/cold-read/measured-pairs.jpg"
    monkeypatch.setattr(cold_read, "ROOT", tmp_path)
    monkeypatch.setattr(cold_read, "folder", lambda s: tmp_path / "studio/carousels" / s)
    monkeypatch.setattr(sameness, "asked", lambda s: [("evening-2026-12-11", 0.79, "03", "03", 0.81)])
    monkeypatch.setattr(sameness, "pair_sheet", lambda s, p, out: out)
    inline, _ = cold_read.echo_part("p", inline=True)
    files, got = cold_read.echo_part("p")
    assert "slide 3 against evening-2026-12-11 slide 3 (measured 0.81)" in inline and '"Measured pairs" above' in inline
    assert "You may also Read studio/carousels/p/cold-read/measured-pairs.jpg" in files and got == sheet
    monkeypatch.setattr(sameness, "asked", lambda s: [])
    assert cold_read.echo_part("p") == ("", None)


def test_a_fourth_pair_is_named_too(tmp_path, monkeypatch):
    """evening-2026-12-21-v5 measures close to four posts; the fourth, its closest (0.809), was left out of the question and then asked for by the rule"""
    four = [("midday-2026-12-25-v4", 0.72, "06", "03", 0.79), ("midday-2026-12-26-v2", 0.776, "06", "04", 0.8),
            ("midday-2026-12-24-v2", 0.771, "06", "03", 0.8), ("evening-2026-12-19-v2", 0.809, "05", "04", 0.83)]
    monkeypatch.setattr(cold_read, "folder", lambda s: tmp_path / s)
    monkeypatch.setattr(sameness, "asked", lambda s: four)
    monkeypatch.setattr(sameness, "pair_sheet", lambda s, p, out: out if p == four else None)
    said, _ = cold_read.echo_part("p", inline=True)
    assert all(o in said for o, *_ in four) and "slide 5 against evening-2026-12-19-v2 slide 4" in said


def test_five_pairs_stand_two_across(tmp_path, monkeypatch):
    monkeypatch.setattr(sameness, "CAR", tmp_path)
    for slug in ("mine", "a", "b", "c", "d", "e"):
        (tmp_path / slug / "out").mkdir(parents=True)
        Image.new("RGB", (1080, 1350), "red" if slug == "mine" else "blue").save(tmp_path / slug / "out" / "03.png")
    size = lambda names: Image.open(sameness.pair_sheet("mine", [(o, 0.8, "03", "03", 0.81) for o in names], tmp_path / "p.jpg")).size
    assert size("abc") == (990, 3 * 640)
    assert size("abcde") == (2 * 990 + 40, 3 * 640)
