"""engine/edition_clock.py: a past day's post stands on its own day (audit of 2026-12-23, section C and case R06; E-170)"""
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edition_clock as ck  # noqa: E402
import fact_pack  # noqa: E402
import gift_nifty  # noqa: E402
import market_gate  # noqa: E402

PRE, MID = "premarket-2026-12-22", "midday-2026-12-21-v2"
at = lambda s: datetime.fromisoformat(s + "+05:30")  # noqa: E731


@pytest.fixture
def post(tmp_path, monkeypatch):
    for m in (fact_pack, gift_nifty, market_gate):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(market_gate, "holidays", lambda: {"2026-12-25"})
    monkeypatch.delenv("RM_BUILD_REQUEST", raising=False)

    def make(slug):
        d = tmp_path / "studio/carousels" / slug
        d.mkdir(parents=True)
        return d
    return make


def test_the_record_of_a_past_day():
    got = ck.build(PRE, at("2026-12-23T21:00:00"))
    assert got == {"edition": "premarket", "publication_date": "2026-12-22", "market_state": "pre_open", "previous_trading_day": "2026-12-21",
                   "last_session": "2026-12-21", "data_cutoff": "2026-12-22T07:00:00+05:30", "historical_replay": True}


@pytest.mark.parametrize("slug,now,state,last,cutoff", [
    (MID, "2026-12-23T22:00:00", "open", "2026-12-18", "2026-12-21T12:30:00+05:30"),            # at night it was told the 21st had closed
    ("midday-2026-12-20", "2026-12-20T12:30:00", "holiday", "2026-12-18", "2026-12-20T15:29:00+05:30"),
    ("evening-2026-12-21", "2026-12-23T01:00:00", "closed", "2026-12-21", "2026-12-21T19:30:00+05:30"),
    ("premarket-2026-12-28", "2026-12-28T07:00:00", "pre_open", "2026-12-24", "2026-12-28T09:14:00+05:30"),       # over a holiday
])
def test_every_edition_has_its_own_hour(monkeypatch, slug, now, state, last, cutoff):
    monkeypatch.setattr(market_gate, "holidays", lambda: {"2026-12-25"})
    got = ck.build(slug, at(now))
    assert (got["market_state"], got["last_session"], got["data_cutoff"]) == (state, last, cutoff)


def test_the_record_is_written_once(post):
    d = post(PRE)
    first = ck.context(PRE, at("2026-12-22T07:00:00"))
    assert not first["historical_replay"] and json.loads((d / ck.FILE).read_text()) == first
    assert ck.context(PRE, at("2026-12-24T07:00:00")) == first
    assert ck.build("adani-story") == {}


def test_the_market_check_asks_for_the_posts_own_session(post):
    """R06: the same post, run a day later, asked for the 22 December close"""
    post(PRE)
    asked = []
    market_gate.gate("premarket", PRE, at("2026-12-23T18:00:00"), lambda day: asked.append(day.isoformat()) or {})
    assert asked == ["2026-12-21"]


def test_an_article_from_after_the_cutoff_is_no_source(post, monkeypatch):
    d = post(PRE)
    ck.context(PRE, at("2026-12-23T18:00:00"))
    when = {"https://a.in/1": "2026-12-22T06:22:21+05:30", "https://a.in/2": "2026-12-22T14:27:10+05:30", "https://a.in/3": None}
    monkeypatch.setattr(fact_pack, "read_once", lambda _, url: ({"headline": url, "published": when[url], "domain": url[-1],
                                                                "paragraphs": [f"Story {url[-1]} rose {url[-1]}5%."], "words": 4}, "json"))
    for reg in (fact_pack.sources(PRE, list(when)), fact_pack.sources(PRE, list(when), fresh=True)):
        assert [r["ok"] for r in reg] == [True, False, True]
        assert "after this post's cutoff" in reg[1]["why"]
    assert len(list((d / "sources").glob("S*.md"))) == 2


def test_a_date_without_an_hour_is_only_judged_by_its_day(post):
    post(PRE)
    ck.context(PRE, at("2026-12-23T18:00:00"))
    assert ck.too_new(PRE, "2026-12-22") == "" and ck.too_new(PRE, "2026-12-23")
    assert ck.too_new(PRE, "2026-12-22T01:00:00Z") == "" and ck.too_new(PRE, "2026-12-22T02:00:00Z")


def test_todays_gift_nifty_never_lands_on_a_past_post(post, monkeypatch):
    d = post(PRE)
    monkeypatch.setattr(gift_nifty, "fetch", lambda: ({"at": "23-Dec-2026 21:35", "value": "25600", "previousClose": "25500", "pct": "+0.39%"}, ""))
    assert gift_nifty.notes(PRE) == 1
    assert not (d / "gift-nifty.json").exists()


def test_yesterdays_close_is_not_todays(post):
    post(PRE)
    ck.context(PRE, at("2026-12-23T18:00:00"))
    assert ck.wording(PRE, "The buyback price is higher than today's close, which owners keep in mind.")
    assert ck.wording(PRE, "Nifty 50 closed lower today.")
    for fine in ("Nifty 50 closed at 25,465.20 yesterday.", "The IPO closes today.", "Today the board meets."):
        assert ck.wording(PRE, fine) == [], fine
    assert "Monday 21 December 2026" in ck.line(PRE) and "never today's" in ck.line(PRE)
    post("evening-2026-12-21")
    ck.context("evening-2026-12-21")
    assert ck.wording("evening-2026-12-21", "Belrise closed at a record today.") == []


def test_the_blind_reader_reads_on_the_posts_own_day(monkeypatch):
    """test 52 (E-304): a meeting on 22 December had "already passed" for a post of 19 December"""
    import cold_read
    import recheck
    import reviewer_words
    monkeypatch.setattr(reviewer_words, "on", lambda slug: True)
    for prompt in (cold_read.BRIEF, recheck.READ):
        assert "came out on 2026-12-19 and you read it that day" in reviewer_words.reader(prompt, "midday-2026-12-19-v2")


@pytest.mark.parametrize("slug,came,built,ok", [
    ("midday-2026-12-26-v8", "2026-12-26T17:55:32", "2026-12-26T21:20:00", True),        # a Saturday: no session to run ahead of
    ("midday-2026-12-26-v8", "2026-12-26T17:55:32", "2026-12-27T10:00:00", True),        # the retry of the next day
    ("evening-2026-12-22", "2026-12-22T20:40:00", "2026-12-23T01:00:00", True),
    ("midday-2026-12-26-v8", "2026-12-27T09:00:00", "2026-12-27T10:00:00", False),       # another day's news
    ("midday-2026-12-22", "2026-12-22T17:55:00", "2026-12-22T21:00:00", False),          # the market was open at midday: it knows no close
    ("premarket-2026-12-22", "2026-12-22T11:00:00", "2026-12-22T12:00:00", False),
])
def test_a_post_waits_for_the_editors_own_link(post, slug, came, built, ok):
    d = post(slug)
    first = ck.context(slug, at(built))
    said = ck.editors_link(slug, "https://a.in/own", came + "+05:30")
    now = json.loads((d / ck.FILE).read_text())
    assert (said == "") is ok and (ok or "after this post's" in said)
    assert bool(ck.too_new(slug, came + "+05:30", "https://a.in/own")) is not ok
    assert ck.too_new(slug, came + "+05:30", "https://a.in/feed")                      # a story from the feed keeps the edition's hour
    assert {k: now[k] for k in first} == first and ck.moment(slug, at(built)) == min(at(built), datetime.fromisoformat(first["data_cutoff"]))
    assert ("except the editor's own article" in ck.line(slug)) is ok
