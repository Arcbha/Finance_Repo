"""One build, stage by stage: DeepSeek split over its stages, an unmetered call never shown as zero, and only this run's rows."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import post_cost  # noqa: E402
import run_report  # noqa: E402

RUN, SLUG = "build-1-premarket-2099-01-04", "premarket-2099-01-04"


def make(root, monkeypatch, paid, calls):
    monkeypatch.setattr(post_cost, "ROOT", post_cost.ROOT)      # report() points it at root; put it back after the test
    monkeypatch.setattr(run_report, "plan_prompt", lambda root, slug: 4000)
    d = root / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    (root / "studio/schedule/build").mkdir(parents=True)
    (root / "studio/schedule/build" / f"{RUN}.json").write_text(json.dumps({"slug": SLUG, "started": "2099-01-04T01:00:00+00:00"}))
    (root / "studio/carousel-usage.json").write_text(json.dumps({"runs": {f"{RUN}:1": {
        "slug": SLUG, "status": "failed", "at": "2099-01-04T01:10:00+00:00", "measurements": [
            {"model": "deepseek", "requests": 3, "spend": 0.0, "detail": {"input": 300, "cache_read": 900, "output": 100}, "per_stage": []},
            {"model": "opus", "role": "creative-director", "tokens": 60, "session_pct": 6.0,
             "detail": {"input": 10, "cache_read": 20, "cache_write": 5, "output": 25}, "attempt": {"turns": 6}},
            {"model": "codex-account", "session_pct": None, "reading": "unavailable"}]}}}))
    rows = [{"at": "2099-01-04T01:01:00Z", "run": RUN, "step": "controller:facts", "status": "done"},
            {"at": "2099-01-04T01:02:00Z", "run": RUN, "step": "plan", "status": "done", "calls": calls},
            {"at": "2099-01-04T01:02:30Z", "run": RUN, "step": "controller:plan", "status": "done"},
            {"at": "2099-01-04T00:30:00Z", "run": "older", "step": "controller:render", "status": "failed"}]
    (d / "steps.jsonl").write_text("\n".join(map(json.dumps, rows)))
    (d / ".paid-calls.json").write_text(json.dumps(paid))
    (d / "stages.jsonl").write_text(json.dumps({"at": "2099-01-04T01:03:00Z", "stage": "slide-build", "calls": 2, "input": 250, "output": 80}))
    return run_report.report(RUN, root)


def sol(**k):
    return [{"provider": "codex", "model": "sol", "role": "coordinator", "seconds": 9, **k}]


def test_facts_come_off_the_kept_reply_and_slides_get_the_rest(tmp_path, monkeypatch):
    got = make(tmp_path, monkeypatch, {"a": {"step": "facts", "provider": "deepseek", "req": RUN, "reply": {
        "usage": {"input_tokens": 50, "cache_read_input_tokens": 700, "output_tokens": 20}}}}, sol())["stages"]
    assert got["facts"]["models"]["deepseek"]["cached"] == 700
    s = got["slides"]["models"]["deepseek"]
    assert (s["requests"], s["input"], s["cached"], s["output"]) == (2, 250, 200, 80)
    assert got["facts"]["seconds"] == 60 and got["plan"]["seconds"] == 90 and not got["render"]["status"]


def test_a_dropped_facts_reply_is_worked_out_from_the_slide_rows(tmp_path, monkeypatch):
    got = make(tmp_path, monkeypatch, {}, sol())["stages"]
    assert got["slides"]["models"]["deepseek"]["requests"] == 2
    f = got["facts"]["models"]["deepseek"]
    assert (f["requests"], f["input"], f["cached"], f["output"]) == (1, 50, 900, 20)


def test_unmetered_sol_is_marked_estimated_and_metered_sol_is_not(tmp_path, monkeypatch):
    got = make(tmp_path / "a", monkeypatch, {}, sol())
    p = got["stages"]["plan"]["models"]["sol"]
    text = "\n".join(run_report.lines(got))
    assert p["standing"] == "estimated" and p["input"] == 1000 and "~1,000" in text and "Codex: not recorded" in text
    assert "6.0 % of a Claude session" in text
    p = make(tmp_path / "b", monkeypatch, {}, sol(tokens=1234))["stages"]["plan"]["models"]["sol"]
    assert p["standing"] == "recorded" and p["input"] == 1234


def test_scorecard_uses_the_receipt_and_names_a_mismatch(tmp_path, monkeypatch):
    import step_result
    make(tmp_path, monkeypatch, {}, sol())
    monkeypatch.setattr(step_result, "ROOT", tmp_path)
    monkeypatch.setattr(step_result, "ledger", lambda slug: tmp_path / "studio/carousels" / slug / "steps.jsonl")
    card = step_result.scorecard(SLUG, RUN)
    assert card["providers"]["deepseek"]["calls"] == 3 and card["providers"]["claude"]["pct"] == 6.0
    assert "deepseek 3 metered, 2 in stage records ✗" in card["requests"] and "sol 1 called, not metered" in card["requests"]
    assert "requests" not in step_result.scorecard(SLUG, "some-other-run")


def test_a_rehearsal_reads_its_own_folder_not_its_editions(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch, {}, sol())
    c = tmp_path / "studio/carousels"
    (c / SLUG).rename(c / f"{SLUG}-v9")                       # the receipt files the run under its edition's slug
    (tmp_path / "studio/schedule/build" / f"{RUN}.json").write_text(json.dumps({"slug": f"{SLUG}-v9", "started": "2099-01-04T01:00:00+00:00"}))
    got = run_report.report(RUN, tmp_path)
    assert got["slug"] == f"{SLUG}-v9" and got["stages"]["plan"]["models"]["sol"]["calls"] == 1


def test_the_start_up_question_is_not_a_mismatch(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch, {}, sol())
    steps = tmp_path / "studio/carousels" / SLUG / "steps.jsonl"
    assert "deepseek 3 metered, 2 in stage records" in run_report.reconcile(RUN, tmp_path)
    steps.write_text(steps.read_text() + "\n" + json.dumps({"run": RUN, "step": "controller:readiness", "status": "done"}))
    assert "deepseek 3 = 2 + the start-up check" in run_report.reconcile(RUN, tmp_path)


# ── the card (Archit 2026-12-23) ──
def test_a_stage_that_did_not_run_never_reads_as_free_success():
    w = run_report.labels({"readiness": ["done"], "plan": ["done"], "art": ["done"], "render": ["failed", "done"], "loop": ["failed"]}, {"plan", "loop"})
    assert (w["facts"], w["plan"], w["art"], w["render"], w["loop"], w["review"]) == ("reused", "fresh", "reused", "repaired", "failed", "not reached")
    assert set(run_report.labels({}).values()) == {"unknown"}
    w = run_report.labels({"facts": ["done"], "options": ["done"], "pick": ["parked"]}, {"facts", "options"}, waiting=True)
    assert w["options"] == "fresh" and w["pick"] == "waiting" and w["art"] == "not reached"


def test_stopping_early_or_reusing_is_not_a_saving():
    x = lambda reach, **per: {"began": "facts", "reach": reach, "per": {k: {"tokens": v[0], "usd": v[1]} for k, v in per.items()}}  # noqa: E731
    v = run_report.verdict
    assert v(x(5, facts=(100, 0)), None)[0] == "Inconclusive"
    assert v(x(3, facts=(100, 0)), x(9, facts=(100, 0), art=(0, 0.1)))[0] == "Regressed"          # cheaper in total, only because it stopped
    assert v(x(9, facts=(100, 0), art=(0, 0.1)), x(3, facts=(100, 0)))[0] == "Improved"
    assert v(x(9, plan=(50, 0)), x(9, plan=(100, 0)))[0] == "Improved" and v(x(9, plan=(200, 0)), x(9, plan=(100, 0)))[0] == "Regressed"
    assert v(x(9, plan=(100, 0)), x(9, plan=(None, 0)))[0] == "Inconclusive"
    assert v(x(9, plan=(100, 0)), x(9, plan=(101, 0)))[0] == "Unchanged"
    word, why = v(x(9, review=(48000, 0)), x(9, review=(0, 0)))                                    # the older review was held before its call
    assert word == "Inconclusive" and "no paid step ran in both" in why


def test_card_shows_what_nobody_read(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch, {}, sol(tokens=1234))
    got = run_report.card(RUN, tmp_path)
    text = "\n".join(run_report.card_lines(got))
    assert got["build"]["use"]["codex_pct"] is None and "| Codex session % | not recorded |" in text
    assert got["build"]["use"]["sol_calls"] == 1 and got["build"]["use"]["commands"] == 0 and got["build"]["use"]["opus_calls"] == 1
    assert "| Claude session % | 6 | — | 6 ✗ over | 5 |" in text and "none of 1 publishable" in text


def test_a_build_without_a_receipt_is_unknown_not_free(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch, {}, sol())
    (tmp_path / "studio/schedule/build/build-2-premarket-2099-01-04.json").write_text(json.dumps(
        {"slug": SLUG, "status": "dead", "started": "2099-01-04T02:00:00+00:00"}))
    got = run_report.card("build-2-premarket-2099-01-04", tmp_path)
    assert set(got["build"]["use"].values()) == {None}
    assert got["post"]["attempts"] == 2 and any("whole build" in x for x in got["post"]["unknown"])


def test_an_agent_build_says_at_least(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch, {}, sol())
    f = tmp_path / "studio/carousel-usage.json"
    d = json.loads(f.read_text())
    d["runs"][f"{RUN}:1"]["measurements"][0]["per_stage"] = [{"stage": "copy", "turns": 3, "tools": 7}]
    f.write_text(json.dumps(d))
    text = "\n".join(run_report.card_lines(run_report.card(RUN, tmp_path)))
    assert "| Agent shell commands | at least 7 |" in text


def test_every_finished_or_dead_build_keeps_its_card(tmp_path, monkeypatch):
    import build_now
    make(tmp_path, monkeypatch, {}, sol())
    monkeypatch.setattr(build_now, "ROOT", tmp_path)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    p = tmp_path / "studio/schedule/build" / f"{RUN}.json"
    build_now.bury(p, json.loads(p.read_text()), "the runner died on every attempt")
    assert json.loads(p.read_text())["card"]["build"]["run"] == RUN
    r = {"slug": SLUG}
    monkeypatch.setattr(run_report, "card", lambda *_: 1 / 0)
    build_now.save_card(RUN, r)
    assert "ZeroDivisionError" in r["card"]["error"]                                               # a report never stops a build


def test_deepseek_calls_the_receipt_missed_are_not_free(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch, {}, [{"provider": "deepseek", "model": "deepseek", "tokens": 900}])
    f = tmp_path / "studio/carousel-usage.json"
    d = json.loads(f.read_text())
    d["runs"][f"{RUN}:1"]["measurements"].pop(0)
    f.write_text(json.dumps(d))
    use = run_report.measure(RUN, tmp_path)["use"]
    assert use["deepseek_calls"] >= 1 and use["deepseek_tokens"] is None
