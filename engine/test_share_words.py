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


TABLE = "The UPI platform processed 24.7 billion transactions in November 2026, with PhonePe leading with a share of 44.9% and Google Pay with 31.4%."


@pytest.mark.parametrize("said,high", [
    ("The combined market share of PhonePe and Google Pay fell from 81% to 76.81%.", None),                                                              # an earlier reading is not a peak
    ("The combined market share of PhonePe and Google Pay is 76.81%, and 97% of merchants accept UPI.", None),                                           # an unrelated larger figure
    ("The combined market share of PhonePe and Google Pay fell from 81% to 76.81%, and UPI use hit a record high of 92% of digital payments.", None) ,   # a record, of something else
    ("The combined market share of PhonePe and Google Pay could reach a peak of 90% by 2028 from 76.81%.", None),                                        # not yet
    ("The combined market share of PhonePe and Google Pay by value fell from a peak of 88% to 76.81%.", None),                                           # another measure
    ("The combined market share of PhonePe and Google Pay has declined from a peak of 86.45% to 76.81% over the past two-and-a-half years.", "86.45"),
    ("The combined market share of PhonePe and Google Pay peaked at 86.45% and is now 76.81%.", "86.45"),
    ("The combined market share of PhonePe and Google Pay, 86.45% at its peak, has come down to 76.81%.", "86.45"),
])
def test_only_what_the_article_calls_a_peak_is_told_as_one(monkeypatch, said, high):
    got = W.pair([f"{said} {TABLE}"])
    assert (str(got["peak"]) if got["peak"] else None) == high
    monkeypatch.setattr(W, "on", lambda slug: True)
    monkeypatch.setattr(W, "articles", lambda slug: [f"{said} {TABLE}"])
    spec = {"slides": [{"type": "cover", "title": "c"}, {"heading": "November 2026", "rows": [{"name": "PhonePe", "value": "44.9%"}, {"name": "Google Pay", "value": "31.4%"}]},
                       {"heading": "The joint share of PhonePe and Google Pay is 76.81%", "dek": "It fell from 81%."}]}
    for _ in range(2):                                     # and again after a retry has read its own lines
        W.settle("x", spec, lambda s: [])
    last = spec["slides"][2]
    assert "76.3% in November 2026" in last["heading"] and ("peak" in last["dek"]) == bool(high) and "81%" not in last["dek"], last


UPI = ("2027-01-01\n\nNPCI gave PhonePe and Google Pay until 31 December 2027 to meet the 30% cap on market share. In November 2026 PhonePe had a 44.9% share of UPI transactions, followed by Google Pay with 31.4%. "
       "Paytm had 7.8%. Their combined share fell from a peak of 86.45% to 76.81%.")
ROADS = ("2026-12-30\n\nFour state-run insurers carry half the pending motor claims and ₹41,373 crore of the reserves of ₹91,927 crore. Death claims make up 40% of pending motor cases but 69% of the money.")
INFY = "2026-12-27\n\nInfosys shares closed 2% lower on Thursday, and Infosys stock has declined 34.9% in one year."
SHOP = "2026-12-21\n\nLotus Bakers sells 24% of India's packaged bread. Its profit fell to ₹60 crore from ₹90 crore."


@pytest.mark.parametrize("good,src,line", [
    (1, UPI, "Two apps handle three in four UPI payments"), (0, UPI, "Two apps handle nine in ten UPI payments"), (0, UPI, "Two apps handle half of all UPI payments"), (1, UPI, "PhonePe handles nearly half of UPI payments"),
    (0, UPI, "PhonePe handles more than half of UPI payments"), (1, UPI, "PhonePe has to shrink by a third to meet the 30% cap on its share"), (0, UPI, "PhonePe has to shrink by half to meet the 30% cap on its share"),
    (1, UPI, "That is their two shares added up: about three in every four UPI payments"), (1, UPI, "The two apps make up three in four UPI payments"), (0, UPI, "The two apps make up nine in ten UPI payments"),
    (0, UPI, "PhonePe's share of UPI payments is up by a half"), (1, UPI, "Google Pay handles nearly a third of UPI payments"), (0, UPI, "Google Pay handles two in three UPI payments"),
    (1, ROADS, "State-run insurers carry half the pending motor claims"), (1, ROADS, "State-run insurers hold less than half of the motor reserves"), (0, ROADS, "State-run insurers carry a fifth of the pending motor claims"),
    (1, ROADS, "Death claims take about two-thirds of the motor claims money"), (1, SHOP, "Lotus Bakers sells almost a quarter of packaged bread"), (1, SHOP, "Lotus Bakers' profit fell by a third"),
    (0, SHOP, "Lotus Bakers' profit fell by a quarter"), (1, SHOP, "Lotus Bakers sold less in the second half"), (1, SHOP, "Lotus Bakers lost money in one quarter"), (1, INFY, "Infosys fell over a third in one year"), (0, INFY, "Infosys fell by half in one year"), (1, SHOP, "Five of seven Lotus Bakers ovens run at night"),
])
def test_a_fraction_in_words_has_a_figure_behind_it(good, src, line):
    """written before their first run; first sight is told in the handoff"""
    got = W.untold({"slides": [{"type": "cover", "title": line}]}, [src])
    assert bool(got) != bool(good), (line, got)
