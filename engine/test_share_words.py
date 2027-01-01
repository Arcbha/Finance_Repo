"""E-712: one thing has one value in a post, and a limit on a company's share is never the reader's"""
import json
from pathlib import Path

import pytest

import share_words as W

ALL = json.loads((Path(__file__).parent / "fixtures/share-words.json").read_text())
BOX = ALL["stories"]


def post(story, line):
    return {"slides": [{"type": "cover", "title": "A cover"}, {"heading": "The shares", "copy": BOX[story]["table"]}, {"heading": "", "dek": line}]}


def held(story, line):
    return [x for n, x in W.faults(post(story, line), [BOX[story]["source"]]) if n == 3]


@pytest.mark.parametrize("story,line", [(k, x) for k, v in BOX.items() for x in v["bad"]])
def test_a_damaged_line_is_held(story, line):
    assert held(story, line), line


@pytest.mark.parametrize("story,line", [(k, x) for k, v in BOX.items() for x in v["good"]])
def test_a_right_line_passes(story, line):
    assert not held(story, line), held(story, line)


@pytest.mark.parametrize("x", ALL["split"], ids=lambda x: f"{x['story']}-{x['slide']['heading']}")
def test_a_fact_split_over_the_slides_fields(x):
    got = [w for n, w in W.faults({"slides": [{"type": "cover", "title": "c"}, {"heading": "x", "copy": BOX[x["story"]]["table"]}, x["slide"]]}, [BOX[x["story"]]["source"]]) if n == 3]
    assert bool(got) == x["bad"], got


def test_a_joint_share_told_alone_needs_no_sum():
    """without the two parts on any slide there is one value, and it stands undated as the article has it"""
    spec = {"slides": [{"type": "cover", "title": "c"}, {"heading": "PhonePe and Google Pay's joint share fell to 76.81%", "dek": "It was 86.45% at its peak."}]}
    assert W.faults(spec, [BOX["upi"]["source"]]) == []
    spec["slides"].append({"heading": "November 2026", "rows": [{"name": "PhonePe", "value": "44.9%"}, {"name": "Google Pay", "value": "31.4%"}]})
    assert [n for n, _ in W.faults(spec, [BOX["upi"]["source"]])] == [2]


def test_the_plan_is_told_before_it_writes_and_only_where_it_applies():
    told = W.note([BOX["upi"]["source"]])
    assert "76.3%" in told and "a share of what" in told and "nobody has broken it" in told
    assert W.note([BOX["free"]["source"]]) == W.note([BOX["loans"]["source"]]) == ""


def test_a_stop_inside_a_name_does_not_hide_a_share():
    """the page of the saved UPI article reads "a share of 44.9% and Google. Pay with 31.4%": the pair was not seen, and the undated 76.81% went through"""
    said = ("PhonePe and Google Pay on Friday won another year's time to comply with the cap. The combined market share of PhonePe and Google Pay has declined from a peak of 86.45% to 76.81% over the past two-and-a-half years. "
            "The UPI platform processed 24.7 billion transactions in November 2026, with PhonePe leading with a share of 44.9% and Google. Pay with 31.4%.")
    got = W.pair([said])
    assert str(got["sum"]) == "76.3" and got["off"]
    assert W.whole_names("Profits rose at Tata. Steel fell.") == "Profits rose at Tata. Steel fell."
