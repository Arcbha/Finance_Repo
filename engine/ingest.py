#!/usr/bin/env python3
"""engine/ingest.py — measure each reference video ONCE.

    python engine/ingest.py [--mechanical] [--force] [video.mp4 ...]
        no videos → every references/inbox/*.mp4 that has no card yet
        writes references/cards/<id>/{metrics.json, sheet.jpg, thumb.jpg, clip.mp4, card.md} and a line in references/index.json
    python engine/ingest.py --metrics video.mp4      print metrics only (nothing written; style-audit uses measure())

Mechanical only. The card's Techniques section is written by the studier agent (/study); a card counts as
studied when its index entry has "studied": true.

Metric definitions (calibrated on golden/golden-reel-v3.mp4 — one reel, so treat them as provisional; see CALIBRATION):
  mean_motion        mean absolute RGB difference between consecutive frames (0–255), analysed at 540 px wide, × MOTION_SCALE
  pan_frames_pct     % of frames whose camera translation (RANSAC similarity fit on tracked features, zoom removed)
                     exceeds PAN_PX per frame, in 1080-wide pixels
  reversals_per_s    sign flips of camera translation, per axis, among frames moving more than REV_PX
  still_frames_pct   % of frames with mean_motion below STILL_MAD
  hard_cuts          isolated one-frame jumps (≥4× both neighbours); sweeps/morphs/dives spread over many frames
  events             peaks of content change after camera compensation, in the most-changing ≈60 px region
                     (things appearing, morphing, counting, caption changes)
"""
import argparse, hashlib, json, math, os, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
INBOX, CARDS, INDEX = ROOT / "references/inbox", ROOT / "references/cards", ROOT / "references/index.json"
GOLDEN_METRICS = ROOT / "golden/metrics.json"
FONT = ROOT / "golden/source/fonts/Inter-Variable.woff2"
VERSION = 1

AN_W = 540            # analysis width (px); translations are reported in 1080-wide px
PAN_PX = 1.5          # camera translation per frame that counts as a pan
REV_PX = 0.95         # noise floor for reversal counting
STILL_MAD = 0.25      # below this a frame is "still"
EVENT_MIN = 4.0       # strongest-region (≈60 px tile) camera-compensated change that counts as a content event
MOTION_SCALE = 1.154  # puts mean_motion on golden/metrics.json's scale (our raw golden = 2.01, theirs = 2.32)
EVENT_SEP = 0.2       # s between distinct events
MAX_ANALYSE_S = 240   # long videos: analyse the first 4 minutes
CALIBRATION = "fit to golden v3 (pan 11%, reversals 0.66/s, mean motion 2.32, max event gap ≤1.5s) — one reel; /consolidate refits on exemplars"


# ---------------------------------------------------------------- measurement
def measure(path, progress=False):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n_total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    w0, h0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    an_h = int(round(h0 * AN_W / w0 / 2) * 2)
    to1080 = 1080 / AN_W
    limit = int(MAX_ANALYSE_S * fps)
    prev = prev_g = None
    mad, tx, ty, zoom, resid = [], [], [], [], []
    i = 0
    while i < limit:
        ok, f = cap.read()
        if not ok:
            break
        a = cv2.resize(f, (AN_W, an_h), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            mad.append(float(np.abs(a.astype(np.int16) - prev.astype(np.int16)).mean()))
            M = camera(prev_g, g)
            if M is None:
                tx.append(0.0); ty.append(0.0); zoom.append(1.0); resid.append(tile_max(a, prev))
            else:
                c = np.array([AN_W / 2, an_h / 2])
                d = M[:, :2] @ c + M[:, 2] - c
                tx.append(float(d[0] * to1080)); ty.append(float(d[1] * to1080)); zoom.append(float(math.hypot(M[0, 0], M[1, 0])))
                warped = cv2.warpAffine(prev, M, (AN_W, an_h), borderMode=cv2.BORDER_REPLICATE)
                resid.append(tile_max(a, warped))
        prev, prev_g = a, g
        i += 1
        if progress and i % 300 == 0:
            print(f"  … {i / fps:.0f}s", file=sys.stderr)
    cap.release()
    mad, tx, ty, zoom, resid = map(np.array, (mad, tx, ty, zoom, resid))
    n = len(mad)
    dur = (n + 1) / fps
    if n < 2:
        raise RuntimeError("video too short to measure")

    trans = np.hypot(tx, ty)
    pan = trans > PAN_PX
    rev = sum(int((np.sign(c[np.abs(c) > REV_PX])[1:] * np.sign(c[np.abs(c) > REV_PX])[:-1] < 0).sum()) for c in (tx, ty))
    cuts = detect_cuts(mad, fps)
    events = detect_events(resid, fps, cuts)
    bounds = [0.0] + [c for c in cuts] + [dur]
    shots = [b - a for a, b in zip(bounds, bounds[1:]) if b - a > 0]
    ev_t = [0.0] + events + [dur]
    gaps = np.diff(ev_t)
    sec = int(math.ceil(dur))
    per_s = [{"t": s,
              "motion": round(float(mad[int(s * fps):int((s + 1) * fps)].mean()) * MOTION_SCALE, 2) if int(s * fps) < n else 0,
              "pan": round(float(pan[int(s * fps):int((s + 1) * fps)].mean()), 2) if int(s * fps) < n else 0,
              "zoom_pct_s": round(float((np.prod(zoom[int(s * fps):int((s + 1) * fps)]) - 1) * 100), 1) if int(s * fps) < n else 0,
              "events": sum(1 for e in events if s <= e < s + 1)} for s in range(sec)]
    return {
        "engine": f"ingest v{VERSION}", "calibration": CALIBRATION,
        "duration_s": round(dur, 2), "analysed_s": round(dur, 2), "fps": round(fps, 3),
        "width": w0, "height": h0, "aspect": "9:16" if h0 > w0 * 1.5 else "1:1" if abs(h0 - w0) < w0 * .1 else "16:9" if w0 > h0 * 1.5 else f"{w0}x{h0}",
        "truncated": n_total > limit,
        "pan_frames_pct": round(100 * float(pan.mean()), 1),
        "direction_reversals_per_s": round(rev / dur, 2),
        "mean_motion": round(float(mad.mean()) * MOTION_SCALE, 2),
        "still_frames_pct": round(100 * float((mad < STILL_MAD).mean()), 1),
        "hard_cuts": len(cuts), "cut_times_s": [round(c, 2) for c in cuts],
        "avg_shot_s": round(float(np.mean(shots)), 2),
        "content_events": len(events), "events_per_s": round(len(events) / dur, 2),
        "max_gap_between_events_s": round(float(gaps.max()), 2), "median_gap_s": round(float(np.median(gaps)), 2),
        "event_times_s": [round(e, 2) for e in events],
        "push_in_pct_per_s": round(float((np.prod(zoom) ** (1 / dur) - 1) * 100), 2),
        "per_second": per_s,
    }


def tile_max(a, b):
    """Mean change inside the most-changing ≈60 px tile: small UI events (a chip, a bar) register even on a calm frame."""
    r = np.abs(a.astype(np.int16) - b.astype(np.int16)).mean(axis=2).astype(np.float32)
    h, w = r.shape
    return float(cv2.resize(r, (max(1, w // 60), max(1, h // 80)), interpolation=cv2.INTER_AREA).max())


def camera(a, b):
    """Similarity transform a→b from tracked corners, or None when the frame has too little texture."""
    p0 = cv2.goodFeaturesToTrack(a, 400, 0.01, 8)
    if p0 is None or len(p0) < 12:
        return None
    p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None)
    good = st.ravel() == 1
    if good.sum() < 12:
        return None
    M, inl = cv2.estimateAffinePartial2D(p0[good], p1[good], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None or inl.sum() < 10 or inl.mean() < 0.5:
        return None
    return M


def detect_cuts(mad, fps):
    """A hard cut is an isolated one-frame jump: big difference, with calm frames either side.
    Sweeps, focus pulls and morphs spread their change over many frames and don't qualify."""
    cuts = []
    for i in range(len(mad)):
        lo, hi = max(0, i - 7), min(len(mad), i + 8)
        neigh = np.delete(mad[lo:hi], i - lo)
        side = max(mad[i - 1] if i > 0 else 0, mad[i + 1] if i + 1 < len(mad) else 0)
        if mad[i] > 5.0 and mad[i] > 4 * side and mad[i] > 6 * np.median(neigh):
            cuts.append((i + 1) / fps)
    return cuts


def detect_events(resid, fps, cuts):
    """Peaks of camera-compensated change, ≥EVENT_SEP apart. Cut frames are not events."""
    k = 3
    sm = np.convolve(resid, np.ones(k) / k, mode="same")
    cut_i = {int(round(c * fps)) - 1 for c in cuts}
    ev, last = [], -1e9
    for i in range(1, len(sm) - 1):
        if sm[i] >= EVENT_MIN and sm[i] >= sm[i - 1] and sm[i] > sm[i + 1] and i not in cut_i:
            t = (i + 1) / fps
            if t - last >= EVENT_SEP:
                ev.append(t); last = t
            elif ev and sm[i] > sm[int(round(ev[-1] * fps)) - 1]:
                ev[-1] = t; last = t
    return ev


# ---------------------------------------------------------------- outputs
def font(px):
    try:
        return ImageFont.truetype(str(FONT), px)
    except OSError:
        return ImageFont.load_default(px)


def contact_sheet(path, m, out, cols=10, max_tiles=40):
    """1 tile per second (or evenly spaced if long), timestamp + CUT / PAN marks — same layout as golden-sheet-v3."""
    dur = m["analysed_s"]
    step = max(1.0, dur / max_tiles)
    times = [round(t * step, 2) for t in range(int(dur / step) + (1 if dur % step > .3 else 0))]
    tw = 216 if m["height"] > m["width"] else 320
    th = int(round(tw * m["height"] / m["width"]))
    rows = math.ceil(len(times) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (13, 18, 34))
    cap = cv2.VideoCapture(str(path))
    f_lbl, f_tag = font(15), font(13)
    cuts = m["cut_times_s"]
    for k, t in enumerate(times):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        im = Image.fromarray(cv2.cvtColor(cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(im)
        lbl = f"{int(t // 60):02d}:{t % 60:04.1f}"
        d.rounded_rectangle((6, 6, 12 + d.textlength(lbl, font=f_lbl), 28), 6, fill=(13, 18, 34))
        d.text((9, 8), lbl, font=f_lbl, fill="white")
        tags = []
        if any(t - step < c <= t for c in cuts):
            tags.append(("CUT", (255, 59, 48)))
        s = int(t)
        if s < len(m["per_second"]) and m["per_second"][s]["pan"] >= .5:
            tags.append(("PAN", (10, 92, 255)))
        x = 6
        for name, col in tags:
            wd = d.textlength(name, font=f_tag) + 10
            d.rounded_rectangle((x, th - 26, x + wd, th - 8), 5, fill=col)
            d.text((x + 5, th - 25), name, font=f_tag, fill="white")
            x += wd + 4
        sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    cap.release()
    sheet.save(out, quality=85)


def thumbnail(path, m, out, width=360):
    """One representative frame (the middle of the densest 5 s window) for the RM Inbox library."""
    t = min(m["analysed_s"] - 0.1, m.get("clip_start_s", 0) + 2.5)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", str(path), "-frames:v", "1",
                    "-vf", f"scale={width}:-2", "-q:v", "5", str(out)], check=True)


def best_clip(path, m, out, length=5.0):
    """The 5 s window with the most content events (ties → more motion), cut to 720 px wide H.264."""
    dur = m["analysed_s"]
    if dur <= length:
        start = 0.0
    else:
        best, start = -1, 0.0
        for s in np.arange(0, dur - length + 0.01, 0.5):
            ev = sum(1 for e in m["event_times_s"] if s <= e < s + length)
            mo = np.mean([p["motion"] for p in m["per_second"][int(s):int(s + length)]] or [0])
            score = ev + mo / 100
            if score > best:
                best, start = score, float(s)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}", "-i", str(path), "-t", f"{length}",
                    "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", str(out)], check=True)
    return round(start, 2)


def card_md(cid, meta, m, clip_start):
    g = json.loads(GOLDEN_METRICS.read_text())["golden_v3"] if GOLDEN_METRICS.exists() else {}
    tg = json.loads(GOLDEN_METRICS.read_text())["targets"] if GOLDEN_METRICS.exists() else {}
    note = f" · note: “{meta['note']}”" if meta.get("note") else ""
    tags = f" · tags: {', '.join(meta['tags'])}" if meta.get("tags") else ""
    row = lambda k, lbl, unit="", tgt="": f"| {lbl} | {m[k]}{unit} | {g.get(k, '—')}{unit if k in g else ''} | {tgt} |"
    return f"""# {cid}

Source: {meta.get('url') or meta.get('file_name') or 'upload'}{note}{tags}
{m['duration_s']}s · {m['width']}×{m['height']} ({m['aspect']}) · {m['fps']} fps{' · analysed first ' + str(MAX_ANALYSE_S) + 's' if m['truncated'] else ''}
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from {clip_start}s, the densest window) · `metrics.json`

## Numbers (mechanical — {m['engine']})
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
{row('pan_frames_pct', 'Camera pan frames', '%', '≤ ' + str(tg.get('pan_frames_pct_max', 25)) + '%')}
{row('direction_reversals_per_s', 'Direction reversals /s', '', '≤ ' + str(tg.get('direction_reversals_per_s_max', 1.0)))}
{row('mean_motion', 'Mean frame-to-frame motion', '', '2.0–4.0')}
| Still frames | {m['still_frames_pct']}% | — | low |
{row('hard_cuts', 'Hard cuts', '', '0')}
| Content events /s | {m['events_per_s']} | — | ≥ 0.67 |
| Longest gap between events | {m['max_gap_between_events_s']}s | — | ≤ 1.5s |
| Average shot length | {m['avg_shot_s']}s | — | — |
| Net push-in (whole video) | {m['push_in_pct_per_s']}%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: {', '.join(f'{c}s' for c in m['cut_times_s']) or 'none'}

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
_pending /study_
"""


def load_index():
    if INDEX.exists():
        j = json.loads(INDEX.read_text())
        return j if isinstance(j, dict) else {"version": 1, "cards": j}
    return {"version": 1, "cards": []}


def save_index(ix):
    ix["cards"].sort(key=lambda c: c["id"])
    lines = ",\n".join("  " + json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in ix["cards"])
    INDEX.write_text('{"version":1,\n"cards":[\n' + lines + "\n]}\n")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ingest(video, force=False):
    video = Path(video)
    cid = video.stem
    out = CARDS / cid
    ix = load_index()
    digest = sha256(video)
    dup = next((c for c in ix["cards"] if c.get("sha256") == digest and c["id"] != cid), None)
    if dup and not force:
        print(f"= {cid}: same video as {dup['id']} — skipped")
        return None
    if (out / "metrics.json").exists() and not force:
        if json.loads((out / "metrics.json").read_text()).get("sha256") == digest:
            print(f"= {cid}: already measured — skipped")
            return None
    meta_p = video.with_suffix(".json")
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    out.mkdir(parents=True, exist_ok=True)
    print(f"→ {cid}: measuring")
    m = measure(video, progress=True)
    m["sha256"] = digest
    m["measured"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    contact_sheet(video, m, out / "sheet.jpg")
    m["clip_start_s"] = best_clip(video, m, out / "clip.mp4")
    thumbnail(video, m, out / "thumb.jpg")
    (out / "metrics.json").write_text(json.dumps(m, indent=1) + "\n")
    if not (out / "card.md").exists() or force:
        (out / "card.md").write_text(card_md(cid, meta, m, m["clip_start_s"]))
    entry = next((c for c in ix["cards"] if c["id"] == cid), None)
    keep = {k: entry[k] for k in ("techniques", "studied", "tags_studier") if entry and k in entry}
    ix["cards"] = [c for c in ix["cards"] if c["id"] != cid]
    ix["cards"].append({"id": cid, "src": meta.get("url") or "upload", "note": meta.get("note", ""), "tags": meta.get("tags", []),
                        "dur": m["duration_s"], "aspect": m["aspect"], "pan": m["pan_frames_pct"], "rev": m["direction_reversals_per_s"],
                        "motion": m["mean_motion"], "cuts": m["hard_cuts"], "ev_s": m["events_per_s"], "gap": m["max_gap_between_events_s"],
                        "techniques": keep.get("techniques", []), "studied": keep.get("studied", False), "sha256": digest})
    save_index(ix)
    print(f"✓ {cid}: pan {m['pan_frames_pct']}% · rev {m['direction_reversals_per_s']}/s · motion {m['mean_motion']} · "
          f"cuts {m['hard_cuts']} · events {m['events_per_s']}/s · max gap {m['max_gap_between_events_s']}s")
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="*")
    ap.add_argument("--mechanical", action="store_true", help="(default) sheet, clip, metrics; techniques wait for /study")
    ap.add_argument("--force", action="store_true", help="re-measure even if already carded")
    ap.add_argument("--metrics", action="store_true", help="print metrics for the given videos; write nothing")
    a = ap.parse_args()
    if a.metrics:
        for v in a.videos:
            m = measure(v)
            m.pop("per_second")
            print(json.dumps(m, indent=1))
        return
    vids = [Path(v) for v in a.videos] or sorted(INBOX.glob("*.mp4"))
    failed = 0
    for v in vids:
        try:
            ingest(v, a.force)
        except Exception as e:  # one bad video must not stop the rest
            failed += 1
            print(f"✗ {v.stem}: {e}", file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
