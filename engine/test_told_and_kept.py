"""three posts the last run stopped although their paid work was sound (26 Dec 2026, E-552, E-553, E-554)"""
import json

import pytest

import sameness
import slide_build
import soft_motion
import studio_models


def post(tmp_path, monkeypatch, status, provider="claude-opus"):
    monkeypatch.setattr(studio_models, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels/midday-2099-01-05"
    d.mkdir(parents=True)
    (d / ".produce-creative.json").write_text(json.dumps({"status": "done"}))
    (d / "steps.jsonl").write_text(json.dumps({"step": "creative", "status": "failed", "calls": [{"model": "claude-opus"}]}) + "\n")
    (d / ".paid-calls.json").write_text(json.dumps({"creative-1": {"step": "creative", "provider": provider, "status": status, "at": "2099-01-05T10:00:00+00:00"}}))
    return "midday-2099-01-05"


def test_a_saved_cover_accepted_later_counts_as_the_artists(tmp_path, monkeypatch):
    assert studio_models.kept_creative(post(tmp_path, monkeypatch, "answered"))


@pytest.mark.parametrize("status, provider", [("rejected", "claude-opus"), ("answered", "deepseek")])
def test_a_refused_or_foreign_cover_does_not(tmp_path, monkeypatch, status, provider):
    assert not studio_models.kept_creative(post(tmp_path, monkeypatch, status, provider))


STATION = {"elements": {"E1": {"name": "empty fuel station forecourt at dusk"}}, "posts": {}}


@pytest.mark.parametrize("phrase", ["office tower at dusk, slide 2", "bank of monitors on a desk before a night skyline, slide 7"])
def test_the_hour_alone_makes_no_two_pictures_one(phrase):
    assert sameness.match(json.loads(json.dumps(STATION)), phrase)[0] is None


def test_the_same_place_and_the_same_sky_still_come_back():
    assert sameness.match(json.loads(json.dumps(STATION)), "fuel station forecourt at night")[0] == "E1"
    sky = {"elements": {"E2": {"name": "dawn sky over a quiet harbour"}}, "posts": {}}
    assert sameness.match(sky, "dusk sky over a harbour")[0] == "E2"


TOLD = ["1.76 lakh already said on slide 6 — give it one home and say something new", "₹1.76 is already on slide 6: this slide looks ahead"]
DEK = "This calendar year's IPO fundraising is nearly 10% higher than the previous record of ₹1.76 lakh crore in 2025."


def test_a_figure_told_on_another_slide_leaves_the_words_that_point_back_to_it():
    s = {"dek": DEK, "lockedCopy": {"dek": DEK}}
    assert slide_build.drop_told(s, lambda: TOLD if "1.76" in s["dek"] else [])
    assert s["dek"] == s["lockedCopy"]["dek"] == "This calendar year's IPO fundraising is nearly 10% higher than the previous record."


@pytest.mark.parametrize("dek, faults", [
    (DEK, ["dek 1 sentence(s) / 19 words (≤ 2 / ≤ 26, ≤ 16 a sentence)"]),                     # no other slide tells it: it is essential here
    ("Deposits of ₹1.76 lakh crore mature this week.", TOLD),                                 # the figure is the sentence
    ("The price is above the previous high of ₹176.", TOLD),                                  # another figure
])
def test_an_essential_figure_stays(dek, faults):
    s = {"dek": dek}
    slide_build.drop_told(s, lambda: faults)
    assert s["dek"] == dek


def test_a_cut_that_opens_another_fault_is_undone():
    s = {"dek": DEK}
    assert not slide_build.drop_told(s, lambda: TOLD if "1.76" in s["dek"] else ["the dek compares with nothing"])
    assert s["dek"] == DEK


def test_an_awning_may_sway_for_nothing():
    assert soft_motion.kind("The giant striped awning swells gently upward with the breeze and settles back where it hangs.")[0] == "sway"
