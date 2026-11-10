#!/usr/bin/env python3
"""engine/transition_check.py — how every scene change and entrance moves: duration and easing curve, measured off the render.

    python3 engine/transition_check.py <slug>                 → studio/reels/<slug>/audit/transitions.{txt,json}
    python3 engine/transition_check.py --video <mp4|card id>  → print only (any video: a reference, a carousel clip)
    python3 engine/transition_check.py --learn <card id …>    → studio/easing-library.json (the transitioner agent writes TRANSITIONS.md from it)

Per move: start, duration, class (cut · linear · ease-out · ease-in · ease-in-out · overshoot · continuous), the fitted
cubic-bezier as E.bez(x1,y1,x2,y2), the nearest named curve and where the velocity peaks (0 = at the start = ease-out).
Moves = the reel's shot hand-offs and B-roll cuts (from build/timeline.json) + the entrances in between (content events).

Gates (studio/easing-library.json overrides the defaults once references are learned):
  Linear moves       ≤ 15 % of moves — a linear slide is the "robotic" look (T32); golden measures 14 % (detector floor)
  Cuts               hard cuts only inside kinetic beats, ≤ 3 elsewhere
  Duration variety   coefficient of variation of move durations ≥ 0.25 — one length everywhere reads mechanical
  Curve variety      ≥ 2 easing classes
  Library match      once ≥ 3 references are learned: ≥ 60 % of hand-offs within 0.08 of a library curve and inside its duration range
"""
import argparse, json, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import motionlib as ml  # noqa: E402

LIB = ROOT / "studio/easing-library.json"
DEFAULTS = {"linear_share_max": 0.15, "cuts_outside_kinetic_max": 3, "dur_cv_min": 0.25, "classes_min": 2, "match_share_min": 0.6, "match_dist": 0.08}


def analyse(video, tl=None):
    fps, D = ml.tile_diffs(video)
    dur = len(D) / fps
    anchors, kinetic = [], []
    if tl:
        shots = tl["shots"]
        for i, s in enumerate(shots):
            a = s["at"]["in"]; b = shots[i + 1]["at"]["in"] if i + 1 < len(shots) else tl["duration"]
            if (s.get("props") or {}).get("kinetic"):
                kinetic.append((a, b))
            if i:
                anchors.append((a, "hand-off", f"{shots[i - 1]['type']} → {s['type']}" + (f" (in: {s['in']})" if s.get("in") else "")))
        for b in tl.get("broll") or []:
            at = b.get("at") if isinstance(b.get("at"), list) else [b.get("at")]
            if at and at[0] is not None:
                anchors.append((at[0], "hand-off", f"B-roll {b.get('kind')} in"))
            if b.get("out") is not None:
                anchors.append((b["out"], "hand-off", f"B-roll {b.get('kind')} out"))
    taken = [a for a, _, _ in anchors]
    for t in ml.events(fps, D):
        if all(abs(t - a) > 0.3 for a in taken):
            anchors.append((t - 0.15, "entrance", "content event"))
    moves, seen = [], []
    for t, kind, what in sorted(anchors):
        if t < 0.05 or t > dur - 0.1:
            continue
        seg = ml.motion_at(fps, D, t)
        if not seg or any(abs(seg["t0"] - s) < 0.06 for s in seen):
            continue
        seen.append(seg["t0"])
        c = ml.classify(seg, fps)
        moves.append({"t": round(seg["t0"], 2), "kind": kind, "what": what, "dur": seg["dur"], **c,
                      "kinetic": any(a <= seg["t0"] < b for a, b in kinetic)})
    return {"fps": round(fps, 2), "duration": round(dur, 2), "moves": moves}


def summary(r):
    mv = [m for m in r["moves"] if m["class"] not in ("continuous",)]
    eased = [m for m in mv if m["class"] not in ("cut",)]
    durs = [m["dur"] for m in eased]
    classes = sorted({m["class"] for m in eased})
    return {"moves": len(mv), "hand_offs": sum(1 for m in mv if m["kind"] == "hand-off"),
            "linear": [m["t"] for m in mv if m["class"] == "linear"],
            "cuts_outside_kinetic": [m["t"] for m in mv if m["class"] == "cut" and not m["kinetic"]],
            "dur_median": round(statistics.median(durs), 3) if durs else 0, "dur_cv": round(statistics.pstdev(durs) / statistics.mean(durs), 2) if len(durs) > 1 else 0,
            "classes": classes, "class_share": {k: round(sum(1 for m in eased if m["class"] == k) / max(1, len(eased)), 2) for k in classes},
            "named_top": [n for n, _ in sorted(((n, sum(1 for m in eased if m["named"] == n)) for n in {m["named"] for m in eased}), key=lambda x: -x[1])[:4]]}


def gates(r, s):
    lib = json.loads(LIB.read_text()) if LIB.exists() else {}
    G = {**DEFAULTS, **lib.get("gates", {})}
    rows = []
    add = lambda name, ok, seen, want: rows.append((ok, f"{'✓' if ok else '✗'} {name} · {seen} · want {want}"))
    lin_share = len(s["linear"]) / max(1, s["moves"])
    add("Linear moves", lin_share <= G["linear_share_max"], f"{len(s['linear'])} ({lin_share:.0%})" + (f" at {', '.join(f'{t}s' for t in s['linear'][:6])}" if s["linear"] else ""), f"≤ {int(G['linear_share_max'] * 100)}% of moves (T32)")
    add("Cuts outside kinetic beats", len(s["cuts_outside_kinetic"]) <= G["cuts_outside_kinetic_max"], f"{len(s['cuts_outside_kinetic'])}" + (f" at {', '.join(f'{t}s' for t in s['cuts_outside_kinetic'][:6])}" if s["cuts_outside_kinetic"] else ""), f"≤ {G['cuts_outside_kinetic_max']}")
    add("Duration variety", s["dur_cv"] >= G["dur_cv_min"], f"CV {s['dur_cv']} (median {s['dur_median']}s)", f"CV ≥ {G['dur_cv_min']}")
    add("Curve variety", len(s["classes"]) >= G["classes_min"], ", ".join(f"{k} {int(v * 100)}%" for k, v in s["class_share"].items()) or "none", f"≥ {G['classes_min']} easing classes")
    curves = lib.get("curves") or []
    if len(lib.get("refs", [])) >= 3 and curves:
        ho = [m for m in r["moves"] if m["kind"] == "hand-off" and m.get("bez")]
        what = "hand-offs"
        if not ho:      # a section render (hook + second frames) often has no scene hand-off: judge its entrances instead (E-030)
            ho, what = [m for m in r["moves"] if m["kind"] == "entrance" and m.get("bez")], "entrances (no hand-off in this window)"
        ok_ = [m for m in ho if any(ml.curve_distance(m["bez"], c["bez"]) <= G["match_dist"] and c["dur"][0] * 0.8 <= m["dur"] <= c["dur"][1] * 1.25 for c in curves)]
        share = len(ok_) / max(1, len(ho))
        add("Library match", share >= G["match_share_min"], f"{len(ok_)}/{len(ho)} {what} match a learned curve", f"≥ {int(G['match_share_min'] * 100)}% (studio/TRANSITIONS.md)")
    else:
        rows.append((True, f"· Library match · {len(lib.get('refs', []))} reference(s) learned — needs 3 (share reels tagged transitions, then /study)"))
    return rows


def table(r):
    out = ["  t(s)   kind      dur    class         curve (E.bez)              nearest             what"]
    for m in r["moves"]:
        bz = f"E.bez({', '.join(str(v) for v in m['bez'])})" if m.get("bez") else "—"
        out.append(f"  {m['t']:6.2f} {m['kind'][:8]:8} {m['dur']:5.2f}s {m['class']:13} {bz:26} {m['named'][:19]:19} {m['what']}{' [kinetic]' if m['kinetic'] else ''}")
    return "\n".join(out)


def expand(cards):
    """a carousel id (references/inbox/<id>/ with video slides) → <id>/NN per video slide, so learn never aborts on one (E-034)"""
    out = []
    for c in cards:
        d = ROOT / "references/inbox" / c
        if "/" not in c and d.is_dir():
            out += [f"{c}/{p.stem}" for p in sorted(d.glob("*.mp4"))]
        else:
            out.append(c)
    return out


def learn(cards):
    refs, allm = [], []
    old = json.loads(LIB.read_text()) if LIB.exists() else {}
    for c in expand(cards):
        r = analyse(ml.ref_video(c, ROOT))
        refs.append({"id": c, "summary": summary(r)})
        allm += [dict(m, ref=c) for m in r["moves"] if m.get("bez") and m["class"] not in ("cut", "continuous")]
    clusters = []                                  # group similar curves: the reference vocabulary
    for m in sorted(allm, key=lambda m: m["rmse"]):
        for cl in clusters:
            if ml.curve_distance(m["bez"], cl["bez"]) <= 0.06:
                cl["members"].append(m); break
        else:
            clusters.append({"bez": m["bez"], "members": [m]})
    curves = []
    for cl in sorted(clusters, key=lambda c: -len(c["members"]))[:8]:
        ms = cl["members"]
        if len(ms) < 2:
            continue
        ds = sorted(x["dur"] for x in ms)
        q = lambda f: ds[min(len(ds) - 1, int(f * (len(ds) - 1)))]
        curves.append({"bez": cl["bez"], "named": statistics.mode([x["named"] for x in ms]), "class": statistics.mode([x["class"] for x in ms]),
                       "dur": [round(q(.2), 2), round(q(.8), 2)], "count": len(ms), "refs": sorted({x["ref"] for x in ms})})
    # keep what a learner added by hand (spec / hand-read curves) and every label, so a re-learn never wipes them (E-034)
    for c in curves:
        near = min((o for o in old.get("curves", []) if o.get("label")), key=lambda o: ml.curve_distance(c["bez"], o["bez"]), default=None)
        if near is not None and ml.curve_distance(c["bez"], near["bez"]) <= 0.08 and near["label"] not in {x.get("label") for x in curves}:
            c["label"] = near["label"]
        c.setdefault("source", "auto-fit")
        c.setdefault("label", f"{c['class']}-{int(round(c['dur'][0] * 100))}")   # unique, readable: class + shortest duration
    keep = [o for o in old.get("curves", []) if o.get("source") not in (None, "auto-fit", "auto fit", "fit")
            and all(ml.curve_distance(o["bez"], c["bez"]) > 0.06 for c in curves)]
    curves += keep
    alld = [m["dur"] for m in allm]
    lib = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "refs": refs, "curves": curves,
           "durations": {"median": round(statistics.median(alld), 3) if alld else None, "cv": round(statistics.pstdev(alld) / statistics.mean(alld), 2) if len(alld) > 1 else None},
           "gates": {**DEFAULTS, **(json.loads(LIB.read_text()).get("gates", {}) if LIB.exists() else {})}}
    LIB.write_text(json.dumps(lib, indent=1) + "\n")
    print(f"✓ {LIB.relative_to(ROOT)} · {len(refs)} reference(s) · {len(curves)} curve families")
    for c in curves:
        print(f"  E.bez({', '.join(map(str, c['bez']))}) ≈ {c['named']} · {c['class']} · {c['dur'][0]}–{c['dur'][1]}s · ×{c['count']} ({', '.join(c['refs'])})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--video")
    ap.add_argument("--learn", nargs="+")
    a = ap.parse_args()
    if a.learn:
        return learn(a.learn)
    if a.video:
        r = analyse(ml.ref_video(a.video, ROOT)); s = summary(r)
        print(table(r)); print(json.dumps(s, ensure_ascii=False)); return
    if not a.slug:
        ap.error("give a slug, --video or --learn")
    reel = ROOT / "studio/reels" / a.slug
    r = analyse(ml.reel_video(a.slug, ROOT), ml.timeline(reel))
    s = summary(r)
    rows = gates(r, s)
    ok = all(g for g, _ in rows)
    txt = f"{'PASS' if ok else 'FAIL'} · transitions · {a.slug} · {s['moves']} moves ({s['hand_offs']} hand-offs)\n" + "\n".join(t for _, t in rows) + "\n\n" + table(r) + "\n"
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/transitions.txt").write_text(txt)
    (reel / "audit/transitions.json").write_text(json.dumps({"summary": s, **r}, indent=1, default=float) + "\n")
    print(txt.rstrip())
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
