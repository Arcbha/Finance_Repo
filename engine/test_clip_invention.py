"""E-337: a free check names what a bought cover clip invents (lettering, scenery), on the saved takes. Scenery is a report; lettering is taken out or stops the clip (E-497)."""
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


def test_invented_scenery_is_reported_and_never_stops_the_loop():
    src = (Path(__file__).resolve().parent / "poster.py").read_text()
    assert '"invents": invents, "ok": ok' in src and "a report only" in src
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


def _sky(words=((40, 60, 150, 72),)):
    import numpy as np
    plate = np.full((270, 216, 3), (180, 215, 240), np.float32)
    plate[170:230, 60:160] = (40, 60, 90)                    # the subject
    typed = np.zeros((270, 216), bool)
    for x0, y0, x1, y1 in words:
        typed[y0:y1, x0:x1] = True
    return plate, typed


def test_letters_drawn_on_empty_sky_are_taken_out_and_the_subject_never():
    """red and grey letters stood behind the headline of evening-2026-12-24-v4 (E-497)"""
    import poster
    plate, typed = _sky()
    drawn = plate.copy()
    for x in range(60, 140, 12):
        drawn[55:70, x:x + 7] = (170, 20, 30)
    mask = poster.stray_marks([plate, drawn], plate, typed)
    assert mask is not None and mask[55:70, 60:140].any() and not mask[160:].any()

    risen = plate.copy()                                     # the subject itself passes behind the words: the crossing checks judge that
    risen[50:230, 60:160] = (40, 60, 90)
    assert poster.stray_marks([plate, risen], plate, typed) is None
    assert poster.stray_marks([plate, plate + 25], plate, typed) is None       # the sky only drifts in shade
    apart = plate.copy()
    apart[100:115, 60:120] = (170, 20, 30)                   # away from the words
    assert poster.stray_marks([plate, apart], plate, typed) is None


def test_lettering_left_in_a_clip_stops_it():
    src = (Path(__file__).parent / "poster.py").read_text()
    i = src.index("lettered = [")
    assert "ok = ok and not lettered" in src[i:i + 400] and 'if not stats.get("stray")' in src[i:i + 200]


def test_a_change_of_hue_is_motion_and_a_grey_change_reads_as_before():
    """gold pouring over pink, equally light: 5.4 % in grey, 8.4 % in colour (E-500)"""
    import numpy as np
    import poster
    pink, gold = (200, 95, 155), (215, 130, 20)
    a = np.full((270, 216, 3), pink, float)
    b = a.copy()
    b[100:180, 50:110] = gold
    grey = lambda x: x @ np.array([.299, .587, .114])
    assert poster.loop_motion([grey(a), grey(b)])[0] == 0 and poster.loop_motion([a, b])[0] > 0.08
    c, d = np.full((270, 216, 3), 100.0), np.full((270, 216, 3), 100.0)
    d[:50] = 130
    assert poster.loop_motion([c, d]) == poster.loop_motion([grey(c), grey(d)])
