"""engine/automerge.py on real throwaway git repos: only what a branch itself asks for is merged, and code waits for its tests"""
import json
import os
import subprocess
from pathlib import Path

import pytest

import automerge

STALE = "studio/jobs/premarket-2026-11-30.json"
REQ = "studio/schedule/build/build-1.json"


class Repo:
    def __init__(self, root):
        self.root = root
        self.git("init", "-q", "-b", "main")
        self.commit("start", {STALE: {"merge_requested": "2026-11-30T02:00:00Z"}, "engine/a.py": "a = 1\n", "studio/palettes/x.json": {}})
        self.git("checkout", "-q", "-b", "claude/x")

    def git(self, *a):
        env = {**os.environ, **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        return subprocess.run(["git", *a], cwd=self.root, env=env, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, msg, files):
        for name, body in files.items():
            p = Path(self.root, name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body if isinstance(body, str) else json.dumps(body))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return Repo(tmp_path)


def decide(sha, tested=False):
    d = automerge.decide(sha, "main", lambda s: tested)
    return d["go"], d["tests"]


def test_an_old_job_file_no_longer_merges_every_branch(repo):
    """the trap: the branch changes a palette and code, and main's old jobs still say merge_requested"""
    assert decide(repo.commit("work", {"studio/palettes/x.json": {"a": 1}, "engine/a.py": "a = 2\n"})) == ("no", "no")


def test_touching_the_old_job_without_a_new_request_is_not_asking(repo):
    assert decide(repo.commit("work", {STALE: {"merge_requested": "2026-11-30T02:00:00Z", "stage": "done"}})) == ("no", "no")


def test_merging_main_into_a_branch_is_not_asking(repo):
    """how PR 437 landed"""
    repo.commit("work", {"engine/a.py": "a = 2\n"})
    repo.git("checkout", "-q", "main")
    repo.commit("schedule: kick — palettes", {"studio/jobs/new.json": {"merge_requested": "2026-12-22T10:00:00Z"}, REQ: {"status": "pending"}})
    repo.git("checkout", "-q", "claude/x")
    repo.git("merge", "-q", "--no-edit", "main")
    assert decide(repo.git("rev-parse", "HEAD")) == ("no", "no")


def test_a_run_that_asks_is_merged_without_waiting_when_it_has_no_code(repo):
    assert decide(repo.commit("job", {"studio/jobs/p.json": {"merge_requested": "2026-12-23T01:00:00Z"}})) == ("yes", "no")
    assert decide(repo.commit("job", {STALE: {"merge_requested": "2026-12-23T01:00:00Z"}})) == ("yes", "no")


def test_a_kick_lands_at_once_even_with_a_later_commit_on_top(repo):
    repo.commit("schedule: kick — 1 run(s) queued for build-now", {"studio/schedule/q.json": {}})
    assert decide(repo.commit("more", {"studio/palettes/x.json": {"b": 1}})) == ("yes", "no")


def test_a_new_build_request_with_code_waits_for_the_tests(repo):
    sha = repo.commit("fix; test 16 queued", {REQ: {"status": "pending"}, "engine/a.py": "a = 3\n"})
    assert decide(sha) == ("yes", "yes")
    assert decide(sha, tested=True) == ("yes", "no")


def test_a_branch_already_in_main_does_nothing(repo):
    sha = repo.commit("job", {"studio/jobs/p.json": {"merge_requested": "2026-12-23T01:00:00Z"}})
    repo.git("checkout", "-q", "main")
    repo.git("merge", "-q", "--no-ff", "--no-edit", sha)
    assert decide(sha) == ("no", "no")


def test_an_unreadable_job_file_asks_for_nothing(repo):
    assert decide(repo.commit("job", {"studio/jobs/p.json": "[1"})) == ("no", "no")


def test_the_workflow_merges_only_after_the_decision_and_the_tests():
    yaml = pytest.importorskip("yaml")
    flows = Path(__file__).resolve().parents[1] / ".github/workflows"
    w = yaml.safe_load((flows / "automerge.yml").read_text())
    assert w["jobs"]["merge"]["needs"] == ["decide", "tests"]
    assert "needs.tests.result == 'success'" in w["jobs"]["merge"]["if"]
    here = {s["name"]: s["run"] for s in w["jobs"]["tests"]["steps"] if "run" in s and "name" in s}
    pr = {s["name"]: s["run"] for s in yaml.safe_load((flows / "tests.yml").read_text())["jobs"]["engine"]["steps"] if "run" in s}
    assert all(here[k] == v for k, v in pr.items())
