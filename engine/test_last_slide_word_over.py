"""a last slide one word over, and a move told against the last session's close, need no second plan call (midday-2026-12-17-v3, midday-2026-12-26-v6)"""
import pytest

import carousel
import editorial_coordinator as ec
import meaning_words

SIEMENS = "Siemens shares traded around 2% higher in early trade on 17 December 2026."


def settled(monkeypatch, last, dek, others=()):
    plan = {"follow": {"slide3": "", "last": last}, "slides": [{"n": 1}, {"n": 8, "heading": last, "dek": dek}]}

    def validate(p, *_):
        n = carousel.words(f"{p['follow']['last']} {p['slides'][-1]['dek']}")
        return [*others, *([f"slide 8 and follow.last (the last slide prints follow.last and slide 8's dek): {n} words (≤ 24: one line + the follow)"] if n > 24 else [])]
    monkeypatch.setattr(ec, "validate", validate)
    return ec.local_repairs(plan, validate(plan), 8, "", "midday-2026-12-17-v3", None)


def test_the_follow_line_gives_a_word(monkeypatch):
    plan, left = settled(monkeypatch, "Follow The Rupee Magazine to see how Siemens Limited earnings change.",
                         "Siemens Limited readers can see what the next results change about the price-to-profit comparison.", ["slide 2: another fault"])
    assert left == ["slide 2: another fault"]
    assert plan["follow"]["last"] == plan["slides"][-1]["heading"] == "Follow The Rupee Magazine for how Siemens Limited earnings change."


def test_the_readers_give_a_word(monkeypatch):
    plan, left = settled(monkeypatch, "Follow The Rupee Magazine for what IPO drafts tell you.", "New IPO readers can tell a draft filing from an offer they can apply for.")
    assert left == [] and plan["slides"][-1]["dek"] == "IPO readers can tell a draft filing from an offer they can apply for."


@pytest.mark.parametrize("dek", ["Readers of Siemens Limited can see what the next results change about the price-to-profit comparison of peers.",
                                 "New Delhi's IPO buyers can tell a draft filing from an offer they can apply for this month."])
def test_no_other_word_goes(monkeypatch, dek):
    plan, left = settled(monkeypatch, "Follow The Rupee Magazine for what IPO drafts tell you.", dek)
    assert left and plan["slides"][-1]["dek"] == dek


@pytest.mark.parametrize("day,fact,ok", [
    ("Wednesday", SIEMENS, True),
    ("Tuesday", SIEMENS, False),
    ("Friday", SIEMENS.replace("17 December", "21 December"), True),            # a Monday
    ("Thursday", SIEMENS.replace("17 December", "28 December"), True),          # a Monday after the Christmas holiday
    ("Friday", SIEMENS.replace("17 December", "28 December"), False)])
def test_the_last_sessions_close_needs_no_source(day, fact, ok):
    assert (not meaning_words.swapped(f"Early trade vs {day}’s close up around 2%", [fact], 2026, slide=True)) is ok


def test_another_use_of_that_day_still_needs_one():
    assert meaning_words.swapped("Siemens shares rose 2% on Wednesday", [SIEMENS], 2026, slide=True)
