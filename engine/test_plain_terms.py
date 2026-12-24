"""terms the render's Edition copy check wants explained are put right by code (E-198: the 7:00 post of 24 December stopped on
"basis points", a term the writer had been told of and left)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edition  # noqa: E402
import fact_pack  # noqa: E402


@pytest.mark.parametrize("was, now", [
    ("a hike of at least 25 basis points at the Fed's meeting", "a hike of at least 0.25 percentage points at the Fed's meeting"),
    ("a 25-basis-point hike", "a 0.25 percentage point hike"), ("yields fell 7 bps", "yields fell 0.07 percentage points"),
    ("cuts of 25-50 bps", "cuts of 0.25-0.5 percentage points"), ("rose 100 basis points", "rose 1 percentage point"),
    ("the 25 biggest banks", "the 25 biggest banks")])
def test_basis_points_are_percentage_points(was, now):
    assert fact_pack.plain_points(was) == now


def test_a_facts_figures_follow_its_text():
    row = fact_pack.plain_rows([{"text": "Odds of a 25 basis points hike stand at 85%", "why": "Prices rose 10 bps", "figures": ["25", "85%"]}])[0]
    assert "0.25" in row["figures"] and "25" not in row["figures"] and row["why"] == "Prices rose 0.1 percentage points"


def test_a_bracket_only_after_a_whole_noun():
    slides = [{"type": "cover", "title": "Rates"}, {"heading": "The Fed's call", "dek": "", "copy": ["The Fed's vote is next, and the Fed will speak."]}, {"type": "end"}]
    assert edition.unexplained(slides) == [(2, "The Fed")]
    assert edition.explain(slides) == {2: "the Fed"}
    assert slides[1]["copy"] == ["The Fed's vote is next, and the Fed (the US central bank) will speak."]
    assert edition.unexplained(slides) == []


def test_words_that_no_longer_fit_are_taken_back():
    slides = [{"type": "cover"}, {"copy": ["Watch the Fed."]}, {"type": "end"}]
    assert edition.explain(slides, lambda n: ["too long"] if "(" in slides[1]["copy"][0] else []) == {}
    assert slides[1]["copy"] == ["Watch the Fed."]
