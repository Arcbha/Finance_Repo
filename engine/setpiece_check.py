#!/usr/bin/env python3
"""engine/setpiece_check.py — section 3, the INDUSTRY SET PIECE (studio/SECTIONS.md, studio/SETPIECES.md).

Editor, 2026-11-11: "third would be something like what we were making earlier at spacex level, such unique animation specific
to industry."

    python3 engine/setpiece_check.py <slug>          → audit/setpiece.{json,txt} + one line; exit 1 on a fail
    python3 engine/setpiece_check.py <slug> --plan   → declaration + placement only (before any render)

The shot list declares
    "setpiece": {"shot": "<type of the bespoke shot>", "industry": "…", "device": "the industry object/process the data becomes",
                 "data": "which real figures drive it", "why_only_this_industry": "…", "entry": "…", "exit": "…"}
Checks
  declared   every field present and non-trivial (device/why ≥ 4 words).
  bespoke    the shot is reel-local (studio/reels/<slug>/shots/<shot>.js) — a set piece is built for its story.
  placement  it starts after the explainer's first shot and at or after 8 s (S1 + S2 come first), and lasts ≥ 3 s.
  data       the shot file reads the story's data (props from prices:/figures: or E.fig), never only typed numbers.
  repeat     its device shares no 2-word phrase with a device in studio/SETPIECES.md's library table (a renamed repeat).
  picture    (render) S2 frames vs S3 frames, turn_check's structure similarity: > SP_MAX is a WARNING (the jump should
             read as a pattern interrupt — scale, viewpoint or medium), reported with its value; not yet a fail (to calibrate).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
SP_MAX = 0.55
FIELDS = ("shot", "industry", "device", "data", "why_only_this_industry", "entry", "exit")


def words(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def check(slug, plan=False):
    import compile as compiler
    reel = ROOT / "studio/reels" / slug
    sl = json.loads((reel / "shotlist.json").read_text())
    sp, ex = sl.get("setpiece") or {}, sl.get("explainer") or {}
    fails, warns, info = [], [], {}
    miss = [f for f in FIELDS if not str(sp.get(f, "")).strip()]
    if miss:
        fails.append("setpiece missing " + ", ".join(miss))
    for f in ("device", "why_only_this_industry"):
        if sp.get(f) and len(words(sp[f])) < 4:
            fails.append(f"setpiece.{f} too thin — say what object/process the data becomes and why only this industry has it")
    shot = sp.get("shot")
    f = reel / "shots" / f"{shot}.js"
    if shot and not f.exists():
        fails.append(f"set piece '{shot}' is not a reel-local shot (shots/{shot}.js) — build it for this story")
    elif shot:
        src = f.read_text()
        if not re.search(r"E\.fig|\.points|\.first|\.last|figure|prices|p\.\w+\.(value|display)", src):
            fails.append(f"shots/{shot}.js never reads the story's data (prices:/figures: props, E.fig) — the real figure must drive the object")
    _, tl = compiler.compile_reel(slug)
    shots = tl["shots"]
    i3 = next((i for i, s in enumerate(shots) if s.get("type") == shot), None)
    i2 = next((i for i, s in enumerate(shots) if s.get("type") == ex.get("shot")), None)
    if shot and i3 is None:
        fails.append(f"set piece '{shot}' is not in the timeline")
    if i3 is not None:
        t0 = shots[i3]["at"]["in"]
        t1 = shots[i3 + 1]["at"]["in"] if i3 + 1 < len(shots) else tl["duration"]
        info.update(start_s=round(t0, 2), end_s=round(t1, 2))
        if i2 is not None and i3 <= i2:
            fails.append("the set piece must come after the explainer")
        if t0 < 8.0:
            fails.append(f"set piece starts at {t0:.2f} s — S1 and S2 come first (≥ 8 s)")
        if t1 - t0 < 3.0:
            fails.append(f"set piece lasts {t1 - t0:.2f} s — give the mechanism ≥ 3 s")
    lib = (ROOT / "studio/SETPIECES.md").read_text() if (ROOT / "studio/SETPIECES.md").exists() else ""
    rows = [r for r in lib.splitlines() if r.startswith("| ") and slug not in r and not r.startswith("| Reel") and not r.startswith("| ---")]
    mine = words(sp.get("device", ""))
    STOP = {"the", "a", "an", "of", "as", "in", "on", "for", "to", "and", "into", "its", "it", "with", "by", "at", "from", "that", "is", "are", "data", "price"}
    bigr = {" ".join(mine[k:k + 2]) for k in range(len(mine) - 1) if not (mine[k] in STOP or mine[k + 1] in STOP)}   # content pairs only
    for r in rows:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if len(cells) >= 5:
            dv = words(cells[4])
            hit = bigr & {" ".join(dv[k:k + 2]) for k in range(len(dv) - 1) if not (dv[k] in STOP or dv[k + 1] in STOP)}
            if hit:
                fails.append(f"device repeats {cells[0]}'s set piece ({sorted(hit)[0]!r}) — invent past the library")
    if not plan and i3 is not None and i2 is not None:
        rd = sorted((reel / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
        if rd:
            import numpy as np
            import hook_novelty as hn
            import turn_check as tc
            s2a, s3a = shots[i2]["at"]["in"], shots[i3]["at"]["in"]
            a, b = tc._fp(rd[0], s2a + 0.5, s3a - 0.15), tc._fp(rd[0], s3a + 0.4, min(info["end_s"], s3a + 6) - 0.1)
            if a and b:
                lay = hn.similarity(a, b)["layout"]
                tone = float(np.minimum(a["L"], b["L"]).sum()); ab = float(np.minimum(a["ab"], b["ab"]).sum())
                st = round(0.35 * tone + 0.25 * ab + 0.40 * lay, 3)
                info.update(render=rd[0].name, s2_s3_structure=st)
                if st > SP_MAX:
                    warns.append(f"S2→S3 structure {st} > {SP_MAX}: the set piece may read as more of the explainer — jump scale, viewpoint or medium")
        else:
            fails.append("no render yet — run with --plan before rendering")
    res = {"pass": not fails, "fails": fails, "warnings": warns, **info, "setpiece": sp}
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/setpiece.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    (reel / "audit/setpiece.txt").write_text(line(res) + "\n")
    return res


def line(res):
    sp = res.get("setpiece") or {}
    head = f"{sp.get('shot')} · {sp.get('industry')} · {res.get('start_s')}–{res.get('end_s')} s"
    if res.get("s2_s3_structure") is not None:
        head += f" · S2→S3 structure {res['s2_s3_structure']}"
    w = (" · ⚠ " + " · ".join(res["warnings"])) if res.get("warnings") else ""
    return (f"PASS · set piece · {head}" if res["pass"] else f"FAIL · set piece · {head} · " + " · ".join(res["fails"])) + w


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    r = check(sys.argv[1], plan="--plan" in sys.argv)
    print(line(r))
    sys.exit(0 if r["pass"] else 1)
