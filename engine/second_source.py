"""Bounded, read-only source discovery for a dated morning edition."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo

import morning

OFFICIAL = [
    {"outlet": "RBI", "url": "https://www.rbi.org.in/pressreleases_rss.xml"},
    {"outlet": "PIB", "url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3"},
    {"outlet": "NSE", "url": "https://nsearchives.nseindia.com/content/RSS/Online_announcements.xml"},
]
INDICES = {"Nasdaq": "^IXIC", "S&P 500": "^GSPC", "Dow Jones": "^DJI", "Nifty 50": "^NSEI",
           "Sensex": "^BSESN"}


def host(url):
    return (urlsplit(url).hostname or "").lower().removeprefix("www.")


def feed_items(feed):
    try:
        items = morning.parse_feed(morning.fetch(feed["url"]), feed["outlet"])
        domain = host(feed["url"])
        return [x for x in items if x["link"].startswith("https://") and
                (host(x["link"]) == domain or host(x["link"]) in {
                    "NSE": {"nseindia.com", "nsearchives.nseindia.com"},
                    "RBI": {"rbi.org.in", "website.rbi.org.in"}}.get(feed["outlet"], set()))]
    except (OSError, ValueError, morning.ET.ParseError):
        return []


def related(snapshot, items, limit=3):
    """Rank leads only. Headlines and feed summaries never count as evidence."""
    since, cutoff = (datetime.fromisoformat(snapshot[k]) for k in ("since", "gathered"))
    stories = snapshot["candidates"][:5]
    used = {link for c in stories for link in c["links"]}
    scores = {}
    for item in items:
        link = item["link"]
        if link in used or not item.get("published"):
            continue
        if not since <= datetime.fromisoformat(item["published"]) <= cutoff:
            continue
        tokens = morning.tokens(item["title"] + " " + item["summary"])
        for story in stories:
            if host(link) in {host(x) for x in story["links"]}:
                continue
            common = tokens & morning.tokens(story["headline"] + " " + story["summary"])
            if len(common) < 2 or not any(len(t) >= 5 for t in common):
                continue
            score = len(common) + 5 * (item["outlet"] in ("RBI", "PIB", "NSE"))
            scores[link] = max(scores.get(link, 0), score)
    return sorted(scores, key=lambda url: (-scores[url], url))[:limit]


def closes(name, symbol, day, fetch=morning.fetch):
    """Return only the requested completed trading session. Never substitute a latest quote."""
    start = int((day - timedelta(days=6)).timestamp())
    end = int((day + timedelta(days=2)).timestamp())
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe='')}?interval=1d&period1={start}&period2={end}"
    result = json.loads(fetch(url))["chart"]["result"][0]
    if result["meta"]["symbol"] != symbol:
        return None
    tz = ZoneInfo(result["meta"]["exchangeTimezoneName"])
    values = result["indicators"]["quote"][0]["close"]
    rows = sorted((datetime.fromtimestamp(t, tz).date(), p) for t, p in zip(result["timestamp"], values)
                  if p and p > 0 and datetime.fromtimestamp(t, tz).date() <= day.date())
    if len(rows) < 2 or rows[-1][0] != day.date():
        return None
    close, previous = rows[-1][1], rows[-2][1]
    return {"url": url, "date": day.date().isoformat(), "name": name, "close": f"{close:.2f}",
            "change": f"{100*(close/previous-1):+.2f}%"}


def discover(date):
    snapshot = json.loads((morning.OUT / date / "candidates.json").read_text())
    feeds = json.loads(morning.CFG.read_text())["feeds"] + OFFICIAL
    day = datetime.fromisoformat(snapshot["since"])
    title = " ".join(c["headline"] for c in snapshot["candidates"][:5])
    def market(pair):
        name, symbol = pair
        if name not in title:
            return None
        try:
            return closes(name, symbol, day)
        except (ValueError, OSError, KeyError, IndexError, TypeError):
            return None
    with ThreadPoolExecutor(max_workers=4) as pool:
        groups = list(pool.map(feed_items, feeds))
        quotes = list(filter(None, pool.map(market, INDICES.items())))
    return related(snapshot, [item for group in groups for item in group]), quotes


def corroborate(rows, quotes):
    """One matched news article plus one exact dated index close. Intraday and futures are excluded."""
    import fig_meaning
    import fact_pack
    for row in rows:
        if row["status"] != "HOLD" or len(row["verified_in"]) != 1:
            continue
        text = row["text"]
        for i, q in enumerate(quotes, 1):
            date = datetime.fromisoformat(q["date"])
            day = f"{date.day} {date:%b}"
            if not re.fullmatch(re.escape(q["name"]) + r" (?:closed|ended) at [\d,.]+ on " +
                                re.escape(day) + r"\.?", text, re.I):
                continue
            figures = fig_meaning.read(text, fact_pack.NOT_FIGURES)
            if len(figures) == 1 and fig_meaning.same_number(figures[0]["num"], q["close"]):
                row["verified_in"].append(f"M{i:02}")
                row.update(status="OK", reason="dated_market_close")
                break
