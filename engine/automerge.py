#!/usr/bin/env python3
"""engine/automerge.py — what the automerge Action does with a pushed claude/ branch (2026-12-23, E-123).

The Action used to look for "merge_requested" in EVERY job file of the branch. Two old jobs (premarket-2026-11-30,
postmarket-2026-12-03) carry it for good, so any push that touched studio/jobs, studio/schedule/build or studio/palettes merged the
whole branch, asked or not, and engine changes landed before their tests had run (PR 437, 2026-12-22).

  go      the branch's own changes include a new merge request (a job file), a new build request (studio/schedule/build) or a
          kick commit. What it merged in from main, and a request main already has, count for nothing
  tests   its changes touch code (the same paths as .github/workflows/tests.yml): the engine tests must pass first, unless GitHub
          already ran them on this very commit

  python3 engine/automerge.py decide <sha> [--base origin/main]    prints go=, tests=, why= (GITHUB_OUTPUT lines)
"""
import argparse
import json
import os
import re
import subprocess

CODE = re.compile(r"^(engine/|scripts/|\.github/workflows/|studio/model-routing\.json$|requirements[^/]*\.txt$)")
JOB = re.compile(r"^studio/jobs/[^/]+\.json$")
BUILD = re.compile(r"^studio/schedule/build/[^/]+\.json$")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def read(ref, path):
    try:
        d = json.loads(git("show", f"{ref}:{path}"))
    except (subprocess.CalledProcessError, ValueError):       # not there, or unreadable
        return None
    return d if isinstance(d, dict) else None


def asks(sha, base, path):
    new, old = read(sha, path) or {}, read(base, path)
    if JOB.match(path):
        return bool(new.get("merge_requested")) and new["merge_requested"] != (old or {}).get("merge_requested")
    return bool(BUILD.match(path)) and new.get("status") == "pending" and (old or {}).get("status") != "pending"


def tested(sha):
    """GitHub's own engine tests already passed on this commit (its pull request)"""
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        return False
    r = subprocess.run(["gh", "api", f"repos/{repo}/commits/{sha}/check-runs?check_name=engine",
                        "-q", '[.check_runs[]|select(.app.slug=="github-actions")]|sort_by(.started_at)|last|.conclusion'],
                       capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == "success"


def decide(sha, base="origin/main", tested=tested):
    if subprocess.run(["git", "merge-base", "--is-ancestor", sha, base]).returncode == 0:
        return {"go": "no", "tests": "no", "why": "already in main"}
    changed = git("diff", "--name-only", "--no-renames", f"{base}...{sha}").splitlines()      # the branch's own work, not what it merged in
    asked = [f for f in changed if asks(sha, base, f)]
    if any(m.startswith("schedule: kick") for m in git("log", "--no-merges", "--format=%s", f"{base}..{sha}").splitlines()):
        asked.append("a kick")
    if not asked:
        return {"go": "no", "tests": "no", "why": "no merge requested by this branch's own changes"}
    code = [f for f in changed if CODE.match(f)]
    need = bool(code) and not tested(sha)
    return {"go": "yes", "tests": "yes" if need else "no",
            "why": "asked by " + ", ".join(asked) +
                   (f"; {len(code)} code file(s), " + ("tests first" if need else "already tested") if code else "")}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["decide"])
    ap.add_argument("sha")
    ap.add_argument("--base", default="origin/main")
    a = ap.parse_args()
    lines = "".join(f"{k}={v}\n" for k, v in decide(a.sha, a.base).items())
    print(lines, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(lines)
