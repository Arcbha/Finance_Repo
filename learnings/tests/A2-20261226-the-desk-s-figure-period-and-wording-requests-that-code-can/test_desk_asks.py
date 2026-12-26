"""desk_asks.py on the lines of saved posts that the desk sent back, each with the line that says it right"""
import json
import pathlib

import pytest

import desk_asks as D

EIGHT = "NSE's unique registered investor base crossed 14 crore on December 17, 2026, adding one crore investors in eight months."
PACK = {"F03": {"text": EIGHT, "background": "Additions of one crore investors now take six to eight months."},
        "F02": {"text": "As of September 30, 2026, Scripbox manages over ₹22,000 crore.", "background": "A digital wealth manager founded in 2012."},
        "F01": {"text": "Lupin sold Medquimica.", "background": "Part of the group since 2015.", "compare": "Lupin has owned Medquimica since 2015"},
        "F12": {"text": "Brent rose 1.5%.", "compare": "a rebound from four-month lows"}}
AE = "AE Group estimates its EBITDA margin will be above 30%, compared with Belrise's 12.4% EBITDA margin in FY26."
YIELD = "The 1-year implied yield fell, dipping below 4% for the first time in over one month."


@pytest.mark.parametrize("line, texts, word", [
    ("Adding another crore now takes six to eight months.", [EIGHT], "six to eight months"),
    ("The firm, founded in 2012, helps families invest.", [EIGHT], "2012"),
    ("The index has fallen for four weeks in a row.", [EIGHT], "four weeks"),
    ("AE Group's profit margin is above 30%.", [AE], "EBITDA"),
    ("The one-year rate fell, the first drop in over a month.", [YIELD], "first drop"),
    ("Nearly small investors together held of Vedanta Aluminium Metal.", [EIGHT], "broken"),
    ("Indian retail investors finish below the open", [EIGHT], "people don't"),
])
def test_the_desks_request_is_found(line, texts, word):
    assert any(word in x for x in D.problems([line], texts, PACK)), D.problems([line], texts, PACK)


@pytest.mark.parametrize("line, texts", [
    ("NSE added one crore investors in eight months.", [EIGHT]),
    ("Lupin has owned the arm since 2015.", [EIGHT]),              # stands in a comparison: the desk accepted it
    ("Brent rose from four-month lows.", [EIGHT]),
    ("AE Group's EBITDA margin is above 30%.", [AE]),
    ("The rate fell below 4% for the first time in over a month.", [YIELD]),
    ("Nearly 20 lakh small investors together held 11.3% of the company.", [EIGHT]),
    ("Bank Nifty finished below the open.", [EIGHT]),
])
def test_the_right_line_stays(line, texts):
    assert not D.problems([line], texts, PACK)


def test_nothing_is_said_without_facts():
    assert not D.problems(["Adding another crore takes six months."], [], {})


def test_slide_build_asks_it():
    import slide_build as S
    slide = {"type": "rows", "heading": "NSE adds one crore investors", "copy": ["Adding another crore now takes six to eight months."], "cite": "F03"}
    got = S.check(slide, PACK) if hasattr(S, "check") else S.check_all({"slides": [{}, slide]}, [2], PACK, [])
    assert "six to eight months" in json.dumps(got, ensure_ascii=False)
