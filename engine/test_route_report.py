"""what really makes each stage of a post (engine/route_report.py): the same switches the build reads, no model calls"""
import json
from datetime import datetime
from pathlib import Path

import market_gate
import produce
import route_report

ROOT = Path(__file__).resolve().parents[1]


def on(monkeypatch, path):
    monkeypatch.setattr(produce, "controller_on", lambda s: path == "code")
    monkeypatch.setattr(produce, "words_first", lambda s: path == "words")


def test_code_path_names_a_maker_and_a_bound_for_every_stage(monkeypatch):
    on(monkeypatch, "code")
    monkeypatch.setattr(route_report, "missing", lambda s: [])
    r = route_report.report("premarket-2099-01-05")
    assert [x["stage"] for x in r["stages"]] == [s.name for s in produce.STAGES]
    assert not any(x["maker"] == route_report.LOOP for x in r["stages"]) and r["problems"] == []
    by = {x["stage"]: x for x in r["stages"]}
    assert (by["pick"]["maker"], by["pick"]["max_calls"]) == ("Python", 0)          # a cover choice needs no model
    assert by["review"]["max_calls"] == 1 and r["max_model_calls"] == sum(x["max_calls"] for x in r["stages"])


def test_old_paths_are_named_stage_by_stage(monkeypatch):
    on(monkeypatch, "words")
    r = route_report.report("premarket-2099-01-05")
    assert {x["stage"] for x in r["stages"] if x["code"]} == set(route_report.WORDS)
    assert r["problems"][0].endswith("creative, layout, options, pick, art, render, loop, review, certify, done")
    on(monkeypatch, "planner")
    assert route_report.report("premarket-2099-01-05")["problems"][0].startswith("17 of 17")


def test_a_controller_post_missing_a_switch_is_a_problem(monkeypatch):
    on(monkeypatch, "code")
    assert any("editorial_coordinator" in p for p in route_report.report("premarket-2099-01-05")["problems"])


def test_next_edition_skips_weekends_and_keeps_today_in_the_morning():
    at = lambda *a: datetime(*a, tzinfo=market_gate.IST)  # noqa: E731
    assert route_report.next_premarket(at(2026, 12, 23, 18, 0)) == "premarket-2026-12-24"
    assert route_report.next_premarket(at(2026, 12, 24, 7, 40)) == "premarket-2026-12-24"
    assert route_report.next_premarket(at(2026, 12, 26, 9, 0)) == "premarket-2026-12-28"


def test_words_list_matches_what_the_build_runs_before_the_planner():
    names = [s.name for s in produce.STAGES]
    assert tuple(names[:names.index("copy") + 1]) == route_report.WORDS
    assert 'produce.py run "$SLUG" copy' in (ROOT / "engine/planner_studio_run.sh").read_text()


def test_every_premarket_post_on_the_controller_has_the_switches_its_stages_need():
    """a slug added to one list and forgotten in another changes the maker of a stage without a word"""
    for slug in json.loads((ROOT / "studio/model-routing.json").read_text())["controller"]["trial_slugs"]:
        if slug.startswith("premarket-"):
            assert (slug, route_report.missing(slug)) == (slug, [])
