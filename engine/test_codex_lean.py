"""Archit's plan of 2026-12-24, step 5: the Sol plan call without Codex's own prompt and tools, and a correction that carries only
the refused parts (engine/codex_lean.py, editorial_coordinator.narrow / correction)."""
import json
import subprocess as sp
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import codex_lean  # noqa: E402
import editorial_coordinator as ec  # noqa: E402
import studio_role  # noqa: E402


def test_the_lean_settings_replace_the_instructions_and_turn_the_tools_off():
    a = codex_lean.args()
    assert a[0::2] == ["-c"] * (len(a) // 2)
    assert f'model_instructions_file="{codex_lean.INSTRUCTIONS}"' in a and codex_lean.INSTRUCTIONS.is_file()
    assert "features.shell_tool=false" in a and "include_environment_context=false" in a
    out = sp.run([sys.executable, str(ROOT / "engine/codex_lean.py")], capture_output=True, text=True, check=True).stdout.split("\n")
    assert [x for x in out if x] == a


def test_codex_run_reads_the_lean_settings_only_when_asked_and_retries_without_them():
    sh = (ROOT / "engine/codex_run.sh").read_text()
    assert '[ "${CODEX_RUN_LEAN:-}" = 1 ] && mapfile -t lean < <(python3 engine/codex_lean.py)' in sh
    assert '"${lean[@]}"' in sh and "once more without the lean settings" in sh


def _server(tmp, results):
    live = Path(tmp) / "live"
    live.mkdir()
    (live / "auth.json").write_text(json.dumps({"tokens": {"access_token": "a" * 10, "refresh_token": "r" * 10}}))
    fake = types.SimpleNamespace(env={"CODEX_HOME": str(live)}, directory=Path(tmp))
    seen = []

    def run(cmd, **kw):
        seen.append(cmd)
        rc, out = results.pop(0)
        if not rc:
            Path(cmd[cmd.index("--output-last-message") + 1]).write_text("{}")
        return sp.CompletedProcess(cmd, rc, stdout=out, stderr="")
    return fake, seen, run


def _call(fake, run, job):
    old = studio_role.subprocess.run, studio_role.record_codex_turn
    studio_role.subprocess.run, studio_role.record_codex_turn = run, lambda *a, **k: None
    try:
        return studio_role.RoleServer.run_coordinator_call(fake, json.dumps(job))
    finally:
        studio_role.subprocess.run, studio_role.record_codex_turn = old


def test_a_lean_call_that_fails_is_made_once_more_as_before_and_a_limit_is_not():
    with tempfile.TemporaryDirectory() as t:
        fake, seen, run = _server(t, [(1, '{"type":"error","message":"unknown key"}\n'), (0, "")])
        got = _call(fake, run, {"provider": "sol", "prompt": "plan", "lean": True})
        assert got.get("result") == "{}" and len(seen) == 2
        assert "features.shell_tool=false" in seen[0] and "features.shell_tool=false" not in seen[1]
    with tempfile.TemporaryDirectory() as t:
        fake, seen, run = _server(t, [(1, '{"type":"error","message":"You\'ve hit your usage limit"}\n')])
        got = _call(fake, run, {"provider": "sol", "prompt": "plan", "lean": True})
        assert len(seen) == 1 and "limit" in got["error"]
    with tempfile.TemporaryDirectory() as t:
        fake, seen, run = _server(t, [(0, "")])
        _call(fake, run, {"provider": "sol", "prompt": "plan"})
        assert "features.shell_tool=false" not in seen[0]


PREV = {"picks": [{"key": "F01"}], "structure": {"hook": "x"}, "follow": {"slide3": "a", "last": "b"},
        "slides": [{"n": 1, "heading": "h"}, {"n": 3, "cite": "F08", "heading": "Accenture beats"},
                   {"n": 8, "cite": "F90", "dek": "keep track"}]}


def test_a_correction_names_only_the_refused_slides_and_parts():
    probs = ["slide 3: the headline names nothing a reader can check",
             "slide 8 and follow.last (the last slide prints follow.last): echoes an earlier post"]
    assert ec.narrow(probs, PREV) == ([3, 8], ["follow"])
    assert ec.narrow(["the reply was not one JSON object"], PREV) is None              # the whole plan goes back
    assert ec.narrow(probs + ["picks are fewer than three"], PREV) == ([3, 8], ["follow", "picks"])
    notes = "| F08 | Accenture consulting revenue was $9.82 billion | IT | S05 | S06 | OK |\n" \
            "| F90 | GIFT Nifty was at 25,781.00 | traders | NSE | — | OK |\n| F01 | Nasdaq closed at 24420.18 | tech | S04 | M01 | OK |\n"
    text = ec.correction("premarket-2026-12-18-v2", notes, probs, PREV, ([3, 8], ["follow"]))
    assert "$9.82 billion" in text and "25,781.00" in text and "24420.18" not in text          # only the facts the parts cite
    part = json.loads(text.split("(the rest of the plan is kept as it is):\n")[1].split("\n\nThe checks said")[0])
    assert [s["n"] for s in part["slides"]] == [3, 8] and set(part) == {"slides", "follow"}
