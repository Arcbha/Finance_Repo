"""engine/soft_motion.py — a soft cover subject moves for free (Archit, 2026-12-23: picture and video spend must fall, not move from one
provider to another; switch economics.budget.phase_slugs "18_free_motion").

On 22 and 23 December seven cover clips cost $0.62 and one is in use: takes too small to see, a balloon that flew through the words,
chips that melted. A barrier's boom broke and fell over the headline (E-574). Cloth, a balloon or a tree only has to breathe where it stands, and code can do that to the cover's own pixels: a
smooth bend of the finished plate, so nothing melts, doubles, leaves or loses sharpness, and the last frame flows into the first.

This is not the sliding crop E-090 rules out: no piece is cut out and nothing travels. The subject bends most in its middle and not at
all where it stands, nor behind the words; the plain ground around it stretches by the same few pixels. A rigid thing beside it is held still.

It is used only when the cover's own action names a soft thing first, code finds that thing alone on a plain ground, and it is large
enough to see. A spring, a coil or a cushion is pressed down on its foot, with whatever sits on it, away from the words (E-501). A road
barrier's striped bar turns a few degrees on its post, straight, and covers what is above it (E-574). A thing that floats rocks and dips
whole, with whatever it carries, and the water around it gives way (E-580). poster.py judges the result with every check a bought clip gets, and the Sonnet review looks at it. Anything else, and
any refusal, goes to Seedance as before. A hammock is cloth; a wide ribbon needs 8 px to be seen, and bent that far it still holds its
shape: both had bought clips, one that showed no swing and two that grew over the words (evening-2026-12-27-v2 and -v3, E-714).
"""
import re
import subprocess
from pathlib import Path

PHASE = "18_free_motion"
MODEL = "soft-motion"
CLOTH = r"cloth|fabric|silk|drapes?|curtains?|flags?|banners?|ribbons?|sails?|tarpaulin|hammocks?"
DRAPED = r"tarpaulin|cloth|fabric"      # hangs over a thing and stands on its ground; a flag or a curtain hangs from above
SWAY = r"balloon|trees?|palms?|fronds?|plants?|flowers?|blossoms?|bouquet|spires?|stems?|leaves|branch(?:es)?|reeds?|grass(?:es)?|sapling|bush|crops?|wheat|stalks?|tent|canopy|awnings?|wings?"
HANG = r"chains?|necklaces?|ropes?|garlands?|pendants?|earrings?|tassels?|lanterns?|medals?"      # hangs from above and swings below it (E-733)
PRESS = r"springs?|coils?|cushions?|mattress|trampoline"      # only when it is pressed: a spring that is a season has no coils
PRESSED = r"\b(?:press|compress|squash|squeez|bounc|sink|bob|flex)"
BOOM = r"boom|barrier|toll (?:gate|bar)"      # rigid, but it only turns on its post (E-574)
LIFTED = r"\b(?:sway|swing|lift|rais|ris(?:e|es|ing)\b|tilt|bob|nod)"
AFLOAT = r"\b(?:floats?|floating|afloat)\b(?! (?:down|up|upward|away|off|past|across|an?)\b)|\b(?:on|in) the (?:\w+ )?water\b"      # rigid, but the water round it is soft (E-580)
ROCKED = r"\b(?:rock|bob|tilt|dip|sway)"
RIGID = r"\b(?:collid|crash|knock|hits?\b|break|snap|tear|burst|pops?\b|falls?\b|drops?\b|cut|opens?\b|flies|lifts? off|tak(?:es|ing) off|rises? out)"
SMALL, LARGE = 0.08, 0.55      # share of the picture the subject may take: under it nobody sees it, over it no plain ground is left
FPS, FRAMES = 25, 75           # one breath of 3 s, seamless by construction; slide 1 plays it back to back
STEPS = {"cloth": (3, 4, 5, 6, 7, 8), "sway": (7, 9, 11, 13, 15, 17), "hang": (4, 6, 8, 10, 12, 15, 18, 21), "press": (12, 15, 18, 22, 26, 30), "boom": (2.5, 3, 3.5, 4, 4.5), "float": (1.5, 2, 2.5, 3)}     # bend in pixels of the 270-px picture (a boom and a floating thing turn in degrees), smallest visible one first
CLOSES = 3.0                   # the strip a lifted bar leaves is closed over this many times its height
REACH = 40                     # how far around a floating thing the water gives way, in pixels of the 270-px picture
FOLD = 0.6                     # and how much of a pixel it may give per pixel: more would crease it
PEAK, MEAN = 0.0625, 0.03       # a little over poster.LOOP_PEAK / LOOP_MEAN, so the judged clip never sits on the line
W, H = 270, 338


def on(slug):
    import post_budget
    return post_budget.phase_on(PHASE, slug.split("-cover")[0])


def kind(action):
    """("cloth" | "sway" | "hang" | "press" | "boom" | "float", its word) when the first thing the action moves is soft, floats or is a road barrier, and stays where it stands, else (None, why)"""
    first = re.split(r";|\.|, while | while | as the ", str(action or ""))[0].lower()
    if re.search(RIGID, first):
        return None, "the action is a contact, a fall or a flight"
    found = [(m.start(), k, m[0]) for k, words in (("cloth", CLOTH), ("sway", SWAY)) if (m := re.search(rf"\b(?:{words})\b", first))]
    if re.search(r"\b(?:sway|swing)", first) and (m := re.search(rf"\b(?:{HANG})\b", first)):
        found.append((m.start(), "hang", m[0]))
    if re.search(PRESSED, first) and (m := re.search(rf"\b(?:{PRESS})\b", first)):
        found.append((m.start(), "press", m[0]))
    if re.search(LIFTED, first) and re.search(rf"\b(?:{BOOM})\b", first):
        found.append((re.search(rf"\b(?:{BOOM})\b", first).start(), "boom", "barrier"))
    if re.search(AFLOAT, first) and re.search(ROCKED, first) and not re.search(r"\b(?:air|sky)\b", first) and (not found or "water" in first):      # a balloon that floats and sways is cloth
        named = re.match(r"(?:the |an? )?([a-z' -]+?)(?=,| with\b| slowly\b| gently\b| softly\b| rock| bob| tilt| dip| sway| float| on\b| in\b)", first)
        return "float", named[1] if named else "thing"          # a boat with a sail is the boat
    if not found:
        return None, "the action names nothing soft"
    return min(found)[1:]                          # "the balloon cloth swells" is the balloon


def subject(img, many=False, press=False):
    """mask (270 × 338) of the largest thing that stands out from the plain ground by colour; many: its like-sized companions too; press: cut finely, so a hand beside a ledge is not joined to it"""
    import cv2
    import numpy as np
    lab = cv2.cvtColor(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB).astype(np.float32)
    ground = cv2.GaussianBlur(np.median(lab, axis=1, keepdims=True), (1, 41), 0).reshape(H, 1, 3)
    far = cv2.GaussianBlur(np.linalg.norm((lab - ground) * [.6, 1.4, 1.4], axis=2), (5, 5), 0)
    cut, _ = cv2.threshold(np.clip(far, 0, 255).astype("uint8"), 0, 255, cv2.THRESH_OTSU)
    mask = cv2.morphologyEx((far > max(14, cut)).astype("uint8"), cv2.MORPH_CLOSE, np.ones((3, 3) if press else (7, 7)))
    _, label, stat, _ = cv2.connectedComponentsWithStats(mask)
    order = sorted(range(1, len(stat)), key=lambda i: -stat[i][4])
    if press:                                      # what runs out of the picture is a wall or a ledge beside it
        order = [i for i in order if stat[i][0] > 0 and stat[i][0] + stat[i][2] < W] or order
    if not order:
        return np.zeros((H, W), "uint8")
    keep = [i for i in order if stat[i][4] >= 0.35 * stat[order[0]][4]] if many else order[:1]
    return np.isin(label, keep).astype("uint8")


def bar(img):
    """(mask, (hinge x, 1 when it reaches right of it or -1, its upper edge, its lower edge)) of a road barrier's bar, or (None, why). An edge is (slope, y at x = 0). The bar is two long, nearly parallel edges with four or more changes of stripe and
    hardly any ground between them; it turns on the end that something stands under"""
    import cv2
    import numpy as np
    w, h = 2 * W, 2 * H
    small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
    plain = np.linalg.norm((lab - np.median(lab.reshape(-1, 3), axis=0)) * [.6, 1.4, 1.4], axis=2) < 16
    found = cv2.HoughLinesP(cv2.Canny(small, 60, 160), 1, np.pi / 360, 90, minLineLength=int(.35 * w), maxLineGap=24)
    lines = []                                     # (left x, right x, slope, y at x = 0)
    for x0, y0, x1, y1 in (found.reshape(-1, 4).astype(float) if found is not None else ()):
        x0, y0, x1, y1 = (x0, y0, x1, y1) if x0 < x1 else (x1, y1, x0, y0)
        if x1 - x0 > .3 * w and abs(y1 - y0) < .6 * (x1 - x0):
            slope = (y1 - y0) / (x1 - x0)
            lines.append((x0, x1, slope, y0 - slope * x0))
    lines = sorted(lines, key=lambda q: q[0] - q[1])[:60]
    size, best = 0, None
    for a in lines:
        for b in lines:
            x0, x1 = max(a[0], b[0]), min(a[1], b[1])
            if x1 - x0 < .35 * w or abs(a[2] - b[2]) > .13:
                continue
            xs = np.arange(int(x0), int(x1))
            top, foot = a[2] * xs + a[3], b[2] * xs + b[3]
            if (foot - top).min() < .03 * h or (foot - top).max() > .17 * h or (foot - top).sum() <= size:
                continue
            rows = [np.clip(top + f * (foot - top), 0, h - 1).astype(int) for f in (.2, .35, .65, .8)]
            if np.mean([plain[r, xs] for r in rows]) <= .12 and np.median([stripes(lab[r, xs]) for r in rows]) >= 4:
                size, best = (foot - top).sum(), (a, b)
    if not best:
        return None, "no striped bar stands out in the picture"
    a, b = best
    x0, x1 = min(a[0], b[0]), max(a[1], b[1])
    stands = []
    for left, right in ((x0, x0 + .14 * w), (x1 - .1 * w, x1 + .04 * w)):
        y = int(np.clip(b[2] * (left + right) / 2 + b[3] + 10, 0, h - 2))
        under = plain[y:int(y + .14 * h), int(max(0, left)):int(min(w, right))]
        stands.append(1 - float(under.mean()))
    if abs(stands[0] - stands[1]) < .15:
        return None, "the picture does not show which end of the bar its post holds"
    at_left = stands[0] > stands[1]
    middle = lambda xs: np.clip(((a[2] + b[2]) * xs + a[3] + b[3]) / 2, 0, h - 1).astype(int)  # noqa: E731
    beyond = np.arange(int(max(0, x0 - .2 * w)), int(x0)) if not at_left else np.arange(int(x1), int(min(w, x1 + .2 * w)))
    past = np.arange(int(max(0, x0 - .2 * w)), int(x0)) if at_left else np.arange(int(x1), int(min(w, x1 + .2 * w)))
    if any(len(xs) > .08 * w and stripes(lab[middle(xs), xs]) >= 2 and plain[middle(xs), xs].mean() < .2 for xs in (beyond, past)):
        return None, "only a part of the bar was found"
    if at_left:
        x1 = w - 1 if x1 > .94 * w else x1         # a free end that runs out of the picture
    else:
        x0 = 0 if x0 < .06 * w else x0
    mask = np.zeros((H, W), "uint8")
    cv2.fillPoly(mask, [np.round(np.array([(x, q[2] * x + q[3]) for q, x in ((a, x0), (a, x1), (b, x1), (b, x0))]) / 2).astype(int)], 1)
    if at := second_piece(lab, cv2.resize(mask, (w, h), interpolation=cv2.INTER_NEAREST), a, b):
        return None, f"a second striped piece stands {at} the bar and would be left behind when the bar lifts: paint it out of the picture first"
    return mask, ((x0 if at_left else x1) / 2, 1 if at_left else -1, (a[2], a[3] / 2), (b[2], b[3] / 2))


def second_piece(lab, mask, a, b):
    """"above" or "under" when a piece in the bar's own two stripe colours stands close to it. midday-2026-12-25-v2's cover had a short one
    painted under its barrier: the bar rose, the piece stayed, and the review read it as a broken part (E-584). Rows that run along the
    bar are read at each tenth of its height; both colours side by side, over one place in three rows, make a piece. A post in one of the
    colours is none"""
    import cv2
    import numpy as np
    h, w = lab.shape[:2]
    inside = cv2.erode(mask, np.ones((9, 9), "uint8")) > 0
    if not inside.any():
        return ""
    cv2.setRNGSeed(1)
    colours = cv2.kmeans(lab[inside], 2, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS)[2]
    of = np.zeros((h, w), int)
    for i, c in enumerate(colours, 1):
        of[np.linalg.norm((lab - c) * [.6, 1.4, 1.4], axis=2) < 16] = i
    xs = np.arange(w)
    for side, away in (("under", np.arange(1.1, 2, .1)), ("above", np.arange(-.1, -1, -.1))):
        seen = np.zeros(w, int)
        for off in away:
            ys = ((a[2] + (b[2] - a[2]) * off) * xs + a[3] + (b[3] - a[3]) * off).astype(int)
            row = np.where((ys >= 0) & (ys < h), of[ys.clip(0, h - 1), xs], 0)
            cuts = [0, *(np.flatnonzero(np.diff(row)) + 1), w]
            runs = [(row[s], s, e) for s, e in zip(cuts, cuts[1:]) if row[s] and e - s >= .02 * w]
            here = np.zeros(w, int)
            for (c0, s, e), (c1, s1, e1) in zip(runs, runs[1:]):
                if c0 != c1 and s1 - e <= .012 * w:
                    here[s:e1] = 1
            seen = (seen + 1) * here               # rows in a run that have it at this place
            if seen.max() >= 3:
                return side
    return ""


def stripes(line):
    """how often a row of LAB pixels changes from one stripe colour to the other"""
    import cv2
    import numpy as np
    line = cv2.blur(line[None], (5, 1))[0]
    line = line - line.mean(0)
    axis = line[np.linalg.norm(line, axis=1).argmax()]
    side = line @ (axis / max(1e-3, float(np.linalg.norm(axis))))
    side = np.sign(side[abs(side) > 12])
    return int((np.diff(side) != 0).sum())


def afloat(img, poster):
    """(mask of the one thing that floats with all it carries and holds, 0…1 weight: 1 on it, falling to 0 in the water around it, at the words and at
    the picture's sides), or (None, why)"""
    import cv2
    import numpy as np
    lab = cv2.cvtColor(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB).astype(np.float32)
    far = cv2.GaussianBlur(np.linalg.norm((lab - np.median(lab.reshape(-1, 3), axis=0)) * [.6, 1.4, 1.4], axis=2), (5, 5), 0)
    cut, _ = cv2.threshold(np.clip(far, 0, 255).astype("uint8"), 0, 255, cv2.THRESH_OTSU)
    stands_out = cv2.morphologyEx((far > max(14, cut)).astype("uint8"), cv2.MORPH_CLOSE, np.ones((5, 5)))
    _, label, stat, _ = cv2.connectedComponentsWithStats(stands_out)
    if len(stat) < 2:
        return None, "nothing stands out from the water"
    main = 1 + int(stat[1:, 4].argmax())
    mask = np.zeros((H, W), "uint8")
    cv2.fillConvexPoly(mask, cv2.convexHull(cv2.findNonZero((label == main).astype("uint8"))), 1)      # the water inside a ring goes with it
    if mask[0].any() or mask[-1].any() or mask[:, 0].any() or mask[:, -1].any():
        return None, "what floats runs out of the picture"
    out = cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5)
    if ((stands_out > 0) & (mask == 0) & (out < REACH)).sum() > .02 * mask.sum():
        return None, "something else stands in the water beside it"
    still = (under_words(img, poster) == 0).astype("uint8")
    still[[0, -1]] = still[:, [0, -1]] = 1
    room = np.minimum(cv2.distanceTransform(1 - still, cv2.DIST_L2, 5), np.maximum(0, REACH - out))
    return mask, ease(room / np.maximum(room + out, 1e-3)) * (1 - still)


def held(img, mask, ramp=22):
    """0…1 weight that is 0 on the hard-edged things beside the subject, so a pedestal never bends with the cloth it holds"""
    import cv2
    import numpy as np
    grey = cv2.cvtColor(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    edge = np.hypot(cv2.Sobel(grey, cv2.CV_32F, 1, 0), cv2.Sobel(grey, cv2.CV_32F, 0, 1))
    things = ((edge > 45) * (1 - cv2.dilate(mask, np.ones((5, 5))))).astype("uint8")
    things = cv2.morphologyEx(cv2.morphologyEx(things, cv2.MORPH_CLOSE, np.ones((11, 11))), cv2.MORPH_OPEN, np.ones((5, 5)))
    if not things.any():
        return np.ones((H, W), np.float32)
    far = np.clip((cv2.distanceTransform(1 - things, cv2.DIST_L2, 5) - (2 if ramp > 9 else 0)) / ramp, 0, 1).astype(np.float32)
    return far * far * (3 - 2 * far)


def below(hold, reach=max(STEPS["press"])):
    """what hangs over a pressed subject's ground is held a little further down too, or its edge would be drawn down with the ground"""
    import cv2
    import numpy as np
    return cv2.erode(hold, np.ones((reach + 1, 1)), anchor=(0, reach))


def ease(x):
    import numpy as np
    x = np.clip(x, 0, 1).astype(np.float32)
    return x * x * (3 - 2 * x)


def under_words(img, poster):
    """0…1 weight that is 0 behind the words and their boxes and grows back over 40 px, so what reaches up behind them never moves
    there. The lupins of midday-2026-12-20-v2 stood behind the dek's box: 23 % of a bought clip's motion was under it, in every cut
    (E-319). poster: the finished cover with its words on, or None"""
    import cv2
    import numpy as np
    if poster is None:
        return np.ones((H, W), np.float32)
    full = cv2.resize(poster, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA)
    typed = (cv2.absdiff(full, img).max(2) > 10).astype("uint8") * 255
    typed = (cv2.resize(typed, (W, H), interpolation=cv2.INTER_AREA) > 60).astype("uint8")
    typed = cv2.morphologyEx(typed, cv2.MORPH_CLOSE, np.ones((9, 9)))
    return ease(cv2.distanceTransform(1 - typed, cv2.DIST_L2, 5) / 40) if typed.any() else np.ones((H, W), np.float32)


def from_edge(mask):
    """0…1 weight that is 0 at the picture's sides when the subject runs out of them: an arm that holds the flowers stays put there.
    Rows that reach both sides are a strip of ground caught in the cut-out, no arm: it held the whole wing cover still
    (evening-2026-12-21-v3, E-397)"""
    import numpy as np
    left, right = mask[:, :2].any(1), mask[:, -2:].any(1)
    if not (left ^ right).any() or (left & right).any() and (left ^ right).sum() <= (left & right).sum():
        return np.ones((H, W), np.float32)
    x = np.arange(W)
    return np.repeat(ease(np.minimum(x, W - 1 - x) / (W * .35))[None, :], H, 0)


def bend(how, mask, hold, t, amp):
    """the displacement (dx, dy) at phase t of the loop, zero at t = 0: a wave that runs along the cloth, or a sway and a breath from
    the foot up"""
    import cv2
    import numpy as np
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ys, xs = np.nonzero(mask)
    cx, cy, a = xs.mean(), ys.mean(), 2 * np.pi * t
    soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((9, 9))).astype(np.float32), (0, 0), 6) * hold
    if how == "cloth":
        spread, axes = np.linalg.eigh(np.cov(np.stack([xs - cx, ys - cy])))
        ax = axes[:, 1]
        s, long = (xx - cx) * ax[0] + (yy - cy) * ax[1], max(40.0, 4 * np.sqrt(spread[1]))
        wave = lambda b: (np.sin(2 * np.pi * s / (long * .55) - b) * .8 + np.sin(2 * np.pi * s / (long * .31) - 2 * b + 1.3) * .35)  # noqa: E731
        w = amp * (wave(a) - wave(0)) * soft
        return -ax[1] * w, ax[0] * w
    foot, top, size = ys.max(), ys.min(), np.sqrt(len(xs))
    up, breath = np.clip((foot - yy) / max(1, foot - top), 0, 1), (1 - np.cos(a)) / 2
    if how == "press":                              # down on its foot and back, what sits on it goes with it: never up, where the words are
        soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((21, 21))).astype(np.float32), (0, 0), 4) * hold
        down = .7 * (1 - abs(2 * t - 1)) + .3 * breath                      # it hardly rests at either end
        return np.zeros((H, W), np.float32), amp * up * down * soft
    if how == "float":                              # it rocks about its middle and dips once a round: never at rest, back where it began
        turn = np.radians(amp) * (1.4 / np.pi * np.arcsin(np.clip(np.sin(a), -1, 1)) + .3 * np.sin(a))
        dx, dy = xx - cx, yy - cy
        return ((np.cos(turn) - 1) * dx - np.sin(turn) * dy) * hold, (np.sin(turn) * dx + (np.cos(turn) - 1) * dy + amp * breath) * hold
    if how == "hang":                               # like a slow pendulum: what it hangs from stays, its lowest part goes furthest, both ways
        low = np.clip(((yy - top) / max(1, foot - top) - .3) / .7, 0, 1) ** .8
        swing = 1.4 / np.pi * np.arcsin(np.clip(np.sin(a), -1, 1)) + .3 * np.sin(a)      # it hardly rests at either end
        return amp * low * swing * soft, np.zeros((H, W), np.float32)
    ripple = lambda b: np.sin(5.65 * (yy - cy) / size - b)  # noqa: E731
    dx = up * (amp * 1.1 * np.sin(a) + (xx - cx) * .015 * amp * breath + amp * .35 * (ripple(a) - ripple(0)))
    return dx * soft, (yy - foot) * .006 * amp * breath * soft


def lift(edges, xx, yy, turn):
    """for a picture of any size, how far below each of its points the pixel shown there stands: the bar's free end is up by turn (a tangent), the bar
    stays straight, what is above it is covered, and what shows just under it is drawn up a little to close the strip it leaves. Nothing else moves"""
    import numpy as np
    hinge, side, top, foot = edges
    up = turn * np.maximum(0, (xx - hinge) * side)
    high, low = top[0] * xx + top[1] - .9, foot[0] * xx + foot[1] + .9            # its outline goes with it
    under = np.clip(1 - (yy - low + up) / np.maximum(CLOSES * up, .01), 0, 1)      # 1 at the bar's lower edge, 0 where the ground rests again
    return np.where(yy <= low - up, np.where(yy >= high - up, up, 0), up * under * under).astype(np.float32)


def frames(img, how, mask, hold, amp, size=None, count=FRAMES):
    """the loop's frames, bent from the plate itself (never from the frame before, so nothing softens)"""
    import cv2
    import numpy as np
    h, w = img.shape[:2]
    if size:
        w, h = size
        img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(count):
        if how == "boom":
            t = k / count
            turn = np.tan(np.radians(amp)) * (.7 * (1 - abs(2 * t - 1)) + .15 * (1 - np.cos(2 * np.pi * t)))
            yield cv2.remap(img, xx, yy + lift(hold, xx * W / w, yy * H / h, turn) * h / H, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            continue
        dx, dy = (cv2.resize(v.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for v in bend(how, mask, hold, k / count, amp))
        yield cv2.remap(img, xx - dx * w / W, yy - dy * h / H, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def make(plate, action, out, again=None):
    """write the loop of the plate → {"action": what it shows, "seconds": …} or {"why": why this cover needs a bought clip}.
    out None: only say whether it can be made"""
    import cv2
    import numpy as np
    import poster
    how, word = kind(action)
    if not how:
        return {"why": word}
    how = again or how
    img = cv2.imread(str(plate))
    beside = Path(plate).parent / "poster.png"
    page = cv2.imread(str(beside)) if beside.is_file() else None
    words = under_words(img, page)
    mask, edges = bar(img) if how == "boom" else afloat(img, page) if how == "float" else (subject(img, many=how == "cloth", press=how == "press"), None)
    if mask is None:
        return {"why": edges}
    share = float(mask.mean())
    if how != "boom" and not SMALL <= share <= LARGE:
        return {"why": f"the {word} takes {share:.0%} of the picture, wanted {SMALL:.0%} to {LARGE:.0%}"}
    hold = edges if how in ("boom", "float") else below(held(img, mask, 3)) if how == "press" else words * (held(img, mask) if how == "cloth" else from_edge(mask))
    for amp in STEPS[how]:
        small = list(frames(img, how, mask, hold, amp, size=(216, 270)))
        grey = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in small]
        peak, mean = poster.loop_motion(small if how == "hang" else grey)          # gold on leaf green moves in colour, hardly in grey (E-500)
        if peak >= PEAK and mean >= MEAN and (how not in ("press", "boom", "float") or poster.loop_alive(grey) >= 0.9):
            break
    else:
        if how == "cloth" and re.fullmatch(DRAPED, word):       # a sheet pulled tight over a thing shows no ripple; it swells from the ground (E-556)
            return make(plate, action, out, "sway")
        return {"why": f"the {word} would have to bend too far to be seen (peak {peak:.1%})"}
    if how == "boom":                               # it rises, and words stand still: a bar that would pass behind them is not lifted
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        above = yy < edges[2][0] * xx + edges[2][1]
        if (above & (lift(edges, xx, yy, np.tan(np.radians(amp))) > 0) & (words == 0)).any():
            return {"why": f"the {word} would rise behind the words"}
    if how == "float":
        if (hold[mask > 0] < .99).any():
            return {"why": f"the {word} would rock behind the words"}
        crease = max(abs(np.gradient(v, axis=k)).max() for t in (.25, .5, .75) for v in bend(how, mask, hold, t, amp) for k in (0, 1))
        if crease > FOLD:
            return {"why": f"the {word} has too little water around it to rock in"}
    band = poster.loop_band_slide(grey)
    if poster.loop_alive(grey) < 0.9 or poster.loop_is_push_in(grey) or band[0] >= 0.35:
        return {"why": f"the {word}'s movement does not read as its own"}
    if out is None:
        return {"action": word}
    h, w = img.shape[:2]
    out.parent.mkdir(parents=True, exist_ok=True)
    with subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv444p", str(out)],
                          stdin=subprocess.PIPE) as p:
        for f in frames(img, how, mask, hold, amp):
            p.stdin.write(f.tobytes())
        p.stdin.close()
    if p.returncode:
        return {"why": "ffmpeg could not write the free loop"}
    many = word.endswith("s") and word != "canvas"
    if how == "boom":
        return {"action": "The barrier's bar lifts a few degrees on its post and settles back, in one steady repeating swing; everything else stays still.",
                "seconds": FRAMES / FPS, "bend": amp, "peak": round(peak, 3), "returns": True}
    if how == "float":
        return {"action": f"The {word} rocks a few degrees where it floats and dips a little, with everything it carries, in one steady repeating movement; "
                          "the water close around it gives way and everything else stays still.", "seconds": FRAMES / FPS, "bend": amp, "peak": round(peak, 3), "returns": False}
    if how == "hang":
        return {"action": f"The {word} {'sway' if word.endswith('s') else 'sways'} a few degrees to each side below where {'they hang' if word.endswith('s') else 'it hangs'}, in one steady "
                          "repeating movement; what holds it and everything else stays still.", "seconds": FRAMES / FPS, "bend": amp, "peak": round(peak, 3), "returns": False}
    does = ("press down on their foot and rise back" if many else "presses down on its foot and rises back") if how == "press" else (
        ("ripple softly along their folds" if how == "cloth" else "sway and swell gently from their foot") if many
        else "ripples softly along its folds" if how == "cloth" else "sways and swells gently from its foot")
    rest = "what holds it follows a little, everything else" if hold[:, 0].max() == 0 else "everything else"
    return {"action": f"The {word} {does} where {'they stand' if many else 'it stands'}, in one steady repeating breath; {rest} stays still.",
            "seconds": FRAMES / FPS, "bend": amp, "peak": round(peak, 3), "returns": how == "press"}


def possible(pdir, action):
    """can code move this cover's subject at all? About two seconds, nothing written. Without a saved plate only the action's words can
    tell (test 56, 2026-12-25: a ribbon was promised a free loop code could not make, and the repair round was spent on it, E-311)"""
    plate = Path(pdir) / "loop-plate.png"
    if not kind(action)[0]:
        return False
    return not plate.is_file() or bool(make(plate, action, None).get("action"))
