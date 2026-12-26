"""E-505: a list of two passes no words check, because the render refuses it after the pictures are paid for."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slide_build  # noqa: E402

GOLD = {"block": "numbered", "heading": "February gold futures recover", "dek": "The bounce gave gold investors some relief.",
        "items": ["February gold rose 1.61% to ₹1,26,400 per 10 grams.", "Gold jumped ₹1,997 on the day."]}
PLAN = {"block": "numbered", "items": ["Previous session: down 2.16% vs previous close", "February contract up ₹1,997", "₹1,26,400 per 10 grams"]}


def fresh():
    return {**GOLD, "items": list(GOLD["items"])}


def test_two_or_six_are_refused_and_three_to_five_pass():
    assert "2 items" in slide_build.list_count(GOLD)[0]
    assert slide_build.list_count({"block": "bullets", "bullets": list("abcdef")})
    for n in (3, 4, 5):
        assert not slide_build.list_count({"block": "bullets", "bullets": list("abcde")[:n]})


def test_other_blocks_are_not_counted():
    assert not slide_build.list_count({"block": "para", "copy": ["one line"]})
    assert not slide_build.list_count({"block": "rows", "rows": [{"name": "a", "value": "1"}]})
    assert not slide_build.list_count({"block": "numbered"})


def test_the_plans_untold_line_completes_the_list():
    s = fresh()
    assert slide_build.fill_list(s, PLAN, lambda: slide_build.list_count(s)) == [PLAN["items"][0]]
    assert s["items"] == [*GOLD["items"], PLAN["items"][0]]


def test_nothing_told_twice_and_nothing_kept_that_fails():
    s = fresh()
    assert slide_build.fill_list(s, {**PLAN, "items": PLAN["items"][1:]}, lambda: slide_build.list_count(s)) == [] and s["items"] == GOLD["items"]
    assert slide_build.fill_list(s, PLAN, lambda: ["another fault"]) == [] and s["items"] == GOLD["items"]
    assert slide_build.fill_list(s, {"block": "rows", "rows": []}, lambda: []) == []


def test_the_words_stage_reads_the_same_count(monkeypatch):
    monkeypatch.setattr(slide_build, "problems", lambda *a: [])
    spec = {"slug": "x", "slides": [{"type": "cover"}, fresh(), fresh(), {"type": "end"}]}
    assert any("2 items" in x for x in slide_build.own_checks(spec, [2], {}, set()).get(2, []))
    assert not any("2 items" in x for x in slide_build.own_checks(spec, [3], {}, set()).get(3, []))          # the closing slide is the render's exception too
