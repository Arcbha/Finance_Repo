import picture_orders as P

ORDER = {"approach": "direction", "at": "lower", "medium": "Close photograph", "view": "from the side at table height", "shows": "a felt tray with four cushions",
         "relations": ["only four cushions, only one of them wine", "a very steep slope"], "visible": ["the whole tray"],
         "never": [{"implies": "three lenders have paid", "so": "three cushions are completely empty"}, "money arriving"]}


def test_only_what_can_be_counted_or_measured_is_ordered():
    o, notes, lacks = P.tidy(ORDER)
    assert o["relations"] == ["only four cushions, only one of them wine"] and not lacks
    assert any("very steep" in x for x in notes)


def test_what_must_not_be_implied_becomes_something_in_the_picture():
    o, notes, _ = P.tidy(ORDER)
    said = P.text(o, {"accent": "#8C1546"}, "#F3E9D8")
    assert "Three cushions are completely empty." in said and "three lenders have paid" not in said        # an image model draws what it is told about
    assert any("money arriving" in x for x in notes)
    assert "must not suggest: money arriving" in P.reviewer(o)


def test_a_view_from_above_sends_no_reference():
    o, notes, _ = P.tidy({**ORDER, "approach": "hybrid", "view": "straight down, from directly above"})
    assert o["approach"] == "direction" and any("camera" in x for x in notes)
    assert P.tidy({**ORDER, "approach": "hybrid"})[0]["approach"] == "hybrid"


def test_an_order_without_a_measure_is_named_not_guessed():
    assert P.tidy({**ORDER, "relations": ["wide"]})[2] == ["a measured relation"]
    assert P.tidy(None)[2][:3] == ["medium", "view", "shows"]


def test_colours_come_from_the_palette_and_no_words_are_drawn():
    said = P.text(P.tidy(ORDER)[0], {"accent": "#8C1546", "counter": "#0F6E5C"}, "#F3E9D8", ("top", 45))
    assert "#8C1546" in said and "#0F6E5C" in said and "upper 45 percent" in said and said.endswith("No text, no letters, no numbers, no logos.")


def test_a_long_order_stays_within_the_providers_limit():
    o = P.tidy({**ORDER, "shows": "a tray. " * 2000})[0]
    assert len(P.text(o, {})) < 6000
