#!/usr/bin/env python3
"""engine/run_save.py — a build's paid work leaves the machine while the build runs (2026-12-23).

A GitHub build pushed its work only in its last step ("Save to main"). When the machine goes first (the 150-minute limit on
2026-12-09, a lost runner) that step never runs, and every saved reply, picture and checkpoint of the run went with it: the next run
bought them again. Now each paid answer and each finished stage is also pushed to the branch `run-save`, which holds the running post
alone and is replaced by the next build. A run that starts takes it back when main never got it.

  push(slug)      after a paid answer (engine/paid_calls.py), a picture or clip (studio_role.py), a stage (produce.py)
  restore(slug)   before the first stage (engine/produce.py)

Only in a GitHub build (GH_TOKEN and REQ set); a chat's jobs.py already pushes every stage. It never stops a build: a failed push or
fetch is one printed line.   python3 engine/run_save.py restore|push <slug>
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRANCH = "run-save"
SECONDS = 90
LOOKS = "studio/carousels/sameness.json"      # every post's looks: only this post's row is taken back, into main's newest copy


def remote():
    if os.environ.get("RM_SAVE_REMOTE"):                       # the crash rehearsal and the tests: a folder
        return os.environ["RM_SAVE_REMOTE"]
    if os.environ.get("GITHUB_ACTIONS") and os.environ.get("GH_TOKEN") and os.environ.get("GITHUB_REPOSITORY") and os.environ.get("REQ"):
        return f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{os.environ['GITHUB_REPOSITORY']}"
    return ""


def git(*a, **env):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=SECONDS,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0", **env})
    if r.returncode:
        raise RuntimeError(f"git {a[0]}: {r.stderr.strip()[-200:]}")
    return r.stdout.strip()


def paths(slug):
    return [f"studio/carousels/{slug}", f"studio/posters/{slug}-cover", f"studio/jobs/{slug}.json"]


def base(slug):
    """the post's folder as the checked-out commit holds it"""
    return git("ls-tree", "-d", "HEAD", f"studio/carousels/{slug}").partition("\t")[0].split(" ")[-1] or "none"


def notes():
    return Path(git("rev-parse", "--absolute-git-dir")) / "run-save.json"


def begun(slug):
    """this run's note: what the post was on main when the run started, and its last save"""
    run = [os.environ.get("REQ", ""), os.environ.get("GITHUB_RUN_ID", ""), os.environ.get("GITHUB_RUN_ATTEMPT", ""), slug]
    try:
        got = json.loads(notes().read_text())
    except (OSError, ValueError):
        got = {}
    if got.get("run") != run:
        got = {"run": run, "base": base(slug)}
        notes().write_text(json.dumps(got))
    return got


def quietly(what):
    def go(slug):
        try:
            return what(slug) if remote() else False
        except Exception as exc:  # noqa: BLE001 — the build matters more than its spare copy
            said = str(exc).replace(os.environ.get("GH_TOKEN") or "\0", "***")
            print(f"run-save: {what.__name__} skipped, {type(exc).__name__} {said[:200]}", file=sys.stderr)
            return False
    return go


@quietly
def push(slug):
    """the post's files as they are now, on top of this run's last save: only what is new travels"""
    me = begun(slug)
    with tempfile.TemporaryDirectory() as t:
        index = {"GIT_INDEX_FILE": str(Path(t) / "index")}
        git("add", "-A", "--sparse", "--", *[p for p in [*paths(slug), LOOKS] if (ROOT / p).exists()], **index)
        tree = git("write-tree", **index)
    if me.get("tree") == tree:
        return False
    who = {f"GIT_{x}_{y}": v for x in ("AUTHOR", "COMMITTER") for y, v in (("NAME", "rm-studio[bot]"), ("EMAIL", "rm-studio-bot@users.noreply.github.com"))}
    commit = git("commit-tree", tree, *(["-p", me["commit"]] if me.get("commit") else []), "-m", f"run-save {slug}\n\nbase {me['base']}", **who)
    git("push", "-q", "-f", remote(), f"{commit}:refs/heads/{BRANCH}")
    notes().write_text(json.dumps({**me, "tree": tree, "commit": commit}))
    return True


def looks(slug, phrases):
    import contextlib
    import io
    import sameness
    with contextlib.redirect_stdout(io.StringIO()):
        sameness.record(slug, "; ".join(phrases))


@quietly
def restore(slug):
    """a run that ended before "Save to main": its files are back. Only onto the post that run started from: once main's copy has
    moved on (the run was saved, or somebody changed or emptied the post), the spare copy is history"""
    start = begun(slug)["base"]
    if not git("ls-remote", remote(), f"refs/heads/{BRANCH}"):
        return False
    git("fetch", "-q", "--no-tags", "--depth=1", remote(), f"refs/heads/{BRANCH}")
    saved = git("rev-parse", "FETCH_HEAD")
    if git("log", "-1", "--format=%B", saved).split() != ["run-save", slug, "base", start]:
        return False
    git("restore", "--source", saved, "--worktree", "--ignore-skip-worktree-bits", "--", *[p for p in paths(slug) if git("ls-tree", saved, p)])
    if git("ls-tree", saved, LOOKS):
        row = json.loads(git("show", f"{saved}:{LOOKS}")).get("posts", {}).get(slug)
        if row and row.get("phrases"):                       # without it the finished review counts for nothing at the last audit
            looks(slug, row["phrases"])
    print("run-save: the last run ended before its work reached main; its saved files are back")
    return True


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("push", "restore"):
        sys.exit(__doc__)
    print({"push": push, "restore": restore}[sys.argv[1]](sys.argv[2]))
