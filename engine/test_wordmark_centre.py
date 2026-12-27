"""Art under the cover's wordmark: it stands in the middle of the header band (E-609)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import slide_fields as sf

INKS = ["#1E1A2E", "#FFB59A", "#000000", "#FFFFFF"]


def cover(*trunks):
    im = np.full((1350, 1080, 3), (238.0, 110.0, 90.0))
    for x0, x1 in trunks:
        im[:, x0:x1:2], im[:, x0 + 1:x1:2] = (20, 20, 20), (240, 230, 210)          # striped bark: no ink reads on it
    return im


def test_it_moves_off_a_trunk():
    s = {}
    assert sf.centre_wordmark(s, cover((0, 200), (900, 1080)), INKS)
    assert sf.chrome_boxes(s)["wm"] == sf.CENTRE and sf.chrome_boxes(s)["swipe"] == sf.REGIONS["swipe"]


def test_it_stays_on_calm_ground_and_when_the_middle_is_no_better():
    for im in (cover(), cover((900, 1080)), cover((0, 1080))):
        s = {}
        assert not sf.centre_wordmark(s, im, INKS)
        assert sf.chrome_boxes(s) is sf.REGIONS


def test_the_page_draws_it_there():
    import carousel
    page = Path(carousel.__file__).read_text()
    assert 'if s.get("wmAt") == "centre"' in page and "#s .bar{justify-content:center}" in page
