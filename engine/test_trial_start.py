import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import flash_agent as fa
import flash_contain
import morning
import trial_start

SLUG = "premarket-2026-12-22"


def test_prepaid_intake(monkeypatch, tmp_path):
    now = datetime(2026, 12, 22, 7, tzinfo=morning.IST)
    cfg = tmp_path / "config"
    cfg.write_text(json.dumps({"feeds": list(range(4))}))
    monkeypatch.setattr(morning, "CFG", cfg)
    monkeypatch.setattr(morning, "OUT", tmp_path)
    gathers = []

    def gather(day, top):
        gathers.append(day)
        folder = tmp_path / str(day)
        folder.mkdir(exist_ok=True)
        (folder / "candidates.md").write_text("news")
        (folder / "candidates.json").write_text(json.dumps({
            "date": str(day), "gathered": now.isoformat(),
            "feed_errors": ["offline"] * len(gathers), "candidates": ["news"]}))

    monkeypatch.setattr(morning, "gather", gather)
    with pytest.raises(ValueError):
        trial_start.prepare("premarket-2026-12-21", now)
    assert "candidates.md" in trial_start.prepare(SLUG, now)
    trial_start.prepare(SLUG, now + timedelta(minutes=14))
    assert len(gathers) == 1
    with pytest.raises(ValueError, match="2 feeds"):
        trial_start.prepare(SLUG, now + timedelta(minutes=15))
    assert len(gathers) == 2


@pytest.mark.parametrize("trial,code,count", [(1, 3, 1), (1, 75, 2), (0, 1, 2)])
def test_planner_restart(trial, code, count):
    script = Path(__file__).with_name("planner_studio_run.sh").read_text()
    logic = script[script.index('  [ "$rc" -eq 75 ] && echo "Planner'):script.index('\ndone\ntail -c 400')]
    out = subprocess.check_output(["bash", "-c",
        f"trial={trial}; rc={code}; for planner in sol sonnet; do echo started;\n{logic}\ndone; echo rc=$rc"], text=True)
    assert out.count("started") == count
    if count == 1:
        assert "rc=1" in out


@pytest.mark.parametrize("trial,changing,expected", [(True, False, 2), (True, True, 3), (False, False, 3)])
def test_shell_rounds(monkeypatch, tmp_path, trial, changing, expected):
    brief = tmp_path / "brief"
    brief.write_text("verify news")
    monkeypatch.setattr(sys, "argv", ["flash", "--slug", SLUG, "--stage", "facts", "--brief-file", str(brief)])
    monkeypatch.setenv("RM_FLASH_LOG", str(tmp_path / "log"))
    monkeypatch.setattr(flash_contain, "ROOT", tmp_path)
    monkeypatch.setattr(flash_contain, "applies", lambda slug: trial)
    monkeypatch.setattr(fa, "worker_route", lambda: {})
    monkeypatch.setattr(fa, "context_pack", lambda *a: "")
    monkeypatch.setattr(fa.signal, "signal", lambda *a: None)
    tools = []
    calls = iter(range(4))

    def reply(*args, **kwargs):
        i = next(calls)
        if i == 3:
            return {"content": [{"type": "text", "text": "DONE"}]}
        return {"content": [{"type": "tool_use", "id": str(i), "name": "bash",
                             "input": {"command": "pwd", "timeout": 5+i}}]}

    def execute(name, args):
        tools.append(name)
        return str(len(tools)) if changing else "same"

    monkeypatch.setattr(fa, "run_tool", execute)
    monkeypatch.setattr(fa, "call", reply)
    with pytest.raises(SystemExit) as stop:
        fa.main()
    assert len(tools) == expected
    assert stop.value.code == int(expected == 2)


def test_transport_attempts(monkeypatch):
    from io import BytesIO
    from unittest.mock import Mock
    request = Mock(side_effect=[ConnectionRefusedError(), BytesIO(b'{}'), TimeoutError()])
    monkeypatch.setattr(fa.urllib.request, "urlopen", request)
    monkeypatch.setattr(fa.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fa, "REQUEST_ATTEMPTS", [0])
    assert fa.call([], "test", trial=True) == {}
    assert fa.REQUEST_ATTEMPTS == [2]
    with pytest.raises(RuntimeError, match="No automatic replay"):
        fa.call([], "test", trial=True)
    assert fa.REQUEST_ATTEMPTS == [3]
