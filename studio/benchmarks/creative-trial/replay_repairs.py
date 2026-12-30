#!/usr/bin/env python3
"""studio/benchmarks/creative-trial/replay_repairs.py: the repairs of evening-2026-12-30-v2 played again from what its runs saved, with nothing edited by hand and
nothing bought (Codex, 30 December 2026: "replay crop and partial review from saved state without hand editing findings").

  python3 studio/benchmarks/creative-trial/replay_repairs.py <record of the run that lost the finding> <record of the run whose crop hid it> <scratch folder>

A record is the folder a run's own record unpacks to (repo/studio/…). Each step reads the saved answers and calls the engine's own functions."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SLUG = "evening-2026-12-30-v2"
HERE = Path(__file__).resolve().parents[3]
STEP = '''
import json, sys
sys.path.insert(0, "engine")
import art_direction, picture_limits, recheck, repair_round
from pathlib import Path
slug, what = sys.argv[1:3]
d = Path("studio/carousels") / slug
bought = lambda: [r["slide"] for r in picture_limits.bought(Path.cwd(), slug)]
before = bought()
if what == "finding":
    calls = json.loads((d / ".paid-calls.json").read_text())
    calls = calls.get("calls", calls)
    first = recheck.answer(next(v["reply"] for k, v in calls.items() if k.startswith("review-")))
    second = recheck.answer(next(v["reply"] for k, v in calls.items() if k.startswith("recheck-")))
    was = json.loads((d / "cold-read.json").read_text())
    print("pictures bought:", before)
    print("first look called lost:", [r["slide"] for r in first["desk"]["pictures"] if r["point"] == "lost"])
    print("the run's own saved answer after the second look:", [(r["slide"], r["point"]) for r in was["desk"]["pictures"]])
    job = {"changed": was["recheck"]["slides"], "own": was["recheck"]["own"], "pictures": [n for n in set(before) if n != 1 and before.count(n) > 1]}
    now = recheck.merged(first, second, job)
    print("the same two answers, merged by today's code:", [(r["slide"], r["point"]) for r in now["desk"]["pictures"]])
    desk = art_direction.picture_fixes(slug, now["desk"])
    print("verdict:", desk["verdict"])
    for f in desk["fixes"]:
        print("fix, slide", f["slide"], ":", f["change"])
    spec = json.loads((d / "carousel.json").read_text())
    o = lambda: spec["slides"][2]["pictureOrder"]["relations"]
    print("saved order says:", o())
    art_direction.order_again(slug, spec, 3)
    print("ordered again from the saved creative answer:", o())
else:
    cut = repair_round.cut_of(d, 3)
    was = json.loads((d / "cold-read.json").read_text())
    print("the run's saved answer:", [(r["slide"], r["point"]) for r in was["desk"]["pictures"]])
    lost = [r["slide"] for r in was["desk"]["pictures"] if r["point"] == "lost"]
    moved = repair_round.recut(d, slug, {n: [] for n in lost})
    print("cut before:", cut, "after:", repair_round.cut_of(d, 3), "slides cut again:", moved)
print("bought in this replay:", len(bought()) - len(before))
'''


def scratch(record, at):
    shutil.rmtree(at, ignore_errors=True)
    at.mkdir(parents=True)
    tar = subprocess.run(["git", "archive", "HEAD"], cwd=HERE, stdout=subprocess.PIPE, check=True).stdout
    subprocess.run(["tar", "x"], cwd=at, input=tar, check=True)
    for f in [*(HERE / "engine").glob("*.py"), HERE / "studio/model-routing.json", HERE / "studio/benchmarks/creative-trial/build.py"]:
        shutil.copy(f, at / f.relative_to(HERE))
    shutil.copytree(Path(record) / "repo", at, dirs_exist_ok=True)
    sys.path.insert(0, str(HERE / "studio/benchmarks/creative-trial"))
    import build
    routing = at / "studio/model-routing.json"
    text = (HERE / "studio/model-routing.json").read_text()
    data = json.loads(text)

    def switch(x):
        if isinstance(x, dict):
            if isinstance(x.get("phase_slugs"), dict):
                x["phase_slugs"].update({n: [SLUG] for n in build.SWITCHES})
            for v in x.values():
                switch(v)
    switch(data)
    routing.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return at


def main(lost, cut, out):
    for name, record in (("finding", lost), ("crop", cut)):
        at = scratch(record, Path(out) / name)
        saved = at / "studio/carousels" / SLUG
        mark = {f: hashlib.sha256((saved / f).read_bytes()).hexdigest()[:12] for f in (".paid-calls.json", "cold-read.json", "carousel.json")}
        print(f"\n== {name}: saved state as the run left it {mark}")
        r = subprocess.run([sys.executable, "-c", STEP, SLUG, name], cwd=at, capture_output=True, text=True, env=os.environ)
        print(r.stdout.strip() or r.stderr[-1500:])
        if r.returncode:
            sys.exit(r.stderr[-1500:])


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
