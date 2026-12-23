"""a Seedance take that never comes back to its opening (engine/poster.py, E-146): the cut used to dissolve two poses into each other"""
import numpy as np

import poster


def take(rise):
    """100 frames: a dark block that rises `rise` px and stays up"""
    out = []
    for k in range(100):
        f = np.full((270, 216, 3), 200.0, np.float32)
        y = 150 - int(rise * min(1, k / 50))
        f[y:y + 80, 40:160] = 40
        out.append(f)
    return out


def test_the_ghost_is_measured_before_the_dissolve():
    far, near = take(120), take(4)
    end = lambda fr: poster.changed_share(fr[len(poster.loop_unit([f.copy() for f in fr])[0]) - 1], fr[0])  # noqa: E731
    assert end(far) > poster.GHOST_MAX > end(near)


def test_a_subject_behind_the_words_is_measured_in_the_worst_frame():
    words = np.zeros((270, 216), bool)
    words[30:60, 40:160] = True
    fr = take(120)
    assert max(poster.changed_share(f, fr[0], words) for f in fr) > poster.CROSS_MAX
    assert max(poster.changed_share(f, fr[0], words) for f in take(20)) == 0
