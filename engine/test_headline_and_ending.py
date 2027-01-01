"""E-713, E-714: a cover headline that is whole, an ending that tells something, a slide that is not the cover again, and the other side of the news"""
import json

import pytest

import deal_words
import headline as H
import share_words
import worth as W


@pytest.fixture(autouse=True)
def switched_on(monkeypatch):
    monkeypatch.setattr(deal_words, "on", lambda slug: slug != "off")
    monkeypatch.setattr(share_words, "on", lambda slug: slug != "off")
    monkeypatch.setattr(deal_words, "articles", lambda slug: [])
    monkeypatch.setattr(share_words, "articles", lambda slug: [])


@pytest.mark.parametrize("line", ["PhonePe and Google Pay get one more year", "Vodafone Idea wins more time", "SpiceJet secures fresh funds", "How steady are Tata Consultancy Services dividends?",
                                  "UPI cap: what changes now", "Indian traders get fresh US rate odds", "Bank stocks in bloodbath", "Lenders seek relief"])
def test_a_headline_that_leaves_the_news_out(line):
    assert H.faults(line), line


@pytest.mark.parametrize("line", ["PhonePe and Google Pay get another year to shrink", "PhonePe, Google Pay still top UPI's 30% share cap", "Lenders seek relief on gold loans", "Vodafone Idea gets more time to pay",
                                  "Bank fraud cases fall, amount climbs 56%", "Morgan Stanley sees central pay bill up 10–20%", "Yes Bank stock closes below deal price", "SpiceJet seeks up to ₹55 billion",
                                  "Why did the rupee close 0.1% lower?", "Sebi clears Baanganga Gold’s ₹720 crore IPO", "NSE crosses 14 crore investors", "Pernod Ricard India files for its IPO"])
def test_a_plain_headline_has_no_fault(line):
    assert H.faults(line) == []


def plan(head, more, dek="Learn how that plan may touch the UPI apps you use.", reader=None):
    return {"headlines": more, "surprise": {"facts": ["F02", "F05"], "line": "Their joint share has fallen, yet each app remains above the limit."}, "structure": {"HOOK": head},
            "reader": reader or {}, "slides": [{"n": 1, "heading": head, "dek": "The limit waits until December 2027.", "cite": "F01"}, {"n": 2, "heading": "PhonePe and Google Pay each sit above the limit", "dek": "x"},
                                               {"n": 3, "heading": "NPCI gives PhonePe and Google Pay until 31 December 2027", "dek": "It cites customer convenience."}, {"n": 4, "heading": "Follow", "dek": dek}]}


def test_the_plans_own_surprise_wins_among_the_whole_ones():
    more = ["UPI limit delayed for PhonePe, Google Pay", "PhonePe, Google Pay remain above UPI's share limit", "PhonePe and Google Pay get one more year"]
    got, note = H.choose("x", plan(more[2], more), {}, lambda p: [])
    assert got["slides"][0]["heading"] == got["structure"]["HOOK"] == more[1] and "not what for" in note


def test_a_sound_headline_is_never_replaced_and_a_refused_one_never_taken():
    p = plan("UPI limit delayed for PhonePe, Google Pay", ["PhonePe, Google Pay remain above UPI's share limit"])
    assert H.choose("x", p, {}, lambda p: []) == (p, "")
    p = plan("PhonePe and Google Pay get one more year", ["PhonePe, Google Pay remain above UPI's share limit", "UPI limit delayed for PhonePe, Google Pay"])
    got, _ = H.choose("x", p, {}, lambda p: ["slide 1: no"] if "remain" in p["slides"][0]["heading"] else [])
    assert got["slides"][0]["heading"] == "UPI limit delayed for PhonePe, Google Pay"
    assert H.choose("off", p, {}, lambda p: []) == (p, "")


BLAND = {"heading": "NPCI changes the deadline for UPI apps", "dek": "PhonePe and Google Pay now have until 31 December 2027.", "rank": 3}
STRONG = {"heading": "PhonePe and Google Pay get another year", "dek": "Each app has until 31 December 2027 to meet the 30% cap on its share of UPI payments.", "rank": 1}
PUNCHY = {"heading": "PhonePe and Google Pay escape the UPI cap", "dek": "The 30% limit is gone for both apps until 31 December 2027.", "rank": 2}


@pytest.mark.parametrize("order", [(0, 1, 2), (2, 1, 0), (1, 2, 0), (0, 2, 1)])
def test_the_planners_rank_decides_wherever_the_option_stands(order):
    """a bland first headline without a fault won because it came first (Codex, revision 21)"""
    p = plan(BLAND["heading"], [[BLAND, STRONG, PUNCHY][i] for i in order])
    got, note = H.choose("x", p, {}, lambda p: [])
    assert (got["slides"][0]["heading"], got["slides"][0]["dek"]) == (STRONG["heading"], STRONG["dek"]) and "ranks below" in note


@pytest.mark.parametrize("order", [(0, 1, 2), (2, 1, 0), (1, 2, 0)])
def test_a_misleading_rank_one_is_refused_and_the_next_right_one_runs(order):
    wrong = lambda p: ["slide 1: the cap still stands"] if "escape" in p["slides"][0]["heading"] else []  # noqa: E731
    rows = [BLAND, {**STRONG, "rank": 2}, {**PUNCHY, "rank": 1}]
    got, _ = H.choose("x", plan(BLAND["heading"], [rows[i] for i in order]), {}, wrong)
    assert got["slides"][0]["heading"] == STRONG["heading"]
    p = plan(BLAND["heading"], [{**PUNCHY, "rank": 1}])
    assert H.choose("x", p, {}, wrong) == (p, "")                      # nothing better is right: the safe one stays


def test_a_sound_headline_outside_the_list_gives_way_to_its_first_two_only():
    wrong = lambda p: [] if p["slides"][0]["heading"] in (BLAND["heading"], STRONG["heading"]) else ["slide 1: no"]  # noqa: E731
    rows = [{**PUNCHY, "rank": 1}, {**PUNCHY, "heading": "UPI apps are free of the cap", "rank": 2}, {**STRONG, "rank": 3}]
    p = plan(BLAND["heading"], rows)
    assert H.choose("x", p, {}, wrong) == (p, "")


def test_an_option_with_a_term_the_safe_one_did_not_need_is_passed_over():
    """a blind reader preferred the plain dividend cover to the one with "record date" (1 January)"""
    own = "Indian Oil sets its dividend date"
    rows = [{"heading": "Indian Oil pays ₹3 a share", "dek": "Its record date is 30 December and the shares trade without it after.", "rank": 1},
            {"heading": "Indian Oil pays ₹3 if you own by Tuesday", "dek": "Shares have to be in your account by 30 December; buying that day is too late.", "rank": 2}]
    assert H.choose("x", plan(own, rows), {}, lambda p: [])[0]["slides"][0]["heading"] == rows[1]["heading"]


def test_headline_and_line_are_read_as_one():
    assert H.faults(STRONG["heading"]) and not H.faults(STRONG["heading"], STRONG["dek"])
    assert H.faults(STRONG["heading"], "The limit waits until December 2027.")                       # the line does not rescue it
    assert "again" in H.faults("PhonePe and Google Pay get another year to meet the cap", "Google Pay and PhonePe get another year")[0]


@pytest.mark.parametrize("line", ["You'll see whether eligible airports get scheduled routes.", "Learn how that plan may touch the UPI apps you use.", "See which tax requests turn into Budget decisions.", "Shareholders will get a breakdown of what the board decides.",
                                  "Indian investors can keep track of export duties and company news.", "We’ll explain the panel’s recommendations for readers."])
def test_a_last_line_that_only_promises(line):
    assert W.hollow(line)


@pytest.mark.parametrize("line", ["NPCI has yet to say how the apps will reach the limit.", "The European Parliament must still agree.", "Its shareholders still await a final order.", "Watch for clearance from Brazil's antitrust body.",
                                  "Still undecided: the approvals, and how many shareholders would sell.", "The part to follow: third-party claims pending for more than five years.", "Check the record date before you buy."])
def test_a_last_line_that_tells_where_it_stands(line):
    assert not W.hollow(line)


def test_the_ending_takes_the_plans_open_point_then_what_is_open_in_the_promise():
    p = plan("h", [], reader={"open": "NPCI has yet to say how the two apps get under the limit."})
    assert "promised" in W.ends("x", p) and p["slides"][-1]["dek"].startswith("NPCI has yet to say")
    p = plan("h", [], "You'll see whether eligible airports get scheduled routes.", {"open": "You will learn more."})
    assert W.ends("x", p) and p["slides"][-1]["dek"] == "Still open: whether eligible airports get scheduled routes."
    p = plan("h", [])
    assert W.ends("x", p) == "" and p["slides"][-1]["dek"].startswith("Learn how")          # nothing better is known: it is told to nobody as better
    assert W.ends("off", plan("h", [], reader={"open": "The regulator has yet to decide."})) == ""


def test_a_headline_that_is_the_cover_again_is_written_new_by_the_call_that_writes_the_slide():
    p = plan("PhonePe and Google Pay get one more year", [])
    notes = W.at_plan("x", p, lambda p: [])
    assert [s.get("reword") is not None for s in p["slides"]] == [False, False, True, False] and len(notes) == 1          # slide 2 compares, and is news
    other = [{"heading": "Indian Oil Corporation sets ₹3 dividend cutoff", "dek": "Shares must be in your account by 30 December."}, {"heading": "Rail Vikas Nigam Limited declares a dividend"}, {"heading": "Indian Oil Corporation sets its dividend cutoff"}, {"type": "end"}]
    assert W.retold(other) == [3]


def test_the_other_side_is_read_from_the_article_and_market_talk_is_not():
    said = ("# A limit waits\nThe regulator moved the date by a year. Industry experts have said that such a cap is not very feasible given the scale that the leaders have reached. "
            "However, the stock fell 2% after the news. Smaller lenders argue that the rule makes it harder to grow their loan books. The apps handled more payments in November than in October.")
    assert [x.split()[0] for x in W.other_side([said])] == ["Industry", "Smaller"]
    assert "never as a fact of ours" in W.side_note([said]) and W.side_note(["The stock rose 2%. However, it fell later in the day."]) == ""


def test_the_ask_stays_json_and_plain():
    for x in (H.ASK, W.ASK):
        assert "{{" not in x and json.dumps(x)


@pytest.mark.parametrize("line", ("PhonePe now makes money ahead of its share sale", "Scripbox, manager of ₹22,000 crore, moves towards listing", "Stylam moves its share split to January 8"))
def test_ahead_of_and_moves_to_are_no_empty_phrases(line):
    assert not any("empty" in x for x in H.faults(line, "It made ₹201 crore in six months after a loss."))
    assert any("empty" in x for x in H.faults("Markets look to the year ahead")) and any("empty" in x for x in H.faults("Five stock moves"))


@pytest.mark.parametrize("fields,weak", [
    ({"cta": "Learn how the rule affects you."}, True),
    ({"line": "We’ll explain the next steps."}, True),
    ({"dek": "Learn how the rule affects you.", "cta": "The board must still vote."}, False),
    ({"clip": "end.mp4", "copy": ["Follow The Rupee Magazine", "See which rules change."]}, True),
    ({"clip": "end.mp4", "copy": ["The board must still vote."], "cta": "Learn how it works."}, False),
])
def test_review_the_visible_ending(fields, weak):
    end = {"type": "end", "dek": "The board must still vote.", **fields}
    assert (2 in W.review([{}, end])) == weak


def test_new_plan_cannot_inherit_an_old_takeaway():
    spec = {"slides": [{}, {}, {}], "reader": {"open": "An old decision."}}
    W.keep({"reader": {"open": "Learn how this works."}}, spec)
    assert "reader" not in spec
