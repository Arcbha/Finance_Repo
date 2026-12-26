#!/usr/bin/env python3
"""engine/flow_filing.py — the flow reel's second source in Python: the company's own results filing (2026-12-23).

flow-2026-12-23 spent 15 DeepSeek calls (the confirm stage's cap) writing PDF parsers in /tmp to check nine figures against one
table. The engine reads that table itself:
  1. find: studio/flowviz/filings.json holds the exchange link (BSE, NSE) of each company's filing for the quarter; a result announcement
     or a presentation on Screener's company page comes after it. A wrong link cannot do harm: its figures would not match
  2. text: pdftotext -layout; a scanned filing, or a poor text layer, → tesseract
  3. confirm: one statement (consolidated or standalone, whichever the pack says) must print the pack's revenue, total expenses,
     staff, finance and depreciation lines and the profits in ONE column, in one unit (crore, lakh or million). The year-ago
     column of the same table is read the same way.
Two independent sources agree or the company is not used (house rule): this file never adjusts a figure to fit.

  python3 engine/flow_filing.py probe [SYMBOL …]    which companies hold today (no files, no model call)

Each results season (late January, May, July, October) filings.json needs the new quarter: search the exchange for "<company> consolidated
financial results quarter ended <date>", add the links, run probe. Companies without one are skipped.
"""
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
SCALES = {"crore": 1.0, "lakh": 0.01, "million": 0.1}
OCR_PAGES = 20
TRY_LINKS = 4
LINKS = ROOT / "studio/flowviz/filings.json"
NUM = re.compile(r"\(?-?\s?(?:\d{1,3}(?:,\d{2,3})+|\d+)(?:\.\d+)?\)?")
ROWS = {
    "revenue": r"(?:total\s+)?(?:revenue|income)\s+from\s+operations?",
    "other_income": r"other\s+income",
    "total_income": r"total\s+(?:income|revenue)(?!\s+tax)",
    "materials": r"cost\s+of\s+(?:raw\s+|the\s+)?(?:materials?|goods)|(?:raw\s+)?materials?\s+consumed|cost\s+of\s+(?:food|ingredients|services\s+and\s+materials)",
    "purchases": r"purchases?\s+of\s+(?:stock|traded|finished)|purchase\s+of\s+goods",
    "inventory": r"changes?\s+in\s+inventor|\(increase\)\s*/?\s*decrease\s+in\s+(?:inventor|stock)",
    "staff": r"employees?\s*'?s?\s+benefits?\s+(?:expenses?|cost)|staff\s+cost",
    "finance": r"finance\s+costs?|interest\s+(?:and|expense|cost)",
    "depreciation": r"depreciation",
    "exchange": r"derivative|exchange\s+(?:difference|\(?gain|\(?loss)",
    "excise": r"excise\s+duty",
    "other_expenses": r"other\s+expenses?",
    "total_expenses": r"tot\s?al\s+(?:ex[po]enses?|expenditure)",
    "pbt": r"before\s+(?:t[ae]x|exceptional)",
    "associates": r"^[\W\d]*share\s+of\s+(?:net\s+)?(?:profit|loss)",
    "tax": r"total\s+tax\s+expenses?|tax\s+expenses?",
    "net_profit": r"(?:pro\w+|loss)[\W\w]{0,3}(?:loss\W+)?\s*(?:for\s+the\s+\w|after\s+tax)",
}


def download(url, timeout=60):
    """→ (bytes, final url)"""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*", "Referer": "https://www.screener.in/"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.geturl()


def layer(pdf):
    """the filing's own text, one string per page"""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "f.pdf"
        f.write_bytes(pdf)
        return subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True, errors="replace",
                              timeout=120).stdout.split("\f")


def scan(pdf):
    """the first pages read with tesseract"""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "f.pdf"
        f.write_bytes(pdf)
        subprocess.run(["pdftoppm", "-r", "200", "-gray", "-l", str(OCR_PAGES), str(f), f"{tmp}/p"], check=True, timeout=300)

        def read(p):
            return subprocess.run(["tesseract", str(p), "-", "--psm", "6"], capture_output=True, text=True, timeout=180,
                                  env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout
        with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
            return list(pool.map(read, sorted(Path(tmp).glob("p-*.pgm"))))


def numbers(text):
    """the figures of a table row, in column order; (4.90) and -4.90 are negative, "-" columns are skipped. Filings with a scanned text
    layer print 325 .98, 8.617.82, 2,017,60 and 410 86: a last group of two digits is the decimals"""
    out = []
    text = text.replace("{", "(").replace("}", ")")          # Reliance's text layer: {8,421) for (8,421)
    text = re.sub(r"\(\s*[\dIVX]{1,4}\s*[-+±]\s*[\dIVX]{1,4}[^)]{0,12}\)", " ", text)            # "(3+4)" is the row's formula
    text = re.sub(r"(?<=\d) ?([.,]) ?(?=\d)", r"\1", text)
    if re.search(r"\d\)?\s{3,}\(?\d", text):          # columns set apart by wide gaps: one space is inside a figure
        text = re.sub(r"(?<=\d) (\d\d)(?=\)?(?:\s{2}|$))", r".\1", text)
    text = re.sub(r"(?<![\d.,])([1-9]\d{0,2})\.(\d{3})(?![\d.,])", r"\1,\2", text)      # 1.146 is a misread 1,146: results print 2 decimals
    text = re.sub(r"\d{1,3}(?:[.,]\d{2,3})+[.,]\d{1,2}(?![\d.,])", lambda m: re.sub(r"[.,](?=.*[.,])", "", m.group()).replace(",", "."), text)
    for m in NUM.findall(text):
        raw = m.replace(",", "").replace(" ", "")
        v = float(raw.strip("()-"))
        out.append(-v if raw.startswith(("(", "-")) else v)
    return out


def table(page, side="after"):
    """{row name: [[figures], …]} of one page. A label's figures sit after it on its line, or alone on one of the next two lines;
    side "before": the table prints this quarter to the left of the label; side "above": the figures sit on the line before it"""
    # a poor text layer splits a figure before its decimals ("61 .63"), which would shift every column after it
    rows, lines = {}, re.sub(r"(?<=\d) (?=\.\d)", "", page).splitlines()
    for i, line in enumerate(lines):
        for key, pat in ROWS.items():
            m = re.search(pat, line, re.I)
            if not m:
                continue
            if side == "before":
                got = numbers(line[:m.start()])
            elif side == "above":
                got = numbers(line[m.end():]) or numbers(lines[i - 1] if i else "")
            else:
                got = numbers(re.sub(r"^\W*\(.*?\)", "", line[m.end():]))
                for nxt in lines[i + 1:i + 3]:
                    if len(got) >= 2 or any(re.search(q, nxt, re.I) for q in ROWS.values()):
                        break
                    got = numbers(nxt)
            if len(got) >= 2:
                rows.setdefault(key, []).append(got)
        # Bharti Airtel prints the sum of its operating costs with no label, on the line above this profit
        if i and re.match(r"\W*profit\s+before\s+depreciation", line, re.I) and not re.search(r"[a-z]{2}", lines[i - 1], re.I):
            if len(got := numbers(lines[i - 1])) >= 2:
                rows.setdefault("operating_costs", []).append(got)
    return rows


def near(a, b, tol):
    return a is not None and b is not None and abs(a - b) <= tol


def costs_added(printed, out, q):
    """the total costs from the filing's own lines, when its total is not printed (Bharti Airtel) or was misread (Pidilite: 3,632.87 for
    3,532.87). Every line must be there with one reading only, so no combination is searched for, and total income less their sum, with the
    share of associates, must be the printed profit before tax; None otherwise"""
    operating = [v for v in printed("operating_costs") if near(v, q["expenses"], 2.0)]
    if operating:
        return operating[0] + out["depreciation"] + out["finance"]
    read = [set(printed(k)) for k in ("materials", "purchases", "inventory", "staff", "finance", "depreciation", "other_expenses")]
    if any(len(v) != 1 for v in read):
        return None
    whole = sum(v.pop() for v in read)
    return whole if any(near(t - whole + a, out["pbt"], 0.05) for t in printed("total_income") for a in (0.0, *printed("associates"))) else None


def column(rows, scale, idx, q):
    """one column of the table as ₹ crore if it prints the pack's quarter, else (None, the first line that does not hold)"""
    def printed(*keys):
        return [r[idx] * scale for k in keys for r in rows.get(k, []) if len(r) > idx]

    def pick(key, want, tol=1.0):
        """the row's figure in this column that equals `want` (₹ crore, rounded to 1 by Screener)"""
        hit = [v for v in printed(key) if near(v, want, max(tol, 0.0005 * abs(want)))]
        return round(hit[0], 2) if hit else None

    def added(want, *keys):
        """a line Screener prints as one and the filing as several rows: their sum must equal it"""
        sums = [0.0]
        for k in keys:                              # one reading per row name; every currency and derivative row counts
            rows_ = [{v} for v in dict.fromkeys(printed(k))] if k == "exchange" else [set(printed(k))]
            for r in rows_[:5]:
                sums = [a + v for a in sums for v in {0.0, *r}]
        hit = [v for v in sums if near(v, want, max(1.5, 0.0005 * want))]
        return round(hit[0], 2) if hit else None
    out, excise = {"revenue": pick("revenue", q["revenue"])}, 0.0
    if out["revenue"] is None:                     # excise duty is in the filing's sales and its costs; Screener takes it out of both
        for sales in printed("revenue"):
            for duty in printed("excise"):
                if out["revenue"] is None and duty > 0 and near(sales - duty, q["revenue"], 1.0):
                    out["revenue"], out["excise"], excise = round(sales - duty, 2), round(duty, 2), duty
    if out["revenue"] is None:                     # only its parts are printed: total income − other income
        whole = [t - o for t in printed("total_income") for o in printed("other_income") if near(t - o, q["revenue"], 1.0)]
        if not whole:
            return None, "revenue"
        out["revenue"] = round(whole[0], 2)
    lines = q.get("expense_lines") or {}
    interest, dep = q.get("interest") or 0, q.get("depreciation") or 0
    for key, want, tol in (("staff", lines.get("Employee Cost"), 1.0), ("depreciation", dep, 1.0),
                           ("pbt", q.get("pbt"), 1.5), ("net_profit", q.get("net_profit"), 1.5)):
        out[key] = pick(key, want, tol) if want is not None else None
        if out[key] is None:
            return None, key
    out["finance"] = added(interest, "finance", "exchange") if interest > 1 else round(interest, 2)
    if out["finance"] is None:
        return None, "finance"
    spent = q["expenses"] + interest + dep
    out["total_expenses"] = pick("total_expenses", spent + excise, 2.0)
    if out["total_expenses"] is None and not excise:
        whole = costs_added(printed, out, q)
        out["total_expenses"] = round(whole, 2) if near(whole, spent, 2.0) else None
    elif excise and out["total_expenses"] is not None:
        out["total_expenses"] = round(out["total_expenses"] - excise, 2)
    if out["total_expenses"] is None:              # e.g. Screener counts a one-off among the costs: the operating profits differ
        return None, "total_expenses"
    out["other_income"] = pick("other_income", q["other_income"]) if q.get("other_income") is not None else None
    # one-offs shown apart: what separates income less costs from the printed profit before tax, the share of associates aside. The smallest
    # gap over the readings, so a misread figure cannot invent one
    income = printed("total_income") + [v + o for v in printed("revenue") for o in printed("other_income")]
    gaps = [out["pbt"] - (t - out["total_expenses"] - excise) - a for t in income for a in (0.0, *printed("associates"), *(-x for x in printed("associates")))]
    gap = min(gaps, key=abs, default=0.0)
    out["exceptional"] = round(gap, 2) if abs(gap) > max(0.05, 2 * scale) else None
    if lines.get("Material Cost"):                 # goods = materials + purchases − stock change
        out["materials"] = added(lines["Material Cost"], "materials", "purchases", "inventory")
    return out, ""


def other_basis(text, basis):
    """a page headed as the other statement: IRCTC's standalone table is within ₹1 crore of its consolidated one, eight pages later"""
    heads = [x.lower() for x in text.splitlines() if re.search(r"(?:financial\s+)?results?\b", x, re.I) and re.search(r"standalone|consolidated", x, re.I)]
    return bool(heads) and not any(basis in x for x in heads[:2])


def confirm(pack, pages_):
    """→ ({unit, page, quarters: {quarter: figures in ₹ crore}}, "") or (None, why). The latest quarter must hold; the year-ago
    column is added when it holds too."""
    latest = pack["latest"]
    q, best = pack["quarters"][latest], "no page prints this quarter's revenue"
    others = [k for k in pack["quarters"] if k != latest]
    singles = [(n, p) for n, p in enumerate(pages_)]
    basis = pack.get("basis") or ""
    singles = [(n, p) for n, p in singles if not basis or not other_basis(p, basis)]
    for n, text in singles + [(n, "\n".join(pages_[n:n + 2])) for n, _ in singles[:-1]]:      # a table may run on to the next page
        for rows in (table(text), table(text, "before"), table(text, "above")):
            for unit, scale in SCALES.items():
                for idx in range(max((len(r) for k in ("revenue", "total_income") for r in rows.get(k, [])), default=0)):
                    got, miss = column(rows, scale, idx, q)
                    if not got:
                        if miss != "revenue":
                            best = f"page {n + 1}: revenue matches but not {miss}"
                        continue
                    out = {"unit": unit, "page": n + 1, "column": idx + 1, "quarters": {latest: got}}
                    for ya in others:
                        for j in range(idx + 6):
                            prev, _ = column(rows, scale, j, pack["quarters"][ya])
                            if prev:
                                out["quarters"][ya] = prev
                                break
                    return out, ""
    return None, best


def known():
    """the companies with a saved filing link for the newest quarter on file"""
    q = json.loads(LINKS.read_text()).get("quarters", {}) if LINKS.is_file() else {}
    return set(q[max(q, key=lambda k: datetime.strptime(k, "%b %Y"))]) if q else set()


def links(symbol, quarter, page=""):
    """where this quarter's filing can be read: the saved exchange links (studio/flowviz/filings.json), then the result announcements and
    the presentation on Screener's company page"""
    saved = json.loads(LINKS.read_text()).get("quarters", {}).get(quarter, {}).get(symbol, []) if LINKS.is_file() else []
    return list(dict.fromkeys([*saved, *announced(page, quarter)]))[:TRY_LINKS]


def announced(page, quarter):
    """the exchange documents Screener lists for the results of `quarter`: announcements about results, then that season's presentation"""
    end = datetime.strptime(quarter, "%b %Y")
    season = [f"{date(end.year + (end.month + n - 1) // 12, (end.month + n - 1) % 12 + 1, 1):%b %Y}" for n in (1, 2)]
    docs = page[page.find('id="documents"'):] if 'id="documents"' in page else ""
    out = []
    for url, text in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', docs, re.S):
        words = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))
        when = re.search(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b", words)
        if re.search(r"financial results?|results?\b.*quarter|outcome of board", words, re.I) and (
                not when or when.group(2) in [x[:3] for x in season] or re.search(r"\d+[hd] ago", words)):
            out.append(url)
    for item in re.findall(r"<li[^>]*>(.*?)</li>", docs, re.S):
        if any(m in re.sub(r"\s+", " ", item) for m in season):
            out += [u for u, t in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', item, re.S) if "PPT" in t]
    return [html.unescape(u) for u in out if re.match(r"https://(?:www\.bseindia|nsearchives\.nseindia)\.com/", u)]


def fetch(url):
    """a filing's bytes; BSE moves a document from AttachLive to AttachHis after some weeks"""
    urls = [url, url.replace("/AttachLive/", "/AttachHis/")]
    for n, u in enumerate(dict.fromkeys(urls)):
        try:
            data, final = download(u)
        except OSError:
            if n or urls[0] == urls[1]:
                raise
            continue
        if data[:1024].lstrip().startswith(b"%PDF"):
            return data, final
    return b"", url


def second_source(pack):
    """find this quarter's filing and confirm the pack in it → (record with the filing's url, "") or (None, why)"""
    import flow_facts
    try:
        page = flow_facts.get(pack["source"]["url"].split("#")[0])
    except OSError:
        page = ""
    why = "no filing found for this quarter"
    for url in links(pack["symbol"], pack["latest"], page):
        try:
            data, final = fetch(url)
        except OSError as e:
            why = f"filing not reachable ({type(e).__name__})"
            continue
        if not data:
            continue
        text = layer(data)
        got, why = confirm(pack, text)
        if not got:                                # a scan, or a poor text layer: read the pages, then the two readings together
            seen = scan(data)
            how = "scan"
            got, why = confirm(pack, seen)
            if not got and any(x.strip() for x in text):
                how = "text and scan"
                got, why = confirm(pack, [a + "\n\n\n" + b for a, b in zip_longest(text, seen, fillvalue="")])
        else:
            how = "text"
        if got:
            return {**got, "url": final, "read": how}, ""
    return None, why


def main(argv):
    import flow_facts
    if not argv or argv[0] != "probe":
        print(__doc__)
        return 2
    companies = json.loads((ROOT / "studio/flowviz/recall.json").read_text())["companies"]
    for c in companies:
        sym = c["symbol"]
        if argv[1:] and sym not in argv[1:]:
            continue
        try:
            p = flow_facts.pack(sym)
            got, why = second_source(p) if p else (None, "no pack")
            print(f"{sym}: " + (f"holds · page {got['page']} · {got['unit']} · {got['read']} · {', '.join(got['quarters'])}" if got else why))
        except Exception as e:  # noqa: BLE001 — a probe reports, never stops
            print(f"{sym}: {type(e).__name__} {str(e)[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
