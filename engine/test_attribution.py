import json
from pathlib import Path

import pytest

import attribution as A

ROOT = Path(__file__).resolve().parents[1]


def test_the_gold_loan_lines_that_said_more_than_their_facts():
    if not (ROOT / "studio/carousels/evening-2026-12-26-v2/facts.json").is_file():
        pytest.skip("the saved post is not here")
    got = A.post("evening-2026-12-26-v2")
    assert [g["slide"] for g in got] == [3, 4] and all("RBI" in g["line"] for g in got)


def test_every_saved_post_gives_only_those_two():
    posts = [f.parent.name for f in (ROOT / "studio/carousels").glob("*/facts.json")]
    assert {(s, g["slide"]) for s in posts for g in A.post(s)} <= {("evening-2026-12-26-v2", 3), ("evening-2026-12-26-v2", 4)}


def test_asked_is_not_considered_and_considered_is_not_approved():
    fact = {"F01": {"id": "F01", "status": "OK", "text": "Lenders have sought flexibility from the RBI to let borrowers repay over a longer period."}}
    line = lambda t: [{"heading": "x"}, {"heading": t, "cite": "F01"}]  # noqa: E731
    assert A.check(line("RBI approves longer gold loan repayment"), fact, "")
    assert A.check(line("RBI weighs longer gold loan repayment"), fact, "")
    assert not A.check(line("Lenders ask RBI for longer gold loan repayment"), fact, "")
