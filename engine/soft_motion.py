"""engine/soft_motion.py — a soft cover subject moves for free (Archit, 2026-12-23: picture and video spend must fall, not move from one
provider to another; switch economics.budget.phase_slugs "18_free_motion").

On 22 and 23 December seven cover clips cost $0.62 and one is in use: takes too small to see, a balloon that flew through the words,
chips that melted. Cloth, a balloon or a tree only has to breathe where it stands, and code can do that to the cover's own pixels: a
smooth bend of the finished plate, so nothing melts, doubles, leaves or loses sharpness, and the last frame flows into the first.

This is not the sliding crop E-090 rules out: no piece is cut out and nothing travels. The subject bends most in its middle and not at
all where it stands, nor behind the words; the plain ground around it stretches by the same few pixels. A rigid thing beside it is held still.

It is used only when the cover's own action names a soft thing first, code finds that thing alone on a plain ground, and it is large
enough to see. A spring, a coil or a cushion is pressed down on its foot, with whatever sits on it, away from the words (E-501). poster.py judges the result with every check a bought clip gets, and the Sonnet review looks at it. Anything else, and
any refusal, goes to Seedance as before.
"""
import re
import subprocess
from pathlib import Path

PHASE = "18_free_motion"
MODEL = "soft-motion"
CLOTH = r"cloth|fabric|silk|drapes?|curtains?|flags?|banners?|ribbons?|sails?|tarpaulin"
AWNING = r"awnings?|marquees?|parasols?|umbrellas?"            # cloth on a frame, with people and goods under it that stay still
SWAY = r"balloon|trees?|plants?|flowers?|blossoms?|bouquet|spires?|stems?|leaves|branch(?:es)?|reeds?|grass(?:es)?|sapling|bush|crops?|wheat|stalks?|tent|canopy|wings?"
PRESS = r"springs?|coils?|cushions?|mattress|trampoline"      # only when it is pressed: a spring that is a season has no coils
PRESSED = r"\b(?:press|compress|squash|squeez|bounc|sink|bob|flex)"
RIGID = r"\b(?:collid|crash|knock|hits?\b|break|snap|tear|burst|pops?\b|falls?\b|drops?\b|cut|opens?\b|flies|lifts? off|tak(?:es|ing) off|rises? out)"
SMALL, LARGE = 0.08, 0.55      # share of the picture the subject may take: under it nobody sees it, over it no plain ground is left
FPS, FRAMES = 25, 75           # one breath of 3 s, seamless by construction; slide 1 plays it back to back
STEPS = {"cloth": (3, 4, 5), "awning": (4, 5, 6, 7, 8, 9, 10), "sway": (7, 9, 11, 13, 15, 17), "press": (12, 15, 18, 22, 26, 30)}     # bend in pixels of the 270-px picture, smallest visible one first
PEAK, MEAN = 0.0625, 0.03       # a little over poster.LOOP_PEAK / LOOP_MEAN, so the judged clip never sits on the line
W, H = 270, 338


def on(slug):
    import post_budget
    return post_budget.phase_on(PHASE, slug.split("-cover")[0])


def kind(action):
    """("cloth" | "sway" | "press", its word) when the first thing the action moves is soft and stays where it stands, else (None, why)"""
    first = re.split(r";|\.|, while | while | as the ", str(action or ""))[0].lower()
    if re.search(RIGID, first):
        return None, "the action is a contact, a fall or a flight"
    found = [(m.start(), k, m[0]) for k, words in (("cloth", CLOTH), ("awning", AWNING), ("sway", SWAY)) if (m := re.search(rf"\b(?:{words})\b", first))]
    if re.search(PRESSED, first) and (m := re.search(rf"\b(?:{PRESS})\b", first)):
        found.append((m.start(), "press", m[0]))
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
    if how == "awning":                             # fixed along its top, its lower edge only ever drops below where it hangs and comes back
        top, foot, long = ys.min(), ys.max(), max(40.0, np.ptp(xs))
        down, inside = ease((yy - top) / max(1, .5 * (foot - top))), ease((cv2.distanceTransform(mask, cv2.DIST_L2, 5) - 3) / 24)       # its hem and sides keep their shape
        wave = lambda b: np.sin(2 * np.pi * xx / (long * 1.1) - b)  # noqa: E731
        return (amp * (wave(a) - wave(0)) * down * inside * hold,           # never so far that a stripe folds over the next (test_soft_motion)
                amp * .4 * (1 - np.cos(a)) / 2 * (1 + .6 * wave(a)) * down * hold)
    foot, top, size = ys.max(), ys.min(), np.sqrt(len(xs))
    up, breath = np.clip((foot - yy) / max(1, foot - top), 0, 1), (1 - np.cos(a)) / 2
    if how == "press":                              # down on its foot and back, what sits on it goes with it: never up, where the words are
        soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((21, 21))).astype(np.float32), (0, 0), 4) * hold
        down = .7 * (1 - abs(2 * t - 1)) + .3 * breath                      # it hardly rests at either end
        return np.zeros((H, W), np.float32), amp * up * down * soft
    ripple = lambda b: np.sin(5.65 * (yy - cy) / size - b)  # noqa: E731
    dx = up * (amp * 1.1 * np.sin(a) + (xx - cx) * .015 * amp * breath + amp * .35 * (ripple(a) - ripple(0)))
    return dx * soft, (yy - foot) * .006 * amp * breath * soft


def roof(img, mask):
    """the cloth of a stall or a held umbrella, without the posts, people and goods under it: in every column the run of the cloth's own
    colours down from its top, the colours taken from its upper half. Any size; the mask of midday-2026-12-26-v5 held the seller and his
    parcels too (E-553)"""
    import cv2
    import numpy as np
    h, w = img.shape[:2]
    solid = np.array([max(map(len, "".join(map(str, row)).split("0"))) for row in mask])      # the longest unbroken run of each row
    if not solid.any():
        return np.zeros((h, w), "uint8")
    top = int(np.argmax(solid > 0))
    under = next((y for y in range(int(np.argmax(solid)), H) if solid[y] < .6 * solid.max()), H)
    big = cv2.resize(mask, (w, h), interpolation=cv2.INTER_NEAREST)
    big[int(under * h / H):] = 0
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    body = cv2.erode(mask, np.ones((7, 7), "uint8"))
    body[(top + under) // 2:] = 0
    seen = cv2.resize(lab, (W, H), interpolation=cv2.INTER_AREA)[body > 0]
    if len(seen) < 200:
        return np.zeros((h, w), "uint8")
    cv2.setRNGSeed(1)
    _, label, tone = cv2.kmeans(seen, 4, None, (3, 20, 1.0), 2, cv2.KMEANS_PP_CENTERS)
    ground = np.median(lab[: max(1, int(top * h / H) - 4)].reshape(-1, 3), axis=0) if top > 3 else np.full(3, -999.0)
    tone = tone[(np.bincount(label.ravel(), minlength=4) >= .06 * len(seen)) & (np.linalg.norm((tone - ground) * [.6, 1, 1], axis=1) > 20)]
    if not len(tone):
        return np.zeros((h, w), "uint8")
    off = lambda c: np.linalg.norm((lab - c) * [.6, 1, 1], axis=2)  # noqa: E731
    near = np.min([off(c) for c in tone], axis=0)
    cloth = ((near < 34) & (near < off(ground)) & (big > 0)).astype("uint8")
    cloth = cv2.morphologyEx(cloth, cv2.MORPH_CLOSE, np.ones((9, 9), "uint8"))
    first = np.argmax(cloth > 0, axis=0)
    gone = (cloth == 0) & (np.arange(h)[:, None] > first)
    last = np.where(gone.any(0), np.argmax(gone, axis=0), h)
    rows = np.arange(h)[:, None]
    cloth = ((rows >= first) & (rows < last) & (cloth.any(0))).astype("uint8")
    _, label, stat, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(cloth, cv2.MORPH_OPEN, np.ones((7, 7), "uint8")))
    return (label == 1 + int(np.argmax(stat[1:, 4]))).astype("uint8") if len(stat) > 1 else np.zeros((h, w), "uint8")


def frames(img, how, mask, hold, amp, size=None, count=FRAMES, cloth=None):
    """the loop's frames, bent from the plate itself (never from the frame before, so nothing softens). cloth: this part alone moves, laid
    over the untouched picture, so a face right under an awning's edge is covered a little, never bent"""
    import cv2
    import numpy as np
    h, w = img.shape[:2]
    if size:
        w, h = size
        img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    if cloth is not None:
        cloth = cv2.resize(cloth.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
        cloth = cv2.GaussianBlur(cloth, (0, 0), 1.2 * w / 1080)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(count):
        dx, dy = (cv2.resize(v.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for v in bend(how, mask, hold, k / count, amp))
        at = xx - dx * w / W, yy - dy * h / H
        moved = cv2.remap(img, *at, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if cloth is not None:
            over = cv2.remap(cloth, *at, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]
            moved = np.clip(img * (1 - over) + moved * over + .5, 0, 255).astype("uint8")
        yield moved


def make(plate, action, out):
    """write the loop of the plate → {"action": what it shows, "seconds": …} or {"why": why this cover needs a bought clip}.
    out None: only say whether it can be made."""
    import cv2
    import numpy as np
    import poster
    how, word = kind(action)
    if not how:
        return {"why": word}
    img = cv2.imread(str(plate))
    beside = Path(plate).parent / "poster.png"
    words = under_words(img, cv2.imread(str(beside)) if beside.is_file() else None)
    mask = subject(img, many=how == "cloth", press=how == "press")
    cloth = None
    if how == "awning":
        cloth = roof(img, mask)
        mask = (cv2.resize(cloth.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) > .5).astype("uint8")
    share = float(mask.mean())
    if not SMALL <= share <= LARGE:
        return {"why": f"the {word} takes {share:.0%} of the picture, wanted {SMALL:.0%} to {LARGE:.0%}"}
    hold = below(held(img, mask, 3)) if how == "press" else words * (held(img, mask) if how == "cloth" else from_edge(mask) if how == "sway" else 1)
    for amp in STEPS[how]:
        grey = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames(img, how, mask, hold, amp, size=(216, 270), cloth=cloth)]
        peak, mean = poster.loop_motion(grey)
        if peak >= PEAK and mean >= MEAN and (how != "press" or poster.loop_alive(grey) >= 0.9):
            break
    else:
        return {"why": f"the {word} would have to bend too far to be seen (peak {peak:.1%})"}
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
        for f in frames(img, how, mask, hold, amp, cloth=cloth):
            p.stdin.write(f.tobytes())
        p.stdin.close()
    if p.returncode:
        return {"why": "ffmpeg could not write the free loop"}
    many = word.endswith("s") and word != "canvas"
    does = {"cloth": ("ripples softly along its folds", "ripple softly along their folds"),
            "awning": ("billows softly in the air, its lower edge stirring", "billow softly in the air, their lower edges stirring"),
            "sway": ("sways and swells gently from its foot", "sway and swell gently from their foot"),
            "press": ("presses down on its foot and rises back", "press down on their foot and rise back")}[how][many]
    rest = "what holds it follows a little, everything else" if hold[:, 0].max() == 0 else "everything else"
    return {"action": f"The {word} {does} where {'they stand' if many else 'it stands'}, in one steady repeating breath; {rest} stays still.",
            "seconds": FRAMES / FPS, "bend": amp, "peak": round(peak, 3), "returns": how in ("press", "awning")}


def possible(pdir, action):
    """can code move this cover's subject at all? About two seconds, nothing written. Without a saved plate only the action's words can
    tell (test 56, 2026-12-25: a ribbon was promised a free loop code could not make, and the repair round was spent on it, E-311)"""
    plate = Path(pdir) / "loop-plate.png"
    if not kind(action)[0]:
        return False
    return not plate.is_file() or bool(make(plate, action, None).get("action"))
