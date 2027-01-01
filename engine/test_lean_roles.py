"""token plan S10a: Opus roles run lean (no CLAUDE.md/AGENTS.md, no hooks) behind 10_lean_roles, with a normal-mode fallback"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import studio_role  # noqa: E402

ROLE = {"name": "poster-artist", "instructions": "Make the cover."}


def fake(calls, fail_lean=None):
    def run(directory, name, model, text, env, **kw):
        lean = "CLAUDE_RUN_LEAN" in env
        calls.append((lean, text))
        if lean and fail_lean:
            raise studio_role.RoleFailure(fail_lean)
        return "done"
    return run


def test_off_runs_normal(monkeypatch):
    calls = []
    monkeypatch.setattr(studio_role, "lean", lambda slug: False)
    monkeypatch.setattr(studio_role, "run_claude", fake(calls))
    assert studio_role.run_opus("/tmp", "premarket-2026-12-24", ROLE, "opus", "brief", {}) == "done"
    assert calls == [(False, calls[0][1])] and "empty scratch folder" not in calls[0][1]


def test_on_runs_lean_with_repo_note(monkeypatch):
    calls = []
    monkeypatch.setattr(studio_role, "lean", lambda slug: True)
    monkeypatch.setattr(studio_role, "run_claude", fake(calls))
    studio_role.run_opus("/tmp", "premarket-2026-12-24", ROLE, "opus", "brief", {})
    assert len(calls) == 1 and calls[0][0] and f"cd {studio_role.ROOT}" in calls[0][1] and "Make the cover." in calls[0][1]


def test_lean_failure_reruns_normal_once(monkeypatch):
    calls = []
    monkeypatch.setattr(studio_role, "lean", lambda slug: True)
    monkeypatch.setattr(studio_role, "run_claude", fake(calls, "Claude opus poster-artist did not complete."))
    assert studio_role.run_opus("/tmp", "s", ROLE, "opus", "brief", {}) == "done"
    assert [c[0] for c in calls] == [True, False]


def test_account_limits_are_not_retried(monkeypatch):
    calls = []
    monkeypatch.setattr(studio_role, "lean", lambda slug: True)
    monkeypatch.setattr(studio_role, "run_claude", fake(calls, "Both Claude accounts are unavailable for opus."))
    with pytest.raises(studio_role.RoleFailure):
        studio_role.run_opus("/tmp", "s", ROLE, "opus", "brief", {})
    assert len(calls) == 1


def test_switch_is_one_post():
    r = json.loads((studio_role.ROOT / "studio/model-routing.json").read_text())
    b = r["primary"]["economics"]["budget"]
    live = b["phase_slugs"]["10_lean_roles"]          # a post is named when its job starts (validation_gate), so the list grows by itself; what is not named stays off
    assert b["phases"]["10_lean_roles"].startswith("off") and "premarket-2026-12-24" in live and "premarket-2026-12-23" not in live
    assert studio_role.lean("premarket-2026-12-24") and not studio_role.lean("premarket-2026-12-23")


def test_shell_lean_block(tmp_path):
    s = (studio_role.ROOT / "engine/claude_run.sh").read_text()
    block = s[s.index("ALLOW=(); [ $# -gt 0 ]"):s.index("# CLAUDE_RUN_MAX_TURNS")]
    out = subprocess.check_output(["bash", "-c", f"set -- Read Bash; RT={tmp_path}; CLAUDE_RUN_LEAN=/repo\n{block}\n"
                                   'printf "%s\\n" "$CWD" "${ALLOW[*]}"'], text=True).splitlines()
    assert out[0].startswith(f"{tmp_path}/claude-lean.") and not any(Path(out[0]).iterdir())
    assert out[1] == "--allowedTools Read Bash --strict-mcp-config --setting-sources  --add-dir /repo"
