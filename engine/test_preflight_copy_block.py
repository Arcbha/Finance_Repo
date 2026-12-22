"""token plan S5b: preflight's copy gates stop a full render; a checker that could not run never does"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import preflight  # noqa: E402


def test_copy_lines_block():
    got = preflight.copy_blockers({"Edition copy": ["slide 2: 21% of what?"], "Type case": ["slide 4: 'NIFTY UP'"]})
    assert got == ["Edition copy: slide 2: 21% of what?", "Type case: slide 4: 'NIFTY UP'"]


def test_broken_checker_never_blocks():
    assert preflight.copy_blockers({"Script rulebook": ["couldn't be checked: KeyError x"]}) == []


def test_other_gates_ignored():
    assert preflight.copy_blockers({"Something else": ["x"]}) == []
    assert preflight.copy_blockers(None) == []


def test_dek_length_blocks_like_the_audit():
    import grammar
    long = {"type": "news", "headline": "Nifty fell", "dek": " ".join(["word"] * (grammar.DEK_SENT_WORDS + 3)) + "."}
    probs = grammar.dek_problems(2, long, None)
    assert probs and "a child reads it" in " ".join(probs)
    assert preflight.copy_blockers({"Headline + dek": probs})[0].startswith("Headline + dek: slide 2")
