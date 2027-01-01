#!/usr/bin/env python3
"""engine/gift_nifty.py — GIFT Nifty for the pre-market post from market data, not from an article (2026-12-22).

Why: the pre-market audit's "Reader clarity" check wants slide 2 to carry a cited `marketMoves` row for GIFT Nifty (value and
previous close, the % printed as "vs previous close"). On 2026-12-22 none of the eight fetched articles mentioned GIFT Nifty, so the
row could never be written. The editor's facts rule (2026-12-22): index levels come from market data.

Source: NSE's own market-status feed (www.nseindia.com/api/marketStatus → `giftnifty`: LASTPRICE, DAYCHANGE, TIMESTMP), read after
the home page sets its cookies; NSE refuses GitHub's servers (403, market-probe 2026-12-22), so Groww's GIFT Nifty page
(__NEXT_DATA__ priceData: value, close = previous close) is the fallback. Zero model calls. Any failure returns None with the
reason; nothing is invented.

  python3 engine/gift_nifty.py fetch                 print the reading (JSON); .github/workflows/market-probe.yml runs it on GitHub
  python3 engine/gift_nifty.py notes <slug>          add the reading as fact `F90` to the post's notes.md (pre-market only)

The editorial coordinator (merge) then puts the marketMoves row, the slide-2 line and the fact text on slide 2 by code.
"""
import json
import re
import sys
import urllib.request
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = "F90"
HOME = "https://www.nseindia.com/"
API = "https://www.nseindia.com/api/marketStatus"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def num(x):
    return Decimal(str(x).replace(",", "").strip())


def parse(data):
    """the `giftnifty` object of marketStatus → {value, previousClose, change, pct, at, expiry} or raise ValueError"""
    g = data.get("giftnifty") if isinstance(data, dict) else None
    if not isinstance(g, dict):
        raise ValueError("no giftnifty object in marketStatus")
    value = num(g.get("LASTPRICE"))
    change = num(g.get("DAYCHANGE"))
    prev = value - change
    if not (value > 0 and prev > 0):
        raise ValueError(f"giftnifty not positive: last {value}, change {change}")
    pct = ((value - prev) * 100 / prev).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
    q = Decimal(".01")
    return {"value": str(value.quantize(q)), "previousClose": str(prev.quantize(q)), "change": str(change.quantize(q)),
            "pct": f"{pct:+.2f}%", "at": str(g.get("TIMESTMP") or ""), "expiry": str(g.get("EXPIRYDATE") or "")}


GROWW = "https://groww.in/indices/global-indices/sgx-nifty"


def parse_groww(page):
    """Groww's GIFT Nifty page → the same reading. Its __NEXT_DATA__ carries priceData {value, close = previous close, dayChange,
    tsInMillis (seconds)}; the market-probe workflow showed it answers GitHub's servers when NSE refuses them (2026-12-22, 403)."""
    m = re.search(r'"priceData"\s*:\s*(\{[^{}]*\})', page)
    if not m:
        raise ValueError("no priceData on the Groww page")
    p = json.loads(m.group(1))
    from datetime import datetime, timedelta, timezone
    ts = int(p.get("tsInMillis") or 0)
    ts = ts / 1000 if ts > 10**11 else ts
    at = datetime.fromtimestamp(ts, timezone(timedelta(hours=5, minutes=30))).strftime("%d-%b-%Y %H:%M") if ts else ""
    value, prev = num(p.get("value")), num(p.get("close"))
    return parse({"giftnifty": {"LASTPRICE": value, "DAYCHANGE": value - prev, "TIMESTMP": at}})


MAX_AGE_H = 12           # a pre-market reading older than this is yesterday's (GIFT trades from 06:30 IST)


def stale(r, now=None):
    """why the reading is not today's, or "" — its time stamp (IST, "22-Dec-2026 21:35") against now, and its % recomputed
    from value and previous close (2026-12-22 audit: freshness and an independent % before anything paid)"""
    from datetime import datetime, timedelta, timezone
    ist = timezone(timedelta(hours=5, minutes=30))
    now = now or datetime.now(ist)
    try:
        v, p = Decimal(str(r["value"])), Decimal(str(r["previousClose"]))
        pct = ((v - p) * 100 / p).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
    except (KeyError, ArithmeticError, ValueError):
        return "no value or previous close"
    if f"{pct:+.2f}%" != r.get("pct"):
        return f"its % {r.get('pct')} is not ({v} − {p}) / {p} = {pct:+.2f}%"
    at = str(r.get("at") or "").strip()
    for f in ("%d-%b-%Y %H:%M", "%d-%b-%Y %H:%M:%S"):
        try:
            t = datetime.strptime(at, f).replace(tzinfo=ist)
            break
        except ValueError:
            t = None
    if t is None:
        return "" if not at else ""          # an unreadable stamp is not judged (NSE's format varies); the % still was
    age = (now - t).total_seconds() / 3600
    if age > MAX_AGE_H or age < -1:
        return f"the reading is from {at} IST, {age:.0f} h before now"
    return ""


def moment(r):
    """the reading's time stamp as an IST datetime, or None"""
    import morning
    for f in ("%d-%b-%Y %H:%M", "%d-%b-%Y %H:%M:%S"):
        try:
            return datetime.strptime(str(r.get("at") or "").strip(), f).replace(tzinfo=morning.IST)
        except ValueError:
            continue
    return None


def old_close(r):
    """why its previous close is not the last one, or "". A previous close changes with every session's close; the same one in a reading
    taken before the last close is an old one. Groww gave 25,488.00 in every reading from 22 December 19:49 to 24 December 10:02, over
    the close of 23 December, and the 24 December post printed -0.06% from it (E-294)"""
    import morning
    from datetime import timedelta
    at = moment(r)
    if not at or not r.get("previousClose"):
        return ""
    last = next(c for c in (morning.last_close(at.date() + timedelta(days=1)), morning.last_close(at.date())) if c <= at)
    for f in sorted((ROOT / "studio/carousels").glob("premarket-*/gift-nifty.json")):
        try:
            o = json.loads(f.read_text())
            then = moment(o)
            if then and then < last and num(o.get("previousClose") or o.get("oldClose")) == num(r["previousClose"]):
                return f"its previous close {r['previousClose']} was already the previous close at {o['at']}, before the last close"
        except (OSError, ValueError, ArithmeticError, AttributeError):
            continue
    return ""


def without_close(r):
    """the reading with its value alone: no move is worked out from a close that is not the last one"""
    return {**{k: v for k, v in r.items() if k not in ("previousClose", "change", "pct")}, "oldClose": r["previousClose"]}


def fetch(timeout=15):
    """(reading, None) or (None, why): NSE's feed first, then Groww's page; a stale reading is no reading"""
    r, why = fetch_nse(timeout)
    if r:
        r = {**r, "source": "NSE"}
    else:
        try:
            page = urllib.request.urlopen(urllib.request.Request(GROWW, headers={"User-Agent": UA, "Accept": "text/html"}),
                                          timeout=timeout).read().decode("utf-8", "ignore")
            r = {**parse_groww(page), "source": "Groww"}
        except Exception as exc:  # noqa: BLE001
            return None, f"NSE {why}; Groww {type(exc).__name__}: {str(exc)[:120]}"
    bad = stale(r)
    return (None, f"{r['source']}: {bad}") if bad else (r, None)


def fetch_nse(timeout=15):
    """(reading, None) or (None, why)"""
    jar = CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    head = {"User-Agent": UA, "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9",
            "Referer": HOME}
    try:
        op.open(urllib.request.Request(HOME, headers={**head, "Accept": "text/html"}), timeout=timeout).read()
        body = op.open(urllib.request.Request(API, headers=head), timeout=timeout).read()
        return parse(json.loads(body)), None
    except Exception as exc:  # noqa: BLE001 — the reason is reported, never a made-up figure
        return None, f"{type(exc).__name__}: {str(exc)[:160]}"


def fmt(x):
    d = num(x)
    whole, _, frac = f"{d:.2f}".partition(".")
    return f"{int(whole):,}.{frac}"


def clock(r):
    """" at 7:50 am IST", or nothing. Small letters: AM is no acronym of the type-case check"""
    at = moment(r)
    return f" at {at.hour % 12 or 12}:{at:%M} {'am' if at.hour < 12 else 'pm'} IST" if at else ""


def fact_text(r):
    when = f" at {r['at']} IST" if r.get("at") else ""
    if not r.get("previousClose"):
        return (f"GIFT Nifty was at {fmt(r['value'])}{when}{f' ({clock(r)[4:]})' if clock(r) else ''} "
                f"(NSE IX contract, from {r.get('source', 'NSE')} market data; no confirmed previous close)")
    return (f"GIFT Nifty was at {fmt(r['value'])}{when}, {r['pct']} vs previous close of {fmt(r['previousClose'])} "
            f"(NSE IX contract, from {r.get('source', 'NSE')} market data)")


def slide_line(r):
    """the slide-2 sentence editorial.market_issues reads: name, value and "<±x.xx%> vs previous close" together"""
    if not r.get("previousClose"):
        return f"GIFT Nifty (overnight Nifty futures) was at {fmt(r['value'])}{clock(r)}."
    # "… of <close>": the audit's Plain English asks "% of what?" of a % with no "of" (test 7 of premarket-2026-12-22)
    # what it is, in the same line (test 18's reader: "GIFT Nifty is never explained")
    # in few words: the longer wording made slide 2 a 4-line paragraph (gate "Paragraphs": 3), rehearsed 2026-12-23
    return (f"GIFT Nifty (overnight Nifty futures) was at {fmt(r['value'])}, {r['pct']} vs previous close "
            f"of {fmt(r['previousClose'])}.")


PARA = 180          # characters a composed paragraph holds in its three lines (engine/compose.py, about 62 a line)


# Why it stands on a slide of another story: under a dollar headline the reader "could not tell why it was there", and a test reader said the
# same of other posts (premarket-2026-12-30, E-717)
LEAD = "An early signal for Indian shares: "


def ours(line):
    """code's own market sentence, no draft line for a writer or a wording check"""
    return str(line).startswith(("GIFT Nifty", LEAD + "GIFT Nifty"))


def fitting_line(r, others, lead=True):
    """slide_line, saying why it is there; without that, and then without its explanation, when the slide's own sentences leave no room for it
    in three lines"""
    line = slide_line(r)
    fits = lambda x: len(" ".join([*map(str, others), x])) <= PARA  # noqa: E731
    return next((x for x in (*((LEAD + whose_close(line), LEAD + line) if lead else ()), whose_close(line), line) if fits(x)), line.replace(" (overnight Nifty futures)", ""))


FULL = 186          # what three lines can hold at most: a repair may try it, the render's gate "Paragraphs" decides


def whose_close(line):
    """the sentence saying whose previous close it prints. Beside a cover with Nifty's own close, two readers had to guess
    (run 12 of premarket-2026-12-23, E-179). "vs previous close" stays as the audit reads it"""
    return line if "vs previous close" not in line or "(overnight Nifty futures)" not in line or line.endswith((" in futures.", " for these futures.")) \
        else line.rstrip(".") + " for these futures."


def after_open(slug, r):
    """a reading stamped after 09:15 IST on the post's own day is no pre-open reading. A cover picked late, or a test finished in the
    afternoon, replaced the morning's figure with it, and the desk refused slide 2 (premarket-2026-12-23, 17:41 IST; E-146)"""
    import morning
    at = re.match(r"(\d{1,2}-\w{3}-\d{4}) (\d{2}:\d{2})", str(r.get("at") or ""))
    if not at:
        return False
    try:
        when = datetime.strptime(f"{at[1]} {at[2]}", "%d-%b-%Y %H:%M")
    except ValueError:
        return False
    return when >= datetime.fromisoformat(f"{morning.slug_day(slug)}T09:15")


def printed(slug):
    """slide 2 is rendered: a new reading now would change the fact under a slide that still prints the old one. Test 19
    (2026-12-23): a rerun from the review took a new reading into notes.md, the repair round's render wrote it into carousel.json
    but re-rendered only the slides it repaired, and the desk refused slide 2's printed 25,547.00 as "no confirmed fact" (E-150)"""
    out = ROOT / "studio/carousels" / slug / "out"
    return any(out.glob("02.*")) if out.is_dir() else False


def add_to_notes(slug, r):
    """`F90` as a row of the notes table (cited like any fact) + the reading in gift-nifty.json"""
    r = lasting(slug, r)
    d = ROOT / "studio/carousels" / slug
    (d / "gift-nifty.json").write_text(json.dumps({**r, "key": KEY, "url": API if r.get("source") == "NSE" else GROWW}, indent=2) + "\n")
    p = d / "notes.md"
    notes = p.read_text() if p.is_file() else ""
    notes = re.sub(rf"^\| {KEY} \|.*\n", "", notes, flags=re.M)
    row = f"| {KEY} | {fact_text(r)} | traders before the open | {r.get('source', 'NSE')} market data | — | OK |\n"
    lines = notes.splitlines(keepends=True)
    at = max((i for i, ln in enumerate(lines) if re.match(r"\| `?F\d+`? \|", ln)), default=None)
    if at is None:
        notes = notes.rstrip() + "\n\n| key | fact (as it goes on screen) | who | source 1 | source 2 | status |\n|---|---|---|---|---|---|\n" + row
    else:
        lines.insert(at + 1, row)
        notes = "".join(lines)
    p.write_text(notes)


def lasting(slug, r):
    """the reading as it may be printed: without its move when the close under it is an old one. A rendered slide 2 keeps what it prints"""
    why = "" if printed(slug) else old_close(r)
    if why:
        print(f"GIFT Nifty: only the level is printed, {why}")
    return without_close(r) if why else r


def keep(slug):
    """before a render: the saved reading's row back into notes.md when a later step wrote the notes again without it. No fetch:
    the slides already print this reading. Test 20 resumed from render (2026-12-23): the facts stage that writes the row did not
    run again, notes.md had lost it, and "Two real sources" failed on F90 a second time (E-157)"""
    r = reading(slug)
    p = ROOT / "studio/carousels" / slug / "notes.md"
    if not slug.startswith("premarket-") or not r or not p.is_file():
        return False
    if re.search(rf"^\| `?{KEY}`? \|", p.read_text(), flags=re.M):
        return False
    add_to_notes(slug, r)
    return True


def reading(slug):
    f = ROOT / "studio/carousels" / slug / "gift-nifty.json"
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def apply(slug, slides):
    """slide 2 of a pre-market post: the marketMoves row, the GIFT Nifty sentence and the fact text its figures are checked
    against. No reading → nothing changes (the audit then names the gap)."""
    r = reading(slug)
    if not slug.startswith("premarket-") or not r or len(slides) < 3:
        return False
    if (now := lasting(slug, r)) != r:               # a saved reading from before the check: its file and its row in notes.md too
        add_to_notes(slug, r)
        r = reading(slug) or now
    s = slides[1]
    s["marketMoves"] = {"GIFT Nifty": {"cite": KEY, "value": r["value"], **({"previousClose": r["previousClose"]} if r.get("previousClose")
                                                                            else {"levelOnly": True})}}
    copy = [c for c in (s.get("copy") or []) if "GIFT Nifty" not in str(c)]
    line = fitting_line(r, copy) if s.get("block", "para") == "para" else slide_line(r)
    # a sentence with this same reading stays: worded again here, the page would no longer print what carousel.json says
    same = [lead + x for lead in (LEAD, "") for x in (slide_line(r), whose_close(slide_line(r)))]
    s["copy"] = copy + [next((c for c in s.get("copy") or [] if c in same and len(" ".join([*map(str, copy), c])) <= FULL), line)]
    import slide_build                             # the reason goes first when it would take the slide past its words (E-717)
    if s["copy"][-1].startswith(LEAD) and slide_build.visible_words(s) > slide_build.copy_limit(s):
        s["copy"][-1] = fitting_line(r, copy, lead=False)
    # the reading is re-taken on every run: an older GIFT segment is replaced, never kept (test 16, 2026-12-22: the line said
    # +0.33% from the 01:23 reading while the fact still held the 00:46 one at +0.28% → "numbers outside fact" at render)
    base = re.sub(r"\s*·?\s*`" + KEY + r"`\s*\|.*$", "", str(s.get("fact") or ""), flags=re.S)
    close = f" {r['previousClose']} {r['pct']} {fmt(r['previousClose'])}" if r.get("previousClose") else ""
    s["fact"] = (base + f" · `{KEY}` | {fact_text(r)} · values {r['value']} {fmt(r['value'])}{close}").strip(" ·")
    return True


def notes(slug):
    """a fresh reading into notes.md, or the saved one when it has to stay. The saved one is written back too: facts written again drop
    the row from notes.md, and the audit then found no market baseline for slide 2 (test 20, E-154)"""
    r, why = fetch()
    old = reading(slug)
    if old and not r:
        why = f"not read now: {why}"
    elif old and after_open(slug, r):
        why = f"{r['at']} is after the market opened"
    elif old and printed(slug):
        why = "slide 2 is already rendered with it"
    elif not r or after_open(slug, r):               # no saved reading, and this one is from after the post's morning (E-170)
        print(f"GIFT Nifty not read: {why or r['at'] + ' is after the market opened, and no reading from before it is saved'}")
        return 1
    else:
        add_to_notes(slug, r)
        r = reading(slug) or r
        move = f" ({r['pct']} vs previous close {r['previousClose']})" if r.get("previousClose") else ""
        print(f"GIFT Nifty {r['value']}{move} → notes.md `{KEY}`")
        return 0
    add_to_notes(slug, old)
    print(f"GIFT Nifty: the reading of {old.get('at')} stays; {why}")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        r, why = fetch()
        print(json.dumps(r, indent=2) if r else f"GIFT Nifty not read: {why}")
        sys.exit(0 if r else 1)
    if cmd == "notes" and len(sys.argv) > 2:
        sys.exit(notes(sys.argv[2]))
    sys.exit(__doc__)
