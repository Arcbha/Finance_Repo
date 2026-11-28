#!/usr/bin/env python3
"""engine/jobs.py — the job ledger that lets work survive a usage limit (editor, 2026-11-25: "Whenever tokens get
finished, after the time limit the agents automatically start working again and resume where they left").

Every long piece of work (a /reel, /carousel, /poster, /study run, or any multi-step fix) is a JOB: one file
studio/jobs/<id>.json, checkpointed (commit + push) at every stage boundary. When the session dies (usage limit,
container reclaimed, worker restart), the work up to the last stage is on GitHub, and a fresh session —
started by the auto-resume scheduled task, `npm run autoresume`, or the editor typing /resume — finds it and continues.
Stage detection inside /reel, /carousel and /poster already works from the files on disk; the ledger says WHICH job,
on WHICH branch, and what the next step was.

    python3 engine/jobs.py start <id> "<command>" [--pipeline reel|carousel|poster|study|other] [--next "…"]
    python3 engine/jobs.py stage <id> <stage> [--next "…"] [--agent who] [--progress "3/7"]   checkpoint: record the stage, commit + push
                                            (--agent / --progress feed RM Inbox's live bar: who is working, how far)
    python3 engine/jobs.py beat [<id>]                          heartbeat + commit + push (long stages: every ~20 min)
    python3 engine/jobs.py block <id> "<what the editor must decide>"   waiting on the editor (paid credits, sign-off)
                                            (RM Inbox's live bar shows it: answered in the app for GitHub runs; a chat run
                                            shows "Open the chat" — the job records where it runs and the chat's link)
    python3 engine/jobs.py unblock <id>
    python3 engine/jobs.py done <id> [--note "…"]
    python3 engine/jobs.py next [--any]     → "RESUME <id> …" for the job to continue, or "NONE"
                                            scans this checkout AND every claude/* branch + main on GitHub; newest copy of
                                            a job wins; a job touched in the last LEASE minutes is still running elsewhere
                                            and is skipped (--any ignores the lease)
    python3 engine/jobs.py adopt <id>       merge the job's branch into this one, take the job over, checkpoint
    python3 engine/jobs.py merge <id>       ask the automerge Action to merge this branch into main (scheduled runs have no
                                            GitHub tools; RM Inbox previews read main) — .github/workflows/automerge.yml
    python3 engine/jobs.py list | brief     brief = one block for the SessionStart hook (no output when nothing is open)

A job is never resumed past a gate that needs the editor: those are `block`ed, and /resume reports them instead.
"""
import argparse, json, os, subprocess, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(os.environ.get("RM_JOBS_ROOT") or Path(__file__).resolve().parent.parent)   # override for tests
JOBS = ROOT / "studio/jobs"
LEASE_MIN = int(os.environ.get("RM_JOB_LEASE_MIN", "30"))
FETCH_S = int(os.environ.get("RM_JOB_FETCH_S", "25"))


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ts(s):
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except Exception:
        return datetime(1970, 1, 1, tzinfo=timezone.utc)


def git(*a, check=False, quiet=True):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(a)} failed: {r.stderr.strip()[:300]}")
    return r


def branch():
    return git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()


def load(i):
    p = JOBS / f"{i}.json"
    if not p.exists():
        raise SystemExit(f"no job {i} (studio/jobs/{i}.json) — start it first")
    return json.loads(p.read_text())


def where():
    """where this run lives, for RM Inbox: a GitHub Action, a claude.ai chat (with its link), or a computer/codespace"""
    if os.environ.get("GITHUB_ACTIONS"):
        return {"where": "github"}
    sid = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "")
    if sid:
        return {"where": "chat", "session_url": "https://claude.ai/code/session_" + sid.removeprefix("cse_")}
    return {"where": "computer"}


def save(j, msg):
    JOBS.mkdir(parents=True, exist_ok=True)
    j["updated"] = now()
    j["branch"] = branch()
    j.pop("session_url", None)
    j.update(where())
    (JOBS / f"{j['id']}.json").write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
    checkpoint(msg)


def checkpoint(msg):
    """commit everything and push the current branch (4 tries, backoff) — the container is temporary"""
    git("add", "-A")
    if git("diff", "--cached", "--quiet").returncode:
        git("commit", "-q", "-m", msg)
    b = branch()
    if os.environ.get("RM_JOBS_NO_PUSH"):                # GitHub Actions runs: the workflow saves at the end
        print("✓ checkpoint committed (push left to the workflow)")
        return True
    for k in range(4):
        r = git("push", "-q", "-u", "origin", b)
        if r.returncode == 0:
            print(f"✓ checkpoint pushed ({b})")
            return True
        if "rejected" in r.stderr or "fetch first" in r.stderr:
            git("fetch", "-q", "origin", b)
            git("merge", "--no-edit", "-q", "FETCH_HEAD")
        subprocess.run(["sleep", str(2 ** (k + 1))])
    print(f"✗ checkpoint NOT pushed ({b}): {r.stderr.strip()[:200]} — the work is committed locally only")
    return False


def history(j, stage, note=""):
    j.setdefault("history", []).append({"stage": stage, "at": now(), **({"note": note} if note else {})})


# ---------------------------------------------------------------- discovery
def local_jobs():
    return {p.stem: json.loads(p.read_text()) for p in sorted(JOBS.glob("*.json")) if p.stem != "autoresume"}


def scan_git():
    """the git directory the job scan reads from. A shallow (cloud) checkout scans in its own bare repo .git/jobs-scan.git,
    fetched at depth 1 and sharing objects with the checkout: a depth-1 fetch into the checkout itself marks the branch tips
    shallow, after which a merge (jobs.py adopt) finds no merge base and a push is refused as non-fast-forward (audit
    2026-11-28). A full checkout (codespace) scans its own refs, fetched in full as before."""
    if git("rev-parse", "--is-shallow-repository").stdout.strip() != "true":
        return None
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
    scan = common / "jobs-scan.git"
    if not (scan / "HEAD").exists():
        subprocess.run(["git", "init", "-q", "--bare", str(scan)], capture_output=True)
        (scan / "objects/info").mkdir(parents=True, exist_ok=True)
        (scan / "objects/info/alternates").write_text(str(common / "objects") + "\n")
    url = git("remote", "get-url", "origin").stdout.strip()
    subprocess.run(["git", "--git-dir", str(scan), "remote", "remove", "origin"], capture_output=True)
    subprocess.run(["git", "--git-dir", str(scan), "remote", "add", "origin", url], capture_output=True)
    return scan


def remote_jobs():
    """the newest copy of every job on any claude/* branch or main (fetched from GitHub)"""
    # audit 2026-11-28: a cloud checkout is shallow, and a full fetch of every claude/* branch took ~60 s (and 3 GB) — longer
    # than the SessionStart hook's timeout, so the hook never printed the open jobs. Only the branch tips are read here
    # (ls-tree + show), so a shallow checkout fetches them at depth 1 into its own scan repo; the fetch is time-boxed (the
    # refs already fetched are used after that).
    scan = scan_git()
    g = (lambda *a: subprocess.run(["git", "--git-dir", str(scan), *a], capture_output=True, text=True)) if scan else git
    try:
        subprocess.run(["git", *(["--git-dir", str(scan)] if scan else []), "fetch", "-q", *(["--depth=1"] if scan else []), "origin",
                        "+refs/heads/claude/*:refs/remotes/origin/claude/*", "+refs/heads/main:refs/remotes/origin/main"],
                       cwd=ROOT, capture_output=True, text=True, timeout=FETCH_S)
    except subprocess.TimeoutExpired:
        print(f"(jobs: GitHub fetch took > {FETCH_S} s — showing the branches already fetched)", file=sys.stderr)
    refs = g("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/claude", "refs/remotes/origin/main").stdout.split()
    out = {}
    for ref in refs:
        names = g("ls-tree", "--name-only", f"{ref}:studio/jobs").stdout.split()
        for n in names:
            if not n.endswith(".json") or n == "autoresume.json":
                continue
            r = g("show", f"{ref}:studio/jobs/{n}")
            try:
                j = json.loads(r.stdout)
            except Exception:
                continue
            j["_ref"] = ref
            out.setdefault(j["id"], []).append(j)
    return out


def all_jobs(fetch=True):
    merged = {}
    for i, j in local_jobs().items():
        merged.setdefault(i, []).append(j | {"_ref": "local"})
    if fetch:
        for i, js in remote_jobs().items():
            merged.setdefault(i, []).extend(js)
    return {i: max(js, key=lambda j: (ts(j.get("updated", "")), j.get("_ref") == "local")) for i, js in merged.items()}


def resumable(jobs, any_lease=False):
    cut = datetime.now(timezone.utc) - timedelta(minutes=LEASE_MIN)
    open_ = [j for j in jobs.values() if j.get("status") == "open"]
    ready = [j for j in open_ if any_lease or ts(j.get("updated", "")) < cut or j.get("_ref") == "local" and j.get("branch") == branch()]
    return sorted(ready, key=lambda j: j.get("started", "")), open_


def line(j):
    return (f"{j['id']} · {j['command']} · stage {j.get('stage', '?')} · branch {j.get('branch', '?')} · updated {j.get('updated', '?')}"
            + (f" · next: {j['next']}" if j.get("next") else "") + (f" · BLOCKED: {j['blocked']}" if j.get("status") == "blocked" else ""))


# ---------------------------------------------------------------- commands
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["start", "stage", "beat", "block", "unblock", "done", "next", "adopt", "list", "brief", "merge"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--pipeline", default="other"); ap.add_argument("--next"); ap.add_argument("--note", default="")
    ap.add_argument("--any", action="store_true"); ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--agent"); ap.add_argument("--progress")
    a = ap.parse_args()
    A = a.args

    if a.cmd == "start":
        if len(A) < 2:
            sys.exit("start <id> \"<command>\"")
        p = JOBS / f"{A[0]}.json"
        j = json.loads(p.read_text()) if p.exists() else {"id": A[0], "started": now(), "history": []}
        j.update({"command": A[1], "pipeline": a.pipeline, "status": "open", "stage": j.get("stage", "start")})
        j.pop("blocked", None)
        if a.next:
            j["next"] = a.next
        history(j, "start", A[1])
        save(j, f"job {A[0]}: start — {A[1]}")
        print(f"job {A[0]} open · auto-resume: if a scheduled task id is in studio/jobs/autoresume.json, enable it")
    elif a.cmd == "stage":
        if len(A) < 2:
            sys.exit("stage <id> <stage>")
        j = load(A[0]); j["stage"] = A[1]
        j["agent"] = a.agent or ""; j["progress"] = a.progress or ""
        if a.next:
            j["next"] = a.next
        history(j, A[1], a.note)
        save(j, f"job {A[0]}: stage {A[1]}")
    elif a.cmd == "beat":
        ids = A or [i for i, j in local_jobs().items() if j.get("status") == "open"]
        for i in ids:
            j = load(i); j["heartbeat"] = now()
            if a.agent:
                j["agent"] = a.agent
            if a.progress:
                j["progress"] = a.progress
            JOBS.joinpath(f"{i}.json").write_text(json.dumps(j | {"updated": now(), "branch": branch()}, indent=1, ensure_ascii=False) + "\n")
        checkpoint("jobs: heartbeat " + " ".join(ids))
    elif a.cmd == "block":
        j = load(A[0]); j["status"] = "blocked"; j["blocked"] = " ".join(A[1:]) or "needs the editor"
        history(j, "blocked", j["blocked"]); save(j, f"job {A[0]}: waiting on the editor")
        if j.get("where") == "chat":
            print(f"RM Inbox shows this question with a button that opens this chat: {j['session_url']}")
    elif a.cmd == "unblock":
        j = load(A[0]); j["status"] = "open"; j.pop("blocked", None)
        history(j, "unblocked"); save(j, f"job {A[0]}: unblocked")
    elif a.cmd == "done":
        j = load(A[0]); j["status"] = "done"; j["stage"] = "done"; j.pop("next", None)
        history(j, "done", a.note); save(j, f"job {A[0]}: done")
    elif a.cmd == "merge":
        j = load(A[0]); j["merge_requested"] = now()
        history(j, "merge requested"); save(j, f"job {A[0]}: merge into main requested")
        print("✓ the automerge Action merges this branch into main within a minute (see the repo's Actions tab if it doesn't)")
    elif a.cmd == "adopt":
        jobs = all_jobs()
        if A[0] not in jobs:
            sys.exit(f"no job {A[0]} anywhere")
        j = jobs[A[0]]
        src = j.get("branch")
        if src and src != branch() and j.get("_ref") != "local":
            git("fetch", "-q", "origin", src, check=True)
            r = git("merge", "--no-edit", "FETCH_HEAD")
            if r.returncode:
                git("merge", "--abort")
                sys.exit(f"✗ merging {src} into {branch()} conflicts — resolve by hand:\n{r.stdout[-600:]}{r.stderr[-300:]}")
            print(f"✓ merged {src} → {branch()}")
        j = {k: v for k, v in j.items() if not k.startswith("_")}
        j["status"] = "open" if j.get("status") != "blocked" else "blocked"
        history(j, "adopted", f"from {src} into {branch()}")
        save(j, f"job {A[0]}: resumed on {branch()}")
        print(line(j))
    elif a.cmd == "next":
        ready, open_ = resumable(all_jobs(not a.no_fetch), a.any)
        if ready:
            print("RESUME " + line(ready[0]))
        else:
            print("NONE" + (f" (still running elsewhere, lease {LEASE_MIN} min: " + ", ".join(j["id"] for j in open_) + ")" if open_ else ""))
    elif a.cmd in ("list", "brief"):
        jobs = all_jobs(not a.no_fetch)
        live = [j for j in jobs.values() if j.get("status") in ("open", "blocked")]
        if a.cmd == "brief":
            if live:
                print("Unfinished studio jobs (engine/jobs.py; /resume continues the first open one):")
                for j in live:
                    print("  - " + line(j))
            return
        for j in sorted(jobs.values(), key=lambda j: j.get("updated", ""), reverse=True):
            print(f"{j.get('status', '?'):8} " + line(j) + f"  [{j.get('_ref')}]")


if __name__ == "__main__":
    main()
