"""Exercise the actual dispatch branches without credentials, APIs or a real build."""
import json
import socket
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("planner_studio_run.sh").read_text()
SLUG = "premarket-2099-01-01"
SELECT = SCRIPT[SCRIPT.index("isolated=0"):SCRIPT.index("intake=\n")]
DISPATCH = SCRIPT[SCRIPT.index('if [ "$isolated" = 1 ] || python3'):SCRIPT.index("for planner in $order;")]


def setup_request(root, request, allow=True):
    (root / "studio/schedule/build").mkdir(parents=True)
    (root / "studio/schedule/build/check.json").write_text(json.dumps(dict(slug=SLUG, **request)))
    (root / "studio/model-routing.json").write_text(json.dumps({
        "controller": {"trial_slugs": [SLUG] if allow else []}}))
    return f"SLUG={SLUG}; REQ=check; trial=1; tmp=$PWD; rc=1; order='sol claude-sonnet'\n"


@pytest.mark.parametrize("request_data,allow,want", [
    ({"why": "TEST BUILD 11 (unpublished)"}, True, "1"),
    ({"controller_test": True}, True, "1"),
    ({"controller_test": True}, False, "0"),
    ({"why": "regular scheduled build"}, True, "0"),
])
def test_scope(tmp_path, request_data, allow, want):
    cmd = setup_request(tmp_path, request_data, allow) + SELECT + 'echo "$isolated"'
    assert subprocess.check_output(["bash", "-uc", cmd], cwd=tmp_path, text=True).strip() == want


@pytest.mark.parametrize("complete,code,expected", [(True, 0, 0), (True, 1, 1), (True, 3, 1), (False, 0, 0), (False, 1, 1)])
def test_checkpoint_without_second_planner(tmp_path, complete, code, expected):
    cmd = setup_request(tmp_path, {"why": "TEST BUILD 11", "controller_redo": "render"})
    folder = tmp_path / "studio/carousels" / SLUG
    folder.mkdir(parents=True)
    if complete:
        (folder / "notes.md").write_text("facts")
        (folder / "facts.json").write_text("[{}]")
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine/produce.py").write_text(
        f'import sys; print("controller", *sys.argv[1:]); sys.exit({code})')
    cmd += SELECT + DISPATCH + 'test -z "$order" && test "$who" = controller && echo "rc=$rc"'
    out = subprocess.check_output(["bash", "-uc", cmd], cwd=tmp_path, text=True)
    assert out.endswith(f"rc={expected}\n")
    assert out.count("controller run") == 1             # missing facts are the controller's facts stage: one owner, one run
    assert "--redo=render" in (tmp_path / "result.txt").read_text()


def test_no_inference_probe():
    probe = SCRIPT[SCRIPT.index('if [ "$isolated" = 1 ] && [ "$workers"'):SCRIPT.index("# 2026-12-22: a post with")]
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        server.settimeout(2)
        cmd = f"isolated=1; workers=deepseek; port={server.getsockname()[1]}\n"
        subprocess.run(["bash", "-uc", cmd + 'curl() { exit 9; }\n' + probe], check=True, timeout=10)
        with server.accept()[0] as conn:
            assert conn.recv(1) == b""


def test_render_failure_names_checks_without_planner(tmp_path):
    cmd = setup_request(tmp_path, {"controller_test": True})
    folder = tmp_path / "studio/carousels" / SLUG
    folder.mkdir(parents=True)
    (folder / "notes.md").write_text("facts")
    (folder / "facts.json").write_text("[{}]")
    (folder / "audit.txt").write_text("✗ Cover motion reviewed · missing\n✗ Sameness review · revise\n✓ End hold · good\n")
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine/produce.py").write_text("print('render     failed     preview ready'); exit(1)")
    out = subprocess.check_output(["bash", "-uc", cmd + SELECT + DISPATCH], cwd=tmp_path, text=True)
    assert "✗ Cover motion reviewed" in out and "✗ Sameness review" in out
    assert "End hold" not in out


@pytest.mark.parametrize("code,said", [(0, "WORDS DONE BY CODE"), (1, "CODE STOPPED BEFORE THE WORDS")])
def test_words_come_from_code_before_the_planner(tmp_path, code, said):
    """switch 2_slide_build for one post: facts, plan and words from the controller's stages, then the planner still runs"""
    cmd = setup_request(tmp_path, {}, allow=False)
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine/produce.py").write_text(
        f"import sys\ndef controller_on(slug): return False\nif __name__ == '__main__': print('ran', *sys.argv[1:]); sys.exit({code})")
    out = subprocess.check_output(["bash", "-uc", cmd + "isolated=0; words=1\n" + DISPATCH + 'echo "order=$order rc=$rc"'],
                                  cwd=tmp_path, text=True)
    assert f"ran run {SLUG} copy" in out and out.endswith("order=sol claude-sonnet rc=1\n")
    assert said in (tmp_path / "prompt.md").read_text()


def live(root, code, printed, **request):
    """a live (unmarked) request for a post on the controller, with the real pick rules and a stand-in produce.py run"""
    cmd = setup_request(root, request)
    (root / "engine").mkdir()
    for f in ("produce_end.py", "jobs.py"):
        (root / "engine" / f).write_text(Path(__file__).with_name(f).read_text())
    (root / "engine/produce.py").write_text(
        f"import sys\ndef controller_on(slug): return True\nif __name__ == '__main__': print({printed!r}); sys.exit({code})")
    return subprocess.check_output(["bash", "-uc", cmd + "isolated=0; words=0\n" + DISPATCH + 'echo "order=$order rc=$rc"'], cwd=root, text=True)


def test_a_live_controller_post_never_goes_to_the_planner(tmp_path):
    out = live(tmp_path, 1, "copy       done     \nart        failed   slide 4: no picture", kind="premarket")
    assert out.endswith("order= rc=1\n")
    assert "CONTROLLER STOPPED: art failed slide 4: no picture." in (tmp_path / "result.txt").read_text()


def test_the_editors_own_change_is_not_swallowed_by_a_finished_controller(tmp_path):
    out = live(tmp_path, 0, "controller ran", kind="revise", note="Fix slide 3: the chart is wrong")
    assert "controller ran" not in out and out.endswith("order=sol claude-sonnet rc=1\n")


def test_a_controller_post_waits_for_sol_instead_of_the_claude_coordinator():
    fallback = Path(__file__).with_name("claude_studio_run.sh").read_text()
    guard = fallback.index('produce_end.py takes "${SLUG:-}" "${REQ:-}"')
    assert fallback.index("if [ ! -f \"$reset\" ]") < guard < fallback.index("out used=true\nsol_reset=")
    import provider_ready
    assert "x" in provider_ready.hold_slugs({"controller": {"trial_slugs": ["x"]}})
