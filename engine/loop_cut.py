"""engine/loop_cut.py — one bought cover clip, several ways to cut it into a loop, none of which costs anything (E-223).

Four of the five cover clips the review refused on 22-24 December showed the right action. What it refused was our cut: the last third
of a second was dissolved into the opening, and wherever the subject had not come back it stood there twice, see-through (the mitt of
premarket-2026-12-24, the balloon of the day before). Each refusal bought another clip.

Forward and back never does that: it starts on the finished cover, returns to it, and shows only frames of the take. So the cuts are,
in order: the dissolve, only for a take that really comes back or a flow that cannot run backwards (water, smoke); up to the
frame where the subject meets the words (E-159); up to its first turning point; only its opening, before a wild take leaves the brief; and
the whole take. The tamest come first: a wing that rose through the dek was refused, and the longer cut that followed it was too (E-234).
poster.py uses the first cut that passes its own checks. A review that refuses one gets the next (`motion.cut`), for nothing. When no
cut is left the post keeps its still cover (engine/still_cover.py): the same picture is never filmed twice.
"""
import re

import numpy as np

CLEAN = 0.02                    # a cut that differs from the opening in less of the picture than this has nothing to show twice
SHARE = 0.25                    # … or in less than this share of what the take moves at its widest
FLOW = re.compile(r"\b(?:pour|stream|flow|trickl|drip|spill|cascad|rain|smok|steam|vapou?r|dust|spark|burn|flame|march|convey|roll across)", re.I)
MIN = 12                        # frames: half a second of take each way


def flows(action):
    return bool(FLOW.search(str(action or "")))


def shares(small):
    """share of the picture that differs from the opening, frame by frame. small: float RGB frames"""
    return np.array([(np.abs(f - small[0]).mean(2) > 24).mean() for f in small])


def options(small, action, mode, fps=25, clear=()):
    """[(name, frames of the take)] to try, first choice first. clear: how many frames pass before the subject
    covers one word, and before it covers part of a line: the earlier one comes first"""
    n, ch = len(small), shares(small)
    peak, out = float(ch.max()), []
    ahead = np.convolve(np.pad(ch, 2, mode="edge"), np.ones(5) / 5, "valid")
    if mode == "cycle":
        lo = max(round(.32 * fps) + 2, n // 2)
        grey = [f.mean(2) for f in small]
        end = min(range(lo, n), key=lambda k: float(np.abs(grey[k] - grey[0]).mean()))
        if flows(action) or ch[end] <= max(CLEAN, SHARE * peak):
            out.append(("dissolve", n))
    turn = next((k for k in range(MIN, n - 1) if ahead[k] >= .7 * peak and ahead[k] >= ahead[k + 1]), n - 1)
    half = next((k for k in range(MIN, n) if ch[k] >= .55 * peak), n - 1)
    ways = [("to its turn and back", turn), ("its opening and back", half), ("there and back", n - 1)]
    ways = [("up to the words and back", k - 1) for k in sorted({k for k in clear if k is not None and MIN < k < n})] + ways
    for name, k in ways:
        near = 0 if "words" in name else 3            # one frame earlier may be what keeps the words clear
        if all(abs(k + 1 - x[1]) > near for x in out if x[0] != "dissolve"):
            out.append((name, k + 1))
    return out


def back(frames):
    """the take's own frames, forward and back, on a clock that eases a little into each turn. No frame is mixed from two: a mix is the
    see-through double again"""
    span = len(frames) - 1
    unit = []
    for k in range(2 * span):
        t = k / (2 * span)
        pos = span * (.75 * (1 - abs(2 * t - 1)) + .125 * (1 - np.cos(2 * np.pi * t)))
        unit.append(frames[round(pos)])
    return unit
