"""a bought take that adds a meadow and lettering is named; a take that only moves is not"""
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import clip_invention  # noqa: E402

POSTERS = Path(__file__).resolve().parents[1] / "studio/posters"


def seen(name):
    got = clip_invention.of_poster(POSTERS / f"{name}-cover")
    if got is None:
        pytest.skip(f"{name} is not saved here")
    return got


def test_the_saved_take_with_a_meadow_and_a_fake_title_is_flagged_for_both():
    pytest.importorskip("pytesseract")
    got = seen("evening-2026-12-21-v4")
    assert got["lettering"] and got["new_colour"] > 0.2 and len(got["invents"]) == 2


@pytest.mark.parametrize("name", ["premarket-2026-12-16", "premarket-2026-12-23", "midday-2026-12-19", "postmarket-2026-12-10"])
def test_accepted_takes_are_not_flagged(name):
    """smoke that rises, a balloon that lifts off, a man who leans in, and a take full of fine texture"""
    pytest.importorskip("pytesseract")
    assert seen(name)["invents"] == []


def picture(x=300, extra=None):
    im = np.full((1350, 1080, 3), (225, 220, 240), np.uint8)
    cv2.circle(im, (x, 900), 180, (200, 90, 20), -1)
    if extra:
        cv2.rectangle(im, (0, 0), (1080, 500), extra, -1)
    return im


def test_a_subject_that_moves_is_no_scenery_and_a_new_sky_is():
    moved, sky = clip_invention.scenery(picture(), [picture(420), picture(300, (90, 220, 120))])
    assert moved[0] < 0.01 and moved[1] < clip_invention.NEW_DRAWING
    assert sky[0] > clip_invention.NEW_COLOUR
