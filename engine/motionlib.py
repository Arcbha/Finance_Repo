"""engine/motionlib.py — shared measurements for the pacing and transitions checks (pure numpy + OpenCV).

tile_diffs(video)      per-frame change in a grid of ≈24 px tiles (360 px wide analysis), so one moving element can be
                       followed without the rest of the frame drowning it out
motion_at(...)         the motion segment around a moment: where the change starts and settles, its velocity profile
fit_curve(progress)    best cubic-bezier for a progress curve (0→1 over normalised time) + the nearest named curve
classify(...)          cut · linear · ease-out · ease-in · ease-in-out · overshoot (a settle bump after the main move)

Velocity comes from frame differences (an activity curve, as reanimate's compare.ts uses): independent of colour,
copy and aspect, so a reel and a reference can be compared move for move.
"""
import functools, math
from pathlib import Path

import cv2
import numpy as np

AN_W, TILE = 360, 24
NAMED = {                                  # CSS / easings.net names; the engine's eOut = cubic-out, eIO = cubic-in-out
    "linear": (0, 0, 1, 1), "ease": (.25, .1, .25, 1), "ease-in": (.42, 0, 1, 1), "ease-out": (0, 0, .58, 1),
    "ease-in-out": (.42, 0, .58, 1), "cubic-out (E.eOut)": (.33, 1, .68, 1), "cubic-in-out (E.eIO)": (.65, 0, .35, 1),
    "quart-out": (.25, 1, .5, 1), "expo-out": (.16, 1, .3, 1), "expo-in-out": (.87, 0, .13, 1), "sine-in-out": (.37, 0, .63, 1),
    "quad-out": (.5, 1, .89, 1), "cubic-in": (.32, 0, .67, 0), "expo-in (E.eExpIn)": (.7, 0, .84, 0),
}
XG = np.linspace(0, 1, 101)


# ---------------------------------------------------------------- frames
def tile_diffs(path, max_s=240):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w0, h0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    ah = int(round(h0 * AN_W / w0))
    gw, gh = AN_W // TILE, max(1, ah // TILE)
    prev, out = None, []
    for _ in range(int(max_s * fps)):
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, (AN_W, ah), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.int16)
        if prev is not None:
            d = np.abs(g - prev).astype(np.float32)
            out.append(cv2.resize(d[:gh * TILE, :gw * TILE], (gw, gh), interpolation=cv2.INTER_AREA))
        prev = g
    cap.release()
    if len(out) < 3:
        raise RuntimeError(f"{path}: too short to measure")
    return fps, np.stack(out)            # (frames-1, gh, gw); diff i is between frame i and i+1


# ---------------------------------------------------------------- curves
def bez_y(params, xs=XG, n=256):
    x1, y1, x2, y2 = params
    s = np.linspace(0, 1, n)
    bx = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s ** 2 * x2 + s ** 3
    by = 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s ** 2 * y2 + s ** 3
    return np.interp(xs, bx, by)


@functools.lru_cache(maxsize=1)
def _table():
    g = np.round(np.arange(0, 1.0001, 0.1), 2)
    P = np.array([(a, b, c, d) for a in g for b in g for c in g for d in g])
    return P, np.stack([bez_y(p) for p in P])


def fit_curve(progress):
    """progress: samples of 0→1 over normalised time → (x1,y1,x2,y2), rmse, nearest named curve, its rmse"""
    p = np.interp(XG, np.linspace(0, 1, len(progress)), progress)
    P, Y = _table()
    err = np.sqrt(((Y - p) ** 2).mean(axis=1))
    best = P[int(err.argmin())]
    fine = np.arange(-0.05, 0.0501, 0.025)
    cands = [np.clip(best + np.array([a, b, c, d]), 0, 1) for a in fine for b in fine for c in fine for d in fine]
    errs = [math.sqrt(((bez_y(c) - p) ** 2).mean()) for c in cands]
    k = int(np.argmin(errs))
    bz = tuple(round(float(v), 3) for v in cands[k])
    named = min(NAMED, key=lambda n: ((bez_y(NAMED[n]) - p) ** 2).mean())
    return bz, round(errs[k], 4), named, round(math.sqrt(((bez_y(NAMED[named]) - p) ** 2).mean()), 4)


def curve_distance(a, b):
    return float(np.sqrt(((bez_y(a) - bez_y(b)) ** 2).mean()))


# ---------------------------------------------------------------- one move
def motion_at(fps, D, t, before=0.6, after=1.0, max_len=1.6):
    """The motion segment around time t. Returns None when nothing moves there."""
    n = len(D)
    a, z = max(0, int((t - before) * fps)), min(n, int((t + after) * fps) + 1)
    if z - a < 4:
        return None
    W = D[a:z]
    tot = W.sum(axis=0)
    thr = np.quantile(tot, 0.85)
    mask = tot >= max(thr, tot.max() * 0.25)             # the tiles that change most: the moving element
    c = W[:, mask].mean(axis=1)
    peak_i = int(c.argmax())
    base = float(np.quantile(c, 0.2))
    if c[peak_i] - base < 1.5:                            # < 1.5 grey levels over the floor: nothing moved
        return None
    on = c > base + 0.18 * (c[peak_i] - base)
    i0 = peak_i
    while i0 > 0 and (on[i0 - 1] or (i0 > 1 and on[i0 - 2])):
        i0 -= 1
    i1 = peak_i
    while i1 < len(c) - 1 and (on[i1 + 1] or (i1 < len(c) - 2 and on[i1 + 2])):
        i1 += 1
    seg = c[i0:i1 + 1] - base
    seg = np.clip(seg, 0, None)
    dur = (i1 - i0 + 1) / fps
    return {"t0": round((a + i0) / fps, 3), "t1": round((a + i1 + 1) / fps, 3), "dur": round(dur, 3), "frames": i1 - i0 + 1,
            "v": seg, "continuous": dur >= max_len, "peak_t": round((a + peak_i) / fps, 3)}


def classify(seg, fps):
    v, n = seg["v"], seg["frames"]
    if n <= 2:
        return {"class": "cut", "bez": None, "named": "cut", "rmse": 0.0, "peak": 0.0, "flat": 0.0}
    if seg["continuous"]:
        return {"class": "continuous", "bez": None, "named": "—", "rmse": 0.0, "peak": 0.0, "flat": 0.0}
    vs = np.convolve(v, np.ones(3) / 3, mode="same") if n >= 6 else v
    pk = int(vs.argmax())
    peak = pk / max(1, n - 1)
    flat = float(vs.mean() / (vs.max() + 1e-9))
    after = vs[pk:]
    overshoot = False
    if len(after) >= 5:
        dip = int(after.argmin()) if after.min() < 0.4 * vs.max() else None
        if dip is not None and dip < len(after) - 1 and after[dip:].max() >= 0.35 * vs.max() and after[dip + 1:].max() > after[dip] * 1.8:
            overshoot = True
    prog = np.concatenate([[0], np.cumsum(v)])
    prog = prog / (prog[-1] + 1e-9)
    bz, rmse, named, nrmse = fit_curve(prog)
    lin = curve_distance(bz, NAMED["linear"]) < 0.03 or flat > 0.78
    cls = "overshoot" if overshoot else "linear" if lin else "ease-out" if peak < 0.36 else "ease-in" if peak > 0.64 else "ease-in-out"
    return {"class": cls, "bez": bz, "named": named, "rmse": rmse, "named_rmse": nrmse, "peak": round(peak, 2), "flat": round(flat, 2)}


def timeline(reel_dir):
    p = Path(reel_dir) / "build/timeline.json"
    import json
    return json.loads(p.read_text()) if p.exists() else None


def events(fps, D, min_sep=0.25, floor=4.0):
    """moments something lands: peaks of the most-changing tile's difference (like ingest's content events)"""
    e = D.reshape(len(D), -1).max(axis=1)
    sm = np.convolve(e, np.ones(3) / 3, mode="same")
    out, last = [], -1e9
    for i in range(1, len(sm) - 1):
        if sm[i] >= floor and sm[i] >= sm[i - 1] and sm[i] > sm[i + 1]:
            t = (i + 1) / fps
            if t - last >= min_sep:
                out.append(t); last = t
            elif sm[i] > sm[int(round(last * fps)) - 1]:
                out[-1] = t; last = t
    return out


def reel_video(slug, root):
    """the reel's render, or the RM Inbox preview copy when the render is an LFS pointer on this machine"""
    for p in (root / "studio/reels" / slug / "renders" / f"{slug}.mp4", root / "studio/previews" / f"{slug}.mp4"):
        if p.exists() and p.stat().st_size > 4096:
            return p
    secs = sorted((root / "studio/reels" / slug / "renders").glob(f"{slug}-0-*s.mp4"), key=lambda q: q.stat().st_mtime)
    if secs and secs[-1].stat().st_size > 4096:      # section-first: the newest hook + second-frames render (render.py --until)
        return secs[-1]
    raise SystemExit(f"✗ no render for {slug} (renders/{slug}.mp4 or studio/previews/{slug}.mp4)")


def ref_video(card, root):
    p = Path(card)
    if p.suffix == ".mp4" and (root / p).exists():
        return root / p
    for c in (root / "references/inbox" / f"{card}.mp4", root / "golden" / f"{card}.mp4"):
        if c.exists() and c.stat().st_size > 4096:
            return c
    raise SystemExit(f"✗ no video for reference {card} (git lfs pull -I \"references/inbox/{card}.mp4\")")
