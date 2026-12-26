"""A table cell holds a figure and what it is, never a whole sentence (E-438)."""
import claims


def cell(v):
    spec = {"slides": [{}, {"block": "rows", "rows": [{"name": "H1FY27", "value": v}]}], "rupeeMaths": {"text": v, "slide": 2}}
    claims.short_cells(spec)
    return spec["slides"][1]["rows"][0]["value"], spec["rupeeMaths"]["text"]


def test_the_sentence_becomes_figure_and_name():
    assert cell("The company made a net profit of ₹201 crore.") == ("₹201 crore net profit",) * 2
    assert cell("Kalyan Jewellers reported revenue of ₹7,268 crore") == ("₹7,268 crore revenue",) * 2


def test_what_says_more_stays():
    for v in ("₹1,684 crore loss", "The company made a net profit of ₹201 crore, up from a loss.", "The fund had 40% of its money in gold.",
              "Reported revenue of ₹40 crore", "₹3,781 crore"):
        assert cell(v) == (v, v)


def test_other_blocks_keep_their_sentences():
    spec = {"slides": [{"block": "bullets", "bullets": ["The company made a net profit of ₹201 crore."], "rows": None}]}
    assert claims.short_cells(spec) == []
