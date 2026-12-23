"""One post, one total: every run counted once, an unread meter never shown as zero, Sol's own sessions in the receipt."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel_usage  # noqa: E402
import post_cost  # noqa: E402
import step_result  # noqa: E402

SOL = {"model": "sol", "tokens": 1000, "session_pct": None, "attempt": {"input": 200, "cache_read": 700, "output": 100, "turns": 1}}
METER = {"model": "codex-account", "session_pct": 4.0, "reading": "measured"}
BLIND = {"model": "codex-account", "session_pct": None, "reading": "unavailable"}


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(post_cost, "ROOT", tmp_path)
    for d in ("studio/model-usage", "studio/schedule/build", "studio/carousels/p-v2"):
        (tmp_path / d).mkdir(parents=True)
    run = lambda slug, phase, *m: {"slug": slug, "phase": phase, "at": "2026-12-22", "status": "done", "measurements": list(m)}  # noqa: E731
    opus = {"model": "opus", "tokens": 50, "session_pct": 2.0, "attempt": {"turns": 6}, "detail": {"input": 50}}
    a = run("p", "first-build", opus, SOL, METER)
    b = run("p-v2", "revision", {"model": "sonnet", "role": "cold-reader", "tokens": 7, "session_pct": None}, BLIND)
    menu = run("menu-p", "first-build", {"model": "deepseek", "tokens": 90, "requests": 3, "spend": 0.01, "per_stage": [{"tools": 2}]})
    (tmp_path / "studio/model-usage/2026-12.json").write_text(json.dumps({"runs": {"r1:1": a, "r2:1": b, "r3:1": menu, "x:1": run("q", "first-build", opus)}}))
    (tmp_path / "studio/carousel-usage.json").write_text(json.dumps({"runs": {"r1:1": a}}))
    (tmp_path / "studio/schedule/build/r9.json").write_text(json.dumps({"slug": "p", "status": "failed", "started": "x"}))
    (tmp_path / "studio/schedule/build/r1.json").write_text(json.dumps({"slug": "p", "status": "done", "started": "x"}))
    return tmp_path


def test_every_run_of_the_post_once(root):
    got = post_cost.cost("p")
    assert [r["run"] for r in got["runs"]] == ["r1:1", "r2:1", "r3:1"]
    assert got["phases"] == {"first-build": 2, "revision": 1}
    t = got["total"]
    assert (t["opus"]["calls"], t["opus"]["turns"], t["claude"]["tokens"], t["codex"]["session_pct"]) == (1, 6, 57, 4.0)
    assert t["deepseek"]["requests"] == 3 and t["agents"]["commands"] == 2 and t["review"]["calls"] == 1
    assert [x["run"] for x in got["unmetered"]] == ["r9"]


def test_an_unread_meter_is_reported_not_zeroed(root):
    got = post_cost.cost("p")
    assert got["total"]["codex"]["not_read"] == 1 and got["total"]["claude"]["not_read"] == 1
    text = "\n".join(post_cost.lines(got))
    assert "?    Claude session %: 2.0" in text and "over Codex session %: 4.0" in text and "no receipt for 1 run" in text
    assert post_cost.summary(got)["over_target"] == ["Codex session %", "tool calls by DeepSeek agents"]


def test_sol_sessions_logged_by_the_planner_reach_the_receipt(tmp_path):
    assert carousel_usage.with_planner_turns(tmp_path, [BLIND]) == [BLIND]
    (tmp_path / "codex-run-log.jsonl").write_text(json.dumps({"outcome": "completed", "measurements": [SOL, METER]}) + "\n")
    assert carousel_usage.with_planner_turns(tmp_path, [BLIND]) == [SOL, METER]


def test_step_rows_carry_turns_and_tokens():
    claude = {"attempts": [{"tokens": {"total": 10, "input": 4, "output": 6}, "turns": 3, "session_pct": 1.0},
                           {"tokens": {"total": 5, "input": 5}, "turns": 1}]}
    assert step_result.measured([claude]) == {"tokens": 15, "turns": 4, "session_pct": 1.0, "detail": {"input": 9, "output": 6}}
    got = step_result.measured([{"measurements": [SOL, METER]}])
    assert (got["tokens"], got["turns"], got["session_pct"]) == (1000, 1, 4.0)
    assert step_result.measured([]) == {} and step_result.measured(step_result.usage_rows({})) == {}
    turn = {"tokens": 30, "detail": {"input": 10, "cache_read": 15, "output": 5, "turns": 1, "tool_calls": 0}}
    assert step_result.measured(step_result.codex_usage(turn))["tokens"] == 30


def test_tests_production_and_the_latest_run_are_kept_apart(root):
    build = root / "studio/schedule/build"
    (build / "r2.json").write_text(json.dumps({"slug": "p-v2", "status": "done", "started": "x", "why": "TEST BUILD 3 (not for publishing)"}))
    got = post_cost.cost("p")
    assert got["test_runs"] == 1 and [r["test"] for r in got["runs"]] == [False, True, False]
    assert got["split"]["production"]["opus"]["calls"] == 1 and "sonnet" not in got["split"]["production"]
    assert got["split"]["test"]["sonnet"]["calls"] == 1
    assert "finished: no" in "\n".join(post_cost.lines(got))


def test_cost_per_finished_post_carries_the_failed_ones(root):
    for slug, audit in (("p", "PASS\n"), ("q", "FAIL — 2 gate(s)\n")):
        (root / "studio/carousels" / slug).mkdir(exist_ok=True)
        (root / "studio/carousels" / slug / "audit.txt").write_text(audit)
        (root / "studio/jobs").mkdir(exist_ok=True)
        (root / "studio/jobs" / f"{slug}.json").write_text('{"status": "done"}')
    f = root / "studio/model-usage/2026-12.json"
    d = json.loads(f.read_text())
    d["runs"]["x:1"]["measurements"].append({"model": "seedream", "spend": 0.03})
    f.write_text(json.dumps(d))
    got = post_cost.per_finished("2026-12")
    assert (got["finished"], got["started"], got["usd_per_finished"]) == (1, 2, 0.04)          # $0.01 on p + $0.03 on q, one post


def test_scorecard_of_one_run_ignores_earlier_runs(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/p"
    d.mkdir(parents=True)
    monkeypatch.setattr(step_result, "ROOT", tmp_path)
    row = lambda run, tok: json.dumps({"run": run, "step": "creative", "status": "done", "calls": [{"provider": "claude", "tokens": tok}]})  # noqa: E731
    (d / "steps.jsonl").write_text(row("r1", 33422) + "\n" + row("r2", 43922) + "\n")
    assert step_result.scorecard("p", "r2")["providers"]["claude"]["tokens"] == 43922
    assert step_result.scorecard("p")["providers"]["claude"]["tokens"] == 77344


def test_needs_repair_is_never_a_finished_post(root):
    got = {}
    for slug, publish, audit in (("a", "ready", "PASS"), ("b", "needs-repair", "PASS"), ("c", None, "FAIL")):
        (root / "studio/carousels" / slug).mkdir(parents=True, exist_ok=True)
        (root / "studio/carousels" / slug / "audit.txt").write_text(audit)
        (root / "studio/jobs").mkdir(parents=True, exist_ok=True)
        (root / "studio/jobs" / f"{slug}.json").write_text(json.dumps({"status": "done", **({"publish": publish} if publish else {})}))
        got[slug] = (post_cost.outcome(slug), post_cost.finished(slug))
    assert got == {"a": ("publishable", True), "b": ("needs-repair", False), "c": ("needs-repair", False)}
