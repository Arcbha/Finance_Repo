"""Account 2: a cover whose bottom right no approved ink can be read on loses the word Swipe instead of failing the render for good.
Synthetic picture (stripes of white and black); the saved case is midday-2026-12-20-v3."""
import json
import sys
import numpy as np
import pytest
from PIL import Image
import autofix


@pytest.fixture
def post(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/p"
    (d / "out").mkdir(parents=True)
    (d / "color.json").write_text(json.dumps({"approved": ["#1D1836", "#075C4B"]}))
    (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover", "poster": "p-cover"}, {"type": "text"}]}))
    (d / "audit.txt").write_text("✗ Header contrast (pixels) · 1 “Swipe →” rgb(0, 0, 0) 1.4:1 · want x\n")
    monkeypatch.setattr(autofix, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["autofix.py", "p", "--no-audit"])
    monkeypatch.setattr(autofix.compose, "composable", lambda *a: False)
    return d


def cover(d, busy):
    im = np.full((1350, 1080, 3), 230, dtype=np.uint8)
    if busy:
        im[1200:, 700:][::2] = 0
    Image.fromarray(im).save(d / "out/01.png")
    autofix.main()
    return json.loads((d / "carousel.json").read_text())["slides"][0]


def test_an_unreadable_swipe_leaves_the_cover(post):
    assert cover(post, busy=True)["swipe"] is False


def test_a_readable_swipe_stays_and_gets_its_ink(post):
    s = cover(post, busy=False)
    assert "swipe" not in s and s["chromeColors"]["swipe"]


def test_a_busy_left_corner_does_not_cost_the_swipe(post):
    im = np.full((1350, 1080, 3), 230, dtype=np.uint8)
    im[1200:, :700][::2] = 0
    Image.fromarray(im).save(post / "out/01.png")
    autofix.main()
    assert "swipe" not in json.loads((post / "carousel.json").read_text())["slides"][0]
