import json
from pathlib import Path

import pytest

import art_direction as D
import post_budget

ROOT = Path(__file__).resolve().parents[1]
SWITCHES = (D.APPROACHES, D.INNER, D.PLACE, D.ATTRIBUTION)
ORDER = {"medium": "Photograph", "view": "eye level", "shows": "a gold bangle on a table", "relations": ["one single bangle"], "visible": ["the bangle"], "never": [{"implies": "sold", "so": "the bangle lies whole"}]}
COLOR = {"accent": "#8C1546", "counter": "#0F6E5C", "ground": "#F3E9D8"}


def reply(a="reference", c="direction"):
    block = {"label": {"text": "26 December", "x": 60, "y": 150, "size": 28}, "claim": {"lines": ["Gold"], "x": 60, "y": 200, "w": 900, "size": 96}}
    return {"color": dict(COLOR), "cover_spec": {"options": [
        {"id": "a", "approach": a, "art": {"order": dict(ORDER), "ref": ["studio/artwork/bm-x/01.jpg"]}, **block},
        {"id": "c", "approach": c, "art": {"order": dict(ORDER), "ref": ["studio/artwork/bm-y/01.jpg"]}, **block}]}}


def test_every_switch_is_off_and_no_saved_post_is_named():
    econ = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]["economics"]["budget"]
    for s in SWITCHES:
        assert econ["phases"][s].startswith("off ") and s not in econ["phase_slugs"]
        assert not post_budget.phase_on(s, "evening-2026-12-26-v2")


def test_off_nothing_new_is_reached(monkeypatch):
    """each hook asks its switch first: with every switch off no new function runs"""
    import cover_build
    import creative_director
    import slide_build
    for name in ("brief", "answer", "keep", "prepare", "pages", "settle"):
        monkeypatch.setattr(D, name, lambda *a, **k: pytest.fail("reached with the switch off"))
    slug = "evening-2026-12-26-v2"
    if (ROOT / "studio/carousels" / slug / "carousel.json").is_file():
        creative_director.brief(slug)
    assert cover_build.show(f"{slug}-cover") is cover_build.page and not cover_build.calm_places(slug)
    s = {"art": "A picture of a scale"}
    assert slide_build.order(slug, 4, s, [])[2] == slide_build.WIDE


def test_the_three_approaches_become_prompts():
    r = reply("hybrid", "direction")
    D.answer(r, "x")
    a, c = r["cover_spec"]["options"]
    assert a["art"]["prompt"].startswith("Borrow only the materials") and a["art"]["ref"]
    assert not c["art"]["ref"] and "one single bangle" in c["art"]["prompt"]
    r = reply("reference", "hybrid")
    D.answer(r, "x")
    assert r["cover_spec"]["options"][0]["art"]["prompt"].startswith("Take the arrangement") and r["cover_spec"]["options"][1]["art"]["ref"]


def test_two_options_never_share_an_approach():
    r = reply("hybrid", "hybrid")
    done = D.answer(r, "x")
    assert [o["approach"] for o in r["cover_spec"]["options"]] == ["hybrid", "direction"] and any("→" in x for x in done)


def test_an_answer_without_orders_is_left_as_it_is():
    old = {"cover_spec": {"options": [{"id": "a", "art": {"prompt": "x"}}]}}
    was = json.dumps(old)
    assert D.answer(old, "x") == [] and json.dumps(old) == was


def test_a_changed_brief_keeps_todays_brief(capsys):
    assert D.brief("no-such-post", "another brief", ["sheet.jpg"]) == ("another brief", ["sheet.jpg"])


def test_the_new_brief_is_one_call_and_offers_only_sizes_the_gate_takes(tmp_path):
    import creative_director
    slug = "evening-2026-12-26-v2"
    if not (ROOT / "studio/carousels" / slug / "carousel.json").is_file():
        pytest.skip("the saved post is not here")
    text, sheets = creative_director.brief(slug)
    new, seen = D.brief(slug, text, sheets, out=tmp_path)
    assert new != text and len(seen) == len(sheets) and "80 to 96" not in new
    assert all(x in new for x in ('"reference"', '"direction"', '"hybrid"', '"never"', '"orders"', "should FEEL", "· feels "))
    assert len(new) < len(text) * 1.25


def test_no_new_model_call_or_purchase_is_written_in_the_new_files():
    for f in ("art_direction", "artwork_brief", "artwork_shortlist", "artwork_tone", "attribution", "cover_place", "inner_slides", "picture_limits", "picture_orders"):
        t = (ROOT / "engine" / f"{f}.py").read_text()
        assert not any(x in t for x in ("request_image(", "roles.sock", "urlopen", "requests.", "cd.call(", "subprocess")), f


def test_what_a_drawing_prints_becomes_the_slides_own_words():
    page = '<p>Head</p><div data-inner="STEPS"><b>1</b><span>Open on\n December 28</span></div><div class="cz-text"><p>Body</p></div>'
    assert D.drawn_words(page) == ["1", "Open on December 28"] and D.drawn_words("<p>Head</p>") == []


def test_a_story_led_cover_may_say_no_picture_helped_only_when_switched_on(monkeypatch):
    import carousel
    monkeypatch.setattr(carousel, "artwork_share", lambda *a: (1.0, False, []))
    aw = {"offered": ["bm-1"], "chose": None, "why": "none of the saved pictures helps to tell this story at all", "taste": {}}
    slides = lambda **k: [{"coverTest": {"artwork": aw, **k}}]  # noqa: E731
    said = lambda s: [p for p in carousel.artwork_problems("x-2099-01-01", s) if "taste" in p]  # noqa: E731
    monkeypatch.setattr(D, "on", lambda phase, slug: False)
    assert said(slides(approach="direction"))
    monkeypatch.setattr(D, "on", lambda phase, slug: True)
    assert not said(slides(approach="direction")) and said(slides(approach="hybrid")) and said(slides())
