#!/usr/bin/env python3
"""engine/turn_check.py — T47 THE TURN: at ~3 s the hook hands over to the explainer in a DIFFERENT but RELATED visual
language (editor, 2026-11-11: "The first 3 second will be visual hook … after 3 second it needs be of different visual but
related language, it cannot be same like balrampur chini else we lose people. There should be surprise in visual language
but not random").

    python3 engine/turn_check.py <slug>            → audit/turn.{json,txt} + one line; exit 1 on a fail
    python3 engine/turn_check.py <slug> --plan     → declaration + timing only (before any render)

The shot list declares the turn:
    "explainer": {"design_language": "<id from studio/design-languages.json, ≠ opener.design_language>",
                  "shot": "<type of the first explainer shot>",
                  "threads": ["what carries over from the hook: the accent colour, the story's material/object, a motif"],
                  "differs": ["what changes: ground/luminance, hero carrier, composition, display face, motion grammar"],
                  "motivation": "why this world follows the hook in THIS story (the story's own transformation)"}
Checks
  declared   explainer block present; language known and ≠ the hook's; ≥ 1 thread; ≥ 2 differences; a motivation.
  timing     the first explainer shot starts 2.5–4.5 s (the hook owns ~3 s, up to its stake word — never past 4.5 s).
  picture    (needs the section render) hook frames vs explainer frames, same fingerprint as hook_novelty:
             total similarity ≤ TURN_MAX (a real change of language), and the related thread is visible — the hook's
             coloured hues reappear in the explainer (hue overlap ≥ RELATED_MIN) unless the declared thread is not colour.
Calibration 2026-11-11: balrampur v1 (MeltHook → LevelRise, the version the editor called "same like balrampur chini")
measured total 0.609 · colour 0.641 · layout 0.572 · tonal-L overlap 0.929 → must FAIL; TURN_MAX 0.45.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
TURN_MAX = 0.45
RELATED_MIN = 0.10
WIN = (2.5, 4.5)


def _fp(path, t0, t1, n=4):
    import cv2
    import numpy as np
    import hook_novelty as hn
    fr, _ = hn.frames(path, t0, t1, n)
    if not fr:
        return None
    labs = [cv2.cvtColor(f, cv2.COLOR_BGR2LAB) for f in fr]
    lit = [((l[..., 0] > 50).astype(np.uint8)) for l in labs]
    ab = sum(cv2.calcHist([l], [1, 2], k, [16, 16], [0, 256, 0, 256]) for l, k in zip(labs, lit)).ravel()
    lh = sum(cv2.calcHist([l], [0], None, [8], [0, 256]) for l in labs).ravel()
    edges = [cv2.resize(cv2.Canny(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 60, 140), (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for f in fr]
    return {"ab": (ab / (ab.sum() + 1e-9)).tolist(), "L": (lh / (lh.sum() + 1e-9)).tolist(), "hue": hn.hue_hist(fr),
            "edges": [(e / (np.linalg.norm(e) + 1e-9)).tolist() for e in edges], "motion": None}


def check(slug, plan=False):
    import compile as compiler
    reel = ROOT / "studio/reels" / slug
    sl = json.loads((reel / "shotlist.json").read_text())
    op, ex = sl.get("opener") or {}, sl.get("explainer") or {}
    fails, info = [], {}
    langs = json.loads((ROOT / "studio/design-languages.json").read_text())["languages"]
    if not ex:
        fails.append("shotlist.explainer missing — declare the turn's second language (T47)")
    else:
        el = ex.get("design_language")
        if el not in langs:
            fails.append(f"explainer.design_language '{el}' is not in studio/design-languages.json (add it there first)")
        elif el == op.get("design_language"):
            fails.append(f"explainer language '{el}' = the hook's — after ~3 s the reel must change language (T47)")
        if not ex.get("threads"):
            fails.append("explainer.threads empty — name what carries over from the hook (related, not random)")
        if len(ex.get("differs") or []) < 2:
            fails.append("explainer.differs needs ≥ 2 changes (ground/luminance, carrier, composition, face, motion)")
        if not ex.get("motivation"):
            fails.append("explainer.motivation missing — why this world follows the hook in this story")
    _, tl = compiler.compile_reel(slug)
    shots = tl["shots"]
    idx = next((i for i, s in enumerate(shots) if s.get("type") == ex.get("shot")), 1 if len(shots) > 1 else None)
    switch = shots[idx]["at"]["in"] if idx is not None else None
    info["switch_s"] = round(switch, 2) if switch is not None else None
    if switch is None or not (WIN[0] <= switch <= WIN[1]):
        fails.append(f"turn at {info['switch_s']} s — the explainer language must take over between {WIN[0]} and {WIN[1]} s")
    if not plan and switch is not None:
        rd = sorted((reel / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not rd:
            fails.append("no render yet — run with --plan before rendering")
        else:
            import numpy as np
            import hook_novelty as hn
            end = min(switch + 6.0, tl["duration"]) - 0.1
            a, b = _fp(rd[0], 0.3, switch - 0.15), _fp(rd[0], switch + 0.5, end)
            if not a or not b:
                fails.append(f"could not read frames from {rd[0].name}")
            else:
                sim = hn.similarity(a, b)
                hue = round(float(np.minimum(a["hue"], b["hue"]).sum()), 3)
                tone = round(float(np.minimum(a["L"], b["L"]).sum()), 3)
                info.update(render=rd[0].name, similarity=sim, hue_overlap=hue, tone_overlap=tone)
                if sim["total"] > TURN_MAX:
                    fails.append(f"picture barely changes at the turn (similarity {sim['total']} > {TURN_MAX}: colour {sim['colour']} · layout {sim['layout']}) — the explainer still looks like the hook")
                colour_thread = any(w in " ".join(ex.get("threads") or []).lower() for w in ("colour", "color", "accent", "pink", "hue"))
                if colour_thread and hue < RELATED_MIN:
                    fails.append(f"declared colour thread not visible (hue overlap {hue} < {RELATED_MIN}) — related, not random")
    res = {"pass": not fails, "fails": fails, **info, "explainer": ex.get("design_language"), "hook": op.get("design_language")}
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/turn.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    (reel / "audit/turn.txt").write_text(line(res) + "\n")
    return res


def line(res):
    s = res.get("similarity") or {}
    m = f" · similarity {s.get('total')} · hue overlap {res.get('hue_overlap')}" if s else ""
    head = f"{res.get('hook')} → {res.get('explainer')} at {res.get('switch_s')} s{m}"
    return f"PASS · turn · {head}" if res["pass"] else f"FAIL · turn · {head} · " + " · ".join(res["fails"])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    r = check(sys.argv[1], plan="--plan" in sys.argv)
    print(line(r))
    sys.exit(0 if r["pass"] else 1)
