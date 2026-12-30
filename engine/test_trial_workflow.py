"""The trial's own start: everything build.py needs is installed before it runs (E-649)."""
from pathlib import Path

TEXT = (Path(__file__).resolve().parent.parent / "studio/benchmarks/creative-trial/start-workflow.yml").read_text()


def test_tools_come_before_the_first_use_of_the_trial():
    assert TEXT.index("pip install -q -r requirements-studio.txt") < TEXT.index("creative-trial/build.py setup") < TEXT.index("creative-trial/build.py loop")


def test_the_login_is_checked_before_anything_is_bought():
    assert TEXT.index("codex_login.py check") < TEXT.index("creative-trial/build.py loop")


def test_it_never_runs_on_main_and_cannot_write():
    assert "branches: ['claude/project-thread-1kyqit']" in TEXT and "contents: read" in TEXT and "contents: write" not in TEXT


def test_the_run_that_just_ended_is_parked_with_the_rest():
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1] / "studio/benchmarks/creative-trial/build.py").read_text()
    park = text[text.index("def park("):text.index("def resume(")]
    assert "REQUEST" not in park
