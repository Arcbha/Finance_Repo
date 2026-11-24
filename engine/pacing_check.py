#!/usr/bin/env python3
"""engine/pacing_check.py — the reel's rhythm, measured off the render (and its timeline, for a studio reel).

    python3 engine/pacing_check.py <slug>                 → studio/reels/<slug>/audit/pacing.{txt,json}
    python3 engine/pacing_check.py --video <mp4|card id>  → print only
    python3 engine/pacing_check.py --learn <card id …>    → studio/pacing-profile.json (the pacer agent writes PACING.md from it)

What "robotic" looks like in numbers: hits on a metronome (every gap the same length), one energy level all the way
through (no build, no breath), beats all the same length, and — once the voice is real — hits that miss the words.
  Hits             moments something lands (content events: entrances, snaps, counts, caption changes)
  Gap rhythm       median gap between hits, its variation (CV) and the metronome share (gaps within ±12 % of the median)
  Longest gap      the longest stretch with nothing landing (≤ 1.5 s, a read-breather at most)
  Energy arc       motion per second ÷ the reel's median: hook (0–3 s), contrast (p80 ÷ p20 — too low = one flat level,
                   too high = stop-start), still seconds (< 25 % of the median: the frame has stopped), reads (calm ≥ 0.6 s)
  Beat lengths     shot lengths from build/timeline.json: variation and repeats
  Word sync        (final timing only) share of hits within 0.12 s of a word onset; emphasised words with a hit on them
Gates come from studio/pacing-profile.json (learned from the references the editor shares) or the defaults below.
"""
import argparse, json, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import motionlib as ml  # noqa: E402

PROFILE = ROOT / "studio/pacing-profile.json"
# calibrated 2026-11-09 on golden v3, x-sol-launch-1m and ig-DfKFK7RJdjl (still 0–17 %, contrast 8.5–10, gap CV 0.35–0.78,
# metronome 18–31 %) against us-stocks-3-risks v2 (still 32 %, contrast 28: bursts of motion between dead-still seconds)
HOUSE = {"gap_max": 1.5, "metronome_max": 0.26, "still_max": 0.2, "still_run_max": 1.5, "gap_cv_min": 0.3, "hook_energy_min": 0.51, "contrast_hi": 15.0}   # editor-set ceilings/floors
DEFAULTS = {"gap_max": 1.5, "gap_cv_min": 0.3, "metronome_max": 0.35, "hook_energy_min": 0.7, "contrast_range": [2.0, 15.0],
            "still_max": 0.2, "still_run_max": 1.5, "beat_cv_min": 0.3, "sync_min": 0.6, "emph_hit_min": 0.6}


def analyse(video, tl=None):
    fps, D = ml.tile_diffs(video)
    dur = (len(D) + 1) / fps
    hits = ml.events(fps, D)
    gaps = np.diff([0.0] + hits + [dur])
    med = float(np.median(gaps)) if len(gaps) else 0
    energy_f = D.reshape(len(D), -1).mean(axis=1)
    sec = int(np.ceil(dur))
    per_s = np.array([energy_f[int(s * fps):int((s + 1) * fps)].mean() if int(s * fps) < len(energy_f) else 0 for s in range(sec)])
    em = float(np.median(per_s[per_s > 0])) if (per_s > 0).any() else 1.0
    rel = per_s / (em + 1e-9)
    # reads: ≥ 0.6 s whose frame energy stays under 40 % of the median frame energy
    calm = energy_f < 0.4 * float(np.median(energy_f))
    reads, run = [], 0
    for i, c in enumerate(calm):
        run = run + 1 if c else 0
        if run == int(0.6 * fps):
            reads.append(round((i - run + 1) / fps, 2))
    marks = [0.0] + reads + [dur]
    out = {"duration": round(dur, 2), "hits": len(hits), "hits_per_10s": round(len(hits) / dur * 10, 1), "hit_times": [round(h, 2) for h in hits],
           "gap_median": round(med, 2), "gap_cv": round(float(np.std(gaps) / (np.mean(gaps) + 1e-9)), 2),
           "metronome_share": round(float(np.mean(np.abs(gaps - med) <= 0.12 * med)) if med else 0, 2),
           "gap_longest": round(float(gaps.max()), 2), "gap_longest_at": round(float(([0.0] + hits)[int(gaps.argmax())]), 2),
           "hook_energy": round(float(rel[:3].mean()), 2), "contrast": round(float(np.percentile(rel, 80) / max(0.05, np.percentile(rel, 20))), 2),
           "reads": reads, "no_read_longest": round(float(np.diff(marks).max()), 2),
           "still_share": round(float(np.mean(rel < 0.25)), 2), "still_run": round(float(max((len(x) for x in "".join("s" if v < 0.25 else "." for v in rel).split(".")), default=0)), 1),
           "energy_per_s": [round(float(x), 2) for x in rel]}
    if tl:
        ins = [s["at"]["in"] for s in tl["shots"]] + [tl["duration"]]
        beats = [round(b - a, 2) for a, b in zip(ins, ins[1:]) if b - a > 0.05]
        out["beats"] = beats
        out["beat_cv"] = round(statistics.pstdev(beats) / statistics.mean(beats), 2) if len(beats) > 1 else None
        out["timing"] = tl.get("timingsSource") or "final"
        words = [w for c in tl.get("captions", []) for w in c.get("words", []) if w.get("sp", True)]
        onsets = sorted({w["at"] for w in words})
        if onsets and hits:
            d = [min(abs(h - o) for o in onsets) for h in hits]
            out["sync"] = round(float(np.mean(np.array(d) <= 0.12)), 2)
            emph = [w["at"] for w in words if w.get("k")]
            out["emph_hit"] = round(float(np.mean([min(abs(e - h) for h in hits) <= 0.15 for e in emph])), 2) if emph else None
    return out


def gates(r):
    prof = json.loads(PROFILE.read_text()) if PROFILE.exists() else {}
    G = {**DEFAULTS, **prof.get("gates", {})}
    rows = []
    add = lambda name, ok, seen, want: rows.append((ok, f"{'✓' if ok else '✗'} {name} · {seen} · want {want}"))
    add("Longest gap", r["gap_longest"] <= G["gap_max"], f"{r['gap_longest']}s at {r['gap_longest_at']}s", f"≤ {G['gap_max']}s")
    add("Gap rhythm", r["gap_cv"] >= G["gap_cv_min"] and r["metronome_share"] <= G["metronome_max"],
        f"median {r['gap_median']}s · CV {r['gap_cv']} · metronome {int(r['metronome_share'] * 100)}%", f"CV ≥ {G['gap_cv_min']}, ≤ {int(G['metronome_max'] * 100)}% of gaps on the median (no metronome)")
    add("Hook energy", r["hook_energy"] >= G["hook_energy_min"], f"{r['hook_energy']}× the median", f"≥ {G['hook_energy_min']}× in 0–3 s")
    lo_, hi_ = G["contrast_range"]
    add("Energy contrast", lo_ <= r["contrast"] <= hi_, f"p80/p20 {r['contrast']}", f"{lo_}–{hi_} (below = one flat level; above = stop-start)")
    add("Still run", r["still_run"] <= G.get("still_run_max", 1.5), f"longest still run {r['still_run']}s", "≤ 1.5 s — a dark or settled screen still needs something bright moving (E-046)")
    add("Stop-start", r["still_share"] <= G["still_max"], f"{int(r['still_share'] * 100)}% of seconds still · longest still run {r['still_run']}s", f"≤ {int(G['still_max'] * 100)}% — ambient motion never stops (AGENTS: every frame in motion)")
    rows.append((True, f"· Reads · {len(r['reads'])} calm read(s) · longest run without one {r['no_read_longest']}s"))
    if r.get("beat_cv") is not None:
        add("Beat lengths", r["beat_cv"] >= G["beat_cv_min"], f"{len(r['beats'])} beats {r['beats']} · CV {r['beat_cv']}", f"CV ≥ {G['beat_cv_min']}")
    if r.get("sync") is not None:
        if r.get("timing") == "estimate":
            rows.append((True, f"· Word sync · {int(r['sync'] * 100)}% of hits on a word (estimated timing — judged after the voice)"))
        else:
            add("Word sync", r["sync"] >= G["sync_min"] and (r.get("emph_hit") is None or r["emph_hit"] >= G["emph_hit_min"]),
                f"{int(r['sync'] * 100)}% of hits on a word onset · emphasised words hit {int((r.get('emph_hit') or 0) * 100)}%", f"≥ {int(G['sync_min'] * 100)}% · ≥ {int(G['emph_hit_min'] * 100)}%")
    if not prof.get("refs"):
        rows.append((True, "· Profile · defaults (no references learned yet — share reels tagged pacing, then /study)"))
    else:
        rows.append((True, f"· Profile · learned from {len(prof['refs'])} reference(s): {', '.join(x['id'] for x in prof['refs'])}"))
    return rows


def learn(cards):
    refs = []
    for c in cards:
        r = analyse(ml.ref_video(c, ROOT))
        ref = {"id": c, **{k: r[k] for k in ("duration", "hits_per_10s", "gap_median", "gap_cv", "metronome_share", "gap_longest", "hook_energy", "contrast", "still_share", "no_read_longest")}}
        # the sound clock (engine/rhythm.py): how many visual hits land on a music beat / strong onset / spoken word.
        # Recorded for the pacer to learn from; not a gate until enough references carry it.
        import rhythm
        cd = ROOT / "references/cards" / c
        if (cd / "audio.json").exists():
            a = json.loads((cd / "audio.json").read_text())
            ref["tempo"] = a.get("tempo")
            ref["beat_sync"] = rhythm.sync(r["hit_times"], a.get("beats", []), 0.08)
            ref["onset_sync"] = rhythm.sync(r["hit_times"], a.get("strong_onsets", []), 0.08)
        if (cd / "words.json").exists():
            w = json.loads((cd / "words.json").read_text())["words"]
            ref["word_sync"] = rhythm.sync(r["hit_times"], [x["at"] for x in w], 0.12)
            ref["wpm"] = round(len(w) / max(1e-3, w[-1]["end"] - w[0]["at"]) * 60) if len(w) > 1 else None
        refs.append(ref)
    col = lambda k: [x[k] for x in refs]
    lo = lambda k, f=0.85: round(min(col(k)) * f, 2)
    hi = lambda k, f=1.15: round(max(col(k)) * f, 2)
    # Learning may TIGHTEN a gate, never loosen it past the house ceilings (E-033: the loosest reference used to set the gate —
    # one reel with 39 % even gaps moved the metronome gate 26 % → 45 %). Gates come from the 75th percentile, not the max.
    import numpy as np
    p75 = lambda k, f=1.1: round(float(np.percentile(col(k), 75)) * f, 2)
    p25 = lambda k, f=0.9: round(float(np.percentile(col(k), 25)) * f, 2)
    gates_ = {**DEFAULTS, "gap_cv_min": max(HOUSE["gap_cv_min"], p25("gap_cv")), "metronome_max": min(HOUSE["metronome_max"], p75("metronome_share")),
              "hook_energy_min": max(HOUSE["hook_energy_min"], p25("hook_energy")),
              "contrast_range": [max(2.0, lo("contrast", 0.6)), min(HOUSE["contrast_hi"], p75("contrast", 1.5))], "still_max": max(0.1, min(HOUSE["still_max"], p75("still_share", 1.2))),
              "gap_max": min(HOUSE["gap_max"], max(1.0, p75("gap_longest", 1.0)))}
    prof = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "refs": refs, "gates": gates_,
            "targets": {"hits_per_10s": [lo("hits_per_10s", 1), hi("hits_per_10s", 1)], "gap_median": [lo("gap_median", 1), hi("gap_median", 1)]}}
    PROFILE.write_text(json.dumps(prof, indent=1) + "\n")
    print(f"✓ {PROFILE.relative_to(ROOT)} · {len(refs)} reference(s)")
    for x in refs:
        print(f"  {x['id']}: {x['hits_per_10s']} hits/10s · gap {x['gap_median']}s CV {x['gap_cv']} · metronome {int(x['metronome_share'] * 100)}% · hook {x['hook_energy']}× · contrast {x['contrast']} · still {int(x['still_share'] * 100)}%")
        snd = " · ".join(f"{k} {x[k]}" for k in ("tempo", "beat_sync", "onset_sync", "word_sync", "wpm") if x.get(k) is not None)
        if snd:
            print(f"    sound: {snd}")
    print("  gates:", json.dumps(gates_))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--video")
    ap.add_argument("--learn", nargs="+")
    a = ap.parse_args()
    if a.learn:
        return learn(a.learn)
    if a.video:
        r = analyse(ml.ref_video(a.video, ROOT))
        print(json.dumps({k: v for k, v in r.items() if k not in ("energy_per_s", "hit_times")})); return
    if not a.slug:
        ap.error("give a slug, --video or --learn")
    reel = ROOT / "studio/reels" / a.slug
    r = analyse(ml.reel_video(a.slug, ROOT), ml.timeline(reel))
    rows = gates(r)
    ok = all(g for g, _ in rows)
    spark = "".join(" ▁▂▃▄▅▆▇█"[min(8, int(x * 3))] for x in r["energy_per_s"])
    txt = (f"{'PASS' if ok else 'FAIL'} · pacing · {a.slug} · {r['duration']}s · {r['hits']} hits ({r['hits_per_10s']}/10 s)\n" + "\n".join(t for _, t in rows)
           + f"\n\nenergy per second (÷ median): {spark}\nreads at: {', '.join(f'{t}s' for t in r['reads']) or 'none'}\n")
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/pacing.txt").write_text(txt)
    (reel / "audit/pacing.json").write_text(json.dumps(r, indent=1) + "\n")
    print(txt.rstrip())
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
