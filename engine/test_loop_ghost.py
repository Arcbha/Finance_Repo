"""one bought take, several free cuts (engine/loop_cut.py, E-223). A take that never comes back to its opening used to be dissolved into
it, so two poses stood there see-through (E-146, premarket-2026-12-24)"""
import json

import numpy as np

import loop_cut
import poster
import still_cover


def take(rise):
    """100 frames: a dark disc that rises `rise` px and stays up"""
    yy, xx = np.mgrid[0:270, 0:216]
    out = []
    for k in range(100):
        f = np.full((270, 216, 3), 200.0, np.float32)
        y = 150 - int(rise * min(1, k / 50))
        f[(yy - y - 40) ** 2 + (xx - 100) ** 2 < 45 ** 2] = 40
        out.append(f)
    return out


WORDS = np.zeros((270, 216), bool)
WORDS[30:60, 40:160] = True


def names(fr, action="the mitt folds", mode="cycle", clear=()):
    return [x[0] for x in loop_cut.options(fr, action, mode, 25, clear)]


def test_only_a_take_that_comes_back_or_a_flow_is_dissolved():
    away = take(120)
    home = away[:50] + away[:50][::-1]
    assert "dissolve" not in names(away) and "dissolve" not in names(away, mode="pingpong")
    assert names(home)[0] == "dissolve" and names(away, "water pours over the gate")[0] == "dissolve"


def test_a_cut_shows_the_takes_own_frames_and_starts_and_ends_at_the_cover():
    fr = take(120)
    unit = loop_cut.back(fr[:40])
    assert unit[0] is fr[0] and np.abs(unit[-1] - fr[0]).mean() < 5
    assert all(any(f is x for x in fr) for f in unit)           # never a mix of two: that is the see-through double
    grey = [f.mean(2) for f in unit]
    assert poster.loop_alive(grey) >= poster.LOOP_ALIVE


def test_the_words_are_a_turning_point_and_no_cut_is_offered_twice():
    fr = take(120)
    clear = next(k for k, f in enumerate(fr) if poster.changed_share(f, fr[0], WORDS) > poster.KEPT_TOUCH)
    ways = loop_cut.options(fr, "the balloon swells", "cycle", 25, [clear])
    kept = dict(ways)["up to the words and back"]
    assert kept == clear and max(poster.changed_share(f, fr[0], WORDS) for f in fr[:kept]) <= poster.KEPT_TOUCH
    ends = [e for _, e in ways]
    assert len({*ends}) == len(ends)


def test_the_cut_that_spares_the_words_comes_before_the_wider_ones():
    """evening-2026-12-21-v3: a wing rose through the dek in the first cut, and the second was the whole take (E-234)"""
    order = names(take(120), "the wing flexes", clear=[20])
    assert order[0] == "up to the words and back" and order[-1] == "there and back"


def test_one_covered_word_or_line_is_seen_though_most_words_are_free():
    """midday-2026-12-17-v2: an earring over one word was 1 % of all the words; postmarket-2026-12-21-v2: a ribbon behind half a line, 13 %"""
    words = np.zeros((270, 216), bool)
    for y in (20, 40, 60, 80, 100, 120, 140, 160):
        words[y:y + 8, 20:200] = True
    lines = poster.word_lines(words)
    assert len(lines) == 8
    still = np.full((270, 216, 3), 200.0, np.float32)
    earring, ribbon = still.copy(), still.copy()
    earring[158:200, 100:114] = 40
    ribbon[158:200, 60:170] = 40
    assert poster.word_covered(earring, still, words, lines) and not poster.word_covered(still, still, words, lines)
    assert poster.LINE_TOUCH < poster.line_covered(earring, still, words) < poster.LINE_MAX < poster.line_covered(ribbon, still, words)
    assert poster.changed_share(ribbon, still, words) < poster.CROSS_MAX


def test_a_cut_behind_the_words_is_refused_and_a_shorter_one_passes(monkeypatch):
    monkeypatch.setattr(poster, "loop_band_slide", lambda grey: (0.0, "", 0, 0))      # a flat disc reads as a sliding band; not judged here
    yy, xx = np.mgrid[0:270, 0:216]
    fr = [np.where(((yy - 200) ** 2 + (xx - 100) ** 2 < (75 + .9 * k) ** 2)[..., None], 40, 200).astype(np.float32).repeat(3, 2)
          for k in range(100)]                                      # a balloon that swells until it stands behind the words
    plate = fr[0]
    full = np.where(WORDS[..., None], 0, plate).astype(np.float32)
    ok = lambda way: poster.cut_passes(poster.cut_frames(fr, way, 25), full, plate, WORDS, True)  # noqa: E731
    assert not ok(("there and back", 100)) and ok(("its opening and back", 24))


def cover(tmp_path, **made):
    (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": "x", "review": "fail: a double"}}))
    (tmp_path / "loop.json").write_text(json.dumps({"engine": "seedance", "model": "seedance-1-0-pro-fast-251015", **made}))
    return tmp_path


def test_a_refused_clip_gets_its_next_cut_and_the_last_one_a_still(tmp_path):
    d = cover(tmp_path, cuts_left=[2, 3])
    assert still_cover.next_cut(d) == 2 and not still_cover.spent(d)
    d = cover(tmp_path, cuts_left=[])
    assert still_cover.next_cut(d) is None and still_cover.spent(d)
    d = cover(tmp_path)                                             # made before there were cuts
    assert still_cover.next_cut(d) == 0 and not still_cover.spent(d)
    d = cover(tmp_path, model="soft-motion")                        # nothing was bought yet: the first clip may be
    assert not still_cover.filmed(d) and not still_cover.spent(d)
