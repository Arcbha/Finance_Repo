"""E-337: a free check names what a bought cover clip invents (lettering, scenery), on the saved takes. Report only."""
import shutil
from pathlib import Path

import clip_invention as ci
import pytest

POSTERS = Path(__file__).resolve().parents[1] / "studio/posters"
need = pytest.mark.skipif(not (POSTERS / "evening-2026-12-21-v4-cover/assets/seedance/loop.mp4").is_file(), reason="saved take not here")


@need
def test_the_invented_meadow_and_lettering_are_named():
    got = ci.of_poster(POSTERS / "evening-2026-12-21-v4-cover")
    assert got["new_colour"] >= ci.NEW_COLOUR and len(got["invents"]) == 2
    if shutil.which("tesseract"):                       # the engine check's machine has no OCR; build-now installs it
        assert got["lettering"]
    else:
        assert got["lettering"] is None and "not read" in got["invents"][0]


@need
@pytest.mark.parametrize("cover", ["premarket-2026-12-18-v2-cover", "midday-2026-12-18-cover"])
def test_the_nearest_honest_takes_stay_clean(cover):
    """the coloured light that was asked for, and a stamp sheet that grew: the closest of the 34 honest takes"""
    if not (POSTERS / cover / "assets/seedance/loop.mp4").is_file():
        pytest.skip("saved take not here")
    got = ci.of_poster(POSTERS / cover)
    assert [x for x in got["invents"] if "not read" not in x] == []


def test_a_poster_with_no_bought_take_is_not_judged(tmp_path):
    assert ci.of_poster(tmp_path) is None


def test_the_loop_reports_it_and_never_stops_on_it():
    src = (Path(__file__).resolve().parent / "poster.py").read_text()
    assert '"invents": invents, "ok": ok' in src and "report only" in src
    i = src.index("ok = ok0 and moves")
    assert "invents" not in src[i:src.index("\n", i)]


SAVED = Path(__file__).resolve().parents[1] / "studio/carousels"
ocr = pytest.mark.skipif(not shutil.which("tesseract"), reason="no tesseract here; build-now installs it")


@ocr
@pytest.mark.parametrize("pic", ["premarket-2026-12-18-v2/assets/seedream/premarket-2026-12-18-v2-s4.png",
                                 "premarket-2026-12-24/assets/seedream/premarket-2026-12-24-s7.png",
                                 "premarket-2026-12-22/assets/seedream/premarket-2026-12-22-s3.png"])
def test_slide_pictures_with_invented_lettering_are_read(pic):
    """E-338: invented share prices (22,478.65 in a post that said 25,660.25), a bank name, a headline"""
    if not (SAVED / pic).is_file():
        pytest.skip("saved picture not here")
    assert ci.picture_text(SAVED / pic)


@ocr
@pytest.mark.parametrize("pic", ["premarket-2026-12-24/assets/seedream/premarket-2026-12-24-s4.png",
                                 "evening-2026-12-11/assets/seedream/slide-6.png"])
def test_one_short_reading_is_texture(pic):
    if not (SAVED / pic).is_file():
        pytest.skip("saved picture not here")
    assert ci.picture_text(SAVED / pic) == []


def test_no_ocr_means_unread_not_clean(monkeypatch, tmp_path):
    monkeypatch.setattr(ci.shutil, "which", lambda t: None)
    assert ci.picture_text(tmp_path / "x.png") is None


def test_the_slide_art_stage_reports_and_never_stops_on_it():
    src = (Path(__file__).resolve().parent / "slide_build.py").read_text()
    i = src.index("lettering(slug, n, path)")
    assert "continue" not in src[i - 200:i] and "refused" not in src[i - 200:i + 60]
