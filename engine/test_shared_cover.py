"""E-731: a headline about what companies hold together got the same rule and label as every other mark cover. The picture is now the whole itself, cut by their shares"""
import pytest
from PIL import Image

import deal_words
import marks as M
from test_told_pages import COLOR, SAID

TWO = ["PhonePe", "Google Pay"]


@pytest.fixture(autouse=True)
def article(monkeypatch):
    monkeypatch.setattr(deal_words, "articles", lambda slug: SAID)


@pytest.mark.parametrize("names,head,want", [
    (TWO, "Two apps handled three in four UPI payments", True),
    (TWO, "PhonePe and Google Pay hold 76.3% of UPI payments", True),
    (TWO, "Two apps handled more than three in four UPI payments", True),
    (TWO, "PhonePe and Google Pay get another year", False),                       # not about the share
    (TWO, "Two apps handled half of all UPI payments", False),                     # not their share
    (TWO, "PhonePe leads Google Pay with 44.9% of payments", False),               # one app's figure
    (["PhonePe"], "PhonePe handles three in four UPI payments", False),            # one company holds nothing together
    (["PhonePe", "Paytm"], "Two apps handled three in four UPI payments", False),      # other shares than the article's pair
])
def test_only_a_headline_on_the_joint_share(names, head, want):
    assert bool(M.held_together("x", names, head)) is want


def test_each_field_is_as_wide_as_its_share(tmp_path):
    at = M.fields(TWO, COLOR, tmp_path / "a.png", {"PhonePe": 44.9, "Google Pay": 31.4})
    with Image.open(at) as im:
        row = [im.getpixel((x, 300)) for x in range(im.width)]
    share = [round(row.count(c) / len(row) * 100) for c in dict.fromkeys(row)]
    assert share == [45, 31, 24]


def test_no_cover_when_a_field_is_too_narrow_or_the_colours_are_missing(tmp_path):
    assert M.fields(TWO, COLOR, tmp_path / "a.png", {"PhonePe": 70, "Google Pay": 8}) is None
    assert M.fields(TWO, {**COLOR, "brand": {}}, tmp_path / "a.png", {"PhonePe": 44.9, "Google Pay": 31.4}) is None
