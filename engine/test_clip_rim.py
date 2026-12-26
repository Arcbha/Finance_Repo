"""E-506: no rim of the still picture stays round a box when what stood behind it moves away."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import poster  # noqa: E402


def scene():
    plate = np.full((40, 60, 3), 200, np.float32)
    plate[:, :30] = 10                                     # a dark sleeve behind the box's left half
    full = plate.copy()
    full[10:20, 20:50] = 250                               # the box
    return plate, full, (np.abs(full - plate).max(2) > 10)[..., None]


def test_the_ground_round_the_box_is_the_takes_own():
    plate, full, typed = scene()
    away = np.full_like(plate, 200)                        # the sleeve is gone
    out = poster.laid_back(away, full, plate, typed)
    assert (out[10:20, 20:50] == 250).all()
    assert out[5:10, 15:55].min() == 200 and out[20:25, 15:55].min() == 200


def test_frame_nought_is_the_poster():
    plate, full, typed = scene()
    assert (poster.laid_back(plate, full, plate, typed) == full).all()
