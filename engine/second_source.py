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


def session_quotes(day, names=None):
    def market(pair):
        name, symbol = pair
        if names is not None and name not in names:
            return None
        try:
            return closes(name, symbol, day)
        except (ValueError, OSError, KeyError, IndexError, TypeError):
            return None
    with ThreadPoolExecutor(max_workers=5) as pool:
        return list(filter(None, pool.map(market, INDICES.items())))


def discover(date):
    snapshot = json.loads((morning.OUT / date / "candidates.json").read_text())
    feeds = json.loads(morning.CFG.read_text())["feeds"] + OFFICIAL
    day = datetime.fromisoformat(snapshot["since"])
    with ThreadPoolExecutor(max_workers=4) as pool:
        groups = list(pool.map(feed_items, feeds))
    quotes = session_quotes(day)
    return related(snapshot, [item for group in groups for item in group]), quotes


DAY = re.compile(r"\b(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(?:uary|ruary|ch|il|e|y|ust|t|tember|ober|ember)?\b", re.I)
NOT_CLOSE = re.compile(r"\b(futures?|intraday|gift|sgx|pre-?market|opened|opening|at one point|session high|session low)\b", re.I)


CLOSE = re.compile(r"(?:The )?[A-Z][\w&. ]{2,40} (?:closed|ended) at [\d,.]*\d(?: points)? on (?:[A-Z][a-z]{2,8},? )?\d{1,2} [A-Z][a-z]+(?: \d{4})?(?=[.,;]|\s*\(compare|$)")


def with_change(row, quote):
    """the close with its day's change, both from the exchange's own data. A bare level says nothing: test 21 wrote four slides like
    "S&P 500 closes at 7196.60" on a day it rose 3.19% (E-176)"""
    import fact_pack
    head = CLOSE.match(row["text"])
    m = head and re.match(r"(.*?\bat )([\d,.]*\d)(.*)$", head[0])
    change = float(quote["change"].rstrip("%"))
    if not m or "%" in row["text"]:
        return
    move = f"{'up' if change > 0 else 'down'} {abs(change):.2f}% from the previous close" if abs(change) >= 0.005 else "unchanged"
    tail = row["text"][head.end():]
    row["text"] = f"{m[1]}{float(quote['close']):,.2f}{m[3]}, {move}" + (tail if tail.strip(" .") else ".")
    row["figures"] = sorted("".join(x) for x in fact_pack.norm_figs(row["text"]))


def corroborate(rows, quotes):
    """A dated index close is the authority for that index's figures (2026-12-18: Mint and ET both printed Nasdaq +3.86% /
    24,353.43 mid-session; the 17 Dec close was 24,420.18, +4.14%, and the slide called the wrong one "17 Dec close").
    Per fact: the index's level must round-match the close and its % the close-to-close change (same direction) —
    a mismatch DROPS the fact whatever the news said; only a simple dated close can be verified by
    market data alone. Futures, intraday, GIFT Nifty and another day's figures are not judged."""
    import fig_meaning
    import fact_pack
    for row in rows:
        # "(compare: within a 25,500–26,000 range)" is what the close is measured against, not the close (test 21: a correct Nifty close
        # was dropped for it, E-176)
        text = re.sub(r"\s*\(compare: .*\)\.?$", ".", row.get("text", ""))
        # A separate GIFT/futures clause must not hide a wrong cash close in the same row.
        parts = [part.strip() for part in text.split(";") if part.strip()]
        if len(parts) > 1:
            checks = [{"text": part, "status": "HOLD"} for part in parts]
            corroborate(checks, quotes)
            mismatch = next((part for part in checks if part["status"] == "DROPPED"), None)
            if mismatch:
                row.update(status="DROPPED", reason=mismatch["reason"])
            continue
        for i, q in enumerate(quotes, 1):
            key = fig_meaning.canon({q["name"]}, q["name"])
            date = datetime.fromisoformat(q["date"])
            # "closed at 7196.60 on Thu 17 Dec 2026, its best day since 23 Nov.": the close's date is its own clause's, not the 23rd
            when = (CLOSE.match(text) or [text])[0]
            days = {(int(d), m[:3].lower()) for d, m in DAY.findall(when)}
            years = set(re.findall(r"\b(?:19|20)\d{2}\b", when))
            if days != {(date.day, f"{date:%b}".lower())} or (years and years != {str(date.year)}):
                continue                                   # the fact is about another session
            if NOT_CLOSE.search(text) or re.search(r"\b(?:Nasdaq[ -]?100|Nifty (?:IT|Bank|Auto|Midcap|Next)|Bank Nifty|YTD|year.on.year|weekly|month.to.date)\b", text, re.I):
                continue
            figures = fig_meaning.read(text, fact_pack.NOT_FIGURES)
            mine = [f for f in figures if f["names"] & key and not NOT_CLOSE.search(f["clause"])
                    and f["unit"] in ("", "%")]
            if not mine:
                continue
            change = float(q["change"].rstrip("%"))
            bad = []
            for f in mine:
                if f["unit"] == "%":
                    ok = (fig_meaning.same_number(f"{abs(change):.2f}", f["num"]) and
                          (f["dir"] or "+") == ("+" if change >= 0 else "-"))
                    got = f"{change:+.2f}%"
                else:
                    ok = fig_meaning.same_number(q["close"], f["num"])
                    got = q["close"]
                if not ok:
                    bad.append(f"{f['num']}{f['unit']} (close: {got})")
            if bad:
                row.update(status="DROPPED", reason=f"market_mismatch: {q['name']} {date.day} {date:%b} — " + "; ".join(bad))
                break
            row.setdefault("verified_in", [])
            if f"M{i:02}" not in row["verified_in"]:
                row["verified_in"].append(f"M{i:02}")
            # A price feed cannot verify a causal explanation or an unrelated company claim.
            bare_close = re.fullmatch(re.escape(q["name"]) + r" (?:closed|ended) at [\d,.]+ on \d{1,2} [a-z]+(?: \d{4})?\.?", text, re.I)
            if len(mine) == len(figures) and bare_close:
                row.update(status="OK", reason="dated_market_close")
            if CLOSE.match(row["text"]):
                with_change(row, q)


def saved_quotes(slug):
    if not re.fullmatch(r"premarket-\d{4}-\d{2}-\d{2}(-v\d+)?", slug):
        return []
    try:
        snapshot = json.loads((morning.OUT / morning.slug_day(slug) / "candidates.json").read_text())
        day = datetime.fromisoformat(snapshot["since"])
    except (OSError, ValueError, KeyError):
        from datetime import date
        day = morning.last_close(date.fromisoformat(morning.slug_day(slug)))
    path = morning.ROOT / "studio/carousels" / slug / "market-evidence.json"
    if path.exists():
        quotes = json.loads(path.read_text())
        if quotes and all(q.get("date") == day.date().isoformat() for q in quotes):
            return quotes
    quotes = session_quotes(day)
    if quotes:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(quotes, indent=2) + "\n")
    return quotes


INDEX_LABEL = re.compile(r"^(Nasdaq(?: Composite)?|S&P 500|Dow(?: Jones)?|Nifty(?: 50)?|Sensex)(?:\s+vs\.? (?:prior|previous) close|\s+close)?[,]?\s+(?:on )?\d{1,2} [A-Za-z]+(?: \d{4})?$", re.I)


def check_rows(slug, slides):
    """Validate displayed dated close rows even when facts were prepared manually."""
    if not re.fullmatch(r"premarket-\d{4}-\d{2}-\d{2}(-v\d+)?", slug):
        return []
    from fig_meaning import same_number
    problems = []
    quotes = None
    for i, slide in enumerate(slides, 1):
        for row in slide.get("rows") or []:
            if not isinstance(row, dict):
                continue
            label = str(row.get("name", "")).replace("*", "").strip()
            match = INDEX_LABEL.fullmatch(label)
            if not match:
                continue
            if quotes is None:
                quotes = saved_quotes(slug)
            symbol = match[1].lower().replace(" composite", "")
            symbol = {"dow": "dow jones", "nifty": "nifty 50"}.get(symbol, symbol)
            q = next((x for x in quotes if x["name"].lower() == symbol), None)
            date = datetime.fromisoformat(q["date"]) if q else None
            day = DAY.search(label)
            if not date or not day or (int(day[1]), day[2].lower()) != (date.day, date.strftime("%b").lower()) or (
                    re.search(r"\d{4}$", label) and not label.endswith(str(date.year))):
                problems.append(f"slide {i} {label}: no matching session evidence")
                continue
            level, change = (str(row.get(k) or "").replace(",", "").replace("−", "-").replace("*", "").strip()
                             for k in ("value", "change"))
            if not same_number(q["close"], level) or (change and (not change.endswith("%") or
                    not same_number(q["change"][:-1], change[:-1]))):
                problems.append(f"slide {i} {label}: expected {q['close']} ({q['change']})")
    return problems
