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


def test_a_verb_never_loses_its_figure():
    """test 43, slide 4: "November inflation reached of prices measured a year earlier" (E-254)"""
    s = lambda t: {"heading": "November inflation hits 6.17%", "dek": "", "block": "para", "copy": [t]}
    a = s("November inflation reached 6.17% of prices measured a year earlier, above the band for a second month.")
    slide_build.heading_echo(a)
    assert a["copy"] == ["November inflation was above the band for a second month."]
    a = s("November inflation rose 6.17% from a year earlier, above the band for a second month.")
    slide_build.heading_echo(a)
    assert a["copy"] == ["November inflation was above the band for a second month."]
    for t in ("November inflation reached 6.17%, the RBI said on Friday.", "Prices hit 6.17% for a second month in a row."):
        b = s(t)
        slide_build.heading_echo(b)
        assert b["copy"] == [t]


def test_a_list_one_word_over_is_said_tighter(monkeypatch):
    monkeypatch.setattr(slide_build, "copy_limit", lambda s: 18)
    s = {"block": "bullets", "bullets": ["Dollar rally slowed ahead of inflation data.", "Gold rose after a weekly loss.", "Gold is down 15% since the year began."]}
    assert slide_build.shorten({"slides": [s]}, 1, lambda: [])
    assert s["bullets"] == ["Dollar rally slowed before inflation data.", "Gold rose after a weekly loss.", "Gold is down 15% this year."]
    assert slide_build.tight("Reliance is ahead of its rivals.") == "Reliance is ahead of its rivals."


def test_inflation_is_a_rate_and_needs_no_of():
    import carousel
    import clear_copy
    assert not carousel.english_problems({"type": "slide", "slot": "explainer"}, ["Retail inflation accelerated to 6.17% in November."])
    assert clear_copy.PERIOD.search("Gold has lost about 15% this year.")


def test_a_saved_sentence_without_its_figure_is_written_again():
    """test 44 asked for the slide words again and got test 43's broken sentence back: the redo found the slide finished (E-255)"""
    s = {"heading": "November inflation hits 6.17%", "block": "para", "copy": ["November inflation reached of prices measured a year earlier."]}
    assert any("a figure is missing" in p for p in slide_build.problems(4, s, None, None, {}, []))
    for t in ("Gold rose at the open, one of its best days.", "The cost of living rose 6.17% in November.", "Shares closed at ₹279 on Monday."):
        assert not any("a figure is missing" in p for p in slide_build.problems(4, {**s, "copy": [t]}, None, None, {}, []))


def test_the_first_request_names_the_figures_the_heading_prints():
    s = {"lockedCopy": {"heading": "Patanjali Foods pauses its ₹965 crore buyback", "dek": "Shares fell 5.34% on 22 December 2026 to ₹1,294.60."}}
    assert slide_build.on_top(s) == ["₹965 crore", "5.34%", "₹1,294.60"]
    spec = {"slides": [{}, {**s, "heading": "x", "slot": "data", "block": "para"}]}
    assert "heading_and_dek_print_these_never_in_this_body" in slide_build.request(spec, [2], {}, [], {})


def test_a_row_with_a_size_and_no_figure_is_refused():
    row = lambda v: slide_build.problems(2, {"block": "rows", "rows": [{"name": "Index trackers", "value": v}]}, None, None, {}, [])  # noqa: E731
    assert any("size without its figure" in p for p in row("large estimated"))
    assert not any("size without its figure" in p for p in [*row("$320 million"), *row("Small retail shareholders"), *row("Strong quarter for exports")])
