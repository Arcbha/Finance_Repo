"""what code settles in a slide-words answer before the checks read it (engine/slide_build.merge, E-147)"""
import slide_build as sb

REAL = {"subject": "aluminium ingots outside a plant", "kind": "literal", "why": "the company's own metal"}
DREAM = {"subject": "a lone lamp at dusk", "kind": "metaphor", "why": "a small dip"}


def post(**over):
    s = {"component": "BODY 1", "type": "clip", "block": "para", "layout": "stack-bottom", "picture": REAL, **over}
    return {"slides": [{"type": "cover", "layout": "full-bleed-caption"}, s, {"type": "end", "layout": "centered-poster"}]}


def merged(answer, **over):
    spec = post(**over)
    sb.merge(spec, [2], {"2": answer})
    return spec["slides"][1]


def test_a_metaphor_never_replaces_the_planned_picture():
    assert merged({"picture": DREAM, "art": "a lamp"}, art="ingots")["art"] == "ingots"
    s = merged({"picture": DREAM, "art": "a lamp"})
    assert s["picture"] == REAL and s["art"].startswith(REAL["subject"])
    assert merged({"picture": DREAM, "art": "a lamp"}, picture=None)["picture"] == DREAM        # nothing valid to keep: the check names it
    new = {**REAL, "subject": "the smelter"}
    assert merged({"picture": new, "art": "smelter"}, art="ingots")["art"].startswith("smelter. No readable text")


def test_a_neighbours_layout_is_never_taken():
    assert merged({"layout": "centered-poster"})["layout"] == "stack-bottom"
    got = merged({"layout": "centered-poster"}, layout="centered-poster")["layout"]
    assert got in sb.layouts() and got not in ("centered-poster", "full-bleed-caption")
    assert merged({"layout": "split-vertical"})["layout"] == "split-vertical"


def test_a_price_fall_says_of_what():
    assert sb.of_what("AMD lost 8% on Tuesday as chip stocks fell.") == "AMD lost 8% of its value on Tuesday as chip stocks fell."
    for x in ("Nifty fell 0.38% to 25,465.20.", "Sales dropped 8% last year.", "It lost 8% of its price.", "AMD rose 8% on Tuesday.",
              "Nifty fell 1% and Sensex fell 2%."):
        assert sb.of_what(x) == x


def test_the_writer_is_not_offered_what_the_check_refuses():
    assert "literal|metaphor" not in sb.SYSTEM and "never a metaphor" in sb.SYSTEM


def test_a_row_without_a_change_prints_nothing():
    import compose
    s = merged({"rows": [{"name": "Points", "value": "349.60", "change": None}]}, block="rows", picture=REAL)
    assert s["rows"] == [{"name": "Points", "value": "349.60"}]
    assert compose.mk(None) == "" and compose.mk(0) == "0"
