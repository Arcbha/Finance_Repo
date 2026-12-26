"""Every DeepSeek request a build paid for has its own step row, nothing is counted twice, and what older builds missed is named."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import post_cost  # noqa: E402
import run_report  # noqa: E402
import step_gaps  # noqa: E402
import step_result  # noqa: E402
import token_ledger  # noqa: E402

RUN, SLUG = "build-1-premarket-2099-01-04", "premarket-2099-01-04"
FACTS = {"input_tokens": 50, "cache_read_input_tokens": 700, "output_tokens": 20}
WORDS = {"input_tokens": 250, "cache_read_input_tokens": 100, "output_tokens": 80}
FIX = {"input_tokens": 30, "cache_read_input_tokens": 60, "output_tokens": 10}
HELLO = {"input_tokens": 31, "output_tokens": 8}


@pytest.fixture
def post(tmp_path, monkeypatch):
    monkeypatch.setattr(post_cost, "ROOT", post_cost.ROOT)
    monkeypatch.setattr(step_result, "ROOT", tmp_path)
    monkeypatch.setenv("REQ", RUN)
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    (tmp_path / "studio/schedule/build").mkdir(parents=True)
    (tmp_path / "studio/schedule/build" / f"{RUN}.json").write_text(json.dumps({"slug": SLUG, "started": "2000-01-04T01:00:00+00:00"}))
    used = [FACTS, WORDS, FIX, HELLO]
    n = lambda k: sum(u.get(k, 0) for u in used)  # noqa: E731
    detail = {"input": n("input_tokens"), "cache_read": n("cache_read_input_tokens"), "cache_write": 0, "output": n("output_tokens")}
    (tmp_path / "studio/carousel-usage.json").write_text(json.dumps({"runs": {f"{RUN}:1": {
        "slug": SLUG, "status": "failed", "at": "2099-01-04T01:10:00+00:00", "measurements": [
            {"model": "deepseek", "requests": 4, "tokens": sum(detail.values()), "spend": 0.0, "detail": detail, "per_stage": []}]}}}))
    (d / "steps.jsonl").write_text("".join(json.dumps({"at": "2099-01-04T01:01:00Z", "run": RUN, "step": f"controller:{s}", "status": "done"}) + "\n"
                                           for s in ("readiness", "facts", "slides")))
    (d / "stages.jsonl").write_text("".join(json.dumps({"at": "2099-01-04T01:03:00Z", "stage": s, "calls": 1, "input": u["input_tokens"],
                                                        "output": u["output_tokens"]}) + "\n" for s, u in (("slide-build", WORDS), ("repair-round", FIX))))
    (d / ".paid-calls.json").write_text(json.dumps({"a": {"step": "facts", "provider": "deepseek", "req": RUN, "at": "2099-01-04T01:01:00Z",
                                                          "status": "answered", "reply": {"usage": FACTS}}}))
    return tmp_path


def write_all():
    for step, u in (("start-up", HELLO), ("facts", FACTS), ("slides", WORDS)):
        step_result.deepseek_call(SLUG, step, u)
    step_result.deepseek_call(SLUG, "repair-round", FIX, purpose="repair")


def test_with_every_row_written_nothing_is_missing_and_nothing_counts_twice(post):
    write_all()
    g, = step_gaps.every(SLUG, post)
    assert g["gaps"] == [] and g["receipt"] == g["in_rows"] == 1339
    assert run_report.reconcile(RUN, post) == "deepseek 4 = 4"               # the saved answer and stages.jsonl are not added on top
    st = run_report.report(RUN, post)["stages"]
    got = {s: sum(st[s]["models"]["deepseek"][k] for k in ("input", "cached", "output")) for s in ("readiness", "facts", "slides", "repair")}
    assert got == {"readiness": 39, "facts": 770, "slides": 430, "repair": 100} and "no step row" not in st
    a = token_ledger.attempt(f"{RUN}:1", post_cost.receipts()[f"{RUN}:1"], post)
    assert a["tokens"] == 1339 == sum(n for by in a["stages"].values() for n in by.values()) and a["repair_tokens"] == 100


def test_an_older_build_names_every_missing_token(post):
    g, = step_gaps.every(RUN, post)
    why = {x["reason"].split(":")[0].split(",")[0]: x["tokens"] for x in g["gaps"]}
    assert g["in_rows"] == 0 and sum(why.values()) == 1339
    assert why["facts"] == 770 and why["slide words"] == 330


def test_a_call_nobody_recorded_is_called_unexplained(post):
    f = post / "studio/carousel-usage.json"
    d = json.loads(f.read_text())
    d["runs"][f"{RUN}:1"]["measurements"].append({"model": "sonnet", "role": "editorial-review", "tokens": 500})
    f.write_text(json.dumps(d))
    write_all()
    g, = step_gaps.every(SLUG, post)
    assert g["unexplained"] == 500 and "of which unexplained 500" in step_gaps.lines([g])[-1]


def test_a_lost_row_is_not_taken_for_the_start_up_question(post):
    for step, u in (("start-up", HELLO), ("facts", FACTS), ("slides", WORDS)):
        step_result.deepseek_call(SLUG, step, u)
    assert run_report.reconcile(RUN, post) == "deepseek 4 metered, 3 in stage records ✗"


def test_the_fact_call_writes_a_row_once_and_none_for_its_saved_answer(post, monkeypatch):
    """the real draft() with only the provider replaced: the second run finds the saved answer and pays nothing"""
    import fact_pack
    import flash_agent
    d = post / "studio/carousels" / SLUG
    (d / ".paid-calls.json").unlink()
    asked = []
    monkeypatch.setattr(fact_pack, "folder", lambda slug: d)
    monkeypatch.setattr(fact_pack, "source_texts", lambda slug: {"S01": "Nifty closed at 25,465.20.", "S02": "Nifty closed at 25,465.20 on Friday."})
    monkeypatch.setattr(fact_pack, "check", lambda *a, **k: sys.exit("read"))
    monkeypatch.setattr(flash_agent, "call", lambda *a, **k: asked.append(1) or {"content": [{"type": "text", "text": '{"facts": []}'}], "usage": FACTS})
    for _ in range(2):
        with pytest.raises(SystemExit):
            fact_pack.draft(SLUG, quotes=[])
    rows = [r for r in step_result.rows(SLUG) if r["step"] == "facts"]
    assert len(asked) == len(rows) == 1 and rows[0]["calls"][0]["tokens"] == 770


def test_the_start_up_reply_is_read_off_its_file_and_a_bad_one_stops_nothing(post, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["step_result.py", "start-up", SLUG, "x"])
    step_result.deepseek_call(SLUG, "start-up", None)
    assert step_result.rows(SLUG)[-1]["calls"][0].get("tokens") is None
    sh = (Path(step_result.__file__).parent / "planner_studio_run.sh").read_text()
    assert 'step_result.py start-up "$SLUG" "$tmp/preflight.json" || true' in sh


def test_the_fixture_post_has_no_unexplained_token():
    root = Path(__file__).parent / "fixtures/tokens"
    before = post_cost.ROOT
    try:
        got = step_gaps.every("midday-2026-12-21-v2", root)
    finally:
        post_cost.ROOT = before
    assert sum(g["receipt"] - g["in_rows"] for g in got) == 119_965 and not any(g["unexplained"] for g in got)
