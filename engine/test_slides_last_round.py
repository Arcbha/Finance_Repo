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
        n: ["too long"] for n in nums if sb.visible_words(sp["slides"][n - 1]) > sb.copy_limit(sp["slides"][n - 1])
        or not sp["slides"][n - 1].get("bullets")})
    return tmp_path


def run(answers):
    asked = []

    def ask(msg):
        asked.append(msg)
        return answers[len(asked) - 1], {}
    return sb.plan("post", ask_fn=ask), asked


def test_a_long_slide_gets_its_exact_length(post):
    longer = [{"3": {"bullets": [f"{w} {x}" for x in LONG]}} for w in ("Now", "Still", "Yet")]
    code, asked = run([{"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": LONG}}, *longer[:2], {"3": {"bullets": SHORT}}])
    assert code == 0 and len(asked) == 4
    assert "exactly 3 bullets, each at most" in asked[3] and "exactly 3 bullets, each at most" not in asked[2]


def test_the_finished_slides_stay_and_only_the_open_one_is_asked_next_time(post):
    first = {"2": {**BODY, "bullets": SHORT}, "3": {**BODY, "bullets": LONG}}
    code, asked = run([first, {"3": {"bullets": LONG}}])                 # the same answer twice: no third call
    sl = json.loads((post / "carousel.json").read_text())["slides"]
    assert code == 3 and len(asked) == 2 and sl[1]["bullets"] == SHORT and "bullets" not in sl[2]
    code, asked = run([{"3": {**BODY, "bullets": SHORT}}])
    assert code == 0 and '"n": 2' not in asked[0]
