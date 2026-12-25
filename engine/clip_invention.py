"""engine/clip_invention.py <poster dir> … — what a bought cover clip shows that its approved picture never had: lettering or scenery.

Free and deterministic, no model call. It reports and stops nothing (E-337): the motion checks in poster.py judge how much moves and
where; this names what is there. The take as bought (assets/seedance/loop.mp4) is compared with the picture it was bought for
(loop-plate.png), both without our words: the finished loop.mp4 carries our headline, which hides the picture and reads as lettering.

Scenery: the share of a frame in colours the picture has nowhere (within about 15 Lab units), or drawn on where the picture left the
ground empty. A moving subject brings its own colours and stays near its own edges, so neither is motion.
Lettering: a word of five letters or more, not in the picture, read alike in the same place in two of the frames looked at; a texture
is read as a different word each time.

Design from Account 2's finding A2-20261225-a-bought-cover-clip-can-invent-lettering-and-scenery-that-no, written here anew.
Limits set on the 35 saved takes of 25 Dec: the invented meadow 29 % new colour and 28 % new drawing; every other take at most 5.4 %
and 14 %. It misses scenery in the picture's own colours, short words and lettering seen in one frame only.
"""
import os
import re
import shutil
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

import cv2
import numpy as np

SMALL = (216, 270)              # scenery is judged at a fifth of the size
LOOKS = 8
NEW_COLOUR, NEW_DRAWING = 0.08, 0.20
WORD = 5
LETTER = re.compile(r"[^\W\d_]")


def frames(clip, n=LOOKS, size=(1080, 1350)):
    """n RGB frames spread evenly over the clip, picked and scaled by ffmpeg (OpenCV's seek lands on a key frame, and its upscale blurs
    lettering past reading)"""
    count = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets",
                            "-of", "csv=p=0", str(clip)], capture_output=True, text=True, check=True).stdout.strip().strip(",")
    total = int(count or 1)
    pick = "+".join(rf"eq(n\,{i})" for i in sorted({round(k * (total - 1) / max(n - 1, 1)) for k in range(n)}))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"select='{pick}',scale={size[0]}:{size[1]}", "-fps_mode",
                          "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return list(np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3))


def _bins(rgb):
    """Lab colour in steps of 6, as indices into a 24×60×60 table"""
    q = (cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB) / 6).round().astype(int)
    return q[..., 0].clip(0, 23), (q[..., 1] + 30).clip(0, 59), (q[..., 2] + 30).clip(0, 59)


def _edges(rgb):
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (0, 0), 1)
    return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > 60


def scenery(still, shots):
    """(largest share of a frame in colours the still has nowhere, largest share drawn where the still was empty)"""
    s = cv2.resize(still, SMALL, interpolation=cv2.INTER_AREA)
    have = np.zeros((24, 60, 60), bool)
    have[_bins(s)] = True
    known = np.zeros_like(have)
    for d in np.argwhere(np.ones((5, 5, 5))) - 2:                   # within 2.5 steps (15 Lab units) of a colour the still has
        if (d * d).sum() <= 6.25:
            known |= np.roll(have, tuple(d), (0, 1, 2))
    empty = cv2.dilate(_edges(s).astype(np.uint8), np.ones((25, 25), np.uint8)) == 0
    colour = drawn = 0.0
    for x in shots:
        f = cv2.resize(x, SMALL, interpolation=cv2.INTER_AREA)
        new = cv2.morphologyEx((~known[_bins(f)]).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        colour = max(colour, float(new.mean()))
        drawn = max(drawn, float((cv2.dilate(_edges(f).astype(np.uint8), np.ones((5, 5), np.uint8)) & empty).mean()))
    return colour, drawn


def _words(rgb):
    import pytesseract
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    d = pytesseract.image_to_data(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), config="--psm 11", output_type=pytesseract.Output.DICT)
    return [(t.strip(), (x, y, x + w, y + h)) for t, c, x, y, w, h in
            zip(d["text"], d["conf"], d["left"], d["top"], d["width"], d["height"]) if float(c) >= 30 and len(LETTER.findall(t)) >= WORD]


def _meet(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def lettering(still, shots):
    """words not in the still that stand in the same place, read alike, in two frames"""
    had, seen, out = _words(still), [_words(x) for x in shots], []
    for i, now in enumerate(seen):
        for t, box in now:
            if t in out or any(_meet(box, b) or t.lower() == h.lower() for h, b in had):
                continue
            if any(_meet(box, b) and SequenceMatcher(None, t.lower(), u.lower()).ratio() >= 0.6 for later in seen[i + 1:] for u, b in later):
                out.append(t)
    return out


def look(still_png, clip):
    still = cv2.resize(cv2.cvtColor(cv2.imread(str(still_png)), cv2.COLOR_BGR2RGB), (1080, 1350), interpolation=cv2.INTER_AREA)
    shots = frames(clip)
    colour, drawn = scenery(still, shots)
    told = lettering(still, shots) if shutil.which("tesseract") else None      # no OCR on this machine: lettering unread, said so
    say = [f"lettering the picture never had: {', '.join(told)}"] if told else ["lettering not read (no tesseract here)"] if told is None else []
    if colour >= NEW_COLOUR or drawn >= NEW_DRAWING:
        say.append(f"scenery the picture never had: {colour:.0%} of the frame in new colours, {drawn:.0%} newly drawn on")
    return {"lettering": told, "new_colour": round(colour, 3), "new_drawing": round(drawn, 3), "invents": say}


NUMBER = re.compile(r"\d[\d,.]{2,}")


def picture_text(png):
    """lettering a bought slide picture holds: words of four letters or more and figures of three digits or more, read with
    confidence. The picture order asks for none; a picture meant to show a real document is the caller's to skip. None = no OCR here.
    Account 2 (A2-20261225-bought-slide-pictures-can-hold-invented-words-and-prices): "NIFTY 50 22,478.65" in a post that said 25,660.25."""
    if not shutil.which("tesseract"):
        return None
    import pytesseract
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    rgb = cv2.cvtColor(cv2.imread(str(png)), cv2.COLOR_BGR2RGB)
    d = pytesseract.image_to_data(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), config="--psm 11", output_type=pytesseract.Output.DICT)
    got = [t.strip() for t, c in zip(d["text"], d["conf"])
           if float(c) >= 60 and (len(LETTER.findall(t)) >= 4 and re.fullmatch(r"[\W_]*[^\W\d_]+[\W_]*", t.strip()) or NUMBER.search(t))]
    # one short reading is texture as often as not ("Gate", "344"); two readings, a long word or a price-like figure is lettering
    sure = len(got) >= 2 or any(len(LETTER.findall(t)) >= 6 or re.search(r"\d[,.]\d", t) for t in got)
    return got if sure else []


def of_poster(d):
    """the bought take of a poster folder judged against its picture, or None when there is no bought take"""
    d = Path(d)
    still, clip = d / "loop-plate.png", d / "assets/seedance/loop.mp4"
    return look(still, clip) if still.is_file() and clip.is_file() else None


if __name__ == "__main__":
    for d in sys.argv[1:] or sys.exit(__doc__):
        got = of_poster(d)
        print(f"{Path(d).name}: " + ("no bought take" if got is None else
              f"{'; '.join(got['invents']) or 'nothing invented'} (colour {got['new_colour']}, drawing {got['new_drawing']})"))
