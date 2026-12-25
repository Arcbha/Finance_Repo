"""E-401: the editor's 60/40 rule is about the feed; unpublished test posts are not in it."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402

COVER = [{"type": "cover", "coverTest": {"artwork": {"offered": [], "chose": None, "why": "none of the saved pictures fits this story about a paused buyback",
                                                     "taste": {"from": ["a"], "took": "flat colour and one large object"}}}}]


@pytest.fixture
def feed(tmp_path, monkeypatch):
    """six live posts with the editor's artwork, then nine later posts without; tests: which of those are marked as tests"""
    def make(tests):
        art, build = tmp_path / "studio/artwork", tmp_path / "studio/schedule/build"
        build.mkdir(parents=True)
        live, later = [f"midday-2026-12-0{i}" for i in range(1, 7)], [f"evening-2026-12-1{i}" for i in range(1, 10)]
        for p in live:
            (art / p).mkdir(parents=True)
            (art / p / "art.json").write_text(json.dumps({"id": "bm-" + p, "status": "used", "used_by": p}))
        (art / "status.json").write_text(json.dumps({"unused": 74}))
        for p in later[:tests]:
            (build / f"build-{p}.json").write_text(json.dumps({"slug": p, "controller_test": True}))
        (build / "build-live.json").write_text(json.dumps({"slug": live[0], "why": "editor"}))
        reg = tmp_path / "palettes.json"
        reg.write_text(json.dumps({p: [] for p in live + later}))
        monkeypatch.setattr(carousel, "ROOT", tmp_path)
        monkeypatch.setattr(carousel, "PALETTE_REG", reg)
        return carousel.artwork_share("midday-2026-12-25", COVER)[0], carousel.artwork_problems("midday-2026-12-25", COVER)
    return make


def test_unpublished_tests_do_not_count(feed):
    share, probs = feed(9)
    assert share > 0.8 and probs == []


def test_live_posts_without_the_editors_artwork_still_do(feed):
    share, probs = feed(0)
    assert share == 0 and "artwork share 0%" in probs[0]
