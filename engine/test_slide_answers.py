"""a paid answer is read however it is wrapped (E-251)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slide_build  # noqa: E402

TWO, FOUR = {"copy": ["Oil fell."]}, {"kicker": "Gold prices"}


def test_every_wrapping_gives_the_same_slides():
    for text in (json.dumps({"slides": {"2": TWO, "4": FOUR}}), json.dumps({"2": TWO, "4": FOUR}), json.dumps({"slides": [{"n": 2, **TWO}, {"n": 4, **FOUR}]}),
                 json.dumps([{"n": 2, **TWO}, {"n": 4, **FOUR}]), "```json\n" + json.dumps({"slide_2": TWO, "slide 4": FOUR}) + "\n```",
                 json.dumps({"slides": {"2": TWO}}) + "\n" + json.dumps({"slides": {"4": FOUR}}), f'{json.dumps({"n": 2, **TWO})}\n{json.dumps({"n": 4, **FOUR})}'):
        assert slide_build.slides_in(text) == {"2": TWO, "4": FOUR}, text


def test_a_broken_answer_keeps_what_is_whole_or_says_what_it_was(monkeypatch):
    import flash_agent
    assert slide_build.slides_in('{"slides": {"2": {"rows": [{"name": "A", "value": "1"}], "copy": ') == {}
    assert slide_build.slides_in(json.dumps({"slides": {"2": TWO, "4": FOUR}})[:-6]) == {"2": TWO}
    monkeypatch.setattr(flash_agent, "call", lambda *a, **k: {"content": [{"type": "text", "text": "I cannot do that."}], "usage": {"output_tokens": 5}})
    got, u = slide_build.ask("…")
    assert got == {} and u["unreadable"] == "I cannot do that."


def test_the_correction_names_the_shape_it_wants():
    want = slide_build.fix_request({"slides": [{}] * 5}, [2, 4], [], [{"n": 2}, {"n": 4}], "", False)
    assert want.endswith('{"slides": {"2": {…}, "4": {…}}}')


def test_a_move_in_points_and_percent_says_what_moved():
    import carousel
    s = {"type": "slide", "slot": "explainer"}
    for t in ("The Nasdaq Composite gained 58.08 points, or 0.24% from its previous close, to 24,804.06.", "The index fell 120 points (0.5%) on Wednesday.",
              "The Nifty ended 0.24% above its previous close.", "The stock dropped as much as 5.34% to that low. By 10:36 AM it was 1.45% lower."):
        assert not carousel.english_problems(s, [t]), t
    for t in ("The company now has 17% in hand today.", "The board approved ₹3, or 30% this year."):
        assert any("% of what" in b for b in carousel.english_problems(s, [t])), t


def test_paid_up_capital_is_no_move():
    import clear_copy
    assert not clear_copy.MOVE.search("The size equals 9.98% of paid-up equity capital and free reserves.")
    assert clear_copy.MOVE.search("The stock is up 3%.")
