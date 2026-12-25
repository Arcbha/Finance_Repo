#!/usr/bin/env python3
"""trial_log.py <checkout> [--out row.json] [--jobs jobs.json] [--why push|schedule|...] [--now ISO --rev COMMIT]

One check of the seven-day log-only trial: ask wake_gate.py, ask the engine itself on a throwaway copy, compare, write ONE row.
It starts nothing and changes nothing in the checkout. --rev reads an old commit instead (rehearsal and report)."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import wake_gate as W

HERE = Path(__file__).parent


def engine(files, code, now, jobs):
    """the engine's own answer, from a copy that is deleted afterwards"""
    d = tempfile.mkdtemp(prefix="wake-")
    try:
        shutil.copytree(code, f"{d}/engine", ignore=lambda p, n: [x for x in n if not x.endswith(".py") or x.startswith("test_")])
        for folder in ("studio/schedule", "studio/schedule/items", "studio/schedule/runs", "studio/schedule/build", "studio/jobs"):
            Path(d, folder).mkdir(parents=True, exist_ok=True)
            for p in files.names(folder) if folder != "studio/schedule/items" or Gate_has(files, folder) else []: Path(d, p).write_text(files.text(p))
        Path(d, "jobs.json").write_text(json.dumps(jobs or {}))
        env = {"PATH": os.environ["PATH"], "HOME": d, "TZ": "Asia/Kolkata"}                    # no token reaches the engine
        r = subprocess.run([sys.executable, "-B", str(HERE / "engine_view.py"), d, "--now", now.isoformat(), "--jobs", f"{d}/jobs.json"],
                           capture_output=True, text=True, timeout=60, env=env, cwd=d)
        return json.loads(r.stdout) if r.returncode == 0 else {"error": (r.stderr or "no answer").strip()[-300:]}
    except (W.Broken, OSError, ValueError, subprocess.TimeoutExpired) as e: return {"error": f"{type(e).__name__}: {e}"[:300]}
    finally: shutil.rmtree(d, ignore_errors=True)


def Gate_has(files, folder):
    try: files.names(folder); return True
    except W.Broken: return False


def compare(gate, quiet, eng):
    """differences between the two, less the two on purpose: a build whose own push starts it, and one behind a running build"""
    if "error" in eng: return [f"engine gave no answer: {eng['error']}"]
    do = [a["do"] for a in gate["actions"]]
    mine = {"start": sorted(d[6:] for d in do if d.startswith("start ") and d != "start build-now"), "missed": sorted(d[7:] for d in do if d.startswith("missed ")),
            "new": sorted(d for d in do if d.startswith(("continue ", "resume ", "pick cover for ")))}
    out = [f"{k}: check {mine[k]}, engine {eng[k]}" for k in mine if mine[k] != eng[k]]
    says = any(a["do"] == "start build-now" for a in gate["actions"]); held = any("starts build-now" in q or "starts the next one itself" in q for q in quiet)
    if says and not eng["ready"] or eng["ready"] and not says and not held: out.append(f"ready: check {says}, engine {eng['ready'][:2]}")
    return out


def row(root, now, rev=None, jobs=None, why="", code=None, with_engine=True):
    files = W.Commit(root, rev) if rev else W.Folder(root)
    conditions = json.loads((HERE / "conditions.json").read_text())
    gate = W.Gate(files, now, {}, conditions, None, jobs).run()
    eng = engine(files, code or f"{root}/engine", now, jobs) if with_engine else None
    head = rev or subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    return {"at": now.astimezone(W.IST).isoformat(timespec="seconds"), "main": head[:8], "why": why, "verdict": gate["verdict"],
            "actions": [{k: a[k] for k in ("verdict", "do", "why", "fingerprint")} for a in gate["actions"]], "next_check": gate["next_check"],
            "waiting": gate["quiet"], "engine": eng, "differences": compare(gate, gate["quiet"], eng) if eng else [], "branch_jobs": len(jobs or {})}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--out"); ap.add_argument("--jobs"); ap.add_argument("--why", default=""); ap.add_argument("--now"); ap.add_argument("--rev")
    a = ap.parse_args()
    r = row(a.root, W.when(a.now) if a.now else datetime.now(timezone.utc), a.rev, json.loads(Path(a.jobs).read_text()) if a.jobs else None, a.why)
    text = json.dumps(r, indent=1, ensure_ascii=False)
    if a.out: Path(a.out).write_text(text + "\n")
    print(text)
    if r["differences"]: print("::warning::" + "; ".join(r["differences"]), file=sys.stderr)


if __name__ == "__main__":
    main()
