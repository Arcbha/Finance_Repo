"""a range keeps its meaning whichever way it is typed: the facts store "15% to 20%", so a plan or slide that types "15-20%" is read the same way (E-220 changed the facts alone)"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editorial_coordinator as ec  # noqa: E402
import fig_meaning  # noqa: E402
import slide_build  # noqa: E402


@pytest.mark.parametrize("typed,stored", [
    ("Loan growth may slow to 15-20%", "15% to 20%"), ("Loan growth may slow to 15–20%", "15% to 20%"),
    ("It will invest ₹700-800 crore", "₹700 crore to ₹800 crore")])
def test_a_range_is_read_as_its_fact_stores_it(typed, stored):
    fact = fig_meaning.ranges(typed)
    assert stored in fact
    dek = ec.parse(json.dumps({"slides": [{"n": 2, "dek": typed}]}, ensure_ascii=False))["slides"][0]["dek"]
    body = slide_build.cleaned({"copy": [typed]})["copy"][0]
    assert dek == body == fact
    assert ec.nums(dek) <= ec.nums(fact) and not ec.figure_problems(2, {"dek": dek}, fact, "F01")


@pytest.mark.parametrize("line", ["Loan growth may slow to 15-25%", "Loan growth may slow to 10-20%"])
def test_another_range_is_still_refused(line):
    dek = ec.parse(json.dumps({"dek": line}))["dek"]
    assert ec.nums(dek) - ec.nums("Loan growth may slow to 15% to 20%")


@pytest.mark.parametrize("line", ["Shares rose on 2026-12-22", "Results for FY 2025-26", "The 50-day average", "a 3-year low", "It fell -20%"])
def test_dates_years_and_signs_stay_as_typed(line):
    assert ec.parse(json.dumps({"dek": line}))["dek"] == line == slide_build.cleaned(line)
