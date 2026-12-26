"""A slide that tells no size prints its confirmed fact's own sentence (E-451)."""
import slide_build as b

FACT = "Baanganga Gold had a cash cycle of 33 days, compared with a peer average of 60 days."
CLEAN = lambda n: []  # noqa: E731


def post(copy, elsewhere="Jinesh Ganna sells up to ₹60 crore.", block="para", **slide):
    s = {"block": block, "cite": "F09", "heading": "Baanganga Gold recovers cash faster than peers", "dek": "Its cycle is shorter.", **slide}
    s[{"para": "copy", "bullets": "bullets"}.get(block, block)] = copy
    return {"slides": [{"title": "IPO"}, s, {"heading": "Sellers", "copy": [elsewhere]}]}


def run(spec, faults=CLEAN, **row):
    return b.size_from_fact(spec, 2, {"F09": {"text": FACT, "status": "OK", **row}}, faults), spec["slides"][1]


def test_the_figures_come_back():
    done, s = run(post(["A short cycle ties up less cash."]))
    assert done and s["copy"] == [FACT, "A short cycle ties up less cash."]


def test_a_slide_with_a_figure_or_a_told_one_stays():
    assert not run(post(["It takes 33 days."]))[0]
    assert not run(post(["A short cycle ties up less cash."], elsewhere="It took 33 days."))[0]
    assert not run(post([{"name": "Cycle", "value": "short"}], block="rows"))[0]


def test_a_year_is_no_size():
    assert run(post(["It got shorter in FY26, by 31 March 2026."]))[0]


def test_an_unconfirmed_fact_is_never_printed():
    assert not run(post(["A short cycle."]), status="single-source")[0]


def test_words_stay_when_the_fact_does_not_fit():
    spec = post(["A short cycle ties up less cash."])
    faults = lambda n: ["too long"] if FACT in spec["slides"][1]["copy"] else []  # noqa: E731
    done, s = run(spec, faults)
    assert not done and s["copy"] == ["A short cycle ties up less cash."]


def test_figures_in_the_unprinted_open_line_do_not_count():
    assert run(post(["A short cycle ties up less cash."], openLine="Cash recovery took 33 days."))[0]
