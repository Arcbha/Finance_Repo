#!/usr/bin/env python3
"""One complete, unpublished production build with the four creative switches on for that post only (Archit, 29 December 2026).

    build.py setup              on the build machine only: declares the post in every usual switch and in the four creative ones, and
                                writes its one build request. Nothing of this is ever committed.
    build.py collect <dir>      copies everything the build changed, finished or not, and its receipts; no login file ever

The story is the editor's-link kind of request the test builds of 27 December used; no angle, tone, object or reference is given.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine"))
SLUG = "evening-2026-12-29-v2"
REQUEST = "build-20261229-180000-" + SLUG
LINK = ("https://economictimes.indiatimes.com/news/economy/agriculture/india-basmati-rice-export-revenue-seen-rising-18-20-despite-"
        "west-asia-disruptions/articleshow/137134866.cms")
SWITCHES = ("30_creative_approaches", "31_inner_settings", "32_cover_placement", "33_attribution")
ROUTING = ROOT / "studio/model-routing.json"
QUEUE = ROOT / "studio/schedule/build"
SECRET = re.compile(rb"sk-ant-|\"?(?:access|refresh|id)_token\"?\s*[:=]\s*\"|github_pat_|ghs_[A-Za-z0-9]{20}")


def setup():
    import build_now
    import validation_gate
    text = validation_gate.add(SLUG, ROUTING.read_text())
    for name in SWITCHES:
        assert f'"{name}": [' not in text
    ours = "".join(f'"{name}": ["{SLUG}"], ' for name in SWITCHES)
    text = text.replace('"phase_slugs": {', '"phase_slugs": {' + ours, 1)
    routing = json.loads(text)
    budget = routing["primary"]["economics"]["budget"]
    assert all(budget["phase_slugs"][n] == [SLUG] and budget["phases"][n].startswith("off") for n in SWITCHES)
    ROUTING.write_text(text)
    for p in build_now.waiting(hold=False):          # another request waiting in this copy of the queue is not this trial's
        p.unlink()
        print("set aside here:", p.stem)
    (QUEUE / f"{REQUEST}.json").write_text(json.dumps({
        "slug": SLUG, "kind": "evening", "note": f"Editor's story link: {LINK}", "by": "chat", "controller_test": True, "status": "pending",
        "why": "TEST BUILD: one complete unpublished build with the creative switches on for this post only.",
        "added": "2026-12-29T18:00:00+05:30"}, indent=2) + "\n")
    assert [p.stem for p in build_now.waiting()] == [REQUEST], build_now.waiting()
    print("ready:", REQUEST)


def collect(out):
    import os
    out = Path(out)
    git = ["git", "-C", str(ROOT), "ls-files", "-z", "-m", "-o"]
    names = subprocess.run(git, capture_output=True, check=True).stdout.decode().split("\0")          # ignored files too: a post's renders may be
    # engine/jobs.py commits here at every stage, so what the build made is mostly in commits of this machine
    names += subprocess.run(["git", "-C", str(ROOT), "diff", "-z", "--name-only", os.environ["GITHUB_SHA"], "HEAD"], capture_output=True, check=True).stdout.decode().split("\0")
    keep = [n for n in dict.fromkeys(names) if n and n.split("/")[0] in ("studio", "news") and (ROOT / n).is_file()]
    todo = [(ROOT / n, out / "repo" / n) for n in keep]
    temp = Path(os.environ["RUNNER_TEMP"])
    for f in [*temp.glob("*.json"), *temp.glob("*.jsonl"), *temp.glob("run-cost-note"), *(temp / "planner").glob("*"), *(temp / "planner/claude").glob("*"),
              Path("/tmp/claude.txt"), Path("/tmp/claude_cost.json"), Path("/tmp/flash-stages.jsonl"), Path("/tmp/coordinator_used_planner")]:
        if f.is_file() and "auth" not in f.name:
            todo.append((f, out / "run" / f"{f.parent.name}-{f.name}"))
    n = 0
    for src, dst in todo:
        if src.stat().st_size < 5_000_000 and SECRET.search(src.read_bytes()):
            print("left out, may hold a login:", src.name)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        n += 1
    print(n, "files kept")


if __name__ == "__main__":
    setup() if sys.argv[1] == "setup" else collect(sys.argv[2])
