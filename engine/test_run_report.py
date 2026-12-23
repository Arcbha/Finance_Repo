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
