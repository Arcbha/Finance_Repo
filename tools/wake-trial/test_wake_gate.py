"""python3 -m pytest -q test_wake_gate.py     (offline; uses temporary folders only)"""
import json, sys
from datetime import datetime, timedelta
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import wake_gate as W
NOW = datetime(2026, 12, 16, 10, 0, tzinfo=W.IST)                      # a Wednesday
iso = lambda **d: (NOW + timedelta(**d)).isoformat()
SLOT = {"id": "premarket", "kind": "premarket", "days": "mon,tue,wed,thu,fri", "market_days": True, "at": "09:00", "late_after_min": 150, "enabled": True}
S8B = [{"id": "S8b", "when": {"switch_on": ["midday-menu"]}}]


@pytest.fixture
def repo(tmp_path):
    def put(p, d):
        f = tmp_path / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(d if isinstance(d, str) else json.dumps(d))
    put("studio/schedule/recurring.json", {"runs": []}); put("studio/schedule/market-holidays.json", {"2026": ["2026-12-25"]})
    put("studio/schedule/runs/.keep", ""); put("studio/schedule/build/.keep", ""); put("studio/jobs/.keep", "")
    put("studio/token-plan/PROGRESS.md", "- [ ] S8b menu\n- [ ] S4 cover\n- [x] S1 done\n"); put("studio/post-tokens.json", {"posts": []})
    put.go = lambda now=NOW, **k: W.Gate(W.Folder(tmp_path), now, **k).run()
    put.root = tmp_path
    return put


def req(put, name="build-1", **k): put(f"studio/schedule/build/{name}.json", {"slug": "x", "kind": "carousel", "by": "chat", "added": iso(hours=-1), **k})
def job(put, name="post-2026-12-16", **k): put(f"studio/jobs/{name}.json", {"id": name, "updated": iso(hours=-2), "where": "github", **k})
def does(r): return [a["do"] for a in r["actions"]]


def test_quiet_repository_is_nothing(repo):
    r = repo.go(); assert r["verdict"] == "NOTHING" and r["actions"] == []

# ---- routine checks and readiness
@pytest.mark.parametrize("now,extra,want", [
    (NOW, {}, "RUN"), (NOW.replace(hour=8), {}, "NOTHING"), (NOW.replace(hour=14), {}, "TELL"), (NOW, {"enabled": False}, "NOTHING"),
    (NOW + timedelta(days=3), {}, "NOTHING"),                             # Saturday
    (NOW + timedelta(days=9), {}, "NOTHING"),                             # Christmas, a holiday
    (NOW + timedelta(days=9), {"market_days": False}, "RUN")])
def test_slot(repo, now, extra, want):
    repo("studio/schedule/recurring.json", {"runs": [{**SLOT, **extra}]}); repo("studio/schedule/market-holidays.json", {"2026": ["2026-12-25"], "2027": ["2027-01-26"]})
    assert repo.go(now)["verdict"] == want

def test_started_slot_is_not_started_again(repo):
    repo("studio/schedule/recurring.json", {"runs": [SLOT]}); repo("studio/schedule/runs/2026-12-16-premarket.json", {})
    assert repo.go()["verdict"] == "NOTHING"

def test_next_check_is_the_next_slot(repo):
    repo("studio/schedule/recurring.json", {"runs": [SLOT]}); assert repo.go(NOW.replace(hour=8))["next_check"].startswith("2026-12-16T09:00")

# ---- provider waiting
def test_wait_not_over(repo):
    req(repo, status="limited", retry_at=iso(hours=2)); r = repo.go()
    assert r["verdict"] == "NOTHING" and r["next_check"] == iso(hours=2)
def test_wait_over(repo): req(repo, status="limited", retry_at=iso(minutes=-1)); assert repo.go()["verdict"] == "RUN"
def test_wait_over_but_provider_still_out(repo):
    req(repo, status="limited", retry_at=iso(minutes=-1), error="Seedream returned HTTP 403")
    assert repo.go(providers={"seedream": False})["verdict"] == "NOTHING" and repo.go(providers={"seedream": True})["verdict"] == "RUN"
    assert repo.go(providers={"deepseek": False})["verdict"] == "RUN"      # another provider's outage doesn't hold it
def test_no_credit_tells_once_a_day_and_clears(repo):
    req(repo, status="failed", finished=iso(hours=-1), error="DeepSeek HTTP 402 Insufficient Balance"); r = repo.go()
    assert does(r) == ["top up deepseek"]
    assert repo.go(ledger={r["actions"][0]["fingerprint"]: {"state": "told"}})["verdict"] == "NOTHING"
    req(repo, "build-2", status="done", finished=iso(minutes=-5)); assert repo.go()["verdict"] == "NOTHING"

# ---- duplicates in the build queue
def test_running_build_starts_the_next_itself(repo):
    req(repo, status="running", started=iso(minutes=-30)); req(repo, "build-2", slug="y", status="pending"); assert repo.go()["verdict"] == "NOTHING"
def test_dead_runner_is_found(repo): req(repo, status="running", started=iso(hours=-4), attempts=1); assert repo.go()["verdict"] == "RUN"
def test_dead_runner_out_of_attempts(repo): req(repo, status="running", started=iso(hours=-4), attempts=3); assert repo.go()["verdict"] == "NOTHING"
def test_just_added_starts_by_its_own_push(repo): req(repo, status="pending", added=iso(minutes=-2)); assert repo.go()["verdict"] == "NOTHING"
def test_same_request_twice_starts_once(repo):
    req(repo, status="pending"); req(repo, "build-2", status="pending", added=iso(minutes=-50)); r = repo.go()
    assert does(r) == ["start build-now"] and any("same request" in q for q in r["quiet"])
def test_nothing_starts_a_ready_build(repo): req(repo, status="pending", added=iso(hours=-5)); assert repo.go()["verdict"] == "TELL"

# ---- stopped work
def test_stopped_chat(repo):
    job(repo, status="open", where="chat", branch="claude/a"); assert does(repo.go()) == ["continue post-2026-12-16"]
    job(repo, status="open", where="chat", branch="claude/a", updated=iso(minutes=-20)); assert repo.go()["next_check"] == iso(minutes=40)
def test_stopped_chat_on_its_own_branch(repo):
    j = {"id": "a", "status": "open", "where": "chat", "branch": "claude/a", "updated": iso(hours=-2)}
    assert repo.go()["verdict"] == "NOTHING" and does(repo.go(jobs={"a": j})) == ["continue a"]
    job(repo, "a", status="done", updated=iso(hours=-1)); assert repo.go(jobs={"a": j})["verdict"] == "NOTHING"      # main has the newer copy
def test_question_for_the_editor_is_left_alone(repo): job(repo, status="blocked", where="chat", blocked="Which cover?"); assert repo.go()["verdict"] == "NOTHING"
def test_cover_pick(repo):
    job(repo, status="blocked", blocked="COVER OPTIONS p: a c"); assert does(repo.go()) == ["pick cover for p"]
    req(repo, slug="p", kind="revise", note="Cover option a", added=iso(minutes=-30), status="done", finished=iso(minutes=-5)); assert repo.go()["verdict"] == "NOTHING"
def test_token_cap_is_never_retried(repo): job(repo, status="blocked", blocked="Flash hit its limit: token cap reached, crash"); assert repo.go()["verdict"] == "NOTHING"
def test_old_post_is_left(repo): job(repo, "post-2026-12-01", status="open", where="chat", branch="claude/a"); assert repo.go()["verdict"] == "NOTHING"

# ---- engineering, the only lane that wakes Claude
def test_engineering_sleeps_without_evidence(repo): assert repo.go(conditions=S8B)["verdict"] == "NOTHING"
def test_engineering_wakes_on_evidence_then_never_again_for_it(repo):
    repo("studio/schedule/recurring.json", {"runs": [{**SLOT, "id": "midday-menu", "at": "11:30"}]}); r = repo.go(conditions=S8B)
    assert r["verdict"] == "CLAUDE"; fp = r["actions"][0]["fingerprint"]
    for state in ("done", "told"): assert repo.go(conditions=S8B, ledger={fp: {"state": state}})["verdict"] == "NOTHING"
    assert repo.go(conditions=S8B, ledger={fp: {"state": "taken", "tries": 1, "until": iso(hours=1)}})["verdict"] == "NOTHING"      # someone has it
    assert repo.go(conditions=S8B, ledger={fp: {"state": "taken", "tries": 1, "until": iso(hours=-1)}})["verdict"] == "CLAUDE"      # its worker died
    two = repo.go(conditions=S8B, ledger={fp: {"state": "taken", "tries": 2, "until": iso(hours=-1)}}); assert two["verdict"] == "TELL"
    told = {fp: {"state": "taken", "tries": 2, "until": iso(hours=-1)}, two["actions"][0]["fingerprint"]: {"state": "told"}}
    assert repo.go(conditions=S8B, ledger=told)["verdict"] == "NOTHING"
def test_ticked_item_stays_quiet(repo):
    repo("studio/token-plan/PROGRESS.md", "- [x] S8b menu\n"); repo("studio/schedule/recurring.json", {"runs": [{**SLOT, "id": "midday-menu", "at": "11:30"}]})
    assert repo.go(conditions=S8B)["verdict"] == "NOTHING"
def test_new_evidence_is_new_work(repo):
    c = [{"id": "S4", "when": {"finished": {"since": iso(days=-1), "need": 2}}}]; ok = lambda s: {"slug": s, "outcome": "done", "attempts": [{"at": iso(hours=-1)}]}
    repo("studio/post-tokens.json", {"posts": [ok("a"), ok("b-v2")]}); assert repo.go(conditions=c)["verdict"] == "NOTHING"      # a test copy doesn't count
    repo("studio/post-tokens.json", {"posts": [ok("a"), ok("b")]}); assert repo.go(conditions=c)["verdict"] == "CLAUDE"

# ---- it must never call a problem "nothing"
@pytest.mark.parametrize("path,text", [("studio/schedule/recurring.json", "{"), ("studio/schedule/recurring.json", "[]"), ("studio/schedule/recurring.json", None),
    ("studio/schedule/market-holidays.json", None), ("studio/schedule/build/b.json", "<<<<<<< HEAD"), ("studio/jobs/j.json", "{"), ("studio/schedule/build", None),
    ("studio/jobs", None), ("studio/schedule/runs", None), ("studio/token-plan/PROGRESS.md", None), ("studio/post-tokens.json", "{")])
def test_broken_file_is_unsure(repo, path, text):
    p = repo.root / path
    if text is None:
        import shutil; shutil.rmtree(p) if p.is_dir() else p.unlink()
    else: p.write_text(text)
    c = S8B + [{"id": "S4", "when": {"finished": {"since": iso(days=-1)}}}]
    assert repo.go(conditions=c)["verdict"] == "UNSURE"
def test_broken_file_does_not_hide_other_work(repo):
    repo("studio/schedule/recurring.json", {"runs": [SLOT]}); repo("studio/schedule/build/b.json", "{"); r = repo.go()
    assert r["verdict"] == "UNSURE" and "start 2026-12-16-premarket" in does(r)
