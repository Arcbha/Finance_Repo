#!/usr/bin/env python3
"""engine/flowviz.py — the daily flow chart reel (editor 2026-12-10).

A 9:16 looping reel: one Sankey-family chart (where the money goes · a split of one total · a rank flow
between two years) with dash particles drifting along every band, on paper, in the reference house look.
Spec: engine/FLOWVIZ.md. Runtime: engine/runtime/flowviz/ (HTML canvas) · capture: engine/flowviz_capture.py.

    python3 engine/flowviz.py new <slug> --look A|B|C            scaffold studio/flowviz/<slug>/ (flow.json + color.json)
    python3 engine/flowviz.py check <slug|dir>                   spec + figures + layout gates (no render)
    python3 engine/flowviz.py stills <slug|dir> [0,60]           PNG frames → <dir>/stills/
    python3 engine/flowviz.py render <slug|dir>                  check → colour gate → MP4 → loop gate → <dir>/out/<slug>.mp4
    python3 engine/flowviz.py compare <slug|dir> <ref.mp4> [sec] side by side (reference | ours) → <dir>/compare.jpg (+ compare.mp4)
    python3 engine/flowviz.py topics [--add <slug>]              topic rotation: last 30 days, which side is due / record a post
"""
import json, subprocess, sys, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "studio" / "flowviz"
CAPTURE = ROOT / "engine" / "flowviz_capture.py"
LOOKS = json.loads((BASE / "looks.json").read_text()) if (BASE / "looks.json").exists() else {}


def resolve(arg):
    p = Path(arg)
    if p.is_dir(): return p.resolve()
    for q in (BASE / arg, BASE / "calibration" / arg):
        if q.is_dir(): return q
    sys.exit(f"✗ flowviz: no folder {arg}")


def load(d):
    return json.loads((d / "flow.json").read_text())


# ---------------------------------------------------------------- checks
def check(d, quiet=False):
    s = load(d)
    errs, warns = [], []
    nodes = {n["id"]: n for n in s.get("nodes", [])}
    cols = {c["id"] for c in s.get("columns", [])}
    for n in nodes.values():
        if n.get("col") not in cols: errs.append(f"node {n['id']}: unknown column {n.get('col')}")
        if not isinstance(n.get("value"), (int, float)) or n["value"] <= 0: errs.append(f"node {n['id']}: value must be > 0")
        c = n.get("color")
        if c and c not in s["palette"]: errs.append(f"node {n['id']}: colour '{c}' not in the palette")
    ins, outs = {}, {}
    for l in s.get("links", []):
        if l["from"] not in nodes or l["to"] not in nodes: errs.append(f"link {l['from']}→{l['to']}: unknown node"); continue
        outs.setdefault(l["from"], []).append(l); ins.setdefault(l["to"], []).append(l)
    # the money adds up: every node's bands equal its value (rank charts: each end against its own column)
    tol = s.get("tolerance", 0.006)
    for nid, n in nodes.items():
        v = n["value"]
        if nid in outs:
            o = sum(l["value"] for l in outs[nid])
            if abs(o - v) > tol * max(v, 1) and s.get("grammar") != "rank": errs.append(f"node {nid}: out-bands {o:g} ≠ value {v:g}")
        if nid in ins:
            i = sum(l.get("valueTo", l["value"]) for l in ins[nid])
            if abs(i - v) > tol * max(v, 1): errs.append(f"node {nid}: in-bands {i:g} ≠ value {v:g}")
    # the printed figure is the plotted figure: a label's first number must equal the node value (× labelUnit)
    import re
    for n in nodes.values():
        texts = []
        def walk(o):
            if isinstance(o, dict):
                if isinstance(o.get("t"), str): texts.append(o["t"])
                for k, v in o.items():
                    if k != "o": walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(n.get("label")); walk(n.get("labels"))
        nums = [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])(\d[\d,]*\.?\d*)", " ".join(texts))]
        if n.get("noValueLabel") or not nums: continue
        want = n["value"] * n.get("labelUnit", s.get("labelUnit", 1))
        if not any(abs(x - want) <= max(0.051, 0.006 * want) for x in nums):
            errs.append(f"node {n['id']}: label shows {nums[:3]} but the bar is {want:g}")
    # sources: two per post (house rule) unless a calibration replica
    if not s.get("calibration") and not str(d).startswith(str(BASE / "calibration")):
        src = s.get("sources", [])
        if len(src) < 2: errs.append("sources: need two independent sources (flow.json \"sources\": [{name,url,figures}])")
        if "Rupee Magazine" not in json.dumps(s.get("brand", {})) and (s.get("brand", {}) or {}).get("show") is False:
            errs.append("brand: the post needs The Rupee Magazine mark")
    if not (d / "color.json").exists(): errs.append("color.json missing (looks.json palette as the editor's palette, or the colorist)")
    if not quiet:
        for w in warns: print("  ⚠", w)
        for e in errs: print("  ✗", e)
        print(("✓" if not errs else "✗") + f" flowviz check {d.name}: {len(errs)} error(s)")
    return not errs


def layout_gate(d, layout):
    """text never collides and never leaves the frame"""
    errs = []
    boxes = [b for b in layout["boxes"] if b["w"] > 0 and b["h"] > 0]
    for b in boxes:
        if b["x"] < 0 or b["y"] < 0 or b["x"] + b["w"] > 720 or b["y"] + b["h"] > 1280:
            errs.append(f"text off the frame: {b['text'][:30]!r}")
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a.get("el") is not None and a.get("el") == b.get("el"): continue   # lines inside one block are set by its line-height
            ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            if ox > 1.5 and oy > 1.5:
                errs.append(f"text overlap: {a['text'][:24]!r} × {b['text'][:24]!r}")
    for e in errs: print("  ✗", e)
    print(("✓" if not errs else "✗") + f" layout gate: {len(boxes)} text blocks, {len(errs)} problem(s)")
    return not errs


# ---------------------------------------------------------------- capture
def capture(d, outdir, mode, arg):
    r = subprocess.run([sys.executable, str(CAPTURE), str(d / "flow.json"), str(outdir), mode, arg], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("✗ capture failed:\n" + r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def stills(d, frames="0"):
    out = d / "stills"
    info = capture(d, out, "stills", frames)
    layout_gate(d, json.loads((out / "layout.json").read_text()))
    print(f"✓ stills → {out}  ({info['particles']} dashes, loop {info['frames']} frames)")
    return out


def loop_gate(d, frames):
    """the clip loops without a seam: frame N is frame 0, and the last→first step looks like any other step (lossless frames)"""
    import numpy as np
    from PIL import Image
    tmp = d / "stills" / "loop"
    capture(d, tmp, "stills", f"0,1,{frames - 1},{frames}")
    L = lambda n: np.asarray(Image.open(tmp / f"frame-{n:04d}.png").convert("L"), dtype=float)
    f0, f1, fl, fn = L(0), L(1), L(frames - 1), L(frames)
    step, seam, wrap = np.abs(f1 - f0).mean(), np.abs(f0 - fl).mean(), np.abs(fn - f0).mean()
    ok = wrap < 0.01 and seam <= step * 1.5 + 0.02
    print(("✓" if ok else "✗") + f" loop gate: frame {frames} vs 0 differ by {wrap:.3f}; seam step {seam:.3f} vs normal step {step:.3f}")
    return ok


def render(d):
    s = load(d)
    if not check(d): sys.exit(1)
    g = subprocess.run([sys.executable, str(ROOT / "engine" / "color_gate.py"), str(d)])
    if g.returncode != 0: sys.exit("✗ colour gate blocked the render")
    out = d / "out"; out.mkdir(exist_ok=True)
    mp4 = out / f"{d.name}.mp4"
    info = capture(d, d / "stills", "video", str(mp4))
    lay = layout_gate(d, json.loads((d / "stills" / "layout.json").read_text()))
    lp = loop_gate(d, info["frames"])
    verdict = "PASS" if lay and lp else "FAIL"
    (d / "audit.txt").write_text(f"{verdict} · flowviz · look {s.get('look', '?')} · checks ✓ · colour gate ✓ · layout {'✓' if lay else '✗'} · loop {'✓' if lp else '✗'}\n")
    print(f"{'✓' if lay and lp else '✗'} render → {mp4}  ({s['seconds']} s loop, 1080×1920, silent track)")
    if not str(d).startswith(str(BASE / "calibration")): preview(d, mp4, verdict)
    return mp4


def preview(d, mp4, verdict):
    """phone-size copy + one entry in studio/previews/index.json (RM Inbox → Studio → Reels), same contract as engine/preview.py"""
    from datetime import datetime, timezone
    s, slug, out = load(d), d.name, ROOT / "studio/previews"
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-crf", "24",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(out / f"{slug}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=360:640", "-q:v", "4", str(out / f"{slug}.jpg")], check=True)
    entry = {"slug": slug, "title": s["title"]["text"].replace("\n", " ").replace("**", "").replace("__", ""), "angle": s.get("about", ""),
             "theme": "flowviz", "captions": "none", "moves": 0, "duration": s["seconds"], "timing": "loop",
             "audit": verdict, "critic": "—", "mp4": f"studio/previews/{slug}.mp4", "poster": f"studio/previews/{slug}.jpg",
             "mb": round((out / f"{slug}.mp4").stat().st_size / 1e6, 1), "rendered": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    p = out / "index.json"
    idx = json.loads(p.read_text()) if p.exists() else {"version": 1, "reels": []}
    idx["reels"] = [e for e in idx["reels"] if e["slug"] != slug] + [entry]
    idx["reels"].sort(key=lambda e: e["rendered"], reverse=True)
    p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ preview → studio/previews/{slug}.mp4 ({entry['mb']} MB) · RM Inbox → Studio")


def topics(add=None):
    """topic rotation (FLOWVIZ §2): no subject twice in 30 days, company and macro alternate"""
    from datetime import date, timedelta
    p = BASE / "topics.json"
    led = json.loads(p.read_text()) if p.exists() else {"about": "flowviz topic ledger — engine/flowviz.py topics", "posts": []}
    if add:
        s = load(resolve(add))
        t = s.get("topic", {})
        led["posts"] = [x for x in led["posts"] if x["slug"] != add] + [{"slug": add, "date": add[-10:], "subject": t.get("subject", s["id"]), "side": "company", "look": s.get("look", "?")}]
        p.write_text(json.dumps(led, indent=1, ensure_ascii=False) + "\n")
        print(f"✓ topics: {add} recorded"); return
    cut = (date.today() - timedelta(days=30)).isoformat()
    recent = [x for x in led["posts"] if x["date"] >= cut]
    for x in recent: print(f"  {x['date']} · {x['side']:7} · look {x['look']} · {x['subject']}")
    last = recent[-1]["side"] if recent else "macro"
    looks = [x["look"] for x in recent[-2:]]
    print(f"due: company (high consumer recall only — Adani, Reliance, Zomato, Ather, Tata, IndiGo…; macro paused, editor 2026-12-15) · rested subjects: {', '.join(x['subject'] for x in recent) or 'none'}"
          + (f" · look {looks[-1]} ran last — prefer another" if looks else ""))


def compare(d, ref, sec="2"):
    s = load(d)
    st = d / "stills"
    f = int(float(sec) * s.get("fps", 30))
    capture(d, st, "stills", str(f))
    ours = st / f"frame-{f:04d}.png"
    refpng = st / "ref.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(sec), "-i", str(ref), "-frames:v", "1", str(refpng)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(refpng), "-i", str(ours), "-filter_complex",
                    "[0]scale=1080:1920[a];[a][1]hstack", "-q:v", "3", str(d / "compare.jpg")], check=True)
    mp4 = d / "out" / f"{d.name}.mp4"
    if mp4.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(ref), "-i", str(mp4), "-filter_complex",
                        "[0]scale=1080:1920,fps=30[a];[a][1:v]hstack,scale=1080:-2[v]", "-map", "[v]", "-t", str(s["seconds"]),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(d / "compare.mp4")], check=True)
    print(f"✓ compare → {d / 'compare.jpg'}" + (f" + compare.mp4" if mp4.exists() else ""))


def new(slug, look):
    d = BASE / slug
    if d.exists(): sys.exit(f"✗ {d} exists")
    if look not in LOOKS: sys.exit(f"✗ look {look}: one of {', '.join(LOOKS)}")
    d.mkdir(parents=True)
    L = LOOKS[look]
    tpl = json.loads((BASE / L["template"]).read_text())
    tpl.update({"id": slug, "look": look, "topic": {"subject": "", "side": "company|macro"}, "about": "", "calibration": False, "sources": [], "brand": dict(L.get("brand", {"x": 548, "y": 1034, "r": 16}), lines=["The Rupee", "Magazine"], letter="R")})
    tpl.pop("calibration", None)
    (d / "flow.json").write_text(json.dumps(tpl, indent=1, ensure_ascii=False))
    write_color(d, look)
    print(f"✓ {d}/flow.json from look {look} ({L['name']}) — replace nodes, links, words, sources")


def write_color(d, look):
    L = LOOKS[look]
    pal = json.loads((BASE / L["template"]).read_text())["palette"]
    tokens = {}
    for k, v in pal.items():
        if isinstance(v, str): tokens[k] = v
        else:
            for part, hx in v.items(): tokens[f"{k}_{part}"] = hx
    (d / "color.json").write_text(json.dumps({
        "chosen_by": "editor",
        "editor_palette": "Reference look " + look + " colours, exactly (editor 2026-12-10: \"Take the reference colours exactly so that we can check our content matches 100% to his, which is the agenda\")",
        "look": look, **tokens}, indent=1, ensure_ascii=False))


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    cmd = a[0]
    if cmd == "new": new(a[1], a[a.index("--look") + 1] if "--look" in a else "A")
    elif cmd == "check": sys.exit(0 if check(resolve(a[1])) else 1)
    elif cmd == "stills": stills(resolve(a[1]), a[2] if len(a) > 2 else "0")
    elif cmd == "render": render(resolve(a[1]))
    elif cmd == "compare": compare(resolve(a[1]), a[2], a[3] if len(a) > 3 else "2")
    elif cmd == "color": write_color(resolve(a[1]), a[2])
    elif cmd == "topics": topics(a[a.index("--add") + 1] if "--add" in a else None)
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
