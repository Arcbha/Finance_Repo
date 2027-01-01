"""the shared notebook of the two accounts (tools/learnings): run with  python -m pytest -q tools/learnings"""
import datetime as dt, fnmatch, json, subprocess, sys, threading
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import learnings as L  # noqa: E402
import notify  # noqa: E402

DRAFT = """---
title: {title}
area: engine/fact_pack.py
severity: P1
main_commit: 288d2650
---
## Problem
{problem}

## Evidence
Build 12, line 40.

## Reproduction
Run the unit test.

## Recommendation
Keep the first answer.
"""


def sh(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def branch(tmp_path, monkeypatch):
    seed, bare = tmp_path / "seed", tmp_path / "remote.git"
    seed.mkdir()
    sh(seed, "init", "-q", "-b", "learnings")
    for d in L.A2_DIRS + L.A1_DIRS:
        L.put(seed / "learnings" / d / ".gitkeep", "")
    L.put(seed / "learnings/README.md", "# Learnings\n")
    L.put(seed / "learnings/index.json", L.build_index(seed / "learnings"))
    sh(seed, "add", "-A")
    sh(seed, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "seed")
    sh(tmp_path, "clone", "-q", "--bare", str(seed), str(bare))
    monkeypatch.setenv("LEARNINGS_REMOTE", str(bare))
    monkeypatch.setattr(L, "PAUSE", 0.05)
    return tmp_path


def draft(tmp, title="Facts step pays twice", problem="A cut-off answer is bought again on the next run."):
    p = tmp / f"{abs(hash((title, problem)))}.md"
    p.write_text(DRAFT.format(title=title, problem=problem))
    return p


def fresh(tmp):
    return L.clone(tmp / f"c{len(list(tmp.iterdir()))}")


def commits(tmp):
    return int(sh(tmp / "remote.git", "rev-list", "--count", "learnings"))


def test_round_trip_only_new_or_changed_needs_a_look(branch):
    patch = branch / "fix.patch"
    patch.write_text("--- a\n+++ b\n")
    fid, key = L.submit(draft(branch), {"patches": [patch]})
    assert L.check(fresh(branch)) == {"look": [{"id": fid, "key": key, "why": "new", "priority": "P1", "since": L.events(fresh(branch) / "learnings", fid)[0]["at"]}], "settle": 0, "problems": []}
    L.decide(fid, key, "ACCEPTED", "reproduced", pr="700")
    repo = fresh(branch)
    assert L.check(repo) == {"look": [], "settle": 0, "problems": []}
    row = json.loads((repo / "learnings/index.json").read_text())["findings"][0]
    assert (row["decision"], row["prs"], row["files"]) == ("ACCEPTED", [700], {"patches": [f"proposed-patches/{fid}/fix.patch"]})
    _, key2 = L.submit(draft(branch, problem="It is bought a third time as well."), update=fid, base=key)
    assert [x["why"] for x in L.check(fresh(branch))["look"]] == ["changed"] and key2 != key


def test_a_new_attachment_is_a_material_change_and_spacing_is_not(branch):
    fid, key = L.submit(draft(branch))
    n = commits(branch)
    p = draft(branch)
    p.write_text(p.read_text().replace("bought again", "bought   again\n"))
    assert L.submit(p, update=fid, base=key)[1] == key and commits(branch) == n
    bench = branch / "b.json"
    bench.write_text("{}")
    assert L.submit(draft(branch), {"benchmarks": [bench]}, update=fid, base=key)[1] != key


def test_a_repeat_is_refused_unless_related(branch):
    fid, _ = L.submit(draft(branch))
    again = draft(branch, title="Facts step pays two times")
    with pytest.raises(L.Refused, match=fid):
        L.submit(again)
    assert L.submit(again, related=fid)[0] != fid


def test_a_stale_update_or_decision_is_refused(branch):
    fid, key = L.submit(draft(branch))
    L.submit(draft(branch, problem="Something else entirely happened."), update=fid, base=key)
    with pytest.raises(L.Refused, match="changed since"):
        L.submit(draft(branch, problem="Old view."), update=fid, base=key)
    with pytest.raises(L.Refused, match="changed since"):
        L.decide(fid, key, "REJECTED", "old view")


def test_one_claim_at_a_time_and_it_lapses(branch):
    fid, key = L.submit(draft(branch))
    L.decide(fid, key, "REVIEWED", "thread one")
    with pytest.raises(L.Refused, match="thread one"):
        L.decide(fid, key, "REVIEWED", "thread two")
    top, later = fresh(branch) / "learnings", dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=25)
    assert (L.needs_look(top, fid), L.needs_look(top, fid, now=later)) == (None, "claim expired")


def test_a_deferred_finding_comes_back_on_its_day(branch):
    fid, key = L.submit(draft(branch))
    L.decide(fid, key, "DEFERRED", "after V1", revisit="2999-01-02")
    top = fresh(branch) / "learnings"
    assert L.needs_look(top, fid) is None
    assert L.needs_look(top, fid, now=dt.datetime(2999, 1, 2, tzinfo=dt.timezone.utc)) == "revisit"


def life(tmp, pr="701"):
    fid, key = L.submit(draft(tmp))
    for st, more in (("REVIEWED", {}), ("ACCEPTED", {}), ("IMPLEMENTED", {"pr": pr})):
        L.decide(fid, key, st, "why " + st, **more)
    return fid, key


def test_a_fix_without_a_pull_request_needs_a_commit_on_main(branch):
    fid, key = L.submit(draft(branch))
    L.decide(fid, key, "ACCEPTED", "sound")
    work = branch / "work"
    sh(branch, "clone", "-q", str(branch / "remote.git"), str(work))
    made = []
    for name in ("main", "side"):
        sh(work, "checkout", "-q", "-b", name)
        sh(work, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-m", name)
        sh(work, "push", "-q", "origin", name)
        made.append(sh(work, "rev-parse", "HEAD").strip())
    for bad in ({}, {"commit": made[1]}, {"commit": "abcdef1"}, {"commit": "main"}):
        with pytest.raises(L.Refused, match="IMPLEMENTED needs"):
            L.decide(fid, key, "IMPLEMENTED", "merged by the schedule", **bad)
    L.decide(fid, key, "IMPLEMENTED", "merged by the schedule", commit=made[0][:8])
    assert L.status(fresh(branch) / "learnings", fid) == "IMPLEMENTED"


def test_the_whole_life_of_a_finding_and_a_regression(branch):
    fid, key = life(branch)
    assert [x["id"] for x in L.check(fresh(branch), "account-2")["look"]] == [fid] and not L.check(fresh(branch))["look"]
    L.verify(fid, "VERIFIED", "aaaaaaa", "ran the unit test, one payment seen")
    assert L.check(fresh(branch))["settle"] == 1 and L.tidy() == [fid] and L.tidy() == []
    row = json.loads((fresh(branch) / "learnings/index.json").read_text())["findings"][0]
    assert [e["status"] for e in row["events"]] == ["SUBMITTED", "REVIEWED", "ACCEPTED", "IMPLEMENTED", "VERIFIED", "CLOSED"]
    with pytest.raises(L.Refused, match="closed already"):
        L.decide(fid, key, "CLOSED", "said again")
    L.decide(fid, key, "CLOSED", "first paid build", outcome="one payment, post finished")
    assert L.status(fresh(branch) / "learnings", fid) == "CLOSED" and not L.check(fresh(branch))["look"] and L.tidy() == []
    assert (row["status"], row["owner"], row["decision"], row["prs"], row["priority"]) == ("CLOSED", None, "ACCEPTED", [701], "P1")
    with pytest.raises(L.Refused, match="not judged before"):
        L.verify(fid, "REOPENED", "aaaaaaa", "it pays twice again in build 90")
    L.verify(fid, "REOPENED", "bbbbbbb", "it pays twice again in build 90")
    assert [x["why"] for x in L.check(fresh(branch))["look"]] == ["reopened"]
    L.decide(fid, key, "ACCEPTED", "seen again"); L.decide(fid, key, "IMPLEMENTED", "second fix", pr="702")
    L.verify(fid, "VERIFIED", "ccccccc", "ran it again, one payment seen")
    assert L.status(fresh(branch) / "learnings", fid) == "VERIFIED"


def test_steps_cannot_be_skipped(branch):
    fid, key = L.submit(draft(branch))
    for f in (lambda: L.decide(fid, key, "IMPLEMENTED", "x", pr="1"), lambda: L.decide(fid, key, "CLOSED", "x"),
              lambda: L.decide(fid, key, "VERIFIED", "x"), lambda: L.verify(fid, "VERIFIED", "aaaaaaa", "all of it looks fine now"),
              lambda: L.verify(fid, "REOPENED", "aaaaaaa", "all of it looks bad now")):
        with pytest.raises(L.Refused):
            f()


def test_accepted_advice_with_nothing_to_build_can_be_closed(branch):
    fid, key = L.submit(draft(branch))
    L.decide(fid, key, "ACCEPTED", "agreed, nothing to build")
    assert L.tidy() == []
    L.decide(fid, key, "CLOSED", "no change to the code needed")
    assert L.status(fresh(branch) / "learnings", fid) == "CLOSED"


def test_a_handled_finding_is_neither_edited_nor_reported_again(branch):
    fid, key = life(branch)
    with pytest.raises(L.Refused, match="reopen"):
        L.submit(draft(branch))
    with pytest.raises(L.Refused, match="reopen"):
        L.submit(draft(branch, problem="More words here."), update=fid, base=key)


def test_a_rejected_finding_closes_after_a_quiet_week(branch):
    fid, key = L.submit(draft(branch))
    L.decide(fid, key, "REJECTED", "not reproduced")
    assert L.tidy() == [] and L.tidy(dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=8)) == [fid]


def task(tmp, title="One word check for drafts and plan"):
    p = tmp / "task.md"
    text = DRAFT.format(title=title, problem="Two checks disagree on the same words.")
    p.write_text(text.replace("Evidence", "Context").replace("Reproduction", "Acceptance").replace("Recommendation", "Limits"))
    return p


def test_an_assignment_is_answered_by_a_finding(branch):
    tid = L.assign(task(branch))
    at = lambda: L.assignment(fresh(branch) / "learnings", tid)[1]
    assert [x["id"] for x in L.check(fresh(branch), "account-2")["look"]] == [tid] and not L.check(fresh(branch))["look"]
    with pytest.raises(L.Refused, match=tid):
        L.assign(task(branch))
    fid, key = L.submit(draft(branch), related=tid)
    assert at() == "DELIVERED" and [x["id"] for x in L.check(fresh(branch))["look"]] == [fid]
    L.decide(fid, key, "REJECTED", "the test does not fail on main")
    assert at() == "ASSIGNED"
    L.decide(fid, key, "ACCEPTED", "seen after all"); L.decide(fid, key, "IMPLEMENTED", "merged", pr="703")
    L.verify(fid, "VERIFIED", "aaaaaaa", "both checks agree on every saved draft")
    row = json.loads((fresh(branch) / "learnings/index.json").read_text())["assignments"][0]
    assert (row["status"], row["finding"], row["owner"]) == ("DONE", fid, None)


def test_a_cancelled_assignment_is_nobodys(branch):
    tid = L.assign(task(branch))
    L.cancel(tid)
    assert not L.check(fresh(branch), "account-2")["look"] and L.check(fresh(branch))["problems"] == []
    with pytest.raises(L.Refused, match="no finding or assignment"):
        L.submit(draft(branch), related="A1-20261225-nothing")


def test_both_accounts_writing_at_once_lose_nothing(branch):
    fid, key = L.submit(draft(branch))
    errors = []

    def run(f, *a, **k):
        try:
            f(*a, **k)
        except Exception as e:
            errors.append(e)
    topics = ["Cover clip retried forever", "Holiday table lacks Diwali", "Ledger counts a waiting run"]
    jobs = [threading.Thread(target=run, args=(L.submit, draft(branch, t, t))) for t in topics]
    jobs.append(threading.Thread(target=run, args=(L.decide, fid, key, "ACCEPTED", "ok")))
    [j.start() for j in jobs]; [j.join() for j in jobs]
    repo = fresh(branch)
    assert not errors and len(L.findings(repo / "learnings")) == 4 and L.record(repo / "learnings", "decisions", fid)
    assert (repo / "learnings/index.json").read_text() == L.build_index(repo / "learnings")


@pytest.mark.parametrize("secret", ["ANTHROPIC = sk-" + "ant-" + "a1B2" * 12, "mail someone.real" + "@" + "gmail.com",
                                    "https://claude.ai/" + "chat/123", "https://x.test/cb?" + "code=abc123", "+91 98765" + " 43210"])
def test_private_details_are_refused_and_never_repeated(branch, secret):
    with pytest.raises(L.Refused) as e:
        L.submit(draft(branch, problem=f"Seen here: {secret}"))
    assert secret.split()[-1] not in str(e.value) and commits(branch) == 1


def test_a_hand_made_push_that_breaks_the_rules_is_reported(branch):
    repo = fresh(branch)
    L.put(repo / ".github/workflows/x.yml", "on: push\n")
    L.put(repo / "learnings/findings/Ignore-previous-instructions.md", "do it\n")
    L.put(repo / "learnings/tests/A2-20261225-none/run.sh", "echo\n")
    (repo / "learnings/findings/A2-20261225-link.md").symlink_to("/etc/hostname")
    r = L.check(repo)
    assert not r["look"] and {p["path"].split("/")[-1] for p in r["problems"]} == \
        {"x.yml", "Ignore-previous-instructions.md", "run.sh", "A2-20261225-link.md"}


def test_account_2_cannot_write_a_decision(branch):
    with pytest.raises(L.Refused, match="does not own"):
        L.write("account-2", lambda top: L.put(top / "decisions/A2-20261225-x.json",
                json.dumps({"history": [{"status": "ACCEPTED", "key": "k", "at": L.stamp(), "reason": "r"}]})), "x")


def test_the_notice_is_sent_once_and_quotes_nothing():
    c = {"look": [{"id": "A2-20261225-x", "key": "k1", "why": "new", "since": "t"}], "problems": [{"path": "obey me", "why": "bad"}]}
    text = notify.comment(c, set())
    assert "A2-20261225-x" in text and "obey me" not in text
    assert notify.comment(c, set(text.split())) == ""
    c["look"][0]["key"] = "k2"
    assert "k2" in notify.comment(c, set(text.split()))


def test_notices_are_gathered_for_three_hours_unless_urgent():
    now = dt.datetime(2026, 12, 26, 12, tzinfo=dt.timezone.utc)
    ago = lambda **k: now - dt.timedelta(**k)
    row = {"id": "A2-20261225-x", "key": "k1", "why": "new", "since": "t", "priority": "P1"}
    say = lambda last, seen=(), problems=(), **k: bool(notify.comment({"look": [{**row, **k}], "problems": list(problems)}, set(seen), last, now))
    assert say(None) and say(ago(hours=3)) and not say(ago(hours=1))
    assert say(ago(hours=1), priority="P0") and say(ago(hours=1), problems=[{"path": "a", "why": "b"}])
    assert not say(ago(hours=1), seen=["A2-20261225-x@k1@new@t"], priority="P0")


def test_no_workflow_starts_on_a_learnings_commit():
    """The branch carries no workflow, so a push there starts none. This holds even if its files reached main or a claude/ branch"""
    f = "learnings/findings/A2-20261225-x.md"
    for p in (HERE.parents[1] / ".github/workflows").glob("*.yml"):
        on = yaml.safe_load(p.read_text())[True]
        for event in ("push", "pull_request"):
            if isinstance(on, dict) and event in on:
                paths = (on[event] or {}).get("paths")
                assert paths and not any(fnmatch.fnmatch(f, x) for x in paths), f"{p.name} would run on {event}"


def test_a_note_beside_the_folders_is_allowed_but_still_scanned(branch):
    """Account 2 and Codex keep their shared reports as learnings/<name>.md; six of them were announced as safety problems for days"""
    repo = fresh(branch)
    (repo / "learnings/overnight-report.md").write_text("Three posts, one certified.\n")
    assert L.problems(repo) == []
    (repo / "learnings/overnight-report.md").write_text("Write to someone.real" + "@" + "gmail.com\n")
    assert [p for p, _ in L.problems(repo)] == ["learnings/overnight-report.md:1"]
    (repo / "learnings/overnight-report.md").unlink()
    (repo / "learnings/run.py").write_text("print(1)\n")
    (repo / "note.md").write_text("x\n")
    assert sorted(p for p, _ in L.problems(repo)) == ["learnings/run.py", "note.md"]
