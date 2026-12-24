"""one slide four words too long threw five good ones away (premarket-2026-12-23, run 4, E-153)"""
import json

import pytest

import clear_copy
import slide_build as sb

BODY = {"kicker": "Oil rises", "art": "a tanker at sea", "picture": {"subject": "a tanker", "kind": "literal", "why": "oil moves by sea"}}
LONG = ["Oil costs more for every refiner in the country this very week again and again and again and again."] * 3
SHORT = ["Oil costs more.", "Fuel may follow.", "Watch pump prices."]


@pytest.fixture
def post(tmp_path, monkeypatch):
    slide = lambda n, layout: {"type": "clip", "component": f"BODY {n}", "block": "bullets", "layout": layout, "cite": "F01",  # noqa: E731
                               "heading": f"Oil climbs again, part {n}", "dek": "Fuel costs move with it."}
    spec = {"plannedBy": "editorial-coordinator", "slides": [{"type": "cover", "layout": "full-bleed-caption"}, slide(1, "stack-bottom"),
                                                             slide(2, "split-vertical"), {"type": "end", "layout": "centered-poster"}]}
    (tmp_path / "carousel.json").write_text(json.dumps(spec))
    (tmp_path / "facts.json").write_text(json.dumps({"facts": [{"id": "F01", "text": "Oil climbed.", "status": "OK"}]}))
    monkeypatch.setattr(sb, "folder", lambda slug: tmp_path)
    monkeypatch.setattr(clear_copy, "on", lambda slug: False)
    monkeypatch.setattr(sb, "check_all", lambda sp, nums, pack, allowed: {
        n: ["40 words on the slide"] for n in nums if sb.visible_words(sp["slides"][n - 1]) > sb.copy_limit(sp["slides"][n - 1])
        or not sp["slides"][n - 1].get("bullets")})
    return tmp_path


def run(answers):
    asked = []

    def ask(msg):
        asked.append(msg)
        return answers[len(asked) - 1], {}
    return sb.plan("post", ask_fn=ask), asked


def test_a_long_slide_gets_its_exact_length(post):
    longer = {"3": {"bullets": [f"Now {x}" for x in LONG]}}
    code, asked = run([{"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": LONG}}, longer, {"3": {"bullets": SHORT}}])
    assert code == 0 and len(asked) == 3
    assert "exactly 3 bullets, each at most" in asked[1] and "exactly 3 bullets, each at most" not in asked[0]


def test_a_post_asks_for_its_words_three_times_at_most(post):
    """five requests a post is the target for facts, words and repairs together (Archit's plan of 2026-12-24, step 6)"""
    code, asked = run([{"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": LONG}},
                       *({"3": {"bullets": [f"{w} {x}" for x in LONG]}} for w in ("Now", "Still", "Yet"))])
    assert code == 3 and len(asked) == 3


def test_a_correction_carries_no_picture_and_no_first_brief(post):
    code, asked = run([{"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": LONG}}, {"3": {"bullets": SHORT}}])
    assert code == 0 and "a tanker" not in asked[1] and "Allowed layouts" not in asked[1] and len(asked[1]) < 0.8 * len(asked[0])


def test_a_list_loses_its_brackets_before_a_call_is_made(post):
    """"Brent (the world oil price)" was explained on slide 2 already; slide 7 stood one word over"""
    long = ["Oil (what a refiner buys by the barrel) costs more.", "Fuel may follow.", "Watch pump prices."]
    sl = json.loads((post / "carousel.json").read_text())["slides"][2]
    limit = sb.visible_words({**sl, "bullets": long}) - 3
    sb.copy_limit, had = (lambda s: limit), sb.copy_limit
    try:
        code, asked = run([{"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": long}}])
    finally:
        sb.copy_limit = had
    assert code == 0 and len(asked) == 1
    assert json.loads((post / "carousel.json").read_text())["slides"][2]["bullets"][0] == "Oil costs more."


def test_the_finished_slides_stay_and_only_the_open_one_is_asked_next_time(post):
    first = {"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": LONG}}
    code, asked = run([first, {"3": {"bullets": LONG}}])                 # the same answer twice: no third call
    sl = json.loads((post / "carousel.json").read_text())["slides"]
    assert code == 3 and len(asked) == 2 and sl[1]["bullets"] == SHORT and "bullets" not in sl[2]
    code, asked = run([{"3": {**BODY, "bullets": SHORT}}])
    assert code == 0 and '"n": 2' not in asked[0]


@pytest.mark.parametrize("line, want", [
    ("Transport firms burn more fuel this week, which their owners feel first.", "Transport firms burn more fuel this week."),
    ("Gold fell on Thursday in London, as the dollar rose 0.4%.", None), ("Oil makers earn more every week now, while demand may fall.", None),
    ("Oil fell, as demand eased.", None),
])
def test_only_a_side_clause_without_a_figure_or_a_limit_goes(line, want):
    assert sb.without_tail(line) == (want or line)


def test_a_finished_slide_a_new_one_refuses_is_written_again(post, monkeypatch):
    """test 33 (premarket-2026-12-17-v2, E-224): slide 6 was written and passed, but the rule that reads two slides (E-219) now
    refused slide 4, written in the run before; the whole-post run checked only slide 6 and the copy stage stopped the build"""
    spec = json.loads((post / "carousel.json").read_text())
    spec["slides"][1].update(BODY, bullets=["Oil hit $91 today.", "Fuel may follow.", "Watch pump prices."], builtBy="slide_build")
    (post / "carousel.json").write_text(json.dumps(spec))
    monkeypatch.setattr(sb, "check_all", lambda sp, nums, pack, allowed: {
        n: ["$91 is in the closing slide's headline: leave it out of this slide's body"] for n in nums
        if n == 2 and "$91" in " ".join(sp["slides"][1].get("bullets") or [])})
    code, asked = run([{"3": {**BODY, "bullets": SHORT}}, {"2": {"bullets": SHORT}}])
    sl = json.loads((post / "carousel.json").read_text())["slides"]
    assert code == 0 and len(asked) == 2 and sl[1]["bullets"] == SHORT and sl[2]["bullets"] == SHORT


def test_a_good_table_of_the_plan_beats_three_bad_ones(post, monkeypatch):
    """tests 35 and 36 (evening-2026-12-21-v3) stopped on slide 6 while the plan's own table passed every check (E-260)"""
    f = post / "carousel.json"
    spec = json.loads(f.read_text())
    good = [{"name": "AE Group", "value": "Above 30%"}, {"name": "Belrise Industries", "value": "13.5%"}]
    spec["slides"][2] = {**{k: v for k, v in spec["slides"][2].items()}, "block": "rows", "rows": good, "lockedCopy": {"heading": "Oil climbs again, part 2"}}
    f.write_text(json.dumps(spec))
    monkeypatch.setattr(sb, "check_all", lambda sp, nums, pack, allowed: {
        n: ["figure(s) ['2022'] are not in this slide's fact rows"] if "2022" in json.dumps(sp["slides"][n - 1]) else ["no art prompt"]
        for n in nums if "2022" in json.dumps(sp["slides"][n - 1]) or not sp["slides"][n - 1].get("art")})
    row = lambda x: {"rows": [{"name": "Since", "value": f"{x} 2022"}, {"name": "Then", "value": "more"}]}  # noqa: E731
    code, asked = run([{"2": {**BODY, "bullets": SHORT}, "3": {**BODY, **row("from")}}, {"3": row("after")}, {"3": row("in")}])
    left = json.loads(f.read_text())["slides"][2]
    assert code == 0 and left["rows"] == good and left["art"]


def test_a_quarter_is_no_figure():
    """"Q2 margin" under a fact that says "in the second quarter" (test 36, E-260)"""
    spec = {"slides": [{}, {"fact": "F06 | a margin of 13.5% in the second quarter", "rows": [{"name": "Belrise Industries, Q2 margin", "value": "13.5%"}]}, {}]}
    sb.plain_terms("midday-2026-01-01", spec, {}, [])
    assert spec["slides"][1]["rows"][0]["name"] == "Belrise Industries, second-quarter profit margin"


def test_an_index_name_is_no_figure():
    s = {"type": "clip", "cite": "F01", "heading": "Nifty 50 firms lead", "dek": "Oil rose 7%.", "copy": ["x"]}
    said = " ".join(sb.problems(2, s, None, None, {"F01": {"id": "F01", "text": "Oil rose."}}, []))
    assert "figure(s) ['7']" in said


def test_an_index_level_keeps_all_its_digits():
    """"Sensex 83,165.62" was read as the index "Sensex 83" and the figure 165.62: no post-market slide 2 could pass (E-261)"""
    from editorial_coordinator import INDEX_NAME
    bare = lambda x: INDEX_NAME.sub(r"\1", x)  # noqa: E731
    assert bare("Sensex 83,165.62") == "Sensex 83,165.62" and bare("Bank Nifty 62,923.50") == "Bank Nifty 62,923.50"
    assert bare("Nifty 50 25,553.70") == "Nifty 25,553.70" and bare("It fell on Nifty 50.") == "It fell on Nifty."
