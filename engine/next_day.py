"""engine/next_day.py — "tomorrow" on a day before the market is closed (test 21, premarket-2026-12-18-v2: a Friday post promised
"Tomorrow brings Indian investors another look at chip stocks", and the next market day was Monday; E-216).

When the next NSE market day is not the next calendar day, code writes that day's name for "tomorrow": on the follow slide always, on a
story slide when the sentence is about the market. A sentence whose own fact names the day after (its date, its weekday or "tomorrow")
keeps the word: that event does happen on a closed day. Any other "tomorrow" is a finding for the writer, because code cannot know the day.
"""
import re
from datetime import date, timedelta

import market_gate
import morning

WORD = re.compile(r"\btomorrow\b", re.I)
MARKET = re.compile(r"\b(?:markets?|open(?:s|ing)?|clos(?:e|es|ing)|sessions?|trad(?:e|es|ing|ers?)|stocks?|shares?|ind(?:ex|ices)|nifty|sensex|"
                    r"investors?|briefings?|bell|futures)\b", re.I)
FIELDS = ("kicker", "heading", "title", "dek", "sub", "rows", "items", "bullets", "copy", "line", "cta", "follow", "follow3", "lockedCopy")


def name_for(slug, hol=None):
    """the next market day's name when it is not the day after the post's date, else "" """
    day = morning.slug_day(slug)
    if not day:
        return ""
    after = date.fromisoformat(day) + timedelta(days=1)
    if market_gate.market_day(after, hol):
        return ""
    while not market_gate.market_day(after, hol):
        after += timedelta(days=1)
    return f"{after:%A}"


def fact_says(slug, s):
    """the slide's fact is about the day after itself"""
    after = date.fromisoformat(morning.slug_day(slug)) + timedelta(days=1)
    fact = str(s.get("fact") or "")
    return bool(re.search(rf"\btomorrow\b|\b{after:%A}\b|\b{after.day}(?:st|nd|rd|th)? {after:%b}|\b{after:%b}[a-z]* {after.day}\b", fact, re.I))


def texts(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, (list, dict)):
        for x in v.values() if isinstance(v, dict) else v:
            yield from texts(x)


def sentence(text, m):
    """the sentence the word stands in"""
    start = max((e.end() for e in re.finditer(r"[.!?]\s+", text[:m.start()])), default=0)
    end = re.search(r"[.!?](?:\s|$)", text[m.end():])
    return text[start:m.end() + (end.start() if end else len(text))]


def put(text, name, follow):
    return WORD.sub(lambda m: name if follow or MARKET.search(sentence(text, m)) else m.group(0), text)


def apply(slides, slug, hol=None, nums=None):
    """the day's name in place of "tomorrow" → ["slide n: …"]. The cover's words are printed in its picture and are not changed here"""
    name, done = name_for(slug, hol), []
    if not name:
        return done
    for n, s in enumerate(slides[1:], 2):
        if nums is not None and n not in nums or fact_says(slug, s):
            continue

        def walk(v, follow):
            if isinstance(v, str):
                return put(v, name, follow)
            return [walk(x, follow) for x in v] if isinstance(v, list) else {k: walk(x, follow) for k, x in v.items()} if isinstance(v, dict) else v
        for k in FIELDS:
            if k in s and (new := walk(s[k], s.get("type") == "end" or k in ("follow", "follow3"))) != s[k]:
                s[k] = new
                done.append(f"slide {n}: “tomorrow” is {name}, the next market day")
    return list(dict.fromkeys(done))


def read(s, slug, hol=None):
    """what is left for a writer on one slide"""
    name = name_for(slug, hol)
    if not name or fact_says(slug, s):
        return []
    left = next((sentence(t, m) for k in FIELDS for t in texts(s.get(k)) for m in [WORD.search(t)] if m), "")
    return [f"‘{left[:60]}’ says tomorrow, when the market is closed: name the day; the next market day is {name}"] if left else []
