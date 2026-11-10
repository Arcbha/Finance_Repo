#!/usr/bin/env python3
"""engine/hook_novelty.py — is this reel's visual hook new, or a repeat of an earlier hook or of a hook reference?

    python3 engine/hook_novelty.py <slug>              → audit/hook-novelty.{txt,json}; exit 1 if too close to anything
    python3 engine/hook_novelty.py <slug> --register   → also adds this hook to studio/hook-registry.json (do it once the
                                                          editor accepts the hook, so later reels are compared against it)
    python3 engine/hook_novelty.py <slug> --stills     → BEFORE rendering: renders 6 stills across the hook window and checks
                                                          colour + layout only (cheap; the director runs it before handing over)
    python3 engine/hook_novelty.py --media <mp4> [--window S]   → fingerprint any video (print only)
    python3 engine/hook_novelty.py --pair <a.mp4> <b.mp4>       → similarity of two hooks (calibration)

Editor 2026-11-10: "it's a repeat of the first animation style of the neon dot moving … ensure this repeat of creativity
doesn't come — strong fixes to check creativity repeat doesn't happen in the visual hook." (E-027)

The opener's declared moves are checked by hook_check (words and move families). This checks the PICTURE, measured off the
render over the hook window (first shot, ≤ 5 s), so a repeat can't hide behind new names:
  colour       Lab a*b* histogram (16×16) + L* histogram (8) of 6 frames — same palette & tonal structure?
  layout       32×18 edge maps of the 6 frames, best-matching pairs — same composition / type placement?
  motion       activity curve (frame-difference energy) resampled to 60 points, correlation — same rhythm of hits?
  leader       a small bright moving blob carrying the motion (the "neon dot") — share of hook frames where one tiny
               high-contrast spot holds most of the change
Each comparison is against every registered hook (studio/hook-registry.json) and every hook reference
(references/index.json cards tagged hook → their first 6 s). Fail when the combined similarity ≥ SIM_MAX to any of them,
or when a leading-dot motif is present while any registered hook or hook reference already used one.
"""
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
REG = ROOT / "studio/hook-registry.json"
SIM_MAX = 0.60          # calibrated 2026-11-10 (see CALIBRATION below); /consolidate may tighten it
SIM_MAX_STILLS = 0.55   # --stills has no motion term, so it gates tighter (VitrineHook: stills 0.594 ↔ video 0.671)
LEADER_MAX = 0.20       # share of hook frames with a small saturated moving spot (a "neon dot" leader)
W = {"colour": 0.45, "layout": 0.40, "motion": 0.15}   # rhythm autocorrelation is high for most hooks → low weight
CALIBRATION_V2 = ("2026-11-10, colour v2 (hue of the coloured pixels 0.55 · lit ab 0.25 · tonal L 0.20). Pairs at 3.5 s / 4.8 s: "
                  "SplatHook↔LithoHook 0.468 / 0.633 (the editor's 'neon dot' repeat — at 3.5 s it is caught by the leader-dot rule, "
                  "leaders 30 % / 40 %, not by similarity) · SplatHook↔WallPoster 0.600 / 0.544 (same story, same red palette) · "
                  "LithoHook↔WallPoster 0.346 / 0.414 · Vitrine↔LithoHook 0.522 / 0.498. Why v2: v1 colour (lit ab 0.6 + whole-frame L 0.4) "
                  "scored ~0.55–0.6 for ANY two dark hooks with white type — it measured the house grammar, not the palette.")
CALIBRATION = ("2026-11-10, 0–3.5 s: SplatHook↔LithoHook 0.63 (the editor's \"repeat\" pair, leaders 30 % / 40 %) · SplatHook↔ref 0.55 · "
               "LithoHook↔ref 0.55 · WallPoster↔SplatHook 0.48 · WallPoster↔LithoHook 0.43 · ref leader 11 %")


def frames(path, t0, t1, n):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    out = []
    for t in np.linspace(t0, t1, n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, f = cap.read()
        if ok:
            out.append(cv2.resize(f, (180, 320), interpolation=cv2.INTER_AREA))
    cap.release()
    return out, fps


def activity(path, t1):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    prev, act, blob, pcent = None, [], [], []
    for _ in range(int(t1 * fps)):
        ok, f = cap.read()
        if not ok:
            break
        sm = cv2.resize(f, (180, 320), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            act.append(float(np.abs(g - prev).mean()))
        # leader: a SMALL, SATURATED, BRIGHT spot (a neon dot / comet head / pulse) that moves between frames.
        # White type is unsaturated; big glows are large — neither counts.
        hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 1] > 90) & (hsv[..., 2] > 190)).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
        cents = [tuple(cen[k]) for k in range(1, n) if 2 <= st[k, cv2.CC_STAT_AREA] <= 0.004 * m.size]
        moved = any(min((abs(c[0] - q[0]) + abs(c[1] - q[1])) for q in pcent) > 2.5 for c in cents) if cents and pcent else False
        blob.append(bool(cents) and moved and len(cents) <= 3)
        pcent = cents
        prev = g
    cap.release()
    a = np.array(act) if len(act) > 2 else np.zeros(8)
    # rhythm, not timing: the autocorrelation of the activity curve (lags up to 1.5 s) is shift-invariant — two hooks that
    # hit on the same cadence look alike even if their hits fall at different moments
    a = a - a.mean()
    ac = np.correlate(a, a, "full")[len(a) - 1:][: int(1.5 * fps)]
    ac = ac / (ac[0] + 1e-9)
    ac = np.interp(np.linspace(0, len(ac) - 1, 45), np.arange(len(ac)), ac)
    return ac, (float(np.mean(blob)) if blob else 0.0)


def hue_hist(frames_bgr):
    """chroma-weighted hue histogram (12 × 30°) of the COLOURED pixels (C* > 14, L > 40): the accent / tint palette.
    Near-neutral white type and black grounds — the house constants every hook shares — don't count here."""
    H = np.zeros(12)
    for f in frames_bgr:
        l = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
        a, b = l[..., 1] - 128, l[..., 2] - 128
        C = np.hypot(a, b); m = (C > 14) & (l[..., 0] > 40) & ~((l[..., 0] > 205) & (C < 24))   # a pale tinted ground (bone paper) is not a palette accent
        h, _ = np.histogram((np.degrees(np.arctan2(b[m], a[m])) + 360) % 360, 12, (0, 360), weights=C[m]); H += h
    return (H / (H.sum() + 1e-9)).round(4).tolist()


def fingerprint(path, t1):
    t1 = max(1.0, t1)
    fr, _ = frames(path, 0.1, t1 - 0.05, 6)
    labs = [cv2.cvtColor(f, cv2.COLOR_BGR2LAB) for f in fr]
    lit = [((l[..., 0] > 50).astype(np.uint8)) for l in labs]       # colour of what's lit, not of the black ground
    ab = sum(cv2.calcHist([l], [1, 2], k, [16, 16], [0, 256, 0, 256]) for l, k in zip(labs, lit)).ravel()
    lh = sum(cv2.calcHist([l], [0], None, [8], [0, 256]) for l in labs).ravel()
    edges = [cv2.resize(cv2.Canny(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 60, 140), (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for f in fr]
    act, lead = activity(path, t1)
    return {"ab": (ab / (ab.sum() + 1e-9)).round(5).tolist(), "L": (lh / (lh.sum() + 1e-9)).round(5).tolist(), "hue": hue_hist(fr),
            "edges": [(e / (np.linalg.norm(e) + 1e-9)).round(4).tolist() for e in edges],
            "motion": (act / (np.linalg.norm(act) + 1e-9)).round(5).tolist(), "leader_share": round(lead, 3), "window_s": round(t1, 2)}


def still_fingerprint(paths):
    fr = [cv2.resize(cv2.imread(str(p)), (180, 320), interpolation=cv2.INTER_AREA) for p in paths]
    labs = [cv2.cvtColor(f, cv2.COLOR_BGR2LAB) for f in fr]
    lit = [((l[..., 0] > 50).astype(np.uint8)) for l in labs]
    ab = sum(cv2.calcHist([l], [1, 2], k, [16, 16], [0, 256, 0, 256]) for l, k in zip(labs, lit)).ravel()
    lh = sum(cv2.calcHist([l], [0], None, [8], [0, 256]) for l in labs).ravel()
    edges = [cv2.resize(cv2.Canny(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 60, 140), (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for f in fr]
    return {"ab": (ab / (ab.sum() + 1e-9)).tolist(), "L": (lh / (lh.sum() + 1e-9)).tolist(), "hue": hue_hist(fr),
            "edges": [(e / (np.linalg.norm(e) + 1e-9)).tolist() for e in edges], "motion": None, "leader_share": 0.0}


def similarity(a, b):
    ab, L = float(np.minimum(a["ab"], b["ab"]).sum()), float(np.minimum(a["L"], b["L"]).sum())
    if a.get("hue") and b.get("hue"):       # v2 (2026-11-10): the palette's hue leads; lit chroma + tonal structure follow
        colour = 0.55 * float(np.minimum(a["hue"], b["hue"]).sum()) + 0.25 * ab + 0.20 * L
    else:                                   # an old registry entry without "hue" — re-register it (--register-file)
        colour = 0.6 * ab + 0.4 * L
    E1, E2 = np.array(a["edges"]), np.array(b["edges"])
    layout = float(np.mean([max(float(e1 @ e2) for e2 in E2) for e1 in E1])) if len(E1) and len(E2) else 0.0
    if a.get("motion") is None or b.get("motion") is None:          # stills mode: colour + layout only, renormalised
        total = (W["colour"] * colour + W["layout"] * layout) / (W["colour"] + W["layout"])
        return {"total": round(total, 3), "colour": round(colour, 3), "layout": round(layout, 3), "motion": None}
    m1, m2 = np.array(a["motion"]), np.array(b["motion"])
    motion = float(np.corrcoef(m1, m2)[0, 1]) if m1.std() > 0 and m2.std() > 0 else 0.0
    motion = max(0.0, motion)
    total = W["colour"] * colour + W["layout"] * layout + W["motion"] * motion
    return {"total": round(total, 3), "colour": round(colour, 3), "layout": round(layout, 3), "motion": round(motion, 3)}


def hook_window(slug):
    import compile as compiler
    _, tl = compiler.compile_reel(slug)
    end = tl["shots"][1]["at"]["in"] if len(tl["shots"]) > 1 else tl["duration"]
    return min(5.0, max(2.0, end))


def references():
    ix = json.loads((ROOT / "references/index.json").read_text())
    out = []
    for c in ix["cards"]:
        tags = set(c.get("tags", [])) | set(c.get("tags_studier") or [])
        if "hook" in tags or c.get("learn_for") == "hook":
            p = ROOT / "references/inbox" / f"{c['id']}.mp4"
            if p.exists() and p.stat().st_size > 4096:
                out.append((c["id"], p))
    return out


def load_reg():
    return json.loads(REG.read_text()) if REG.exists() else {"hooks": []}


def check(slug, register=False, stills=False):
    import motionlib as ml
    win = hook_window(slug)
    if stills:
        import subprocess
        times = [round(t, 2) for t in np.linspace(0.1, win - 0.05, 6)]
        subprocess.run([sys.executable, str(ROOT / "engine/render.py"), slug, "stills", ",".join(map(str, times))], check=True, capture_output=True)
        paths = [ROOT / "studio/reels" / slug / "build/stills" / f"s_{t:05.2f}.png" for t in times]
        import render as rd                         # grade the stills like the encode does — ungraded stills under-read colour
        vf = rd.grade_vf(ROOT / "studio/reels" / slug)
        if vf:
            graded = []
            for q in paths:
                g = q.with_name(q.stem + "_graded.png")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(q), "-vf", vf, str(g)], check=True)
                graded.append(g)
            paths = graded
        fp = still_fingerprint(paths)
        register = False
    else:
        fp = fingerprint(ml.reel_video(slug, ROOT), win)
    reg = load_reg()
    rows, worst = [], ("—", {"total": 0})
    for h in reg["hooks"]:
        if h["slug"] == slug:
            continue
        s = similarity(fp, h["fp"])
        rows.append((f"reel {h['slug']}", s, h["fp"].get("leader_share", 0)))
    ref_cache = reg.setdefault("references", {})
    for rid, p in references():
        if rid not in ref_cache:
            ref_cache[rid] = fingerprint(p, 6.0)
        rows.append((f"ref {rid}", similarity(fp, ref_cache[rid]), ref_cache[rid].get("leader_share", 0)))
    REG.write_text(json.dumps(reg, indent=1) + "\n")
    for name, s, _ in rows:
        if s["total"] > worst[1]["total"]:
            worst = (name, s)
    fails = [f"{n} similarity {s['total']} (colour {s['colour']} · layout {s['layout']} · motion {s['motion']})" for n, s, _ in rows if s["total"] >= (SIM_MAX if s["motion"] is not None else SIM_MAX_STILLS)]
    prior_leader = [n for n, _, ls in rows if ls >= LEADER_MAX]
    if fp["leader_share"] >= LEADER_MAX and prior_leader:
        fails.append(f"a leading bright dot carries the motion in {int(fp['leader_share'] * 100)}% of hook frames — already used by {', '.join(prior_leader[:3])} (E-027)")
    ok = not fails
    lines = [f"{'PASS' if ok else 'FAIL'} · hook novelty · {slug} · window 0–{win}s · closest: {worst[0]} {worst[1].get('total', 0)} · leader-dot {int(fp['leader_share'] * 100)}%"]
    lines += [f"  ✗ {f}" for f in fails]
    lines += [f"  · {n}: {s['total']} (colour {s['colour']} · layout {s['layout']} · motion {s['motion']})" for n, s, _ in sorted(rows, key=lambda r: -r[1]["total"])]
    txt = "\n".join(lines) + f"\n  want every similarity < {SIM_MAX}; no leading-dot motif once one has been used\n"
    reel = ROOT / "studio/reels" / slug
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/hook-novelty.txt").write_text(txt)
    (reel / "audit/hook-novelty.json").write_text(json.dumps({"pass": ok, "fails": fails, "rows": [{"vs": n, **s} for n, s, _ in rows], "leader_share": fp["leader_share"]}, indent=1) + "\n")
    if register:
        sl = json.loads((reel / "shotlist.json").read_text())
        reg["hooks"] = [h for h in reg["hooks"] if h["slug"] != slug] + [{"slug": slug, "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                                                                           "moves": (sl.get("opener") or {}).get("moves", {}), "fp": fp}]
        REG.write_text(json.dumps(reg, indent=1) + "\n")
        lines.append(f"  registered {slug} in {REG.relative_to(ROOT)}")
    print("\n".join(lines))
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?"); ap.add_argument("--register", action="store_true"); ap.add_argument("--stills", action="store_true")
    ap.add_argument("--media"); ap.add_argument("--window", type=float, default=5.0); ap.add_argument("--pair", nargs=2)
    ap.add_argument("--register-file", nargs=3, metavar=("SLUG", "MP4", "WINDOW"), help="register an older hook render by file")
    a = ap.parse_args()
    if a.pair:
        fa, fb = fingerprint(a.pair[0], a.window), fingerprint(a.pair[1], a.window)
        print(json.dumps({**similarity(fa, fb), "leader_a": fa["leader_share"], "leader_b": fb["leader_share"]})); return
    if a.media:
        f = fingerprint(a.media, a.window); print(json.dumps({"leader_share": f["leader_share"], "window_s": f["window_s"]})); return
    if a.register_file:
        slug, mp4, w = a.register_file
        reg = load_reg()
        old = next((h for h in reg["hooks"] if h["slug"] == slug), {})          # re-registering keeps the declared moves
        reg["hooks"] = [h for h in reg["hooks"] if h["slug"] != slug] + [{"slug": slug, "date": old.get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d"), "moves": old.get("moves", {}), "fp": fingerprint(mp4, float(w))}]
        REG.write_text(json.dumps(reg, indent=1) + "\n"); print(f"registered {slug}"); return
    if not a.slug:
        ap.error("give a slug, --pair or --media")
    sys.exit(0 if check(a.slug, a.register, a.stills) else 1)


if __name__ == "__main__":
    main()
