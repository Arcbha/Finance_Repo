"""E-619: what the first complete automated carousel (evening-2026-12-29-v2) let through, each held by its own switch"""
import json

import numpy as np
import pytest
from PIL import Image

import art_direction as ad
import picture_orders as orders
import still_cover


def test_a_count_above_six_is_named():
    o = {"relations": ["exactly twelve bowls stand in a row", "the ship is three times as long as the cart"], "visible": ["six sacks", "a 45 degree slope", "8 percent"]}
    assert orders.uncountable(o) == ["exactly twelve bowls stand in a row"]


@pytest.mark.parametrize("scene", ["a man weighs sacks in a warehouse", "a quiet godown at dusk", "rice in a mill floor", "a container port at night"])
def test_places_that_stand_for_any_story(scene):
    assert ad.GENERIC.search(scene)


def test_a_thing_is_not_a_place():
    assert not ad.GENERIC.search("a single runway light left on in tall grass")


def test_the_review_is_told_what_each_picture_had_to_show(tmp_path, monkeypatch):
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    d = tmp_path / "studio/carousels/s"
    d.mkdir(parents=True)
    (d / "cover-strategy.md").write_text("Slide 3 …\nCHECK slide 4: is the forecast Crisil's?\n")
    order = orders.tidy({"slide": 2, "approach": "direction", "medium": "photo", "view": "side", "shows": "a cart", "relations": ["the cart is half as high as the ship"],
                         "visible": ["the whole cart"], "never": ["a loss"], "teaches": "costs rise", "at": "upper"})
    order = order[0] if isinstance(order, tuple) else order
    told = "\n".join(ad.review_notes("s", {"slides": [{}, {"pictureOrder": order}, {"pictureOrder": order, "drawn": "SCALE"}]}))
    assert "slide 2" in told and "half as high" in told and "slide 3" not in told and "CHECK slide 4" in told and "at most 2" in told
    monkeypatch.setattr(ad, "on", lambda name, slug: False)
    assert ad.review_notes("s", {"slides": [{}, {"pictureOrder": order}]}) == []


def settled(plate):
    return {"id": "c", "label": {"text": "x", "x": 60, "y": 150, "size": 28}, "art": {"prompt": "a price tag"},
            "claim": {"lines": ["One long claim", "in two lines"], "x": 60, "y": 216, "w": 972, "size": 118, **({"plate": "near"} if plate else {})},
            "dek": {"lines": ["a line"], "x": 60, "y": 1190, "w": 972, "size": 44}}


@pytest.mark.parametrize("clears", [True, False])
def test_one_more_cover_and_the_better_one_is_kept(tmp_path, monkeypatch, clears):
    rng = np.random.default_rng(1)
    noise = rng.integers(0, 255, (1350, 1080, 3), dtype=np.uint8)
    Image.fromarray(noise).save(tmp_path / "one.png")
    second = noise.copy()
    if clears:
        second[:700] = 200
    Image.fromarray(second).save(tmp_path / "two.png")
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    asked, bought = settled(False), []

    def buy(slug, o):
        bought.append(o)
        return "two.png"

    def set_down(o, path, color, slug):
        if not clears:
            o["claim"]["plate"] = "near"
        return []

    o = settled(True)
    got = ad.clear_cover("s", asked, o, "one.png", {}, buy, set_down)
    assert len(bought) == 1 and "upper" in bought[0]["art"]["prompt"] and bought[0]["art"]["prompt"].endswith("a price tag")
    assert (got is not None) == clears and (o["claim"].get("plate") is None) == clears and o["art"]["prompt"] == "a price tag"


def test_no_second_cover_when_the_words_stand_clear(tmp_path):
    assert ad.clear_cover("s", settled(False), settled(False), "none.png", {}, None, None) is None


def test_no_film_under_a_box(tmp_path):
    page = '<div class="hl" data-bleed style="left:42px;color:#111;%s">'
    (tmp_path / "poster.html").write_text(page % "background:#F6B8CE;")
    assert still_cover.boxed(tmp_path) == "headline"
    (tmp_path / "poster.html").write_text(page % "")
    assert still_cover.boxed(tmp_path) == ""
    (tmp_path / "poster.html").write_text(page % "background:#F6B8CE;")
    (tmp_path / "assets/seedance").mkdir(parents=True)
    (tmp_path / "assets/seedance/loop.mp4").write_bytes(b"x")
    assert still_cover.boxed(tmp_path) == ""
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{}], "editorOverrides": {"stillCover": still_cover.UNFILMED}}))
    assert "box over its picture" in still_cover.issue(tmp_path)


# ---------------------------------------------------------------- E-620: the first overnight build
def test_the_day_it_was_said(tmp_path):
    import said_on
    art = "# T\n2026-12-29T10:31:38+05:30\n\nThe minister informed the Rajya Sabha on Monday that ₹700 crore was spent.\n"
    printed, spoke = said_on.day_said(art)
    assert (printed.day, spoke.day) == (29, 28)
    assert said_on.right("The ministry told Parliament on 29 December 2026. Bids close on 29 December.", printed, spoke) == "The ministry told Parliament on 28 December 2026. Bids close on 29 December."
    assert said_on.day_said(art.replace("Monday", "Tuesday")) is None                   # the same day: nothing to put right
    assert said_on.day_said(art + "He said on Sunday that more is coming.\n") is None     # two days: a guess
    d = tmp_path / "studio/carousels/s"
    (d / "sources").mkdir(parents=True)
    (d / "sources/S01.md").write_text(art)
    (d / "facts.json").write_text(json.dumps({"facts": [{"text": "The ministry said on 29 December 2026 that 18 stand idle."}]}))
    import hashlib
    (d / ".produce-plan.json").write_text(hashlib.sha256((d / "facts.json").read_bytes()).hexdigest())
    assert said_on.settle("s", root=tmp_path) and "28 December" in (d / "facts.json").read_text()
    assert (d / ".produce-plan.json").read_text() == hashlib.sha256((d / "facts.json").read_bytes()).hexdigest()


def test_a_repair_on_the_wrong_step_is_set_on_the_right_one():
    o = {"id": "c", "claim": {"size": 100}, "dek": {"size": 40}, "label": {"size": 28}}
    assert len(ad.on_ladder(o)) == 2 and (o["claim"]["size"], o["dek"]["size"]) == (96, 44)
    o = {"id": "a", "claim": {"size": 124}}
    assert ad.on_ladder(o) == [] and o["claim"]["size"] == 124


def test_colours_go_out_under_their_own_names():
    assert orders.hue("#F1C6DD") == "very pale pink" and orders.hue("#D6E24A") == "lime" and orders.hue("#8C1546").endswith("crimson")
    color = {"roles": {"orchid": {"hex": "#F1C6DD", "role": "cover a field: sky"}, "mauve": {"hex": "#D9CDEB", "role": "cover c field: hazy sky"}}}
    assert orders.own_ground(color, "c") == "#D9CDEB" and orders.own_ground(color, "b") is None


def test_the_review_is_told_of_the_desks_own_words(tmp_path, monkeypatch):
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    d = tmp_path / "studio/carousels/s"
    d.mkdir(parents=True)
    (d / "facts.json").write_text(json.dumps({"facts": [{"status": "OK", "who": "Indian retail investors tracking regional aviation", "text": "18 airports do not currently have flights"}]}))
    told = "\n".join(ad.review_notes("s", {"slides": [{"dek": "Indian retail investors tracking regional aviation can count."}, {"copy": ["Airlines have yet to start flights."]}, {"copy": ["None has flights now."]}]}))
    assert "slide 1 prints" in told and "slide 2 says" in told and "slide 3" not in told


def test_a_part_of_a_whole_can_be_drawn_and_never_swapped():
    import inner_slides
    f = [{"id": "F01", "status": "OK", "text": "18 of the 97 aerodromes built under the UDAN scheme do not currently have scheduled flight operations, the ministry told Parliament on 28 December 2026."}]
    assert inner_slides.stands(f, "do not currently have scheduled flight operations", 18.0, "") == "F01"
    assert inner_slides.stands(f, "aerodromes built under the UDAN scheme", 97.0, "") == "F01"
    for label, n in (("do not currently have scheduled flight operations", 97.0), ("aerodromes built under the UDAN scheme", 18.0)):
        with pytest.raises(ValueError):
            inner_slides.stands(f, label, n, "")


def test_nothing_there_and_where_it_stands_are_measures():
    o, notes, _ = orders.tidy({"medium": "photo", "view": "side", "shows": "a cabin with two passengers", "relations": ["no aircraft anywhere on the model", "the turning flap is in the top row", "a hopeful mood"], "visible": ["x"], "approach": "direction"})
    assert o["relations"] == ["no aircraft anywhere on the model", "the turning flap is in the top row"] and "hopeful" in notes[0]
    said = orders.text(o, {"accent": "#D6E24A"})
    assert "No people" not in said and "natural Indian tones" in said


def test_the_dek_keeps_the_gap_the_gate_measures():
    import inspect
    import cover_place
    assert 'GAP if k == "dek"' in inspect.getsource(cover_place)


def test_a_drawn_page_is_drawn_again_and_not_handed_back(tmp_path, monkeypatch):
    import compose
    import inner_slides
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    monkeypatch.setattr(ad, "chosen", lambda slug: ({}, None))
    monkeypatch.setattr(compose, "chrome_colors", lambda s, n, c: {})
    d = tmp_path / "studio/carousels/s/build"
    d.mkdir(parents=True)
    page = d / "custom-1.html"
    page.write_text("old words")
    # compose.section hands back the page it finds; without one it sets the slide's words
    monkeypatch.setattr(ad, "settings", lambda *a: {1: {"html": page.read_text() if page.is_file() else "new words"}})
    assert ad.pages("s", {"slides": [{"drawn": "SCALE"}]}) == [1] and page.read_text() == "new words"
    monkeypatch.setattr(ad, "settings", lambda *a: {1: {"why": "no fact"}})
    assert ad.pages("s", {"slides": [{"drawn": "SCALE"}]}) == [] and page.read_text() == "new words"
    T = {"ink": "#111111", "accent": "#222222", "soft": "#333333"}
    f = [{"id": "F1", "status": "OK", "text": "18 of the 97 aerodromes built do not have flights."}]
    high = lambda t: int(__import__("re").search(r"height:(\d+)px;box", inner_slides.scale("aerodromes built = 97; do not have flights = 18", f, t, None))[1])  # noqa: E731
    assert high({**T, "tight": True}) < high(T)


def test_the_review_words_that_were_refused_now_stand(monkeypatch):
    import editorial
    import repair_round as rr
    both = ["UDAN 6.0 can consider airports without scheduled flights", "UDAN 6.0, the scheme's ongoing bidding round, can consider them"]
    assert not editorial.copy_issues(both)
    assert editorial.copy_issues(["Prices rose 6.0% in the month of May", "The rise of 6.0% in prices was the fastest"])
    monkeypatch.setattr(ad, "on", lambda name, slug: slug == "on")
    who = "Indian retail investors tracking aviation and infrastructure"
    line = f"For {who}, a built airport may lack regular flights."
    assert rr.without_note(line, who, "on") == "A built airport may lack regular flights."
    assert rr.without_note(line, who, "off") == "" and rr.without_note("For gold borrowers, rates fell.", "gold borrowers", "on") == ""
    assert rr.plural("That is 18 of the 97 airports built") == "These are 18 of the 97 airports built"
    for same in ("That is 18% of the total", "That is 1 of the 97 airports", "That is ₹18 crore a year", "That is 18 per cent of it"):
        assert rr.plural(same) == same, same


def test_a_figure_told_twice_goes_from_the_slide_that_does_not_draw_it(tmp_path, monkeypatch):
    import cold_read
    import repair_round as rr
    spec = {"slides": [{"type": "cover"}, {"heading": "It spent ₹707.91 crore", "copy": ["It went on 18 airports."]},
                       {"heading": "18 of 97 airports lack flights", "drawn": "SCALE", "copy": ["The ministry said 18 have none."]}, {"heading": "x"}]}
    monkeypatch.setattr(rr, "words_owner", lambda d, s, n: "copy")
    monkeypatch.setattr(cold_read, "money_gate", lambda slug: [])
    monkeypatch.setattr(cold_read, "told_twice", lambda rec, d: rec["repeats"])
    (tmp_path / "cold-read.json").write_text(json.dumps({"export": "e", "score": 5, "repeats": [{"slides": [2, 3], "figure": "18"}]}))
    at = lambda: [f["slide"] for f in rr.review_findings(tmp_path, spec, "e") if "told twice" in f["what"]]  # noqa: E731
    assert at() == [2]
    spec["slides"][2].pop("drawn")
    assert at() == [3]


def test_the_plans_own_insight_is_printed_once_and_never_forced(monkeypatch):
    monkeypatch.setattr(ad, "on", lambda name, slug: slug == "on")
    line = "Building an airport and keeping it on an airline’s timetable are different things."
    who = "Indian retail investors tracking aviation and infrastructure"
    post = lambda **k: {"insight": {"line": line, "slide": 3}, "slides": [{}, {"heading": "UDAN spent ₹707.91 crore", "dek": "The count is wide."},  # noqa: E731
                        {"heading": "18 of 97 airports lack flights", "dek": f"{who} can’t count every airport.", "who": who, "lockedCopy": {"dek": "x"}, **k}, {}]}
    p = post()
    assert ad.insight_dek("on", p, [2, 3], lambda n: []) and p["slides"][2]["dek"] == line == p["slides"][2]["lockedCopy"]["dek"] and p["slides"][2]["whoTold"]
    for slug, spec, todo, wrong in (("off", post(), [3], lambda n: []), ("on", post(), [2], lambda n: []), ("on", post(dek="It fell 4%."), [3], lambda n: [])):
        was = json.dumps(spec)
        assert ad.insight_dek(slug, spec, todo, wrong) == [] and json.dumps(spec) == was
    p = post()
    was = json.dumps(p)
    assert ad.insight_dek("on", p, [3], lambda n: ["refused"] if p["slides"][2]["dek"] == line else []) == [] and json.loads(was) == p


def test_a_picture_the_review_calls_lost_becomes_a_fix_within_the_limits(tmp_path, monkeypatch):
    import picture_limits
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    monkeypatch.setattr(picture_limits, "bought", lambda root, slug: [{"slide": n} for n in (1, 2, 4, 5)])
    d = tmp_path / "studio/carousels/s"
    d.mkdir(parents=True)
    order = {"approach": "direction", "medium": "photo", "view": "side", "shows": "a cabin", "relations": ["six seats, four empty"], "visible": ["the seats"], "never": []}
    (d / "carousel.json").write_text(json.dumps({"slides": [{}, {"pictureOrder": order}, {}, {"pictureOrder": order}, {"pictureOrder": order}]}))
    lost = [{"slide": n, "saw": "four seats, two empty", "point": "lost"} for n in (1, 2, 3, 4, 5)]
    got = ad.picture_fixes("s", {"pictures": lost, "fixes": [], "verdict": "PASS"})
    assert [f["slide"] for f in got["fixes"]] == [2, 4] and got["verdict"] == "FIX" and "six seats, four empty" in got["fixes"][0]["change"]
    kept = {"pictures": [{"slide": 2, "point": "kept"}], "fixes": [], "verdict": "PASS"}
    assert ad.picture_fixes("s", kept) is kept
    monkeypatch.setattr(picture_limits, "bought", lambda root, slug: [{"slide": n} for n in (1, 2, 2, 4, 5, 5)])
    assert not ad.picture_fixes("s", {"pictures": lost, "fixes": []})["fixes"]


def test_a_word_that_limits_a_fact_is_not_dropped():
    import attribution
    facts = {"F1": {"text": "18 airports do not have scheduled flights."}, "F2": {"text": "Banks reported 10,085 fraud cases worth ₹48,379 crore."}, "F3": {"text": "Banks reported a loss of ₹2 crore."}}
    at = lambda line, f: [x[1] for x in attribution.unlimited([{"heading": line, "cite": f}], facts)]  # noqa: E731
    assert at("UDAN spent ₹707.91 crore at airports without service", "F1") and at("Banks lost ₹48,379 crore to fraud", "F2") and at("10,085 frauds happened in FY26", "F2")
    assert not at("18 airports are without scheduled flights", "F1") and not at("Reported frauds are not losses", "F2") and not at("The loss was ₹2 crore", "F3")
    assert not at("Low demand closed routes", "F1") and not at("Banks reported fewer fraud cases", "F2")


def test_slides_two_and_three_have_to_add_something(monkeypatch):
    monkeypatch.setattr(ad, "chosen", lambda slug: ({"claim": {"lines": ["UDAN spent", "₹707.91 crore"]}, "dek": {"lines": ["These are 18 of the 97"]}}, None))
    two = {"heading": "UDAN spent ₹707.91 crore", "copy": ["It went on 18 airports."]}
    got = ad.repeats_cover("s", [{}, two, {"heading": "18 of 97", "drawn": "SCALE"}, two])
    assert len(got) == 1 and "slide 2" in got[0]
    assert not ad.repeats_cover("s", [{}, {**two, "dek": "That is ₹39 crore an airport."}, {}])


def test_names_units_and_media_at_their_edges():
    import editorial
    import repair_round as rr
    twice = lambda a: editorial.copy_issues([f"{a} is what the ministry said on Monday", f"The ministry said {a} again on Tuesday"])  # noqa: E731
    assert not twice("UDAN 6.0") and twice("Revenue 6.0") and twice("GDP 6.0") and twice("UDAN 6.5") and twice("PMI 52.0")
    for same in ("That is 12 crore passengers", "That is 30 days", "That is 18 points", "That is 40 paise"):
        assert rr.plural(same) == same
    for text, kind in (("3D cutaway render with matte clay surfaces", "3d"), ("cut-paper and photograph collage", "collage"), ("fine-line engraving with tints", "engraving"),
                       ("studio photograph with crisp side light", "photo"), ("gouache illustration", "")):
        assert ad.medium({"medium": text}) == kind


# ---------------------------------------------------------------- E-626: the second plan call of evening-2026-12-29-v4

def _three_bodies(**st):
    return {"structure": {"BODY 2": {"slides": [4, 5]}, "BODY 3": {"slides": [6]}, **st},
            "slides": [{"n": k, "openLine": f"Line {k}."} for k in range(1, 9)]}


def test_a_missing_second_rehook_is_the_line_the_slide_before_ends_on():
    import editorial_coordinator as ec
    plan = _three_bodies()
    assert ec.bridge(plan) == "Line 5." and plan["structure"]["REHOOK 2"] == "Line 5."
    kept = _three_bodies(**{"REHOOK 2": "Its own."})
    assert ec.bridge(kept) == "" and kept["structure"]["REHOOK 2"] == "Its own."


def test_no_rehook_is_made_up():
    import editorial_coordinator as ec
    plan = _three_bodies()
    plan["slides"][4].pop("openLine")
    assert ec.bridge(plan) == "" and "REHOOK 2" not in plan["structure"]
    two = {"structure": {"BODY 2": {"slides": [4]}}, "slides": []}
    assert ec.bridge(two) == "" and "REHOOK 2" not in two["structure"]


def test_a_body_code_took_out_is_no_fault_of_the_next_answer():
    import editorial_coordinator as ec
    plan = {"slides": [{"n": 4, "block": "bullets"}, {"n": 5, "block": "bullets"}]}
    found = ["slide 4: bullets with 0 items — 3-5 items on a story slide", "slide 5: bullets with 0 items — 3-5 items on a story slide", "slide 5: x"]
    assert ec.handed_over(plan, found, {5}) == [found[0], "slide 5: x"]
    plan["slides"][1]["items"] = ["one"]
    assert ec.handed_over(plan, [found[1]], {5}) == [found[1]]


# ---------------------------------------------------------------- E-627: the covers of evening-2026-12-29-v4

def test_a_count_on_the_cover_brings_its_own_fact(tmp_path, monkeypatch):
    import cover_build
    d = tmp_path / "studio/carousels/evening-2099-01-05"
    d.mkdir(parents=True)
    (d / "notes.md").write_text("| key | fact | who | source 1 | source 2 | status |\n|---|---|---|---|---|---|\n"
                                "| F01 | Banks reported frauds of ₹48,379 crore in FY26, up 56% on the year. | depositors | S01 | — | OK |\n"
                                "| F02 | A fund bought 315 lamps for its new office in Pune. | nobody | S01 | — | OK |\n"
                                "| F03 | The rise was partly driven by 315 older cases that banks examined and reported afresh. | depositors | S01 | — | OK |\n")
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    s = {"title": "Fraud amount jumps 56%", "dek": "Part of the rise: 315 older cases that banks reported again.", "fact": "F01 | up 56%"}
    assert "F03" in cover_build.hold_facts(s, "evening-2099-01-05") and "315 older" in s["fact"] and "lamps" not in s["fact"]
    other = {"title": "Fraud amount jumps 56%", "dek": "A story in 315 words.", "fact": "F01 | up 56%"}
    cover_build.hold_facts(other, "evening-2099-01-05")
    assert "315" not in other["fact"]                      # the number alone proves nothing: the financial check still stops it


def test_small_cover_headlines_only_with_the_switch(monkeypatch):
    import carousel
    assert carousel.ladder_problems([{"px": 82, "text": "x"}]) and not carousel.ladder_problems([{"px": 82, "text": "x"}], 80)
    assert carousel.ladder_problems([{"px": 78, "text": "x"}], 80) and carousel.ladder_problems([{"px": 102, "text": "x"}], 80)
    monkeypatch.setattr(ad, "on", lambda name, slug: False)
    assert ad.least_headline("evening-2099-01-05") is None
    monkeypatch.setattr(ad, "on", lambda name, slug: name == ad.PLACE)
    assert ad.least_headline("evening-2099-01-05") == 80 and ad.least_headline("") is None


def test_the_cover_the_insides_were_ordered_for_stays(tmp_path):
    import json
    import produce_end
    (tmp_path / "cover-settled.json").write_text(json.dumps({"options": [{"id": "a", "claim": {}}, {"id": "c", "claim": {"plate": "near"}}]}))
    assert produce_end.clear_choice(tmp_path, "c", series=True) == "c" and produce_end.clear_choice(tmp_path, "c") == "a"


def test_a_body_that_repeats_the_second_line_gives_way(monkeypatch):
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    slide = lambda **k: {"heading": "Frauds involved ₹48,379 crore", "dek": "That is up 56%. The RBI said older frauds were re-reported.",  # noqa: E731
                         "copy": ["The RBI said older frauds were re-examined and reported again."], "openLine": "The case count moved the other way.", **k}
    spec = {"slides": [{}, slide(), {}]}
    assert ad.fresh_copy("x", spec, lambda n: []) and spec["slides"][1]["copy"] == ["The case count moved the other way."]
    for kept in (slide(copy=["Those cases involved ₹30,364 crore."]), slide(openLine="Next: 315 cases came back again."), slide(openLine="")):
        spec = {"slides": [{}, dict(kept), {}]}
        assert not ad.fresh_copy("x", spec, lambda n: []) and spec["slides"][1]["copy"] == kept["copy"]
    seen = []
    spec = {"slides": [{}, slide(), {}]}
    assert not ad.fresh_copy("x", spec, lambda n: seen.append(1) or (["refused"] if len(seen) > 1 else []))
    assert "re-examined" in spec["slides"][1]["copy"][0]


# ---------------------------------------------------------------- E-628: the last look at evening-2026-12-29-v4

def test_a_place_on_the_slide_is_no_shape_of_the_picture():
    import sameness as s
    assert s.anchor("hanging brass bell rung by two hands amid applauding staff, top band, slide 5") is None
    assert s.anchor("parked airliner at an airport, photo band") is None
    assert s.anchor("speed streaks across the ground") == "streak" == s.anchor("folder, phone and card on a striped band, foot")


def test_a_list_line_never_opens_with_the_group(monkeypatch):
    import repair_round as rr
    who = "digital payment users"
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    assert rr.without_label(["Digital payment users: the FY26 frauds against banks involved ₹29 crore.", "A year earlier: 13,332 cases."], who, "x") == \
        ["The FY26 frauds against banks involved ₹29 crore.", "A year earlier: 13,332 cases."]
    assert rr.without_label(["For digital payment users, these FY26 cases involved ₹29 crore."], who, "x") == ["These FY26 cases involved ₹29 crore."]
    assert rr.without_label(["Digital payment users lost ₹29 crore."], who, "x") == [] and rr.without_label("a para", who, "x") == []
    assert rr.without_label(["For digital payment users, less risk."], who, "x") == []
    monkeypatch.setattr(ad, "on", lambda name, slug: False)
    assert rr.without_label(["For digital payment users, these FY26 cases involved ₹29 crore."], who, "x") == []


def test_a_picture_beside_a_list_is_ordered_as_a_strip():
    import picture_orders as po
    o = {"approach": "direction", "medium": "collage", "view": "from above", "shows": "a folder", "relations": [], "visible": ["the folder"], "never": [], "at": "lower"}
    assert "low strip" in po.text(o, {}, None, None, wide="strip") and "low strip" not in po.text(o, {}, None, None, wide=True)
    assert ad.slide_list({"copy": ["x"], "bullets": ["a", "b", "c"]}) == "bullets" and ad.slide_list({"copy": ["x"]}) == ""


# ---------------------------------------------------------------- E-629: a picture that draws what its slide never says

def test_the_review_is_told_of_a_measure_drawn_and_never_printed():
    s = {"heading": "Reported fraud involved ₹21,951 crore", "dek": "It rose from ₹19,326 crore.", "copy": ["These six months came after FY26."],
         "pictureOrder": {"teaches": "the average reported case is bigger than a year earlier", "relations": ["the right suitcase is nearly half again as tall as the left one"]}}
    assert "slide 2" in ad.drawn_unsaid([{}, s])[0]
    assert not ad.drawn_unsaid([{}, {**s, "copy": ["The average case grew."]}])
    assert not ad.drawn_unsaid([{}, {**s, "pictureOrder": {**s["pictureOrder"], "relations": ["exactly two suitcases"]}}])
    assert not ad.drawn_unsaid([{}, {**s, "pictureOrder": {**s["pictureOrder"], "teaches": "A mule account is the one in the middle"}}])


# ---------------------------------------------------------------- E-630, E-631: Codex's second audit

BANKS = ("The increase was partly driven by 315 older cases. The previous year's figure had also included such re-reported cases. The fraud figures cover cases involving ₹1 lakh and above and do not represent actual losses, "
         "which can be lower as banks recover money. The RBI also said that data on card, internet and digital payment frauds may not be comparable with earlier years because of a change in the reporting framework. "
         "Loans accounted for the largest share.")


def test_what_the_source_says_against_its_own_figures_reaches_plan_and_review(tmp_path, monkeypatch):
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: slug == "p")
    d = tmp_path / "studio/carousels/p/sources"
    d.mkdir(parents=True)
    (d / "S01.md").write_text("# t\n" + BANKS)
    said = ad.limits_said("p")
    assert len(said) == 3 and any("actual losses" in x for x in said) and any("not be comparable" in x for x in said)
    assert "actual losses" in ad.ask_angle("p") and ad.ask_angle("q") == ""
    (d / "S01.md").write_text("Tax rose. However, the government's response did not provide an asset-wise breakup of collections.\n\nNote: The government based the figures on ITRs filed up to November 30, 2026.")
    assert len(ad.limits_said("p")) == 2
    (d / "S01.md").write_text("Sales rose 5%. The company does not expect a delay.")
    assert not ad.limits_said("p") and "limits its own" not in ad.ask_angle("p")


def test_tax_collected_is_never_told_as_the_gain():
    import attribution
    facts = {"F01": {"text": "Long-term capital gains tax collections rose to ₹1.81 lakh crore in FY26 from ₹18,561 crore in FY17."}}
    wrong = lambda x: attribution.unlimited([{"heading": x, "cite": "F01"}], facts)  # noqa: E731
    assert wrong("Investors made ₹1.81 lakh crore in FY26") and wrong("Long-term gains hit ₹1.81 lakh crore")
    assert not wrong("Tax on long-term gains reached ₹1.81 lakh crore") and not wrong("LTCG collections hit ₹1.81 lakh crore")


def test_the_80_px_exception_is_the_headlines_alone():
    import carousel
    x = lambda *px: [{"px": p, "text": "t"} for p in px]  # noqa: E731
    assert not carousel.ladder_problems(x(80, 44, 28), 80)
    assert carousel.ladder_problems(x(79, 44, 28), 80)
    assert carousel.ladder_problems(x(96, 80, 28), 80) and carousel.ladder_problems(x(130, 80), 80)
    assert carousel.ladder_problems(x(80, 44, 28))
    assert carousel.ladder_problems(x(88, 80, 28), 80) and not carousel.ladder_problems(x(88, 88, 28), 80)      # the headline alone, not its context line (E-637)


def test_a_link_past_the_cutoff_says_so(tmp_path, monkeypatch):                     # E-632
    import edition_flow
    import fact_pack
    d = tmp_path / "x"
    d.mkdir()
    monkeypatch.setattr(edition_flow, "folder", lambda slug: d)
    monkeypatch.setattr(edition_flow, "parse", lambda slug: ("midday", "2026-12-30"))
    monkeypatch.setattr(fact_pack, "sources", lambda slug, urls: (d / "sources.json").write_text('[{"ok": false, "why": "published after this post\'s cutoff"}]'))
    assert "cutoff" in edition_flow.thin("s", {"subject": "", "urls": ["u"]})


# ---------------------------------------------------------------- E-633: the plan of midday-2026-12-30-v2

def test_the_hook_follows_a_rewritten_first_slide_and_a_pointer_is_no_row():
    import editorial_coordinator as ec
    plan = {"structure": {"HOOK": "Did both gains taxes bring in more?"}, "slides": [
        {"n": 1, "heading": "Did India collect more from both gains taxes?"},
        {"n": 2, "block": "rows", "rows": [{"name": "FY25", "value": "₹1.76 trillion"}, {"name": "FY26", "value": "Latest total above"}]},
        {"n": 3, "block": "rows", "rows": [{"name": "FY21", "value": "₹38,711 crore"}, {"name": "FY22", "value": "₹85,880 crore"}]}]}
    assert ec.hook_follows(plan) and plan["structure"]["HOOK"].startswith("Did India")
    assert not ec.hook_follows(plan)
    assert ec.pointer_rows(plan) and plan["slides"][1]["copy"] == ["The figure for FY25 was ₹1.76 trillion."] and "rows" not in plan["slides"][1]
    assert len(plan["slides"][2]["rows"]) == 2


def test_a_named_arm_of_the_state_is_a_name():                                     # E-634
    import editorial
    assert not editorial.headline_issues([(7, "Union government receives requests to cut gains tax"), (6, "Finance ministry weighs a cut")], [])
    assert editorial.headline_issues([(7, "Government receives requests for lower tax rates"), (1, "Heat leaves the chip")], [])


def test_three_lines_failed_in_two_looks_are_not_worn(tmp_path):                    # E-635
    import repair_round as rr
    row = lambda *x: json.dumps({"step": "review", "problems": [f"slide 3: ‘{t}’ — why" for t in x]})  # noqa: E731
    at = tmp_path / "steps.jsonl"
    at.write_text(row("Gains tax brought in", "A tax began") + "\n" + row("The total counts returns"))
    assert len(rr.worn(tmp_path)[3]) < rr.WORN
    at.write_text(at.read_text() + "\n" + row("Its count stopped"))
    assert len(rr.worn(tmp_path)[3]) >= rr.WORN


def test_a_lock_keeper_is_a_person():
    import picture_orders
    assert picture_orders.PEOPLE.search("A lock-keeper stands on the bank") and not picture_orders.PEOPLE.search("a keepsake box")


def test_a_source_limit_is_not_worn_away(tmp_path, monkeypatch):                    # E-636
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: slug == "p")
    d = tmp_path / "studio/carousels/p/sources"
    d.mkdir(parents=True)
    (d / "S01.md").write_text("Note: The government based the figures on ITRs filed up to November 30, 2026, and up to May 31, 2021, for earlier assessment years.")
    assert ad.tells_limit("p", ["It counts returns filed by a cutoff years earlier than recent years', so compare carefully."])
    assert not ad.tells_limit("p", ["This FY17 total covers all asset types together."]) and not ad.tells_limit("q", ["filed years earlier"])


def test_the_cover_answers_own_check_takes_the_headline_size_its_brief_offered(monkeypatch):
    """the brief said 80 to 96 px, the preflight and the audit take 80, and the check on the answer did not: the insurance trial stopped there (E-673)"""
    import art_direction as ad
    import cover_quality as cq
    spec = lambda px, dek=44: {"options": [{"id": "c", "claim": {"lines": ["State-run", "motor"], "x": 532, "y": 216, "size": px, "ink": "type"},  # noqa: E731
                                            "dek": {"lines": ["Claims alone were"], "x": 532, "y": 660, "size": dek, "ink": "type"}}]}
    said = lambda *a, slug="evening-2099-01-05": [p for p in cq.problems(spec(*a), {}, slug) if "ladder" in p]  # noqa: E731
    monkeypatch.setattr(ad, "least_headline", lambda slug: 80 if slug else None)
    assert said(80) == [] == said(96) and said(79) and said(80, 40) and said(100)
    assert said(80, slug=None)
