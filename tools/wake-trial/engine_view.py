#!/usr/bin/env python3
"""engine_view.py <folder> [--now ISO] [--jobs jobs.json]: what the engine's own functions would start right now, as JSON.

THE FOLDER IS CHANGED: the engine marks old jobs dead and writes requests. trial_log.py always passes a throwaway copy and never the checkout.
A folder with a .git in it is refused. Nothing here can push, start a workflow or call a model."""
import argparse, contextlib, io, json, re, sys
from datetime import datetime
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("folder"); ap.add_argument("--now"); ap.add_argument("--jobs"); a = ap.parse_args()
root = Path(a.folder).resolve()
if (root / ".git").exists(): sys.exit("refused: this is a checkout, not a throwaway copy")
sys.path.insert(0, str(root / "engine")); sys.dont_write_bytecode = True
import build_now, jobs, schedule
at = datetime.fromisoformat(a.now) if a.now else datetime.now().astimezone()


class Clock(datetime):
    @classmethod
    def now(cls, tz=None): return at.astimezone(tz) if tz else at.replace(tzinfo=None)


jobs.datetime = build_now.datetime = Clock
jobs.ROOT, jobs.JOBS, jobs.BUILD = root, root / "studio/jobs", root / "studio/schedule/build"
build_now.save_card = lambda *x: None
seen = set(p.stem for p in jobs.BUILD.glob("*.json")); out = io.StringIO()
with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
    now = at.astimezone(schedule.IST)
    due, missed = sorted(d[1] for d in schedule.due(now, "github")), sorted(schedule.missed(now))
    jobs.reap(jobs.local_jobs(), at)
    ready = [p.stem for p in build_now.waiting()]
    mine = jobs.local_jobs()
    for i, j in (json.loads(Path(a.jobs).read_text()) if a.jobs else {}).items():
        if i not in mine or jobs.ts(j.get("updated", "")) > jobs.ts(mine[i].get("updated", "")): mine[i] = j
    jobs.autoqueue(mine)
verbs = {"auto-resume": "continue ", "stall-retry": "resume ", "auto-pick": "pick cover for "}
new = [json.loads(p.read_text()) for p in jobs.BUILD.glob("*.json") if p.stem not in seen]
print(json.dumps({"start": due, "missed": missed, "ready": ready, "new": sorted(verbs.get(r.get("by"), "? ") + r["slug"] for r in new)}))
