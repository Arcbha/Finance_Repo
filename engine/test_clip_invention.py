"""E-337: a free check names what a bought cover clip invents (lettering, scenery), on the saved takes. Report only."""
from pathlib import Path

import clip_invention as ci
import pytest

POSTERS = Path(__file__).resolve().parents[1] / "studio/posters"
need = pytest.mark.skipif(not (POSTERS / "evening-2026-12-21-v4-cover/assets/seedance/loop.mp4").is_file(), reason="saved take not here")


@need
def test_the_invented_meadow_and_lettering_are_named():
    got = ci.of_poster(POSTERS / "evening-2026-12-21-v4-cover")
    assert got["lettering"] and got["new_colour"] >= ci.NEW_COLOUR and len(got["invents"]) == 2


@need
@pytest.mark.parametrize("cover", ["premarket-2026-12-18-v2-cover", "midday-2026-12-18-cover"])
def test_the_nearest_honest_takes_stay_clean(cover):
    """the coloured light that was asked for, and a stamp sheet that grew: the closest of the 34 honest takes"""
    if not (POSTERS / cover / "assets/seedance/loop.mp4").is_file():
        pytest.skip("saved take not here")
    assert ci.of_poster(POSTERS / cover)["invents"] == []


def test_a_poster_with_no_bought_take_is_not_judged(tmp_path):
    assert ci.of_poster(tmp_path) is None


def test_the_loop_reports_it_and_never_stops_on_it():
    src = (Path(__file__).resolve().parent / "poster.py").read_text()
    assert '"invents": invents, "ok": ok' in src and "report only" in src
    i = src.index("ok = ok0 and moves")
    assert "invents" not in src[i:src.index("\n", i)]
