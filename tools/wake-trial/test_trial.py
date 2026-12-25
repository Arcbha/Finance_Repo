"""python3 -m pytest -q tools/wake-trial      (offline)"""
import json, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
import pytest
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import branch_jobs as B, trial_log as T, trial_report as R, wake_gate as W
sh = lambda d, *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout
GATE = lambda *do: {"actions": [{"do": d} for d in do]}
ENG = {"start": [], "missed": [], "ready": [], "new": []}


@pytest.mark.parametrize("gate,quiet,eng,n", [
    (GATE(), [], ENG, 0), (GATE("start 2026-12-16-premarket"), [], {**ENG, "start": ["2026-12-16-premarket"]}, 0), (GATE(), [], {**ENG, "start": ["2026-12-16-premarket"]}, 1),
    (GATE("start 2026-12-16-premarket"), [], ENG, 1), (GATE("start build-now"), [], ENG, 1), (GATE(), [], {**ENG, "ready": ["b"]}, 1), (GATE(), ["b: x is running and starts the next one itself"], {**ENG, "ready": ["b"]}, 0),
    (GATE("resume a"), [], {**ENG, "new": ["continue a"]}, 1), (GATE(), [], {"error": "x"}, 1)])
def test_compare(gate, quiet, eng, n): assert len(T.compare(gate, quiet, eng)) == n


def test_workflow_cannot_act():
    yaml = pytest.importorskip("yaml"); text = (HERE.parents[1] / ".github/workflows/wake-trial.yml").read_text(); y = yaml.safe_load(text)
    assert y["permissions"] == {"contents": "read"} and list(y["jobs"]) == ["log"] and "permissions" not in y["jobs"]["log"] and "secrets." not in text
    runs = "\n".join(s.get("run", "") for s in y["jobs"]["log"]["steps"])
    assert not any(x in runs for x in ("git push", "git commit", "gh ", "curl", "dispatch", "claude ", "npm"))
    assert {s["uses"].split("@")[0] for s in y["jobs"]["log"]["steps"] if "uses" in s} == {"actions/checkout", "actions/upload-artifact"}


def test_engine_view_refuses_a_checkout(tmp_path):
    (tmp_path / ".git").mkdir(); r = subprocess.run([sys.executable, str(HERE / "engine_view.py"), str(tmp_path)], capture_output=True, text=True); assert r.returncode and "refused" in r.stderr


def test_branch_jobs(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"; a.mkdir(); sh(a, "init", "-q", "-b", "main"); sh(a, "config", "uploadpack.allowFilter", "true"); sh(a, "config", "uploadpack.allowAnySHA1InWant", "true")
    (a / "studio/jobs").mkdir(parents=True); f = a / "studio/jobs/x.json"
    for br, up in (("main", "2026-12-01T00:00:00Z"), ("claude/one", "2026-12-02T00:00:00Z"), ("claude/two", "2026-12-03T00:00:00Z")):
        if br != "main": sh(a, "checkout", "-q", "-b", br)
        f.write_text(json.dumps({"id": "x", "status": "open", "updated": up, "note": "left out"})); sh(a, "add", "."); sh(a, "commit", "-qm", br)
    sh(tmp_path, "clone", "-q", f"file://{a}", str(b)); assert B.read(str(b)) == {"x": {"id": "x", "status": "open", "updated": "2026-12-03T00:00:00Z"}}
    sh(b, "remote", "set-url", "origin", "/nowhere"); r = subprocess.run([sys.executable, str(HERE / "branch_jobs.py"), str(b)], capture_output=True, text=True); assert r.returncode and not r.stdout


def test_report_finds_a_miss(monkeypatch):
    now = datetime(2026, 12, 16, 9, 5, tzinfo=W.IST); ev = [(now, "p", "start 2026-12-16-premarket")]; day = timedelta(days=1)
    row = {"at": (now - timedelta(minutes=2)).isoformat(), "actions": [{"do": "start 2026-12-16-premarket"}]}
    monkeypatch.setattr(W, "Commit", lambda *a: None); monkeypatch.setattr(W, "Gate", lambda *a: type("G", (), {"run": lambda s: {"actions": []}})())
    monkeypatch.setattr(T, "engine", lambda *a: {"start": ["2026-12-16-premarket"], "new": []})
    count = lambda rows: {k: len(v) for k, v in R.judge(".", rows, ev, now - day, now + day)[1].items()}
    assert count([row])["live"] == 1 and count([])["missed"] == 1
    monkeypatch.setattr(T, "engine", lambda *a: {"start": [], "new": []}); assert count([])["by hand"] == 1
