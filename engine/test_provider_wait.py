"""A provider that is out makes its stage wait, and only that stage runs again (engine/produce.py status "waiting")."""
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

import produce
import provider_ready
import slide_build
from test_controller import SLUG, fake, tree

OUT = ["Seedance: Seedance returned HTTP 429 · check the project's rate limit or available quota.", "RuntimeError: limit",
       "The fresh reader could not run: Both Claude accounts are unavailable for sonnet.", "Sol reached its limit.",
       "urllib.error.HTTPError: HTTP Error 503: Service Unavailable", "Seedream could not be reached; nothing was sent.",
       "RuntimeError: Flash timeout, upstream completion unknown. No automatic replay.", "DeepSeek Flash did not answer (HTTP 402)",
       "option a: Seedream failed — Seedream did not answer after the request was sent.",
       "option a: Seedream failed — Seedream made the picture but its download failed 4 times (IncompleteRead); the link is kept in the sent note.",
       "slide 3: Seedream failed: Seedream returned HTTP 403 · check BytePlus billing and available credits.",
       "paid_calls.Unresolved: slides: this deepseek request already left at 09:00 and its outcome is unknown; not sent again in this run"]
OURS = ["slide 4: 40 words on the slide (≤ 38)", "✗ seamless loop (cycle) · seam 4.1×", "Seedream returned HTTP 400.",
        "slide 5: 503 words", "Seedream returned HTTP 401 · check the repository secret.",
        "Seedream returned HTTP 403 · check BytePlus billing, model activation and project permissions.", "slide 2: the 5 % limit is reached at ₹429",
        "Review held (no call): audit.txt is not PASS", "Claude sonnet cold-reader did not complete. Check the Claude account pool."]


@pytest.mark.parametrize("text", OUT)
def test_an_outage_is_recognised(text):
    assert provider_ready.outage(text)


@pytest.mark.parametrize("text", OURS)
def test_a_failure_of_the_work_is_no_outage(text):
    assert not provider_ready.outage(text)


@pytest.fixture
def ci(monkeypatch, tmp_path):
    monkeypatch.setenv("REQ", "build-1")
    monkeypatch.setenv("GITHUB_RUN_ID", "1")
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    return monkeypatch


def out_at(d, stage, log, text=OUT[4]):
    good, state = fake(d, log=log), {"out": True}

    def runner(argv):
        name = next(st.name for st in produce.STAGES if [produce.fill(x, SLUG) for x in st.cmd] == argv)
        if name == stage and state["out"]:
            log.append(name)
            return SimpleNamespace(returncode=1, stdout="", stderr=text)
        return good(argv)
    return runner, state


@pytest.mark.parametrize("stage", ["facts", "plan", "creative", "slides", "options", "art", "loop", "review"])
def test_only_the_interrupted_stage_runs_again(ci, tmp_path, stage):
    d, log = tree(tmp_path), []
    runner, state = out_at(d, stage, log)
    rows = produce.run(SLUG, runner, d, repair=lambda *a: pytest.fail("an outage is nothing to repair"))
    assert (rows[-1].step, rows[-1].status) == (stage, "waiting") and rows[-1].retry_at > datetime.now(timezone.utc).isoformat()
    before, state["out"] = list(log), False
    log.clear()
    ci.setenv("GITHUB_RUN_ID", "2")                      # the same request, taken up again
    assert produce.run(SLUG, runner, d)[-1].status == "done"
    names = [s.name for s in produce.STAGES]
    assert log == ["readiness", "market"] + names[names.index(stage):] and before[-1] == stage


def test_a_real_failure_still_stops_the_same_request(ci, tmp_path):
    d, log = tree(tmp_path), []
    runner, _ = out_at(d, "slides", log, OURS[0])
    assert produce.run(SLUG, runner, d)[-1].status == "failed"
    ci.setenv("GITHUB_RUN_ID", "2")
    assert produce.run(SLUG, runner, d)[-1].status == "blocked" and log.count("slides") == 1


def test_waiting_ends_after_five_tries_and_a_new_request_starts_over(ci, tmp_path):
    d, log = tree(tmp_path), []
    runner, _ = out_at(d, "slides", log)
    got = []
    for n in range(6):
        ci.setenv("GITHUB_RUN_ID", str(n))
        got.append(produce.run(SLUG, runner, d)[-1].status)
    assert got == ["waiting"] * 5 + ["failed"]
    ci.setenv("REQ", "build-2")
    assert produce.run(SLUG, runner, d)[-1].status == "waiting"


def test_an_empty_balance_waits_for_the_top_up(ci, tmp_path):
    """24 December: four posts with their words and covers done gave up on Seedream's HTTP 403 after five hours, in the night (E-302)"""
    d, log = tree(tmp_path), []
    runner, state = out_at(d, "options", log, "option a: Seedream failed — Seedream returned HTTP 403 · check BytePlus billing and available credits.")
    for n in range(9):
        ci.setenv("GITHUB_RUN_ID", str(n))
        row = produce.run(SLUG, runner, d)[-1]
        assert row.status == "waiting"
    wait = datetime.fromisoformat(row.retry_at) - datetime.now(timezone.utc)
    assert 175 < wait.total_seconds() / 60 < 181
    state["out"] = False
    ci.setenv("GITHUB_RUN_ID", "10")
    assert produce.run(SLUG, runner, d)[-1].status == "done"
    assert not provider_ready.waits_left(41, "Seedream returned HTTP 403 · check BytePlus billing and available credits.")


def test_the_providers_own_reset_time_is_used(ci):
    provider_ready.reset_file().write_text("2099-01-05T05:00:00+05:30\n")
    assert provider_ready.wait_until(1) == "2099-01-04T23:30:00+00:00"
    provider_ready.reset_file().write_text("2020-01-05T05:00:00+05:30\n")
    assert provider_ready.wait_until(1).startswith("20") and provider_ready.wait_until(1) < "2099"


def test_a_picture_out_of_reach_is_told_apart_from_a_refused_one(monkeypatch, tmp_path):
    spec = {"slides": [{"type": "cover"}, {"type": "clip", "art": "a ledger"}, {"type": "end"}]}
    monkeypatch.setattr(slide_build, "load", lambda slug: spec)
    monkeypatch.setattr(slide_build, "folder", lambda slug: tmp_path)
    monkeypatch.setattr(slide_build, "facts", lambda slug: {})
    monkeypatch.setattr(slide_build, "problems", lambda *a: [])
    monkeypatch.setattr(slide_build.post_budget, "phase_on", lambda *a: False)
    for text, missed in (("Seedream returned HTTP 503.", 1), ("Seedream returned HTTP 400.", 0)):
        monkeypatch.setattr(slide_build.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=1, stdout="", stderr=text))
        slide_build.art(SLUG)
        assert (len(slide_build.art.missed), len(slide_build.art.refused)) == (missed, 1 - missed)   # a refusal fails the stage


@pytest.mark.parametrize("line,parked", [("creative   waiting  RuntimeError: limit", True), ("creative   failed   no", False)])
def test_the_runner_parks_the_request_and_starts_no_planner(tmp_path, line, parked):
    script = Path(produce.__file__).with_name("planner_studio_run.sh").read_text()
    park = script[script.index("  park_controller() {"):script.index("  rm -f \"${RUNNER_TEMP:-/tmp}/controller-waiting\"")]
    end = script[script.rindex('if [ "$rc" -eq 75 ]; then'):].split('if [ "$rc" -eq 0 ]; then', 1)[0]
    (tmp_path / "controller.txt").write_text(f"plan       done     \n{line}\n")
    (tmp_path / "controller-waiting").write_text("2099-01-05T00:00:00+00:00\n")
    code = f'rc=1; order="sol"; resets=(); who=\n{park}\npark_controller "$RUNNER_TEMP/controller.txt" || true\necho "order=$order"\n{end}'
    r = subprocess.run(["bash", "-uc", code.replace("/tmp/", f"{tmp_path}/")], capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin", "RUNNER_TEMP": str(tmp_path)})
    assert (r.returncode == 75) == parked and ("order=sol" in r.stdout) != parked, r.stderr
    if parked:
        assert (tmp_path / "codex_studio_reset").read_text().startswith("2099-01-05") and "only this stage runs again" in r.stdout


def test_the_wait_survives_in_the_checkpoint(ci, tmp_path):
    d, log = tree(tmp_path), []
    runner, _ = out_at(d, "plan", log)
    produce.run(SLUG, runner, d)
    row = json.loads((d / ".produce-plan.json").read_text())
    assert row["status"] == "waiting" and row["waits"] == 1 and row["retry_at"]


def test_bought_slide_pictures_reach_the_step_rows_and_found_ones_do_not(monkeypatch, tmp_path):
    import json
    import step_result
    spec = {"slides": [{"type": "cover"}, {"type": "clip", "art": "a ledger"}, {"type": "clip", "art": "a scale"}, {"type": "end"}]}
    for name, fake in (("load", lambda slug: spec), ("folder", lambda slug: tmp_path), ("facts", lambda slug: {}),
                       ("problems", lambda *a: []), ("save", lambda *a: None)):
        monkeypatch.setattr(slide_build, name, fake)
    monkeypatch.setattr(slide_build.post_budget, "phase_on", lambda *a: False)
    replies = iter([{"path": "a.png", "model": "dola-seedream"}, {"path": "b.png", "model": "dola-seedream", "reused": True}])
    monkeypatch.setattr(slide_build.subprocess, "run",
                        lambda *a, **k: SimpleNamespace(returncode=0, stdout=json.dumps(next(replies)), stderr=""))
    rows = []
    monkeypatch.setattr(step_result, "record", lambda slug, r: rows.append(r))
    assert slide_build.art(SLUG) == 2
    assert [r.step for r in rows] == ["slide-art"] and [c["role"] for c in rows[0].calls] == ["slide 2"]
