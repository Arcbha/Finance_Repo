"""a controller post makes only the model calls its plan names, and nothing else can take it over (E-142, Archit's audit 2026-12-23)"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import call_limits  # noqa: E402
import produce  # noqa: E402
import provider_ready  # noqa: E402
import rehearse  # noqa: E402

LIVE = {"RM_STUDIO_ROLE_SOCKET": "/run/roles.sock", "RM_FLASH_RELAY": "http://127.0.0.1:8787", "KEEP": "1"}


def stage(name):
    return next(s for s in produce.STAGES if s.name == name)


def test_only_the_planned_stages_name_a_model():
    asks = {s.name: s.model for s in produce.STAGES if s.model != "none" and s.model not in call_limits.NOT_MODEL}
    assert asks == {k: next(iter(v)) for k, v in call_limits.POST_CALLS.items()}
    for step, name in (("plan", "sol"), ("creative", "claude-opus"), ("review", "claude-sonnet")):
        assert call_limits.LIMITS[step].max_calls == call_limits.POST_CALLS[step][name]
    assert sum(n for v in call_limits.POST_CALLS.values() for n in v.values()) <= 9      # every correction used
    assert call_limits.POST_CALLS["plan"] == {"sol": 2}                                  # one plan, one correction


def test_a_code_stage_cannot_reach_a_model():
    for name in ("copy", "layout", "pick", "render", "certify", "done"):
        env = produce.stage_env(stage(name), LIVE)
        assert "RM_STUDIO_ROLE_SOCKET" not in env and env["RM_FLASH_RELAY"].endswith(":9") and env["KEEP"] == "1", name
    for name in ("plan", "slides", "creative", "art", "loop", "review", "readiness"):
        assert produce.stage_env(stage(name), LIVE) == LIVE, name


def test_run_stage_uses_that_environment(tmp_path, monkeypatch):
    for k, v in LIVE.items():
        monkeypatch.setenv(k, v)
    code = "import os, sys; open(sys.argv[1], 'w').write(str('RM_STUDIO_ROLE_SOCKET' in os.environ))"
    st = produce.Stage("copy", "none", (), ("seen.txt",), (sys.executable, "-c", code, str(tmp_path / "seen.txt")))
    done = produce.run_stage("premarket-2099-01-01", st, d=tmp_path)
    assert done.status == "done", done.problems
    assert (tmp_path / "seen.txt").read_text() == "False"


def test_the_rehearsal_refuses_a_call_outside_the_plan():
    assert rehearse.over_budget("creative", {"creative-call": 2, "seedream-image": 2}) == []
    assert rehearse.over_budget("loop", {"seedance-reused": 1}) == []          # the post's own clip handed back: nothing bought (E-311)
    assert rehearse.over_budget("review", {"cold-reader": 2}) == ["review: 2 cold-reader call(s), the plan allows 1"]
    assert rehearse.over_budget("layout", {"creative-call": 1}) == ["layout: 1 creative-call call(s), the plan allows 0"]


def test_no_planner_or_coordinator_after_a_controller_stop(monkeypatch):
    monkeypatch.setattr(provider_ready, "routing", lambda: {"controller": {"trial_slugs": ["premarket-2099-01-01"]}})
    assert provider_ready.hold("premarket-2099-01-01")            # a missing provider waits, never the old Sol coordinator
    sh = (ROOT / "engine/planner_studio_run.sh").read_text()
    stopped = sh.split("CONTROLLER STOPPED", 1)[1].split("\nelif", 1)[0]
    assert "rc=1; who=controller; order=\n" in stopped            # no name left in the planner loop
    assert "produce_end.py takes" in (ROOT / "engine/claude_studio_run.sh").read_text()
    assert subprocess.run(["bash", "-n", str(ROOT / "engine/planner_studio_run.sh")]).returncode == 0


def test_the_controller_list_alone_switches_on_every_stage(tmp_path, monkeypatch):
    """premarket-2026-12-24 in rehearsal: on the controller only, the review left out its freshness and desk parts, so certify stopped"""
    import json
    import cold_read
    import creative_director
    import editorial_coordinator
    import post_budget
    post = "premarket-2099-01-01"
    (tmp_path / "studio").mkdir()
    (tmp_path / "studio/model-routing.json").write_text(json.dumps({"controller": {"trial_slugs": [post]}}))
    monkeypatch.delenv("RM_BLIND_REVIEW", raising=False)
    monkeypatch.setattr(post_budget, "ROOT", tmp_path)
    for slug, on in ((post, True), ("premarket-2099-01-02", False)):
        assert bool(editorial_coordinator.enabled(slug)) is on
        assert bool(cold_read.combined(slug)) is on
        assert bool(creative_director.trial(slug)) is on
        assert all(post_budget.phase_on(x, slug) is on for x in ("2_slide_build", "3_fact_pack", "4_cover_build"))
