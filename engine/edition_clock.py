#!/usr/bin/env python3
"""engine/edition_clock.py: the day and hour a post stands in (editor's audit, 2026-12-23, section C).

  python3 engine/edition_clock.py <slug>      the post's fixed record (free)

A post is about one moment: a pre-market post knows nothing after the open, a midday post nothing after the close. A build that runs
later, a retry in the evening or a test of last week's post, used to read the wall clock: premarket-2026-12-22 was rebuilt on
23 December with articles from 14:27 on the 22nd, and a midday post rebuilt at night was told its day's session had closed.

The market stage writes studio/carousels/<slug>/market-context.json; every later run of the post reads that file:
  {edition, publication_date, market_state (pre_open|open|closed|holiday), previous_trading_day, last_session, data_cutoff, historical_replay}
A live build may use what came out until its edition's window ends. A build on a later day stands at the edition's own post time.
"""
import json
import re
import sys
from datetime import date, datetime, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import market_gate  # noqa: E402
from market_gate import IST  # noqa: E402

FILE = "market-context.json"
#              post time (a replay)  the window's end (live)
HOURS = {"premarket": (time(7, 0), time(9, 14)),
         "midday": (time(12, 30), time(15, 29)),
         "postmarket": (time(19, 30), time(23, 59)),      # built from the close; market_gate.py stops asking at 19:00
         "evening": (time(19, 30), time(23, 59))}
SAID = {"pre_open": "before the market opens", "open": "while the market is open", "closed": "after the market closed",
        "holiday": "on a day the market is shut"}


def parse(slug):
    m = re.match(r"(premarket|midday|postmarket|evening)-(\d{4}-\d{2}-\d{2})(?:-v?\d+)?$", slug or "")
    return (m[1], date.fromisoformat(m[2])) if m else (None, None)


def build(slug, now=None):
    """the record from the slug and the clock; {} for a post that belongs to no edition"""
    edition, day = parse(slug)
    if not edition:
        return {}
    now = (now or datetime.now(IST)).astimezone(IST)
    replay = now.date() > day
    at = HOURS[edition][0 if replay else 1]
    trading, before = market_gate.market_day(day), market_gate.previous_market_day(day)
    state = ("holiday" if not trading else "pre_open" if edition == "premarket" else "closed" if edition != "midday" else "open")
    return {"edition": edition, "publication_date": day.isoformat(), "market_state": state, "previous_trading_day": before.isoformat(),
            "last_session": (day if state == "closed" else before).isoformat(),
            "data_cutoff": datetime.combine(day, at, IST).isoformat(), "historical_replay": replay}


def folder(slug):
    return market_gate.ROOT / "studio/carousels" / str(slug)


def saved(slug):
    try:
        return json.loads((folder(slug) / FILE).read_text())
    except (OSError, ValueError):
        return {}


def context(slug, now=None):
    """the post's record, written the first time it is asked for and the same ever after"""
    got = saved(slug)
    if got.get("data_cutoff"):
        return got
    got = build(slug, now)
    if got and folder(slug).is_dir():
        (folder(slug) / FILE).write_text(json.dumps(got, indent=1) + "\n")
    return got


def moment(slug, now=None):
    """the time a check of market data stands at: now, but never past the post's cutoff"""
    now = (now or datetime.now(IST)).astimezone(IST)
    c = context(slug, now)
    return min(now, datetime.fromisoformat(c["data_cutoff"])) if c else now


def too_new(slug, published, url=""):
    """why an article may not be used, or "": it came out after the post's cutoff. A page without a date is let through, as before"""
    c = saved(slug) or build(slug)
    try:
        when = datetime.fromisoformat(str(published or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return ""
    if not c or url and url == c.get("editors_link"):
        return ""
    end = datetime.fromisoformat(c["data_cutoff"])
    when = when if when.tzinfo else when.replace(tzinfo=IST)
    if len(str(published).strip()) <= 10:                     # a date with no hour: only a later day is certainly too new
        return f"published {when:%d %b}, after this post's day" if when.date() > end.date() else ""
    return f"published {when.astimezone(IST):%d %b %H:%M}, after this post's cutoff of {end:%d %b %H:%M} IST" if when > end else ""


def editors_link(slug, url, published):
    """→ why the editor's own link may not be used, or "". The link is the story, so a post on a shut market or after the close may stand on
    an article that came out later the same day: the gold loan and India-EU stories (midday-2026-12-26-v8, -v9) came out on a Saturday at
    17:55 and 16:05, and a midday edition's 15:29 refused both. Only this one link: feeds, prices and closes keep the edition's own hour,
    and on a trading day a midday post still knows nothing of that day's close"""
    c = context(slug)
    late = too_new(slug, published, url)
    if not late or c["market_state"] in ("pre_open", "open") or len(str(published).strip()) <= 10:
        return late
    when = datetime.fromisoformat(str(published).strip().replace("Z", "+00:00"))
    when = (when if when.tzinfo else when.replace(tzinfo=IST)).astimezone(IST)
    if when.date().isoformat() != c["publication_date"]:
        return late
    (folder(slug) / FILE).write_text(json.dumps({**c, "editors_link": url, "link_published": when.isoformat()}, indent=1) + "\n")
    return ""


def day_text(iso):
    d = date.fromisoformat(iso)
    return f"{d:%A} {d.day} {d:%B %Y}"


def line(slug):
    """the dates as one sentence for a model"""
    c = saved(slug)
    if not c:
        return ""
    today = "" if c["last_session"] == c["publication_date"] else " Today has no close yet: call that close yesterday's or by its date, never today's."
    own = f", except the editor's own article of {c['link_published'][11:16]} IST" if c.get("link_published") else ""
    return (f"DATES: this post is for {day_text(c['publication_date'])}, {SAID[c['market_state']]}. "
            f"The last finished session is {day_text(c['last_session'])}.{today} Nothing after {c['data_cutoff'][11:16]} IST that day is known{own}.")


TODAYS_CLOSE = re.compile(r"(?i)\btoday[’']s\s+(?:\w+\s+)?close\b|\bclosed\b[^.!?;]{0,60}\btoday\b|\btoday\b[^.!?;]{0,40}\bclosed\b")


def wording(slug, text):
    """a post built before its day's close may not speak of today's close (premarket-2026-12-23, slide 6)"""
    c = saved(slug)
    if not c or c["last_session"] == c["publication_date"] or c["market_state"] == "holiday":
        return []
    return [f"“{m[0]}”: today's session has not closed when this post goes out; the last close is from {day_text(c['last_session'])}"
            for m in [TODAYS_CLOSE.search(str(text or "").replace("*", ""))] if m]


if __name__ == "__main__":
    if len(sys.argv) != 2 or not parse(sys.argv[1])[0]:
        sys.exit(__doc__)
    print(json.dumps(saved(sys.argv[1]) or build(sys.argv[1]), indent=1))
