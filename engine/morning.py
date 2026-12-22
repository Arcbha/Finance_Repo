#!/usr/bin/env python3
"""engine/morning.py — gather the pre-market news and rank what a trader/investor needs before 9:15 (editor, 2026-11-25:
"at 8 AM fetch the news items from ET, Mint and Google News, figure out the top 4–5 things before market start which
are useful for a trader/investor").

    python3 engine/morning.py gather [--date YYYY-MM-DD] [--top 15] [--session pre|post]
        --session post (editor 2026-11-26, the post-market post): news since that day's 09:15 open instead of the last
        close → news/morning/<date>/post-candidates.json + .md
        reads every feed in studio/schedule/morning.json (Mint + ET section RSS — streamlined, editor 2026-11-26) for news since the last
        market close (15:30 IST of the previous trading day), clusters the same story across outlets, scores it and
        writes news/morning/<date>/candidates.json + candidates.md (the shortlist; the storyteller picks the final 4–5)

Scoring (a shortlist, not the decision): + outlets covering the story (the strongest signal) + pre-market weight of its
topic (global cues, GIFT Nifty, FII/DII flows, results and stocks to watch, RBI/Fed, crude, rupee, IPOs, block deals,
SEBI) + recency. Opinion/explainer/"should you buy" items are pushed down. Google News links are redirects: the agent
reads each story from the outlet's own page (engine/article.py), two sources per figure as always, and never names
the outlet on screen (T36).
"""
import argparse, html, json, re, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / "studio/schedule/morning.json"
OUT = ROOT / "news/morning"
IST = ZoneInfo("Asia/Kolkata")
UA = "Mozilla/5.0 (compatible; RupeeMagazineStudio/1.0; feed reader)"
STOP = set("a an the to of in on for and or is are as at by with after from its it this that be was were will has have "
           "today now how why what who should you your can may amid over up down vs new day check here live updates "
           "stock stocks share shares market markets india indian".split())


def slug_day(slug):
    """the post's date: premarket-2026-12-23 and its rehearsal or rebuild premarket-2026-12-23-v9 are the same day ("" = no date)"""
    m = re.search(r"(\d{4}-\d{2}-\d{2})(?:-v\d+)?$", str(slug or ""))
    return m[1] if m else ""


def fetch(url):
    """polite: Google News answers 429 to a burst, so its searches are spaced and retried once"""
    google = "news.google." in url
    for attempt in range(2):
        if google:
            time.sleep(2.5 if attempt == 0 else 12)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt:
                raise


def parse_feed(raw, outlet):
    out = []
    root = ET.fromstring(raw)
    for it in root.iter("item"):
        title = html.unescape((it.findtext("title") or "").strip())
        src = it.find("source")
        o = outlet
        if src is not None and src.text:                       # Google News: "Headline - Outlet" + <source>
            o = src.text.strip()
            title = re.sub(r"\s+-\s+" + re.escape(o) + r"\s*$", "", title)
        try:
            when = parsedate_to_datetime(it.findtext("pubDate") or "")
        except Exception:
            when = None
        desc = re.sub(r"<[^>]+>", " ", html.unescape(it.findtext("description") or ""))
        out.append({"title": title, "link": (it.findtext("link") or "").strip(), "outlet": o, "via": outlet,
                    "published": when.astimezone(IST).isoformat() if when else "", "summary": re.sub(r"\s+", " ", desc).strip()[:300]})
    return out


def last_close(day):
    """15:30 IST of the trading day before `day` (weekends skipped; exchange holidays: studio/schedule/market-holidays.json)"""
    hol = set()
    hp = ROOT / "studio/schedule/market-holidays.json"
    if hp.exists():
        for v in json.loads(hp.read_text()).values():
            hol |= set(v) if isinstance(v, list) else set()
    d = day - timedelta(days=1)
    while d.weekday() >= 5 or d.isoformat() in hol:
        d -= timedelta(days=1)
    return datetime(d.year, d.month, d.day, 15, 30, tzinfo=IST)


def tokens(t):
    return {w for w in re.findall(r"[a-z0-9₹$%.]+", t.lower()) if w not in STOP and len(w) > 2}


def cluster(items):
    groups = []
    for it in items:
        tk = tokens(it["title"])
        for g in groups:
            inter = len(tk & g["tokens"])
            if tk and inter / max(1, min(len(tk), len(g["tokens"]))) >= 0.5 and inter >= 3:
                g["items"].append(it); g["tokens"] |= tk
                break
        else:
            groups.append({"tokens": tk, "items": [it]})
    return groups


def score(g, cfg, now):
    outlets = {i["outlet"].lower() for i in g["items"]}
    sections = {(i["outlet"], i.get("section", "")) for i in g["items"]}
    text = " ".join(i["title"] + " " + i["summary"] for i in g["items"]).lower()
    s, why = 5.0 * len(outlets) + 1.5 * len(sections), [f"{len(outlets)} outlet(s), {len(sections)} section(s)"]
    for topic, (w, words) in cfg["topics"].items():
        if any(re.search(r"\b" + re.escape(k) + r"\b", text) for k in words):
            s += w; why.append(topic)
    for k in cfg["penalise"]:
        if k in text:
            s -= 3; why.append(f"-{k}")
            break
    newest = max((i["published"] for i in g["items"] if i["published"]), default="")
    if newest:
        age_h = (now - datetime.fromisoformat(newest)).total_seconds() / 3600
        s += max(0.0, 3 - age_h / 4); why.append(f"{age_h:.0f}h old")
    return round(s, 1), why, newest


def gather(day, top, session="pre"):
    cfg = json.loads(CFG.read_text())
    now = datetime.now(IST)
    since = last_close(day) if session == "pre" else datetime(day.year, day.month, day.day, 9, 15, tzinfo=IST)
    pre = "" if session == "pre" else "post-"
    items, errors = [], []
    for f in cfg["feeds"]:
        try:
            items += [i | {"section": f.get("section", "")} for i in parse_feed(fetch(f["url"]), f["outlet"])]
        except Exception as e:
            errors.append(f"{f['outlet']} {f['url'][:70]}: {type(e).__name__} {str(e)[:80]}")
    fresh = [i for i in items if not i["published"] or datetime.fromisoformat(i["published"]) >= since]
    seen, uniq = set(), []
    for i in fresh:
        k = re.sub(r"\W+", "", i["title"].lower())[:80]
        if k not in seen:
            seen.add(k); uniq.append(i)
    ranked = []
    for g in cluster(uniq):
        s, why, newest = score(g, cfg, now)
        direct = [i for i in g["items"] if "news.google." not in urlparse(i["link"]).netloc]
        lead = (direct or g["items"])[0]
        ranked.append({"score": s, "headline": lead["title"], "why": why, "newest": newest,
                       "outlets": sorted({i["outlet"] for i in g["items"]}),
                       "links": [i["link"] for i in direct][:4] or [i["link"] for i in g["items"]][:2],
                       "titles": [i["title"] for i in g["items"]][:5], "summary": lead["summary"]})
    ranked.sort(key=lambda r: -r["score"])
    folder = OUT / day.isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    data = {"date": day.isoformat(), "gathered": now.isoformat(timespec="minutes"), "since": since.isoformat(),
            "items_read": len(items), "fresh": len(uniq), "feed_errors": errors, "candidates": ranked[:top]}
    (folder / f"{pre}candidates.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    md = [f"# {'Pre' if session == 'pre' else 'Post'}-market candidates · {day.isoformat()} (gathered {now:%H:%M} IST, news since {since:%a %d %b %H:%M})",
          f"{len(items)} items read, {len(uniq)} fresh, {len(ranked)} stories. Feed errors: {len(errors)}.", ""]
    for n, r in enumerate(ranked[:top], 1):
        md += [f"{n}. **{r['headline']}** — score {r['score']} ({', '.join(r['why'])})",
               f"   outlets: {', '.join(r['outlets'])}", *[f"   - {l}" for l in r["links"]], ""]
    if errors:
        md += ["## Feed errors", *[f"- {e}" for e in errors]]
    (folder / f"{pre}candidates.md").write_text("\n".join(md) + "\n")
    print(f"✓ {len(items)} items · {len(uniq)} fresh since {since:%a %H:%M} · top {min(top, len(ranked))} → {folder.relative_to(ROOT)}/{pre}candidates.md")
    for n, r in enumerate(ranked[:min(top, 8)], 1):
        print(f"  {n}. [{r['score']}] {r['headline'][:90]} ({len(r['outlets'])} outlets)")
    for e in errors:
        print("  ✗ feed", e)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["gather"])
    ap.add_argument("--date"); ap.add_argument("--top", type=int, default=15); ap.add_argument("--session", choices=["pre", "post"], default="pre")
    a = ap.parse_args()
    day = datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else datetime.now(IST).date()
    gather(day, a.top, a.session)
