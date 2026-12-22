"""token plan S5c: the poster audit holds a new carousel cover to the carousel's type ladder"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import poster  # noqa: E402

M = {"texts": [{"text": "21 December · Open", "px": 28}, {"text": "The Nasdaq", "px": 100}]}
COVER = {"for": "carousel-cover", "created": "2026-12-23T07:01:00+05:30"}


def test_off_ladder_cover_fails():
    assert poster.cover_ladder(COVER, M) == ["100px 'The Nasdaq'"]


def test_on_ladder_cover_passes():
    ok = {"texts": [{"text": "21 December · Open", "px": 28}, {"text": "The Nasdaq", "px": 96}, {"text": "₹898 crore", "px": 146}]}
    assert poster.cover_ladder(COVER, ok) == []


def test_older_covers_and_posts_untouched():
    assert poster.cover_ladder({**COVER, "created": "2026-12-21T07:01:00+05:30"}, M) is None
    assert poster.cover_ladder({"for": "post", "created": "2026-12-23"}, M) is None
