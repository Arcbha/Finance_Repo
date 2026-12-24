"""terms the render's Edition copy check wants explained are put right by code (E-198: the 7:00 post of 24 December stopped on
"basis points", a term the writer had been told of and left)"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402
import edition  # noqa: E402
import fact_pack  # noqa: E402
import slide_fields  # noqa: E402
import voice  # noqa: E402


@pytest.mark.parametrize("was, now", [
    ("a hike of at least 25 basis points at the Fed's meeting", "a hike of at least 0.25 percentage points at the Fed's meeting"),
    ("a 25-basis-point hike", "a 0.25 percentage point hike"), ("yields fell 7 bps", "yields fell 0.07 percentage points"),
    ("cuts of 25-50 bps", "cuts of 0.25-0.5 percentage points"), ("rose 100 basis points", "rose 1 percentage point"),
    ("costs to rise to 150 basis points", "costs to rise to 1.5%"), ("rise to 25-50 bps", "rise to 0.25-0.5 percentage points"),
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


def test_a_calendar_period_is_not_a_copied_line():
    page = {"page": voice.words("demand is expected to remain strong in the third quarter, the adviser said")}
    assert voice.copied("The economy grew 4.3% in the third quarter.", page) == []
    assert voice.copied("Demand is expected to remain strong.", page)


def test_the_colour_plan_gate_takes_the_ground_the_earth_rule_made_us_build(tmp_path, monkeypatch):
    d = tmp_path / "premarket-2026-12-24"
    d.mkdir()
    (d / "color.json").write_text(json.dumps({"ground": ["#FBFAFE", "#EDE6FB", "#FFE9DF"], "slides": {"1": {"palette": {"ground": "#FFE9DF"}}}}))
    monkeypatch.setattr(carousel, "created_of", lambda *a: "2099-01-01T00:00:00Z")
    assert slide_fields.safe_ground(d.name, json.loads((d / "color.json").read_text()), "#FFE9DF") == "#FBFAFE"
    assert carousel.plan_problems(d, [{"palette": {"ground": "#FBFAFE"}}]) == []
    assert carousel.plan_problems(d, [{"palette": {"ground": "#21123A"}}])


def test_the_explanation_goes_with_the_term():
    """"0.25 percentage points, hundredths of a percentage point, at 85%" (premarket-2026-12-24, slide 7, E-214)"""
    import fact_pack
    assert fact_pack.plain_points("a hike of at least 25 basis points, hundredths of a percentage point, at 85%.") == \
        "a hike of at least 0.25 percentage points at 85%."
    assert fact_pack.plain_points("a hike of 25 basis points (hundredths of a percentage point).") == "a hike of 0.25 percentage points."


def test_a_facts_rupees_are_written_as_on_the_slide():
    import fact_pack
    assert fact_pack.plain_rows([{"text": "Shares trade 7% below the Rs 574 IPO price."}])[0]["text"] == "Shares trade 7% below the ₹574 IPO price."
