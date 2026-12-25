"""E-415: a live post is held against the posts made for the feed; unpublished tests never fill its likeness, palette, font or cover window."""
import json

import pytest

import carousel
import sameness
import slide_fields

LIVE = [f"midday-2026-11-1{n}" for n in range(1, 7)]
TESTS = [f"evening-2026-11-2{n}-v2" for n in range(1, 7)]


@pytest.fixture
def studio(tmp_path, monkeypatch):
    build = tmp_path / "studio/schedule/build"
    build.mkdir(parents=True)
    for p in TESTS:
        (build / f"build-{p}.json").write_text(json.dumps({"slug": p, "controller_test": True}))
        (tmp_path / "studio/carousels" / p).mkdir(parents=True)
        (tmp_path / "studio/carousels" / p / "carousel.json").write_text(json.dumps({"slides": [{"layout": "split"}]}))
    for p in LIVE:
        (tmp_path / "studio/carousels" / p).mkdir(parents=True)
        (tmp_path / "studio/carousels" / p / "carousel.json").write_text(json.dumps({"slides": [{"layout": "full-bleed"}]}))
    reg = tmp_path / "studio/carousels/palettes.json"
    reg.write_text(json.dumps({p: [{"slide": 1, "ground": "#ffffff", "accent": "#112233"}] for p in LIVE + TESTS}))
    monkeypatch.setattr(carousel, "ROOT", tmp_path)
    monkeypatch.setattr(carousel, "PALETTE_REG", reg)
    monkeypatch.setattr(sameness, "PALETTE_REG", reg)
    monkeypatch.setattr(slide_fields, "ROOT", tmp_path, raising=False)
    (tmp_path / "studio/reels").mkdir()
    return build


def test_a_live_post_is_held_against_the_feed(studio):
    assert sameness.recent("premarket-2026-12-28", 5) == LIVE[-5:]
    assert {h[0].split(" slide")[0] for h in carousel.palette_history("premarket-2026-12-28")} == set(LIVE[-5:])
    assert slide_fields.prev_cover_layout("premarket-2026-12-28") == "full-bleed"


def test_a_test_post_is_still_held_against_every_post(studio):
    (studio / "build-now.json").write_text(json.dumps({"slug": "midday-2026-12-25-v2", "controller_test": True}))
    assert sameness.recent("midday-2026-12-25-v2", 5) == TESTS[-5:]
    assert slide_fields.prev_cover_layout("midday-2026-12-25-v2") == "split"


def test_an_older_live_version_stays_when_a_test_redoes_it(studio):
    (studio / "build-redo.json").write_text(json.dumps({"slug": LIVE[-1] + "-v2", "controller_test": True}))
    reg = json.loads(carousel.PALETTE_REG.read_text())
    carousel.PALETTE_REG.write_text(json.dumps({**reg, LIVE[-1] + "-v2": []}))
    assert sameness.recent("premarket-2026-12-28", 1) == [LIVE[-1]]


def test_a_live_post_that_was_held_back_still_counts(studio):
    """premarket-2026-12-24 was built for its date by a live request and never published"""
    (studio / "build-held.json").write_text(json.dumps({"slug": "premarket-2026-12-24", "why": "The 7:00 post again from the dry run"}))
    carousel.PALETTE_REG.write_text(json.dumps({**json.loads(carousel.PALETTE_REG.read_text()), "premarket-2026-12-24": []}))
    assert sameness.recent("premarket-2026-12-28", 5) == [*LIVE[-4:], "premarket-2026-12-24"]
