"""a build machine whose set-up failed gives the request back at once (E-257)"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_now  # noqa: E402


def finished(tmp_path, monkeypatch, outcome, **extra):
    for name in ("save_card", "sync_schedule", "_record_cost"):
        monkeypatch.setattr(build_now, name, lambda *a, **k: None)
    monkeypatch.setattr(build_now, "Q", tmp_path)
    monkeypatch.setattr(build_now, "output_of", lambda *a: (False, "", ""))
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.delenv("CLAUDE_LOG", raising=False)
    monkeypatch.setitem(sys.modules, "carousel_usage", None)          # as on that machine: the import itself fails
    for name in ("step_result", "post_cost", "token_ledger"):
        monkeypatch.setitem(sys.modules, name, None)
    p = tmp_path / "build-1.json"
    p.write_text(json.dumps({"slug": "midday-2000-01-01-v9", "kind": "midday", "status": "running", "attempts": 1,
                             "started": build_now.now(), **extra}))
    build_now.finish("build-1", outcome)
    return json.loads(p.read_text())


def test_a_failed_set_up_is_tried_again_in_minutes(tmp_path, monkeypatch):
    r = finished(tmp_path, monkeypatch, "skipped")
    assert r["status"] == "limited" and "set-up failed" in r["error"] and r["setup_failed"] == 1
    assert datetime.fromisoformat(r["retry_at"]) <= datetime.now(build_now.IST)          # the workflow's "Next request" step finds it due


def test_it_is_not_tried_for_ever(tmp_path, monkeypatch):
    assert finished(tmp_path, monkeypatch, "skipped", setup_failed=build_now.SETUP_TRIES)["status"] != "limited"


def test_a_studio_step_that_failed_is_still_a_failure(tmp_path, monkeypatch):
    r = finished(tmp_path, monkeypatch, "failure")
    assert r["status"] == "failed" and "setup_failed" not in r
