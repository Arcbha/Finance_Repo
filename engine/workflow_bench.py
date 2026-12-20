#!/usr/bin/env python3
"""workflow_bench.py — the offline full-workflow bench (GPT plan P1): replay the engine's own steps on shipped posts' saved
assets, no model call and no purchase, and show which gates the engine alone passes. Per post:

  shipped   carousel.py <slug> --audit on the post as it shipped
  engine    the builder fields removed (layout, medium, palette, chromeColors), refilled by engine/slide_fields.py, audited
            again — a gate that fails only here is a filler fault; one failing in both is the post's own

Runs in a throwaway git worktree (nothing in this checkout is touched); the report lands in
studio/benchmarks/workflow/<run>/report.json + report.md of THIS checkout.

  python3 engine/workflow_bench.py <slug…> [--run-id ID]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("layout", "medium", "palette", "chromeColors")
MARK = re.compile(r"^([✓✗])\s+(.+?)\s+·")


def gates(text):
    """{gate: True|False} from carousel.py's audit lines"""
    out = {}
    for line in text.splitlines():
        m = MARK.match(line.strip())
        if m:
            out[m.group(2)] = m.group(1) == "✓"
    return out


def audit(root, slug):
    t0 = time.time()
    p = subprocess.run([sys.executable, "engine/carousel.py", slug, "--audit", "--no-preview"], cwd=root,
                       capture_output=True, text=True, timeout=900)
    return gates(p.stdout + p.stderr), round(time.time() - t0)


def strip_and_fill(root, slug):
    cj = root / "studio/carousels" / slug / "carousel.json"
    spec = json.loads(cj.read_text())
    for s in spec.get("slides") or []:
        for k in FIELDS:
            s.pop(k, None)
    cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    p = subprocess.run([sys.executable, "engine/slide_fields.py", slug], cwd=root, capture_output=True, text=True, timeout=300)
    if p.returncode not in (0, 1):                     # 1 = a gate still fails after the fill; anything else is a crash
        raise ValueError("slide_fields crashed: " + (p.stderr.strip().splitlines() or ["?"])[-1][:200])
    return (p.stdout.strip().splitlines() or [""])[-1]


def post(root, slug):
    try:
        shipped, s1 = audit(root, slug)
        fill = strip_and_fill(root, slug)
        engine, s2 = audit(root, slug)
    finally:
        subprocess.run(["git", "checkout", "-q", "--", "studio"], cwd=root)
        subprocess.run(["git", "clean", "-fdq", "studio"], cwd=root)
    names = sorted(set(shipped) | set(engine))
    return {"slug": slug, "fill": fill, "seconds": s1 + s2,
            "gates": len(names),
            "shipped_fail": [g for g in names if shipped.get(g) is False],
            "engine_fail": [g for g in names if engine.get(g) is False],
            "filler_fault": [g for g in names if engine.get(g) is False and shipped.get(g) is not False],
            "filler_fixed": [g for g in names if shipped.get(g) is False and engine.get(g) is True]}


def report_md(rows, run_id):
    out = [f"# Offline workflow bench · {run_id}", "",
           "No model call, no purchase: the engine's audit on saved assets, as shipped and with the builder fields refilled "
           "by engine/slide_fields.py.", "",
           "| post | gates | fail as shipped | fail engine-filled | filler faults | fixed by the filler | s |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r.get("error"):
            out.append(f"| {r['slug']} | — | {r['error']} | | | | |")
            continue
        out.append(f"| {r['slug']} | {r['gates']} | {len(r['shipped_fail'])} | {len(r['engine_fail'])} | "
                   f"{', '.join(r['filler_fault']) or '—'} | {', '.join(r['filler_fixed']) or '—'} | {r['seconds']} |")
    faults = sum(len(r.get("filler_fault", [])) for r in rows)
    out += ["", f"Verdict: {'PASS' if not faults else 'FAIL'} — {faults} gate(s) fail only because of the filler."]
    return "\n".join(out) + "\n"


def run(slugs, run_id=None, here=False):
    run_id = run_id or time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    tmp = None
    root = ROOT
    if not here:
        tmp = Path(tempfile.mkdtemp(prefix="wfbench-"))
        root = tmp / "wt"
        subprocess.run(["git", "worktree", "add", "-q", "--detach", str(root), "HEAD"], cwd=ROOT, check=True)
    rows = []
    try:
        for slug in slugs:
            try:
                rows.append(post(root, slug))
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                rows.append({"slug": slug, "error": str(exc)[:200]})
            r = rows[-1]
            print(f"{slug}: " + (r.get("error") or f"{len(r['shipped_fail'])} fail shipped · {len(r['engine_fail'])} engine-filled · "
                                 f"filler faults {r['filler_fault'] or '—'} · {r['seconds']} s"), flush=True)
    finally:
        if tmp:
            subprocess.run(["git", "worktree", "remove", "--force", str(root)], cwd=ROOT)
            shutil.rmtree(tmp, ignore_errors=True)
    out = ROOT / "studio/benchmarks/workflow" / run_id
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps({"run": run_id, "posts": rows}, indent=1, ensure_ascii=False) + "\n")
    (out / "report.md").write_text(report_md(rows, run_id))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--run-id")
    ap.add_argument("--here", action="store_true", help="run in this checkout (a scratch clone or CI only: it rewrites studio/)")
    a = ap.parse_args()
    rows = run(a.slugs, a.run_id, a.here)
    sys.exit(1 if any(r.get("filler_fault") or r.get("error") for r in rows) else 0)


if __name__ == "__main__":
    main()
