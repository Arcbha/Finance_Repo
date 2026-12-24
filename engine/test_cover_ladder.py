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


def test_cover_spacing_catches_overlap():
    """S5d: spacing.page_problems runs the carousel's Spacing gate on one cover page"""
    import pytest
    pytest.importorskip("playwright")
    import tempfile
    import spacing
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(dir=root / "studio") as t:
        page = Path(t) / "poster.html"
        page.write_text("<html><body style='margin:0;width:1080px;height:1350px;font-family:sans-serif'>"
                        "<div style='position:absolute;left:100px;top:200px;font-size:96px;width:800px'>The Nasdaq rose</div>"
                        "<div style='position:absolute;left:100px;top:250px;font-size:44px;width:800px'>US shares extended "
                        "their gains</div></body></html>")
        probs = spacing.page_problems(page)
    assert any("overlap" in p for p in probs), probs


def test_a_headline_ending_on_its_number_is_one_text():
    """postmarket-2026-12-21-v2, 2026-12-24 (E-262): "Belrise jumps / 15.6%." asked Opus again for a 32 px gap inside the headline"""
    import spacing
    line = lambda text, y, fs=96, x=72: {"text": text, "fs": fs, "x0": x, "x1": 900, "y0": y, "y1": y + 96, "tx0": x, "tx1": 900}
    probs = lambda *b: spacing.problems([{"slide": 1, "blocks": list(b), "gaps": spacing.blocks_to_gaps(list(b)), "layout": ""}])
    assert probs(line("Belrise jumps", 200), line("15.6%.", 296)) == []
    assert any("heading→figure" in p for p in probs(line("Belrise jumps", 200), line("15.6%", 296, fs=180)))     # a big figure of its own
    assert any("overlap" in p for p in probs(line("Belrise jumps", 200), line("15.6%.", 250)))
