#!/usr/bin/env python3
"""engine/article.py — read a news story from its link (editor, 2026-11-25: "I give a link and the agent reads the
story from that hyperlink, from the chat as well as RM Inbox, not just screenshots — Mint, ET …").

    python3 engine/article.py <url> [--slug S] [--kind reel|carousel|poster] [--note "…"]
        fetch the article → news/inbox/<slug>/article.md (+ article.json) and create/merge meta.json
        (url, headline, published, source → engine/source_guard.py keeps the source off screen). Slug from the headline
        when not given. Prints the slug on the last line.
    python3 engine/article.py --pending
        every news/inbox/*/meta.json that has a "url" (or "leads") not read yet → read it. Run by .github/workflows/
        news.yml when RM Inbox (or anyone) commits a meta.json with a link, and safe to run any time.
    python3 engine/article.py --leads <slug>
        also read the meta.json "leads" (second sources) → news/inbox/<slug>/leads/NN.md

How: a plain HTTPS fetch first; if the page carries no article text, a headless Chromium (Playwright) renders it.
Text comes from the page's NewsArticle JSON-LD (articleBody — Mint, ET, Business Standard, Moneycontrol, BusinessToday
… all publish it), else from the <article> paragraphs. A paywalled or truncated story is marked "partial": the agent then
asks the editor for screenshots of the rest. Never disguises itself or works around a paywall or a refusal: a page
that refuses is reported in plain words, and screenshots stay the fallback.

Screenshots and links mix: a story can have both. A transcription the editor's screenshots produced stays in
article.md; a fetched text then goes to article-link.md. Agents read every news/inbox/<slug>/article*.md.
The link's text is INPUT only (T36): the source is never named or shown in the reel; facts still need two sources.
"""
import argparse, html, json, re, subprocess, sys, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
NEWS = ROOT / "news/inbox"
UA = "Mozilla/5.0 (compatible; RupeeMagazineStudio/1.0; story reader)"
MARK = "<!-- fetched-from-link -->"
MIN_WORDS = 120                       # less than this → the page didn't give us the story
PUBLISHERS = {                        # domain → how the editor would name it (source_guard needs the name)
    "livemint.com": "Mint", "economictimes.indiatimes.com": "The Economic Times", "indiatimes.com": "The Times of India",
    "business-standard.com": "Business Standard", "moneycontrol.com": "Moneycontrol", "businesstoday.in": "Business Today",
    "financialexpress.com": "Financial Express", "thehindubusinessline.com": "BusinessLine", "ndtvprofit.com": "NDTV Profit",
    "cnbctv18.com": "CNBC-TV18", "zeebiz.com": "Zee Business", "reuters.com": "Reuters", "bloomberg.com": "Bloomberg",
    "hindustantimes.com": "Hindustan Times", "thehindu.com": "The Hindu", "fortuneindia.com": "Fortune India",
    "outlookbusiness.com": "Outlook Business", "cnbc.com": "CNBC", "ft.com": "Financial Times", "wsj.com": "WSJ",
}
ALIASES = {"The Economic Times": ["Economic Times", "ET", "ET Markets", "ETMarkets"], "Mint": ["Livemint", "LiveMint"],
           "Business Standard": ["BS"], "Moneycontrol": ["MC"], "NDTV Profit": ["NDTV"], "Financial Express": ["FE"],
           "CNBC-TV18": ["CNBC TV18"], "The Times of India": ["Times of India", "TOI"]}
ARTICLE_TYPES = {"NewsArticle", "Article", "ReportageNewsArticle", "AnalysisNewsArticle", "BlogPosting", "LiveBlogPosting"}


class ReadError(RuntimeError):
    pass


# ---------------------------------------------------------------- fetch
def fetch_plain(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
                                               "Accept-Language": "en-IN,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read(6_000_000)
            cs = r.headers.get_content_charset() or "utf-8"
            return r.geturl(), raw.decode(cs, errors="replace")
    except urllib.error.HTTPError as e:
        raise ReadError(f"the site answered HTTP {e.code}" + (" (it refuses automated readers)" if e.code in (401, 403, 429) else ""))
    except Exception as e:
        raise ReadError(f"the page could not be reached ({type(e).__name__}: {str(e)[:120]})")


def fetch_browser(url):
    """a real headless Chromium render, for pages that build the story in JavaScript"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return fetch_browser_node(url)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            pg.goto(url, wait_until="domcontentloaded", timeout=45000)
            try:
                pg.wait_for_load_state("networkidle", timeout=10000)
            except Exception:
                pass
            out = pg.url, pg.content()
            b.close()
            return out
    except Exception as e:
        raise ReadError(f"the browser could not open the page ({type(e).__name__}: {str(e)[:120]})")


NODE_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage();
  await pg.goto(process.argv[1], { waitUntil: 'domcontentloaded', timeout: 45000 });
  try { await pg.waitForLoadState('networkidle', { timeout: 10000 }); } catch (e) {}
  process.stdout.write(JSON.stringify({ url: pg.url(), html: await pg.content() })); await b.close();
})().catch(e => { process.stderr.write(String(e)); process.exit(1); });
"""


def fetch_browser_node(url):
    """the same render through Node's Playwright (preinstalled in cloud sessions and the codespace)"""
    try:
        r = subprocess.run(["node", "-e", NODE_JS, url], capture_output=True, text=True, timeout=90, cwd=ROOT)
    except Exception as e:
        raise ReadError(f"no browser available ({type(e).__name__})")
    if r.returncode:
        raise ReadError("the page needs a browser and none could open it: " + (r.stderr.strip().splitlines() or ["?"])[0][:160])
    j = json.loads(r.stdout)
    return j["url"], j["html"]


# ---------------------------------------------------------------- extract
def _ld_objects(page):
    for m in re.finditer(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page, re.S | re.I):
        try:
            j = json.loads(m.group(1).strip())
        except Exception:
            continue
        stack = j if isinstance(j, list) else [j]
        while stack:
            o = stack.pop(0)
            if isinstance(o, list):
                stack.extend(o)
            elif isinstance(o, dict):
                if "@graph" in o:
                    stack.extend(o["@graph"])
                yield o


def _meta(page, *names):
    for n in names:
        m = re.search(r'<meta[^>]+(?:property|name)=["\']' + re.escape(n) + r'["\'][^>]*content=["\']([^"\']*)', page, re.I) \
            or re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']' + re.escape(n) + r'["\']', page, re.I)
        if m and m.group(1).strip():
            return html.unescape(m.group(1).strip())
    return ""


def _name(v):
    if isinstance(v, list):
        return ", ".join(filter(None, (_name(x) for x in v)))
    if isinstance(v, dict):
        return v.get("name", "")
    return v or ""


def _clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"([.!?])(?=[A-Z])", r"\1 ", text)          # Mint's articleBody glues sentences: "gains.The"
    return re.sub(r"[ \t ]+", " ", text).strip()


def _paragraphs(body):
    """articleBody is one long string on most sites; cut it into readable paragraphs of ≈3 sentences"""
    parts = [p.strip() for p in re.split(r"\n\s*\n|\r\n\r\n", body) if p.strip()]
    if len(parts) > 2:
        return parts
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z₹\"'(])", body)
    return [" ".join(sents[i:i + 3]) for i in range(0, len(sents), 3)]


def _dom_text(page):
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return []
    soup = BeautifulSoup(page, "html.parser")
    for t in soup(["script", "style", "noscript", "aside", "nav", "footer", "header", "form", "figure"]):
        t.decompose()
    root = soup.find("article") or soup.find(attrs={"itemprop": "articleBody"}) or soup.find(class_=re.compile(r"artText|story|article", re.I)) or soup.body
    if not root:
        return []
    ps = [_clean(p.get_text(" ")) for p in root.find_all(["p", "li", "h2", "h3"])]
    return [p for p in ps if len(p.split()) >= 6]


def extract(url, page):
    host = urlparse(url).netloc.lower().removeprefix("www.").removeprefix("m.")
    art = next((o for o in _ld_objects(page) if (set(o.get("@type")) if isinstance(o.get("@type"), list) else {o.get("@type")}) & ARTICLE_TYPES), {})
    body = _clean(art.get("articleBody", "") or "")
    paras = _paragraphs(body) if body else _dom_text(page)
    words = sum(len(p.split()) for p in paras)
    publisher = next((v for d, v in PUBLISHERS.items() if host == d or host.endswith("." + d)), "") \
        or _meta(page, "og:site_name") or _name(art.get("publisher")) or host
    free = art.get("isAccessibleForFree")
    paywalled = str(free).lower() in ("false", "0")
    return {
        "url": url, "domain": host, "publisher": publisher,
        "headline": _clean(art.get("headline") or _meta(page, "og:title", "twitter:title") or ""),
        "summary": _clean(art.get("description") or _meta(page, "og:description", "description") or ""),
        "author": _name(art.get("author")) or _meta(page, "author", "article:author"),
        "published": art.get("datePublished") or _meta(page, "article:published_time"),
        "modified": art.get("dateModified") or _meta(page, "article:modified_time"),
        "section": art.get("articleSection") if isinstance(art.get("articleSection"), str) else "",
        "keywords": art.get("keywords") if isinstance(art.get("keywords"), str) else "",
        "paragraphs": paras, "words": words,
        "partial": paywalled or words < MIN_WORDS,
        "paywalled": paywalled,
    }


def link_of(text):
    """The article link inside whatever was pasted: an app's share text ("<headline> https://… Download mint app … https://bit.ly/…")
    or a bare URL. Skips shorteners / app-download links; '' when there is no link (E-046)."""
    found = [u.rstrip(".,;:)]}'\"") for u in re.findall(r"https?://[^\s<>\"']+", text or "")]
    skip = re.compile(r"^https?://(bit\.ly|t\.co|tinyurl\.com|goo\.gl|lnkd\.in|onelink\.me|[^/]*\.app\.link|apps?\.apple\.com|play\.google\.com)(/|$)", re.I)
    keep = [u for u in found if not skip.match(u)]
    return (keep or found or [""])[0]


def read(url):
    """→ (data, method). Plain fetch, then a browser if the plain page has no story."""
    errors = []
    for method, fn in (("plain", fetch_plain), ("browser", fetch_browser)):
        try:
            final, page = fn(url)
        except ReadError as e:
            errors.append(f"{method}: {e}")
            continue
        d = extract(final, page)
        if d["words"] >= MIN_WORDS or method == "browser":
            if d["words"] == 0:
                errors.append(f"{method}: the page loaded but carried no article text")
                continue
            return d, method
        errors.append(f"{method}: only {d['words']} words of story")
    raise ReadError("; ".join(errors))


# ---------------------------------------------------------------- substance
MIN_CHECKABLE = 4                     # different checkable statements; a deep dive fills six slides. Every finished post's article has 4 or more
SENTENCE = re.compile(r"(?<=[.!?])[\"”’']?\s*(?=[A-Z“\"‘₹])")
ADVICE = re.compile(r"(?i)\b(?:should|must|recommend|advis|consider(?:ing)? (?:buying|accumulating|investing)|warrants? caution|suitable|preferable|"
                    r"disclaimer|educational|views (?:and|expressed)|experts said|financial goals|risk appetite|diversified portfolio|certified)")
AMOUNT = re.compile(r"(?:₹|Rs\.?|\$|€|£)\s?\d[\d,.]*|\d[\d,]*(?:\.\d+)?\s?(?:%|per ?cent|crore|lakh|billion|million|trillion|bps|basis points|points)"
                    r"|\b\d{2,}[\d,]*(?:\.\d+)?\b")
HAPPENED = re.compile(r"\b(?:has|have|had|was|were) (?:also |been |since |already ){0,2}[a-z]+(?:ed|en|wn|ld|nt)\b|\b(?:filed|announced|approved|acquired|"
                      r"agreed|signed|launched|raised|cut|closed|ended|fell|rose|gained|declined|dropped|reported|posted|appointed|resigned|won|sold|"
                      r"bought|ordered|notified|ruled|settled|listed|reached|declared|fixed|began|started|completed|received|backed|founded|proposed|"
                      r"plans to|will)\b")
SAID = re.compile(r"\b(?:said|says|told|directed|clarified|cautioned|noted|highlighted|warned|added|flagged|confirmed|denied|asked|"
                  r"(?:is|are) (?:considering|examining|reviewing|planning|seeking))\b")
HEDGED = re.compile(r"(?i)\b(?:likely|could|may|might|would|if)\b")


def checkable(text):
    """the different statements a slide could stand on: a new figure, something that happened, or what somebody named said. Advice, forecasts,
    disclaimers and a point told again count for nothing. midday-2026-12-26-v3 had 480 words, three of these, and paid for a plan"""
    text = re.sub(r"(?m)^(?:<!--.*|#.*|(?:Link|Published|Headline|Standfirst): .*|\d{4}-\d\d-\d\dT\S*)$", "", text or "")
    out, seen, told = [], set(), []
    for s in (s.strip() for p in text.split("\n") for s in SENTENCE.split(p)):
        if len(s.split()) < 5 or ADVICE.search(s):
            continue
        figures = {re.sub(r"[, ]", "", m[0]).rstrip(".") for m in AMOUNT.finditer(s)}
        fresh = {f for f in figures if not re.fullmatch(r"(?:19|20)\d\d", f)} - seen
        words = set(re.findall(r"[a-z]{4,}", s.lower()))
        again = any(len(words & w) > .6 * max(1, min(len(words), len(w))) for w in told)
        event = re.search(r"[A-Z][a-z]+", s[1:]) and (HAPPENED.search(s) or SAID.search(s) and not HEDGED.search(s))
        if fresh or event and not again:
            out.append(s)
            seen |= fresh
            told.append(words)
    return out


def too_thin(text):
    """→ one line saying why this article can't fill a deep dive, or "". Free, no model"""
    n = len(checkable(text))
    return f"its page tells {n} different checkable thing{'' if n == 1 else 's'} (fewer than {MIN_CHECKABLE}); the rest is advice, forecast or repetition" \
        if n < MIN_CHECKABLE else ""


# ---------------------------------------------------------------- write
def slugify(headline):
    stop = {"a", "an", "the", "to", "of", "in", "on", "for", "and", "or", "is", "are", "as", "at", "by", "with", "after",
            "why", "what", "how", "its", "it", "you", "should", "buy", "sell", "hold", "today", "shares", "share", "price", "stock"}
    w = [x for x in re.findall(r"[a-z0-9]+", headline.lower()) if x not in stop]
    return "-".join(w[:5]) or "story-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")


def source_line(d):
    when = (d["published"] or "")[:16].replace("T", " ")
    return ", ".join(x for x in (f"{d['publisher']} ({d['domain']})", d["author"], f"published {when}" if when else "") if x)


def markdown(d, method):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    head = [MARK, f"# Article (read from the link, {now}, {method} fetch) — input only: never name or show the source (T36).",
            f"Link: {d['url']}", f"Published: {d['published'] or 'not stated'}" + (f" · updated {d['modified']}" if d["modified"] else ""),
            f"Headline: {d['headline']}"]
    if d["summary"]:
        head.append(f"Standfirst: {d['summary']}")
    if d["partial"]:
        head.append(f"**PARTIAL — {'paywalled' if d['paywalled'] else 'short'} ({d['words']} words).** Ask the editor for "
                    "screenshots of the rest before writing; facts still need two sources.")
    return "\n".join(head) + "\n\n" + "\n\n".join(d["paragraphs"]) + "\n"


def write(slug, d, method, kind=None, note=None):
    folder = NEWS / slug
    folder.mkdir(parents=True, exist_ok=True)
    art = folder / "article.md"
    target = art if not art.exists() or art.read_text(errors="ignore").startswith(MARK) else folder / "article-link.md"
    target.write_text(markdown(d, method))
    (folder / "article.json").write_text(json.dumps({k: v for k, v in d.items() if k != "paragraphs"} | {"method": method, "file": target.name}, indent=2, ensure_ascii=False) + "\n")
    mp = folder / "meta.json"
    meta = json.loads(mp.read_text()) if mp.exists() else {}
    meta.setdefault("story", d["headline"])
    meta["url"] = meta.get("url") or d["url"]
    meta.setdefault("headline", d["headline"])
    if not meta.get("source") or "find the article URL" in meta.get("source", ""):
        meta["source"] = source_line(d)
    meta["source_aliases"] = sorted(set(meta.get("source_aliases", [])) | set(ALIASES.get(d["publisher"], [])))
    if kind:
        meta["kind"] = kind
    if note:
        meta["notes"] = (meta.get("notes", "") + " " + note).strip()
    meta.setdefault("images", [])
    meta.setdefault("added", datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"))
    meta["read"] = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "method": method, "words": d["words"],
                    "partial": d["partial"], "file": target.name}
    meta.pop("read_error", None)
    mp.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    return target


def fail(slug, url, err):
    mp = NEWS / slug / "meta.json"
    if mp.exists():
        meta = json.loads(mp.read_text())
        meta["read_error"] = (f"Couldn't read {url}: {err}. Fallback: screenshot the article and upload the pictures "
                              "in RM Inbox (or drop them in news/inbox/<slug>/), or paste a second outlet's link.")
        mp.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")


def read_leads(slug):
    meta = json.loads((NEWS / slug / "meta.json").read_text())
    out = NEWS / slug / "leads"
    for i, u in enumerate(meta.get("leads", []), 1):
        f = out / f"{i:02d}.md"
        if f.exists():
            continue
        if not str(u).startswith("http"):       # a file name saved as a lead ended the whole run, and nothing it had read was saved (E-595)
            print(f"✗ lead {i:02d} {u}: not a link")
            continue
        try:
            d, m = read(u)
            out.mkdir(exist_ok=True)
            f.write_text(markdown(d, m))
            print(f"✓ lead {i:02d} {d['domain']} {d['words']} words")
        except ReadError as e:
            print(f"✗ lead {i:02d} {u}: {e}")


def pending():
    n = 0
    for mp in sorted(NEWS.glob("*/meta.json")):
        meta = json.loads(mp.read_text())
        raw = (meta.get("url") or "").strip()
        url = link_of(raw)
        if url and url != raw:                          # share text pasted into the link box → keep the link, note the rest
            meta["url"], meta["url_pasted"] = url, raw
            mp.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
        if url.startswith("http") and not meta.get("read") and not meta.get("read_error"):
            n += 1
            try:
                d, m = read(url)
                print(f"✓ {mp.parent.name}: {write(mp.parent.name, d, m).name} · {d['words']} words · {m}" + (" · PARTIAL" if d["partial"] else ""))
            except ReadError as e:
                fail(mp.parent.name, url, e)
                print(f"✗ {mp.parent.name}: {e}")
        if meta.get("leads") and url and not (mp.parent / "leads").exists():
            read_leads(mp.parent.name)
    print(f"{n} link(s) read")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", nargs="?")
    ap.add_argument("--slug"); ap.add_argument("--kind", choices=["reel", "carousel", "poster"]); ap.add_argument("--note")
    ap.add_argument("--pending", action="store_true"); ap.add_argument("--leads", metavar="SLUG")
    a = ap.parse_args()
    if a.pending:
        pending(); sys.exit(0)
    if a.leads:
        read_leads(a.leads); sys.exit(0)
    a.url = link_of(a.url)
    if not a.url:
        sys.exit(__doc__)
    try:
        d, m = read(a.url)
    except ReadError as e:
        if a.slug:
            fail(a.slug, a.url, e)
        print(f"✗ couldn't read the link: {e}\n  fallback: screenshots of the article (RM Inbox upload or news/inbox/<slug>/).")
        sys.exit(1)
    slug = a.slug or slugify(d["headline"])
    f = write(slug, d, m, a.kind, a.note)
    print(f"✓ {d['publisher']} · {d['words']} words · {m} fetch → {f.relative_to(ROOT)}" + (" · PARTIAL: ask for screenshots of the rest" if d["partial"] else ""))
    print(f"  headline: {d['headline']}")
    print(slug)
