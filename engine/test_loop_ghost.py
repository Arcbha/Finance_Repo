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


def test_the_part_of_a_take_before_its_subject_reaches_the_words_is_kept():
    """premarket-2026-12-23 run 6: two takes let the balloon take off through the headline; their first swell is a good loop (E-158)"""
    fr = take(120)
    unit, seam = poster.loop_unit([f.copy() for f in fr[:18]], "pingpong", slow=poster.KEPT_SLOW)
    words = np.zeros((270, 216), bool)
    words[30:60, 40:160] = True
    assert len(unit) == round(2 * 17 * poster.KEPT_SLOW) and seam < poster.SEAM_MAX
    assert max(poster.changed_share(f, fr[0], words) for f in unit) == 0 < max(poster.changed_share(f, fr[0], words) for f in fr)
    assert poster.KEPT_TOUCH < poster.CROSS_MAX and poster.KEPT_MIN >= 12
