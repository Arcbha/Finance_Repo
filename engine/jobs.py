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
    python3 engine/jobs.py reap              stale dated jobs (> 3 days, open or blocked) → dead: never retried again (E-115)
    python3 engine/jobs.py done <id> [--note "…"]
    python3 engine/jobs.py next [--any]     → "RESUME <id> …" for the job to continue, or "NONE"
                                            scans this checkout AND every claude/* branch + main on GitHub; newest copy of
                                            a job wins; a job touched in the last LEASE minutes is still running elsewhere
                                            and is skipped (--any ignores the lease)
    python3 engine/jobs.py adopt <id>       merge the job's branch into this one, take the job over, checkpoint
    python3 engine/jobs.py merge <id>       ask the automerge Action to merge this branch into main (scheduled runs have no
                                            GitHub tools; RM Inbox previews read main) — .github/workflows/automerge.yml
    python3 engine/jobs.py list | brief     brief = one block for the SessionStart hook (no output when nothing is open)
    python3 engine/jobs.py autoqueue        chat runs restart by themselves (editor 2026-11-28: "make chat runs restart
                                            automatically too"): every chat job that is open (not blocked) and untouched
                                            for STALL_MIN (60) minutes gets a build-now request of kind "continue" — GitHub
                                            merges the chat's branch and carries the job on, with account failover and the
                                            usage-limit wait. Run by engine/kick.sh (RM kick) and schedule.yml; prints
                                            "QUEUED <n>". At most 3 continues per job.

A job is never resumed past a gate that needs the editor: those are `block`ed, and /resume reports them instead.
"""
import argparse, json, os, re, subprocess, sys, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(os.environ.get("RM_JOBS_ROOT") or Path(__file__).resolve().parent.parent)   # override for tests
JOBS = ROOT / "studio/jobs"
LEASE_MIN = int(os.environ.get("RM_JOB_LEASE_MIN", "30"))
STALL_MIN = int(os.environ.get("RM_JOB_STALL_MIN", "60"))   # a chat job untouched this long is continued on GitHub
MAX_CONTINUES = 3
BUILD = ROOT / "studio/schedule/build"
FETCH_S = int(os.environ.get("RM_JOB_FETCH_S", "25"))
FETCH_STRICT_S = int(os.environ.get("RM_JOB_FETCH_STRICT_S", "150"))    # autoqueue: a full answer, or an error (25 Dec 2026)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ts(s):
    """UTC "...Z" stamps (jobs) and ISO stamps with an offset (build requests use IST +05:30, E-104: the old Z-only parse read
    them as 1970, so the cover auto-pick's "already queued" check never held and every kick queued another pick)"""
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except Exception:
        pass
    try:
        d = datetime.fromisoformat(str(s))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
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


def taken_over(jid, held=""):
    """a chat that comes back after its job was handed to GitHub (autoqueue) must not run the same job twice: returns why,
    or "" — a continue request for this job on main that is pending/running/limited, or main's copy run by GitHub later"""
    if os.environ.get("GITHUB_ACTIONS") or os.environ.get("RM_JOBS_FORCE") or not os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID"):
        return ""
    scan = scan_git()
    g = (lambda *a: subprocess.run(["git", "--git-dir", str(scan), *a], capture_output=True, text=True)) if scan else git
    try:
        subprocess.run(["git", *(["--git-dir", str(scan)] if scan else []), "fetch", "-q", *(["--depth=1"] if scan else []), "origin",
                        "+refs/heads/main:refs/remotes/origin/main"], cwd=ROOT, capture_output=True, timeout=FETCH_S)
    except subprocess.TimeoutExpired:
        return ""
    for n in g("ls-tree", "--name-only", "refs/remotes/origin/main:studio/schedule/build").stdout.split():
        try:
            r = json.loads(g("show", f"refs/remotes/origin/main:studio/schedule/build/{n}").stdout)
        except Exception:
            continue
        if r.get("kind") == "continue" and r.get("slug") == jid and r.get("status") in ("pending", "running", "limited"):
            return f"build-now is continuing it on GitHub (request {n[:-5]}, {r.get('status')})"
    try:
        m = json.loads(g("show", f"refs/remotes/origin/main:studio/jobs/{jid}.json").stdout)
    except Exception:
        return ""
    # main's copy was moved on by GitHub after the checkpoint this chat holds (a /resume adopt holds main's copy: allowed)
    if m.get("where") == "github" and m.get("status") in ("open", "done") and ts(m.get("updated", "")) > ts(held):
        return f"GitHub took it over ({m.get('status')}, stage {m.get('stage')}, {m.get('updated')})"
    return ""


def held(slug):
    """the reason a post must not be published, from studio/publish-hold.json ({slug: reason}); "" when it may be. A redo
    of a held post is held too: it carries the same story and data (the saved -v2 of 24 Dec prints the same stale close; Account 2)."""
    try:
        posts = json.loads((ROOT / "studio/publish-hold.json").read_text()).get("posts") or {}
    except (OSError, ValueError, AttributeError):
        return ""
    import story
    return str(posts.get(slug) or next((why for held_, why in posts.items() if story.same(held_, slug, ROOT)), ""))


def publish_state(slug, state, issues=()):
    """built → needs-repair | ready → published, on the post's card in studio/previews/index.json (RM Inbox → Studio)"""
    p = ROOT / "studio/previews/index.json"
    try:
        idx = json.loads(p.read_text())
    except (OSError, ValueError):
        return
    e = next((x for x in idx.get("carousels", []) if x.get("slug") == slug), None)
    if e is None:
        return
    why = held(slug)
    if why and state != "published":               # never "ready": the editor held this post back (Archit 2026-12-25)
        state, issues = "needs-repair", [f"DO NOT PUBLISH: {why}", *issues]
    e["state"] = state
    e["issues"] = [str(i)[:200] for i in issues][:12]
    p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")


def save(j, msg):
    why = taken_over(j["id"], j.get("updated", "")) if os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") else ""
    if why:
        sys.exit(f"✗ job {j['id']}: {why}. Stop here and tell the editor; RM Inbox shows its progress. To take it back on purpose, "
                 f"re-run with RM_JOBS_FORCE=1 (then the GitHub run must be stopped).")
    JOBS.mkdir(parents=True, exist_ok=True)
    j["updated"] = now()
    j["branch"] = branch()
    j.pop("session_url", None)
    j.update(where())
    (JOBS / f"{j['id']}.json").write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
    checkpoint(msg)


def checkpoint(msg):
    """commit everything and push the current branch (4 tries, backoff) — the container is temporary"""
    um = git("diff", "--name-only", "--diff-filter=U").stdout.strip()
    if um or (ROOT / ".git" / "MERGE_HEAD").exists() and um:
        print("✗ checkpoint skipped: a merge is unresolved (" + ", ".join(um.split()[:4]) + ") — resolve it first; never commit conflict markers")
        return False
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
    # the borrowed objects stop where the checkout's history is cut: the scan repo must know those cut points, or a fetch
    # walks into missing parents ("remote did not send all necessary objects")
    cut = set((common / "shallow").read_text().split()) if (common / "shallow").exists() else set()
    have = set((scan / "shallow").read_text().split()) if (scan / "shallow").exists() else set()
    if cut - have:
        (scan / "shallow").write_text("".join(f"{c}\n" for c in sorted(cut | have)))
    url = git("remote", "get-url", "origin").stdout.strip()
    subprocess.run(["git", "--git-dir", str(scan), "remote", "remove", "origin"], capture_output=True)
    subprocess.run(["git", "--git-dir", str(scan), "remote", "add", "origin", url], capture_output=True)
    return scan


RECENT_DAYS = int(os.environ.get("RM_JOB_RECENT_DAYS", "7"))     # a branch untouched longer holds no job worth continuing


def scan_fetch(scan, wait):
    """→ the refs to read, with every studio/jobs file of them present in the scan repo. Four small fetches (about 4 s for 217 branches,
    25 Dec 2026) in place of one depth-1 fetch of every branch's whole tree (over 4 min): the branch tips' commits alone
    (GitHub allows only the tree:0 filter); then the root trees of branches touched in the last RECENT_DAYS, without blobs, in one
    request; then the job files those trees name, in one request. Raises subprocess.TimeoutExpired or FetchFailed."""
    end = time.monotonic() + wait
    left = lambda: max(1.0, end - time.monotonic())  # noqa: E731

    def run(*a, check=True):
        got = subprocess.run(["git", "--git-dir", str(scan), *a], cwd=ROOT, capture_output=True, text=True, timeout=left())
        if check and got.returncode:
            raise FetchFailed(f"git {a[0]} failed ({got.returncode}): {got.stderr.strip()[-300:]}")
        return got

    for k, v in (("extensions.partialclone", "origin"), ("remote.origin.promisor", "true")):
        run("config", k, v)
    want = "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head"
    run("fetch", "-q", "--depth=1", "--filter=tree:0", "origin", "+refs/heads/claude/*:refs/remotes/origin/claude/*",
        "+refs/heads/main:refs/remotes/origin/main")
    cut = time.time() - RECENT_DAYS * 86400
    rows = [r.split() for r in run("for-each-ref", "--format=%(committerdate:unix) %(refname:short) %(tree)", "refs/remotes/origin/claude",
                                   "refs/remotes/origin/main").stdout.splitlines()]
    recent = [(ref, tree) for when, ref, tree in rows if int(when) >= cut or ref == "origin/main"]
    trees = sorted({t for _, t in recent})        # asked for whether present or not: a presence check would fetch them one by one
    if trees:
        run(*want, "--filter=blob:none", "origin", *trees)
    blobs = sorted({row.split()[2] for ref, _ in recent for row in run("ls-tree", f"{ref}:studio/jobs", check=False).stdout.splitlines()})
    if blobs:
        run(*want, "origin", *blobs)
    return [ref for ref, _ in recent]


class FetchFailed(RuntimeError):
    """the branch fetch did not finish: the job list is incomplete, so "no stopped chats" would be a guess"""


def remote_jobs(strict=False):
    """the newest copy of every job on any claude/* branch or main (fetched from GitHub). strict (autoqueue): a fetch that times out or
    fails raises FetchFailed instead of reading the refs it already had. 25 Dec 2026 (Account 2): GitHub's restart of stopped chats
    timed out at 25 s on ~200 claude/* branches and then printed "QUEUED 0", so no chat stopped by the usage limit was continued.
    Only the job files are read, so the fetch leaves blobs behind (--filter=blob:none); a job file is fetched when shown."""
    # audit 2026-11-28: a cloud checkout is shallow, and a full fetch of every claude/* branch took ~60 s (and 3 GB) — longer
    # than the SessionStart hook's timeout, so the hook never printed the open jobs. Only the branch tips are read here
    # (ls-tree + show), so a shallow checkout fetches them at depth 1 into its own scan repo; the fetch is time-boxed (the
    # refs already fetched are used after that).
    scan = scan_git()
    g = (lambda *a: subprocess.run(["git", "--git-dir", str(scan), *a], capture_output=True, text=True)) if scan else git
    wait = FETCH_STRICT_S if strict else FETCH_S
    refs = None
    try:
        if scan:
            refs = scan_fetch(scan, wait)
        else:
            got = subprocess.run(["git", "fetch", "-q", "origin", "+refs/heads/claude/*:refs/remotes/origin/claude/*",
                                  "+refs/heads/main:refs/remotes/origin/main"], cwd=ROOT, capture_output=True, text=True, timeout=wait)
            if strict and got.returncode:
                raise FetchFailed(f"git fetch failed ({got.returncode}): {got.stderr.strip()[-300:]}")
    except subprocess.TimeoutExpired:
        if strict:
            raise FetchFailed(f"git fetch of the claude/* branches took > {wait} s") from None
        print(f"(jobs: GitHub fetch took > {wait} s — showing the branches already fetched)", file=sys.stderr)
    except FetchFailed:
        if strict:
            raise
        print("(jobs: GitHub fetch failed — showing the branches already fetched)", file=sys.stderr)
    if refs is None:
        refs = g("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/claude", "refs/remotes/origin/main").stdout.split()
    # one `git show` per job per branch was ~30,000 processes for 217 branches (over 4 min of CPU, 25 Dec 2026): the files are listed
    # per branch and every distinct file is read once through one `cat-file --batch`
    where = {}
    for ref in refs:
        for row in g("ls-tree", f"{ref}:studio/jobs").stdout.splitlines():
            meta, _, n = row.partition("\t")
            if n.endswith(".json") and n != "autoresume.json" and len(meta.split()) == 3:
                where.setdefault(meta.split()[2], []).append(ref)
    out = {}
    for oid, text in read_blobs(scan, list(where)).items():
        try:
            j = json.loads(text)
        except ValueError:
            continue
        if not isinstance(j, dict) or "id" not in j:
            continue
        for ref in where[oid]:
            out.setdefault(j["id"], []).append({**j, "_ref": ref})
    return out


def read_blobs(scan, oids):
    """{oid: text} through one `git cat-file --batch`; an object not present is left out"""
    if not oids:
        return {}
    got = subprocess.run(["git", *(["--git-dir", str(scan)] if scan else []), "cat-file", "--batch"], cwd=ROOT, capture_output=True,
                         input=("\n".join(oids) + "\n").encode())
    out, buf, i = {}, got.stdout, 0
    for oid in oids:
        nl = buf.find(b"\n", i)
        if nl < 0:
            break
        head = buf[i:nl].split()
        i = nl + 1
        if len(head) < 3 or head[1] == b"missing":
            continue
        size = int(head[2])
        out[oid] = buf[i:i + size].decode("utf-8", "replace")
        i += size + 1
    return out


def all_jobs(fetch=True, strict=False):
    merged = {}
    for i, j in local_jobs().items():
        merged.setdefault(i, []).append(j | {"_ref": "local"})
    if fetch:
        for i, js in remote_jobs(strict).items():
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


def autoqueue(jobs):
    """chat jobs that stopped (open, not blocked, untouched for STALL_MIN) → one build-now "continue" request each"""
    from zoneinfo import ZoneInfo
    cut = datetime.now(timezone.utc) - timedelta(minutes=STALL_MIN)
    reqs = []
    for p in sorted(BUILD.glob("*.json")):
        try:
            reqs.append(json.loads(p.read_text()))
        except ValueError:
            pass
    n = 0
    for j in jobs.values():
        if j.get("status") != "open" or j.get("where") != "chat" or ts(j.get("updated", "")) >= cut or not str(j.get("branch", "")).startswith("claude/"):
            continue
        mine = [r for r in reqs if r.get("kind") == "continue" and r.get("slug") == j["id"]]
        if any(r.get("status") in ("pending", "running", "limited") for r in mine):
            continue
        if any(r.get("from_updated") == j.get("updated") for r in mine):      # already continued from this very checkpoint
            continue
        if len(mine) >= MAX_CONTINUES:
            print(f"SKIP {j['id']}: continued {len(mine)} times already — needs a look (RM Inbox / /resume)")
            continue
        ist = datetime.now(ZoneInfo("Asia/Kolkata"))
        stem = f"build-{ist:%Y%m%d-%H%M%S}-continue-{j['id']}"[:90]
        BUILD.mkdir(parents=True, exist_ok=True)
        k = 2
        while (BUILD / f"{stem}.json").exists():                    # never overwrite an earlier request's record
            stem = f"build-{ist:%Y%m%d-%H%M%S}-{k}-continue-{j['id']}"[:90]; k += 1
        (BUILD / f"{stem}.json").write_text(json.dumps({
            "slug": j["id"], "kind": "continue", "branch": j["branch"], "from_updated": j.get("updated"),
            "note": f"Chat run stopped at stage {j.get('stage')} (last checkpoint {j.get('updated')}); next: {j.get('next', '—')}",
            "added": ist.isoformat(timespec="seconds"), "status": "pending", "by": "auto-resume"}, indent=2, ensure_ascii=False) + "\n")
        print(f"CONTINUE {j['id']} from {j['branch']} (stage {j.get('stage')}, last checkpoint {j.get('updated')}) → {stem}")
        n += 1
    n += cover_pick_fallback(jobs, reqs)
    n += worker_stall_retry(jobs, reqs)
    return n


PICK_WAIT_MIN = 60
STALL_RETRY_MIN = 30          # a GitHub job blocked by a worker limit waits this long, then is retried
STALL_RETRY_DAYS = 2          # older posts are news gone stale: left for the editor
WORKER_STALL = re.compile(r"call.?cap|call limit|\bturns\b|tool-call limit|budget|Sol coordinator|no report|without a completion|"
                          r"rate.?limit|usage limit|needs the Sol|"
                          # 2026-12-17: midday-2026-12-17 (Muthoot) sat blocked on "role-server socket … timed out at 27 min with
                          # no output" — a tool/infra failure, not an editor question, so it is retried like a worker limit
                          r"timed? ?out|no output|role.?server|socket|HTTP 5\d\d|overloaded|crash", re.I)
EDITOR_ASK = re.compile(r"COVER OPTIONS|\?\s*$|editor (to|must|should)|credits|sign-?off|which ", re.I)


def worker_stall_retry(jobs, reqs):
    """E-098 (2026-12-12): premarket/postmarket-2026-12-11 blocked at the strategy stage on Flash's call cap, BEFORE the cover options
    existed, so the 60-min cover auto-pick never fired and autoqueue (chat jobs only) never looked: they sat 35 h. A GitHub job
    (where github) blocked by a worker limit, not by a question for the editor, is queued once per checkpoint as a build-now
    "resume" with the hand-over, at most MAX_CONTINUES times, only while the post is ≤ STALL_RETRY_DAYS old."""
    from zoneinfo import ZoneInfo
    now = datetime.now(timezone.utc)
    n = 0
    for j in jobs.values():
        why = str(j.get("blocked", ""))
        if j.get("status") != "blocked" or j.get("where") != "github" or not WORKER_STALL.search(why) or EDITOR_ASK.search(why):
            continue
        # A fresh workflow would reset the budget and silently buy more work.
        if re.search(r"token (?:cap|limit|budget)|budget (?:spent|exhausted|reached)|Flash limit reached|reached [0-9,]+ tokens", why, re.I):
            continue
        if ts(j.get("updated", "")) >= now - timedelta(minutes=STALL_RETRY_MIN):
            continue
        m = re.search(r"\d{4}-\d{2}-\d{2}", j["id"])
        if not m or datetime.fromisoformat(m.group(0)).replace(tzinfo=timezone.utc) < now - timedelta(days=STALL_RETRY_DAYS + 1):
            continue
        mine = [r for r in reqs if r.get("slug") == j["id"] and r.get("by") == "stall-retry"]
        if any(r.get("status") in ("pending", "running", "limited", "retry") for r in mine) or \
           any(r.get("from_updated") == j.get("updated") for r in mine):
            continue
        if any(r.get("slug") == j["id"] and r.get("status") in ("pending", "running", "limited", "retry") for r in reqs):
            continue                                   # something else is already working on it
        if len(mine) >= MAX_CONTINUES:
            print(f"SKIP {j['id']}: retried {len(mine)} times after worker limits — needs a look (RM Inbox / /resume)")
            continue
        ist = datetime.now(ZoneInfo("Asia/Kolkata"))
        stem = f"build-{ist:%Y%m%d-%H%M%S}-resume-{j['id']}"[:90]
        BUILD.mkdir(parents=True, exist_ok=True)
        (BUILD / f"{stem}.json").write_text(json.dumps({
            "slug": j["id"], "kind": "resume", "from_updated": j.get("updated"), "by": "stall-retry",
            "note": (f"Not an editor question: the workers stopped at a limit. Continue the job from stage {j.get('stage')} with the "
                     f"hand-over and finish the post (keep the chosen cover and palette). Hand-over: {why[:600]}"),
            "added": ist.isoformat(timespec="seconds"), "status": "pending"}, indent=2, ensure_ascii=False) + "\n")
        print(f"RESUME {j['id']} (blocked by a worker limit at {j.get('stage')}, {j.get('updated')}) → {stem}")
        n += 1
    return n


DEAD_AFTER_DAYS = STALL_RETRY_DAYS + 1   # a dated post this old is stale news: its job dies instead of waiting to be retried


def reap(jobs=None, now=None):
    """E-115 (editor 2026-12-19: "failed runs getting dead and not working"): an open or blocked job whose id carries a date more
    than DEAD_AFTER_DAYS old is marked dead — nothing (autoqueue, stall-retry, cover auto-pick, build-now's automatic retries)
    picks it up again, and the SessionStart list stops showing it. The editor can still revive one with `jobs.py unblock`."""
    now = now or datetime.now(timezone.utc)
    jobs = local_jobs() if jobs is None else jobs
    dead = []
    for jid, j in jobs.items():
        if j.get("status") not in ("open", "blocked") or j.get("dead_why"):   # dead_why on an open job = the editor revived it
            continue
        m = re.search(r"\d{4}-\d{2}-\d{2}", str(j.get("id", jid)))
        if not m or datetime.fromisoformat(m.group(0)).replace(tzinfo=timezone.utc) >= now - timedelta(days=DEAD_AFTER_DAYS):
            continue
        j["dead_why"] = f"stale: dated {m.group(0)}, more than {DEAD_AFTER_DAYS} days old, left {j.get('status')} at {j.get('stage')}" + \
            (f" ({str(j.get('blocked'))[:200]})" if j.get("blocked") else "")
        j["status"] = "dead"
        history(j, "dead", j["dead_why"])
        j["updated"] = now.isoformat(timespec="seconds").replace("+00:00", "Z")
        p = JOBS / f"{j.get('id', jid)}.json"
        if p.is_file():
            p.write_text(json.dumps({k: v for k, v in j.items() if not k.startswith("_")}, indent=2, ensure_ascii=False) + "\n")
        dead.append(j.get("id", jid))
    return dead


def pick_wait_seconds(jobs, at=None):
    """seconds until the earliest GitHub job blocked on COVER OPTIONS reaches PICK_WAIT_MIN (+60 s slack), 0 if one is due,
    "NONE" if nothing waits for a pick (the cover-timer workflow sleeps this long, then runs pickdue)."""
    at = at or datetime.now(timezone.utc)
    waits = [(ts(j.get("updated", "")) + timedelta(minutes=PICK_WAIT_MIN, seconds=60) - at).total_seconds()
             for j in jobs.values()
             if j.get("status") == "blocked" and j.get("where") != "chat"
             and re.match(r"COVER OPTIONS (\S+):", str(j.get("blocked", "")))]
    return "NONE" if not waits else max(0, int(min(waits)))


def cover_pick_fallback(jobs, reqs):
    """three cover options waiting for the editor (COVER-PLAYBOOK §11, editor 2026-12-01): a job blocked with
    "COVER OPTIONS <post slug>: …" and no pick after PICK_WAIT_MIN → a build-now revise "Cover option <studio's pick>" so the post
    is still finished on time (the same fallback as the deep-dive menu's top pick). The editor's own pick in RM Inbox queues the
    same request earlier, and then this does nothing."""
    from zoneinfo import ZoneInfo
    cut = datetime.now(timezone.utc) - timedelta(minutes=PICK_WAIT_MIN)
    n = 0
    for j in jobs.values():
        m = re.match(r"COVER OPTIONS (\S+):", str(j.get("blocked", "")))
        if j.get("status") != "blocked" or not m or ts(j.get("updated", "")) >= cut:
            continue
        if j.get("where") == "chat":          # a chat run / redo waits for the editor's own pick (COVER-PLAYBOOK §11)
            continue
        post = m.group(1)
        if any(r.get("slug") == post and r.get("hold_cover") is True for r in reqs):
            continue
        if any(r.get("kind") == "revise" and r.get("slug") == post and r.get("by") == "auto-pick"
               and r.get("status") in ("pending", "running", "limited", "retry") for r in reqs):
            continue                                   # a pick is already waiting its turn: never queue a second
        if any(r.get("kind") == "revise" and r.get("slug") == post and (r.get("cover_only") or (str(r.get("note", "")).startswith("Cover option")
               and ts(r.get("added", "")) >= ts(j.get("updated", "")))) for r in reqs):
            continue
        chosen = "a"
        try:
            cj = json.loads((ROOT / "studio/carousels" / post / "carousel.json").read_text())
            cov = (cj.get("slides") or [{}])[0].get("poster")
            cs = json.loads((ROOT / "studio/posters" / str(cov) / "concepts" / "concepts.json").read_text())
            chosen = cs.get("editor_pick") or cs.get("chosen") or "a"
        except (OSError, ValueError, AttributeError):
            pass
        ist = datetime.now(ZoneInfo("Asia/Kolkata"))
        stem = f"build-{ist:%Y%m%d-%H%M%S}-{post}"[:90]
        BUILD.mkdir(parents=True, exist_ok=True)
        (BUILD / f"{stem}.json").write_text(json.dumps({
            "slug": post, "kind": "revise", "note": f"Cover option {chosen}", "added": ist.isoformat(timespec="seconds"),
            "status": "pending", "by": "auto-pick", "why": f"no editor pick within {PICK_WAIT_MIN} min — the studio's pick"}, indent=2) + "\n")
        j["status"] = "open"; j.pop("blocked", None); j["updated"] = now()
        (JOBS / f"{j['id']}.json").write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
        print(f"COVER PICK {post}: no editor pick in {PICK_WAIT_MIN} min → Cover option {chosen} → {stem}")
        n += 1
    return n


# ---------------------------------------------------------------- commands
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["start", "stage", "beat", "block", "unblock", "done", "next", "adopt", "list", "brief", "merge", "autoqueue", "pickdue", "pickwait", "published", "reap"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--pipeline", default="other"); ap.add_argument("--next"); ap.add_argument("--note", default="")
    ap.add_argument("--any", action="store_true"); ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--agent"); ap.add_argument("--progress"); ap.add_argument("--force", action="store_true")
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
        print(f"job {A[0]} open · if this chat stops (usage limit, closed tab) the job continues on GitHub after {STALL_MIN} min "
              "without a checkpoint — so checkpoint every stage, and `jobs.py block` before waiting on the editor")
    elif a.cmd == "stage":
        if len(A) < 2:
            sys.exit("stage <id> <stage>")
        j = load(A[0]); j["stage"] = A[1]
        j["agent"] = a.agent or ""; j["progress"] = a.progress or ""
        if a.next:
            j["next"] = a.next
        history(j, A[1], a.note)
        save(j, f"job {A[0]}: stage {A[1]}")
    elif a.cmd == "reap":
        for i in reap():
            print(f"DEAD {i}")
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
        why = " ".join(A[1:])
        if re.search(r"\bBUDGET\b|post budget|DeepSeek (post )?ceiling|past the \$0\.20", why, re.I) and not re.search(
                r"balance is empty|402|budget_exhausted", why, re.I):
            sys.path.insert(0, str(ROOT / "engine"))
            import post_budget
            if not post_budget.config()["enforce"]:
                # Phase 7 P0 (2026-12-19): evening-2026-12-18 was blocked at $0.317 on an advisory line — spend is a note, not a stop
                sys.exit("REFUSED: the DeepSeek budget is advisory (studio/model-routing.json budget.enforce false): spend past "
                         "$0.20 never blocks a post. Finish it with engine commands and name the spend in the done note.")
        j = load(A[0]); j["status"] = "blocked"; j["blocked"] = why or "needs the editor"
        history(j, "blocked", j["blocked"]); save(j, f"job {A[0]}: waiting on the editor")
        if j.get("where") == "chat":
            print(f"RM Inbox shows this question with a button that opens this chat: {j['session_url']}")
    elif a.cmd == "unblock":
        j = load(A[0]); j["status"] = "open"; j.pop("blocked", None)
        history(j, "unblocked"); save(j, f"job {A[0]}: unblocked")
    elif a.cmd == "done":
        j = load(A[0])
        cd = ROOT / "studio/carousels" / A[0]
        why = []
        if cd.is_dir() and (cd / "carousel.json").exists():   # E-065/E-066: a carousel is done only at audit PASS + desk-editor PASS
            au = (cd / "audit.txt").read_text(errors="ignore") if (cd / "audit.txt").exists() else ""
            dk = (cd / "desk.md").read_text(errors="ignore") if (cd / "desk.md").exists() else ""
            fin = dk.rsplit("## Final", 1)[1] if "## Final" in dk else ""
            import desk_verdict               # P0-B (2026-12-21): only an explicit final verdict line counts
            dv, dline = desk_verdict.verdict(dk)
            why = ([] if au.startswith("PASS") else ["audit.txt is not PASS (run python3 engine/carousel.py " + A[0] + ")"]) + \
                  ([] if dv == "PASS" else [f"desk.md final verdict is {dv} ({dline[:120]}) — needs an explicit 'Verdict: PASS' "
                                            f"(run the desk-editor: final {A[0]})"])
            try:                                  # editor 2026-11-29: "the whole story board is written in manner viewer already knows the story"
                pdate = str(json.loads((cd / "carousel.json").read_text()).get("postDate") or "")
            except Exception:  # noqa: BLE001
                pdate = ""
            if pdate >= "2026-11-30" and not re.search(r"Cold read:\s*PASS", fin):
                why.append("the desk-editor's final has no 'Cold read: PASS' (SCRIPT-RULEBOOK §13: a reader who never saw the news follows every slide)")
            import slide_review
            why.extend(slide_review.problems(cd))
            import cold_read                  # the fresh reader who never saw the brief (E-105), posts from 2026-12-17
            try:
                if cold_read.applies(cd.name, json.loads((cd / "carousel.json").read_text())):
                    why.extend(cold_read.problems(cd))
            except (OSError, ValueError) as exc:
                why.append(f"cannot verify the fresh read: {exc}")
            why.extend(desk_verdict.stale_audit(cd))
            taken = None
            if why and not a.force:                # Archit 2026-12-23: only the fresh reader's findings left → done as needs-repair
                import reader_accept
                taken = reader_accept.accepted(A[0], cd)
                if taken is not None:
                    why = ["fresh reader: " + x.removeprefix("fresh reader: ") for x in taken]
                    print("done as needs-repair: only the fresh reader's findings are open (" + reader_accept.RULE + ")")
            if why and not a.force and taken is None:
                sys.exit("not done: " + "; ".join(why) + " — or, when the loop limits are spent, `done --force --note \"why\"`")
            import still_cover                     # both cover clips refused (decision card 2026-12-23): done, never "ready"
            still = still_cover.issue(cd)
            why += [still] if still else []
        if cd.is_dir() and (cd / "carousel.json").exists():   # Phase 7E (2026-12-19): a figure no cited fact holds blocks, --force or not
            import preflight
            try:
                money = preflight.financial(preflight.check(A[0]) or {})
            except Exception as exc:  # noqa: BLE001
                money = [f"preflight could not read the post: {type(exc).__name__} {exc}"]
            if money:
                sys.exit("not done (financial, --force does not pass it): " + "; ".join(money) +
                         " — fix the copy or the facts, then python3 engine/preflight.py " + A[0])
        if cd.is_dir() and (cd / "carousel.json").exists():
            # Phase 7 P1 (2026-12-19): done = built; publication readiness is its own state, shown in RM Inbox → Studio
            j["publish"] = "needs-repair" if why else "ready"
            j["issues"] = why
            import cold_read
            asked = cold_read.minor_question(cd, cold_read.latest(cd))      # allowed, and shown (Archit 2026-12-26, E-503)
            j["reader_question"] = f"slide {asked.get('slide')}: “{asked.get('line')}” {asked.get('why')}" if asked else ""
            publish_state(A[0], j["publish"], why)
        j["status"] = "done"; j["stage"] = "done"; j.pop("next", None)
        history(j, "done", a.note); save(j, f"job {A[0]}: done")
    elif a.cmd == "published":        # the editor posted it (RM Inbox / rate): the last publication state
        publish_state(A[0], "published")
        print(f"{A[0]}: published")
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
    elif a.cmd == "autoqueue":
        try:
            jobs = all_jobs(not a.no_fetch, strict=True)
        except FetchFailed as e:        # never "QUEUED 0" on a list it could not read (25 Dec 2026)
            print(f"::error::jobs.py autoqueue: {e}; stopped chats are unknown, nothing queued. Raise RM_JOB_FETCH_STRICT_S or rerun.",
                  file=sys.stderr)
            sys.exit(3)
        print(f"QUEUED {autoqueue(jobs)}")
    elif a.cmd == "pickdue":
        # 2026-12-17 (evening-2026-12-17 waited 100 min, not 60): the cover auto-pick and the stall retry only ran on the hourly
        # schedule.yml / 2-hourly kick, so a pick fell due between clocks. build-now's half-hourly gate (:11/:41, already billed)
        # runs this on main's jobs alone — no branch fetch, seconds — so a due pick is queued within 30 min of its hour.
        jobs = {i: j | {"_ref": "local"} for i, j in local_jobs().items()}
        reqs = []
        for p in sorted(BUILD.glob("*.json")):
            try:
                reqs.append(json.loads(p.read_text()))
            except ValueError:
                pass
        print(f"QUEUED {cover_pick_fallback(jobs, reqs) + worker_stall_retry(jobs, reqs)}")
    elif a.cmd == "pickwait":
        # 2026-12-18: GitHub ran 2 of build-now's 48 :11/:41 crons that day, so premarket-2026-12-18's pick still came 87 min
        # after the block. engine/cover_timer: seconds until the earliest GitHub cover block falls due (+1 min), or NONE.
        print(pick_wait_seconds(local_jobs()))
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
