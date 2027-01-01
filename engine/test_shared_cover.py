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


# ---- E-732: a headline on who would own the company
J = {"who": "Zen Group", "now": "24.9", "then": "62", "open": True}
BANK = {**COLOR, "type": "#0A1433", "brand": {}}


def spec(monkeypatch, facts):
    s = {"slides": [{"heading": "Yes Bank could get a majority owner"}, {"heading": "Zen would hold 62% of Yes Bank", "dek": "Zen owns 24.9% now.", "cite": "F01"}, {"type": "end"}]}
    monkeypatch.setattr(M, "post", lambda slug: (s, facts, {}))


DEAL = [{"id": "F01", "status": "OK", "text": "Yes Bank's board approved a proposal for Zen Holdings to raise its stake from 24.9% to 62%."}]


@pytest.mark.parametrize("names,head,want", [
    (["Yes Bank"], "Yes Bank could get a Japanese majority owner", True), (["Yes Bank"], "Zen could take control of Yes Bank", True), (["Yes Bank"], "Zen seeks a 62% stake in Yes Bank", True),
    (["Yes Bank"], "Yes Bank stock closes below deal price", False), (["Yes Bank"], "Yes Bank gets fresh money", False), (TWO, "Zen seeks control of both", False)])
def test_only_a_headline_on_ownership(monkeypatch, names, head, want):
    spec(monkeypatch, DEAL)
    got = M.stake_told("x", names, head)
    assert bool(got) is want and (not want or (got["who"], got["now"], got["then"], got["open"]) == ("Zen Holdings", "24.9", "62", True))


def test_no_stake_in_the_facts_no_such_cover(monkeypatch):
    spec(monkeypatch, [{"id": "F01", "status": "OK", "text": "Zen wants to buy Yes Bank shares."}])
    assert M.stake_told("x", ["Yes Bank"], "Zen could take control of Yes Bank") is None


def test_the_buyers_field_is_as_wide_as_its_share(tmp_path):
    with Image.open(M.owned("Yes Bank", BANK, tmp_path / "a.png", J)) as im:
        row = [im.getpixel((x, im.height - 420)) for x in range(im.width)]
    wide = {c: row.count(c) / len(row) * 100 for c in set(row)}          # held now, only proposed (paler), everybody else
    assert len(wide) == 3 and abs(wide[(10, 20, 51)] - 24.9) < .2 and sorted(round(v) for v in wide.values()) == [25, 37, 38]


@pytest.mark.parametrize("j", [{**J, "then": "90"}, {**J, "then": "30"}, {**J, "who": "The Consolidated Overseas Banking Corporation of Somewhere"}])
def test_no_room_no_cover(tmp_path, j):
    assert M.owned("Yes Bank", BANK, tmp_path / "a.png", j) is None


# ---- the sign and the buyer come from one cited deal (Codex on revision 25)
def deals(monkeypatch, facts, turned=False):
    said = [{"heading": "Zen would hold 62% of Yes Bank", "dek": "Zen owns 24.9% now.", "cite": "F01"}, {"heading": "Orion now holds 51% of Acme Finance", "dek": "It had 20%.", "cite": "F02"}]
    s = {"slides": [{"heading": "x"}, *(said[::-1] if turned else said), {"type": "end"}]}
    monkeypatch.setattr(M, "post", lambda slug: (s, facts, {}))


BOTH = [{"id": "F01", "status": "OK", "text": "Yes Bank's board approved a proposal for Zen Holdings to raise its stake from 24.9% to 62%."},
        {"id": "F02", "status": "OK", "text": "Orion Capital has raised its stake in Acme Finance from 20% to 51%."},
        {"id": "F03", "status": "OK", "needs": ["approval"], "text": "The Zen Holdings deal needs the approval of the regulator."}]


@pytest.mark.parametrize("turned", [False, True])
def test_two_deals_each_keep_their_own_buyer(monkeypatch, turned):
    deals(monkeypatch, BOTH, turned)
    a, b = M.stake_told("x", ["Yes Bank"], "Yes Bank could get a majority owner"), M.stake_told("x", ["Acme Finance"], "Acme Finance has a new majority owner")
    assert (a["who"], a["then"], a["open"], a["awaits"]) == ("Zen Holdings", "62", True, True)
    assert (b["who"], b["then"], b["open"], b["awaits"]) == ("Orion Capital", "51", False, False)          # completed: the other deal's approvals say nothing of it
    assert M.stake_told("x", ["Kite Bank"], "Kite Bank could get a majority owner") is None
    assert M.stake_told("x", ["Yes Bank"], "A 51% owner for Yes Bank") is None          # a share of another deal


def test_two_of_one_family_name_are_not_taken_for_each_other(monkeypatch):
    spec(monkeypatch, [{"id": "F01", "status": "OK", "text": "Yes Bank's board approved a proposal for Zen to raise its stake from 24.9% to 62%."}, {"id": "F02", "status": "OK", "text": "Zen Motors and Zen Finance are listed in Tokyo."}])
    assert M.stake_told("x", ["Yes Bank"], "Zen could take control of Yes Bank") is None
