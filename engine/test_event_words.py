"""Wording of market events (Archit's audit of 2026-12-23, cases R03, R05, R07): the three sentences that misled in premarket-2026-12-23 are put
right by code from the facts, the other events steer a rewrite, and correct copy from the saved posts stays as it is."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import event_words as e  # noqa: E402

PRE = "premarket-2026-12-23"
BUYBACK = ["Vedanta Aluminium fixed Tue 29 Dec 2026 as the record date for its ₹3,400 crore share buyback."]
OIL = ["Brent crude climbed above $91 a barrel on Tue 22 Dec 2026, extending gains for the fifth session on Middle East tensions."]


@pytest.mark.parametrize("was, now, facts", [
    ("The board approved purchases worth ₹3,400 crore; shareholders must hold the shares by Tuesday, 29 December.",      # R07
     "The board approved purchases worth ₹3,400 crore; the record date is Tuesday, 29 December.", BUYBACK),
    ("You need to buy shares by 29 December.", "The record date is 29 December.", BUYBACK),
    ("The buyback price is higher than today's close.", "The buyback price is higher than Tuesday's close.", BUYBACK),    # R05
    ("Nifty closed lower today.", "Nifty closed lower on Tuesday.", OIL),
    ("Brent above $91 lifts fuel costs", "Brent above $91 could lift fuel costs", OIL)])                                # R03
def test_code_puts_the_failed_sentences_right(was, now, facts):
    assert e.fix(was, PRE, facts) == now
    assert e.check([was], PRE, facts) and not e.check([now], PRE, facts)


@pytest.mark.parametrize("text, slug, facts", [
    ("Vedanta Aluminium shareholders on the 29 December record date could qualify.", PRE, BUYBACK),
    ("The last day to buy is 28 December.", PRE, BUYBACK),
    ("Investors must buy the shares by 28 December.", PRE, BUYBACK),                       # not the record date: a fact may give it
    ("Nifty fell below today's close.", "postmarket-2026-12-23", OIL),
    ("Watch today's close.", PRE, OIL), ("Shares unlock after today's close.", "midday-2026-12-21", OIL),
    ("Middle East tensions lift crude", PRE, OIL), ("Costlier crude can raise paint makers' costs.", PRE, OIL),
    ("Brent climbs, puts India's import bill in focus", PRE, OIL),
    ("Dearer crude lifts prices, weakens the rupee and raises borrowing costs.", PRE, OIL),
    ("Crude raises fuel costs", PRE, ["Airlines said fuel costs rose 9% as crude climbed."]),    # the source says it
    ("Indian exporters now face a 17% tariff.", PRE, ["The US imposed a 17% tariff on 15 December; more duties are proposed."]),
    ("Acme raised ₹500 crore.", PRE, ["Acme raised ₹500 crore and plans more."]),
    ("GAIL declared an FY27 interim dividend.", PRE, ["GAIL declared an interim dividend of ₹5."])])
def test_correct_copy_is_left_alone(text, slug, facts):
    assert e.fix(text, slug, facts) == text and not e.check([text], slug, facts)


@pytest.mark.parametrize("text, fact, word", [
    ("GAIL paid a dividend of ₹5.", "GAIL declared an interim dividend of ₹5 a share.", "declared"),
    ("Acme listed at ₹210.", "Acme's IPO price band is ₹200 to ₹210.", "issue price"),
    ("Profit rose 12% from the previous quarter.", "Profit rose 12% year-on-year.", "year ago"),
    ("Acme raises ₹500 crore.", "Acme's board approved a plan to raise ₹500 crore.", "not raised yet"),
    ("Indian exporters now face a 17% duty.", "Indian goods could face a 17% duty under the proposed measures.", "proposed")])
def test_the_other_events_steer_a_rewrite(text, fact, word):
    assert any(word in x for x in e.check([text], PRE, [fact]))
    assert e.fix(text, PRE, [fact]) == text


def test_prompt_lines_only_for_the_events_in_the_facts():
    got = e.rules(PRE, BUYBACK)
    assert "record date" in got and "Tuesday's close" in got and "Oil" not in got and "IPO" not in got
    assert e.rules("postmarket-2026-12-23", ["Nifty rose."]) == ""


def test_slides_keep_figures_and_locks_in_step():
    pack = {"F1": {"text": OIL[0]}, "F3": {"text": BUYBACK[0]}}
    slides = [{}, {"heading": "Brent above $91 lifts fuel costs", "lockedCopy": {"heading": "Brent above $91 lifts fuel costs"}, "cite": ["F1"],
                   "bullets": ["Watch transport costs."]},
              {"dek": "Shareholders must hold the shares by 29 December.", "cite": ["F9"], "rows": [{"name": "Close", "value": "₹343.75"}]}]
    was = copy.deepcopy(slides)
    assert len(e.apply(slides, PRE, pack)) == 2
    assert slides[1]["heading"] == slides[1]["lockedCopy"]["heading"] == "Brent above $91 could lift fuel costs"
    assert slides[2]["dek"] == "The record date is 29 December." and slides[2]["rows"] == was[2]["rows"]      # the date's fact sits on another slide
    assert slides[1]["bullets"] == was[1]["bullets"] and not e.read(slides, PRE, pack)


def test_a_repair_answer_is_put_right_before_it_is_judged(monkeypatch):
    import repair_round as rr
    spec = {"slug": PRE, "slides": [{}, {"block": "para", "heading": "Vedanta Aluminium shares closed at ₹343.75", "dek": "Holders saw a small fall.",
                                         "copy": ["The buyback covers part of the shares."], "cite": ["F1"]}, {}]}
    monkeypatch.setattr(rr, "complaints", lambda *_: {})
    monkeypatch.setattr(rr, "writing", lambda *_: {})
    note, why = rr.one_answer(spec, 2, [rr.finding("copy", "the line says nothing new", 2)], {"copy": ["The offer price is higher than today's close."]},
                              {"F1": {"text": "The offer price is above the close.", "status": "OK"}}, None)
    assert not why and spec["slides"][1]["copy"] == ["The offer price is higher than Tuesday's close."]


RECORD = ["Indian Oil set 30 December as the record date for its dividend"]


def test_the_record_date_wording_keeps_its_subject():
    """"Indian Oil shareholders must hold by 30 December" was printed as "Indian Oil the record date is 30 December" (E-323)"""
    import event_words
    said = lambda x: event_words.fix(x, "premarket-2026-12-28", RECORD)  # noqa: E731
    for old, new in (
        ("To get ₹3, Indian Oil shareholders must hold the share by 30 December.", "To get ₹3, the record date for Indian Oil shareholders is 30 December."),
        ("Shareholders of Indian Oil must hold the shares by 30 December to get the dividend.", "The record date for shareholders of Indian Oil to get the dividend is 30 December."),
        ("HDFC Bank's investors should buy the stock by 30 December, analysts say.", "The record date for HDFC Bank's investors is 30 December, analysts say."),
        ("You must hold Indian Oil shares by 30 December.", "The record date for Indian Oil shares is 30 December."),
        ("So shareholders need to hold the stock by 30 December.", "So the record date is 30 December."),
        ("All eligible shareholders must hold by 30 December.", "The record date is 30 December."),
    ):
        assert said(old) == new
    # a clause code can't read whole stays as it is, and the writer is told
    for x in ("Investors who want the dividend must own the shares by 30 December.", "The company says holders must own it by 30 December.",
              "Shareholders must hold by 30 December and wait."):
        assert said(x) == x and event_words.check([x], "premarket-2026-12-28", RECORD)


def test_the_record_date_wording_keeps_the_affected_group():
    """code's own correction took the group off the slide, and the plan was sent back for it (Account 2, rehearsal of 28 December)"""
    import event_words
    pack = {"F01": {"text": "Vedanta Aluminium Metal will buy back shares, with a record date of 29 December"}}
    for k, v in (("dek", "Vedanta Aluminium Metal shareholders must hold by 29 December."), ("copy", ["Shareholders must hold by 29 December."])):
        s = {"who": "Vedanta Aluminium Metal shareholders", "heading": "Vedanta Aluminium Metal will spend ₹3,400 crore", "cite": "F01", k: v}
        event_words.apply([s], "premarket-2026-12-28", pack)
        assert "The record date for Vedanta Aluminium Metal shareholders is 29 December." in (s[k] if k == "dek" else s[k][0])


def test_an_oil_companys_own_rise_is_no_guess():
    import event_words
    said = lambda x: event_words.fix(x, "premarket-2026-12-28", [])  # noqa: E731
    for x in ("Indian Oil raises pump prices.", "Oil India cuts costs."):
        assert said(x) == x and not event_words.check([x], "premarket-2026-12-28", [])
    assert said("Costly Brent crude hits margins.") == "Costly Brent crude could hit margins."


def test_an_old_day_keeps_its_year():
    """a 52-week low of 24 December 2025 was told as "their December low" on 26 December 2026, two slides after that week's close (midday-2026-12-26-v7)"""
    import event_words
    slug, low = "midday-2026-12-26-v7", ["The shares dipped to a 52-week low of ₹247.62 on December 24, 2025."]
    said = lambda x, facts=low: event_words.with_year(x, slug, facts)  # noqa: E731
    assert said("Shares hit their December low") == "Shares hit their December 2025 low"
    assert said("On 24 December, a share cost ₹247.62. That December day was the low.") == "On 24 December 2025, a share cost ₹247.62. That December day was the low."
    assert said("The low came on December 24.") == "The low came on December 24, 2025."
    for x, facts in (("On 24 December 2025 the share cost ₹247.62.", low), ("The bank spoke on 26 December.", low), ("The high came in November.", low),
                     ("The peak was on 17 November.", ["a 52-week high on November 17, 2026"]),                                     # this year's
                     ("The share closed on 24 December.", [*low, "The share closed at ₹308.40 on December 24, 2026."]),             # a newer fact shares the day
                     ("It ran from 3 December to 24 December.", ["sold between December 3 and December 24, 2025"]),                 # a span is the writer's
                     ("The March rally may last.", low)):
        assert said(x, facts) == x
    assert event_words.with_year("On 24 December it fell.", "midday-2026-01-05", low) == "On 24 December it fell."                    # twelve days ago
    s = {"kicker": "December low", "heading": "Shares hit their December low", "cite": "F06", "lockedCopy": {"heading": "x"}}
    assert len(event_words.apply([s], slug, {"F06": {"text": low[0]}})) == 2 and s["lockedCopy"]["heading"] == s["heading"] and "2025" in s["kicker"]
