#!/usr/bin/env python3
"""engine/motion_check.py — does a reel's beat move like the reference beat it borrows from? (reanimate, vendored)

    python3 engine/motion_check.py <slug>            → studio/reels/<slug>/audit/motion.json + a line per beat

A reel declares the beats it takes from a reference in shotlist.json:
    "motionRef": [{"card": "x-sol-launch-1m", "ref": [5.0, 9.0], "reel": "BuildOut", "what": "pinned word over snapping assets"}]
`card` may name a carousel's video slide as "<id>/<n>" (references/inbox/<id>/<nn>.mp4); `ref` is then seconds in that slide.
`reel` is a shot type (its first occurrence), a shot index, or [start, end] seconds of the render. Both windows are
extracted with reanimate's frames.ts (15 fps, 360 px) and compared with compare.ts; only the *activity curve* is used
(how much changes frame to frame — timing and easing, independent of colours, copy and aspect). Motion-faithful, never
pixel-faithful: the look stays ours (.claude/skills/reanimate/STUDIO.md).

Per beat: snap cadence (median interval between activity spikes), snaps per second, the still read after the last snap,
and compare.ts's duration error. Metronome beats (≥ 3 reference snaps) pass on cadence within ±0.08 s of the reference (reanimate's motion threshold), at least
70 % of its snap rate; event beats (a hand-off, a zoom into a still) on a read before the main change of ≥ 80 % of
the reference's. Both keep a still read of ≥ 0.6 s when the reference ends on one, and — when the reference beat is
cut-dominated (peak share ≥ 0.3) — at least 60 % of its peak share (a glide where the reference cuts fails).
"""
import json, statistics, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RA = ROOT / ".claude/skills/reanimate/scripts"
FPS, WIDTH = 15, 360


def bun(script, *args):
    r = subprocess.run(["bun", str(RA / script), *map(str, args)], cwd=RA, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"✗ reanimate {script} failed: {(r.stderr or r.stdout).strip()[-400:]}\n  setup once: npm run motion:setup")
    return r.stdout


def ref_video(card):
    if "/" in card:   # a carousel's video slide: "<id>/02" → references/inbox/<id>/02.mp4
        cid, n = card.split("/", 1)
        p = ROOT / "references/inbox" / cid / f"{int(n):02d}.mp4"
        if p.exists():
            return p
        sys.exit(f"✗ no video slide {n} in carousel {cid!r} (expected {p.relative_to(ROOT)})")
    for p in (ROOT / "references/inbox" / f"{card}.mp4", ROOT / "references/cards" / card / f"{card}.mp4"):
        if p.exists():
            return p
    idx = json.loads((ROOT / "references/index.json").read_text())
    src = next((c.get("src") for c in idx["cards"] if c["id"] == card), None)
    if src and (ROOT / src).exists():
        return ROOT / src
    sys.exit(f"✗ no video for reference card {card!r}")


def window(tl, reel):
    shots = tl["shots"]
    if isinstance(reel, list):
        return float(reel[0]), float(reel[1])
    i = reel if isinstance(reel, int) else next((k for k, s in enumerate(shots) if s["type"] == reel), None)
    if i is None:
        sys.exit(f"✗ motionRef reel {reel!r}: no such shot")
    return shots[i]["at"]["in"], (shots[i + 1]["at"]["in"] if i + 1 < len(shots) else tl["duration"])


def snaps(curve):
    """spikes of the activity curve: local maxima above a quarter of the beat's largest change"""
    if not curve:
        return []
    top = max(curve) or 1
    return [i for i in range(1, len(curve) - 1) if curve[i] >= .25 * top and curve[i] >= curve[i - 1] and curve[i] > curve[i + 1]]


def stats(curve, dur):
    s = snaps(curve)
    gaps = [(b - a) / FPS for a, b in zip(s, s[1:])]
    # peak share: the beat's largest single-frame change over its total change — a hard cut puts most of the change in
    # one frame, a glide spreads it (us-stocks-3-risks: a 0.6 s slide passed the cadence check where the reference cuts)
    return {"snaps": len(s), "per_s": round(len(s) / max(dur, .1), 2), "cadence_s": round(statistics.median(gaps), 3) if gaps else None,
            "still_tail_s": round((len(curve) - 1 - s[-1]) / FPS, 2) if s else round(dur, 2),
            "peak_share": round(max(curve) / (sum(curve) or 1), 3) if curve else 0, "still_before_cut_s": still_before(curve)}


def still_before(curve):
    """how long the frame holds before the beat's biggest change (the reference's 0.73 s read before its hand-off cut)"""
    if not curve:
        return 0
    top = max(curve)
    j = curve.index(top)
    while j > 0 and curve[j - 1] >= .05 * top:      # the cut may spread over 2–3 frames: start where its run starts
        j -= 1
    i = j - 1
    while i >= 0 and curve[i] < .05 * top:          # then count the quiet frames before it
        i -= 1
    return round((j - 1 - i) / FPS, 2)


def check(slug):
    reel = ROOT / "studio/reels" / slug
    sl = json.loads((reel / "shotlist.json").read_text())
    beats = sl.get("motionRef") or []
    tl = json.loads((reel / "build/timeline.json").read_text())
    mp4 = reel / "renders" / f"{slug}.mp4"
    if not beats:
        return {"beats": [], "pass": True, "note": "no motionRef declared"}
    if not mp4.exists():
        sys.exit(f"✗ {mp4.relative_to(ROOT)} not found — render first")
    out, rows = reel / "build/motion", []
    for k, b in enumerate(beats):
        a, z = window(tl, b["reel"])
        d = out / str(k)
        bun("frames.ts", "--in", ref_video(b["card"]), "--out", d / "ref", "--fps", FPS, "--start", b["ref"][0], "--end", b["ref"][1], "--width", WIDTH)
        bun("frames.ts", "--in", mp4, "--out", d / "reel", "--fps", FPS, "--start", round(a, 2), "--end", round(z, 2), "--width", WIDTH)
        bun("compare.ts", "--ref", d / "ref", "--clone", d / "reel", "--out", d / "cmp", "--no-diffs", "--max-shift", 8)
        rep = json.loads((d / "cmp/report.json").read_text())
        r_, c_ = stats(rep["activity"]["reference"], b["ref"][1] - b["ref"][0]), stats(rep["activity"]["clone"], z - a)
        # a metronome beat (≥ 3 snaps in the reference: a montage, a ticking badge) is judged on cadence and snap rate; an event
        # beat (a hand-off, a zoom into a still) has no cadence — its gap between snaps is just how long the voice takes —
        # so it is judged on the read before its main change and on that change being a cut (us-stocks-3-risks hand-off)
        metro = r_["snaps"] >= 3
        ok = ((r_["cadence_s"] is None or (c_["cadence_s"] is not None and abs(c_["cadence_s"] - r_["cadence_s"]) <= .08))
              and c_["per_s"] >= .7 * r_["per_s"]) if metro else c_["still_before_cut_s"] >= .8 * r_["still_before_cut_s"]
        ok = ok and (r_["still_tail_s"] < .6 or c_["still_tail_s"] >= .6) and (r_["peak_share"] < .3 or c_["peak_share"] >= .6 * r_["peak_share"])
        rows.append({"what": b.get("what", ""), "card": b["card"], "ref": b["ref"], "reel": [round(a, 2), round(z, 2)], "reference": r_, "reel_beat": c_,
                     "duration_error_s": rep["motion"]["timingError"].get("durationS"), "pass": ok})
    res = {"beats": rows, "pass": all(r["pass"] for r in rows)}
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/motion.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def line(r):
    a, b = r["reference"], r["reel_beat"]
    if a["snaps"] < 3:
        return (f"{'✓' if r['pass'] else '✗'} {r['what'] or r['card']} · reel {r['reel'][0]}–{r['reel'][1]}s (event beat): still before the cut "
                f"{b['still_before_cut_s']}s vs ref {a['still_before_cut_s']}s · still tail {b['still_tail_s']}s vs {a['still_tail_s']}s · peak share {b['peak_share']} vs {a['peak_share']}")
    return (f"{'✓' if r['pass'] else '✗'} {r['what'] or r['card']} · reel {r['reel'][0]}–{r['reel'][1]}s: cadence {b['cadence_s']}s vs ref {a['cadence_s']}s · "
            f"{b['per_s']} vs {a['per_s']} snaps/s · still tail {b['still_tail_s']}s vs {a['still_tail_s']}s · peak share {b['peak_share']} vs {a['peak_share']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    res = check(sys.argv[1])
    for r in res["beats"]:
        print(line(r))
    print("PASS" if res["pass"] else "FAIL", "—", len(res["beats"]), "beat(s) against reference motion")
