"""P1: the controller — stage order, reuse of finished work, no paid art before the layout preflight, a stop on failure."""
import json
from pathlib import Path
from types import SimpleNamespace

import produce

SLUG = "premarket-2099-01-05"


def tree(tmp_path):
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    return d


def fake(d, fail=None, log=None):
    """a runner that writes every output of the stage it is asked to run"""
    def runner(argv):
        name = next(st.name for st in produce.STAGES if [produce.fill(x, SLUG) for x in st.cmd] == argv)
        (log if log is not None else []).append(name)
        if name == fail:
            return SimpleNamespace(returncode=1, stdout="", stderr=f"{name} broke")
        st = next(s for s in produce.STAGES if s.name == name)
        for o in st.outputs:
            p = (d / produce.fill(o, SLUG)).resolve()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"stage": name, "n": len(log or [])}))
        return SimpleNamespace(returncode=0, stdout="ok", stderr="")
    return runner


def test_order_matches_the_plan():
    assert [s.name for s in produce.STAGES] == ["readiness", "market", "selection", "facts", "plan", "slides", "copy", "creative",
                                                "layout", "options", "pick", "art", "render", "loop", "review", "certify",
                                                "done"]
    assert [s.name for s in produce.STAGES if s.model == "none"] == ["readiness", "market", "selection", "copy", "layout", "pick", "render",
                                                                     "certify", "done"]


def test_full_run_then_everything_is_reused(tmp_path):
    d = tree(tmp_path)
    log = []
    rows = produce.run(SLUG, fake(d, log=log), d)
    assert [r.status for r in rows] == ["done"] * len(produce.STAGES), [(r.step, r.problems) for r in rows]
    log.clear()
    rows = produce.run(SLUG, fake(d, log=log), d)
    assert log == ["readiness", "market"]                      # the checks of the moment run every time
    assert {r.status for r in rows[2:]} == {"skipped"}


def test_failure_stops_and_paid_art_never_runs_before_layout(tmp_path):
    d = tree(tmp_path)
    log = []
    rows = produce.run(SLUG, fake(d, fail="layout", log=log), d)
    assert rows[-1].step == "layout" and rows[-1].status == "failed" and "art" not in log
    log.clear()                                  # same inputs, same failure: not retried blindly
    rows = produce.run(SLUG, fake(d, fail="layout", log=log), d)
    assert rows[-1].status == "blocked" and "layout" not in log


def test_parked_market_is_retried(tmp_path):
    d = tree(tmp_path)
    calls = []

    def runner(argv):
        calls.append(argv)
        if "market_gate.py" in argv[1]:
            return SimpleNamespace(returncode=75, stdout="", stderr="parked until 16:30")
        return fake(d)(argv)
    assert produce.run(SLUG, runner, d)[-1].status == "parked"
    assert produce.run(SLUG, runner, d)[-1].status == "parked"
    assert sum("market_gate.py" in a[1] for a in calls) == 2


def test_scorecard_keeps_measured_estimated_and_unavailable_apart():
    import step_result
    calls = [{"provider": "claude", "role": "review", "session_pct": 1.5, "tokens": 9000},
             {"provider": "codex", "role": "plan", "session_pct": None},
             {"provider": "deepseek", "role": "body", "tokens": 4000, "usd": 0.004},
             {"provider": "seedream", "role": "cover"}]
    c = step_result.consumption("no-such-post-2099-01-01", calls)
    assert c["measured"] == {"claude session %": 1.5, "claude tokens": 9000, "deepseek tokens": 4000}
    assert c["estimated"] == {"deepseek USD": 0.004}
    assert "codex plan session %" in c["unavailable"] and "seedream cover usage" in c["unavailable"]
    assert any("flash workers" in x for x in c["unavailable"])
