#!/usr/bin/env python3
"""branch_jobs.py <checkout>: the jobs chats keep on their own claude/ branches, as JSON {id: job}. It only fetches, into a throwaway folder.

Not jobs.remote_jobs(): that one downloads every file of every branch, stops after 25 s and then reports no jobs at all. This one asks GitHub for
file names first and then only for the job files. If GitHub can't answer it exits 1, so the check says UNSURE instead of "nothing"."""
import json, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone

KEEP = ("id", "status", "where", "branch", "updated", "stage", "blocked", "dead_why")


def when(j):
    try: d = datetime.fromisoformat(str(j.get("updated")).replace("Z", "+00:00"))
    except ValueError: d = datetime.min
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def read(root, limit=60):
    url = subprocess.run(["git", "-C", root, "remote", "get-url", "origin"], capture_output=True, text=True, check=True).stdout.strip()
    d = tempfile.mkdtemp(prefix="wake-git-")
    git = lambda *a, data=None: subprocess.run(["git", "-C", d, *a], input=data, capture_output=True, text=True, check=True, timeout=limit).stdout
    try:
        git("init", "-q", "--bare"); git("remote", "add", "origin", url); git("config", "remote.origin.promisor", "true"); git("config", "remote.origin.partialclonefilter", "blob:none")
        git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", "+refs/heads/claude/*:refs/b/*")
        found = {}
        for ref in git("for-each-ref", "--format=%(refname)", "refs/b").split():
            for l in git("ls-tree", ref, "studio/jobs/").splitlines():
                meta, path = l.split("\t")
                if path.endswith(".json") and not path.endswith("autoresume.json"): found[meta.split()[2]] = path
        if not found: return {}
        git("-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--filter=blob:none", "--stdin", "origin", data="\n".join(found) + "\n")
        out = {}
        for blob in found:
            try: j = json.loads(git("cat-file", "blob", blob))
            except ValueError: continue                                 # a half-written file on somebody's branch
            if isinstance(j, dict) and j.get("id") and (j["id"] not in out or when(j) > when(out[j["id"]])): out[j["id"]] = {k: j[k] for k in KEEP if k in j}
        return out
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    try: print(json.dumps(read(sys.argv[1])))
    except (subprocess.SubprocessError, OSError) as e: sys.exit(f"could not read the branches: {type(e).__name__} {(getattr(e, 'stderr', '') or '')[-200:]}")
