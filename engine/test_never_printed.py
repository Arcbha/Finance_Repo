"""A line two looks could not follow, still printed though the review wrote it anew, buys no third look (E-570). Nothing paid."""
import json

import post_state
from test_post_state import case, draw  # noqa: F401 (fixture)
from test_recheck import GOOD, SLUG, post, run  # noqa: F401 (fixture)

TABLE = [{"name": "Engine source", "value": "Cummins", "change": "Power source"}, {"name": "Power ratings", "value": "5 kVA to the top rating"}]
CLEAN = [{"name": "Engine source", "value": "Cummins"}, {"name": "Power ratings", "value": "5 kVA to the top rating"}]


def look(line="Cummins Power source", rows=CLEAN):
    """one of the three looks at slide 2 of midday-2026-12-26-v6: its question, and the table it wrote"""
    return {**GOOD, "score": 3, "confusions": [{"slide": 2, "line": line, "why": "a stray label"}],
            "desk": {**GOOD["desk"], "verdict": "PASS", "fixes": [], "clearer": [{"slide": 2, "set": {"body": rows}}]}}


def printed(case, rows, dek="Generators for homes"):
    f = case.d / "carousel.json"
    spec = json.loads(f.read_text())
    spec["slides"][1] = {"type": "clip", "block": "rows", "heading": "Jakson makes generators", "dek": dek, "rows": rows}
    f.write_text(json.dumps(spec))
    draw(case, 2, json.dumps([rows, dek]).encode())


def again(case, answer, rows=TABLE, dek="One"):
    printed(case, rows, dek)
    case.answer = answer
    return run()


def test_jaksons_third_look_is_held_and_names_the_line(case):
    again(case, look())
    again(case, look(), dek="Two")
    assert len(case.full) == 1 and len(case.sent) == 1
    again(case, look(), dek="Three")
    got = post_state.decide(SLUG)
    assert got["action"] == "hold" and "Cummins Power source" in got["why"] and "slide 2" in got["why"]
    assert len(case.sent) == 1


def test_it_is_looked_at_again_once_the_words_are_printed(case):
    again(case, look())
    again(case, look(), dek="Two")
    assert again(case, GOOD, rows=CLEAN, dek="Three") == 0 and len(case.sent) == 2


def test_a_line_asked_about_once_may_be_answered_beside_it(case):
    again(case, look())
    assert again(case, GOOD, dek="Two") == 0 and len(case.sent) == 1


def test_a_line_the_review_itself_keeps_is_no_reason(case):
    keeps = look("5 kVA to the top rating")
    again(case, keeps, rows=CLEAN)
    again(case, keeps, rows=CLEAN, dek="Two")
    again(case, GOOD, rows=CLEAN, dek="Three")
    assert len(case.sent) == 2


def test_a_question_carried_over_from_a_slide_not_shown_counts_once(case):
    again(case, look())
    draw(case, 5, b"new five")
    case.answer = GOOD
    run()
    assert len(case.sent) == 1 and [c["slide"] for c in post_state.read(case.d / "cold-read.json")["confusions"]] == [2]
    assert [x["asked"] for x in post_state.read(case.d / ".post-state.json")["looks"]] == [[[2, "Cummins Power source"]], []]
    printed(case, TABLE, "Two")
    assert post_state.decide(SLUG)["action"] == "changed"


def test_a_look_recorded_before_this_rule_holds_nothing(case):
    again(case, look())
    again(case, look(), dek="Two")
    f = case.d / ".post-state.json"
    state = json.loads(f.read_text())
    for x in state["looks"]:
        x.pop("asked")
    f.write_text(json.dumps(state))
    printed(case, TABLE, "Three")
    assert post_state.decide(SLUG)["action"] == "changed"
