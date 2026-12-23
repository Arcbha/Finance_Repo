#!/usr/bin/env python3
"""engine/flow_filing.py — the flow reel's second source in Python: the company's own results filing (2026-12-23).

flow-2026-12-23 spent 15 DeepSeek calls (the confirm stage's cap) writing PDF parsers in /tmp to check nine figures against one
table. Screener links each quarter's filing ("Raw PDF"), so the engine reads that table itself:
  1. fetch: the quarter's filing behind Screener's own link (BSE), cached in studio/flowviz/.filings/ for the run
  2. text: pdftotext -layout; a scanned filing → tesseract, page by page, until the results table is found
  3. confirm: one statement (consolidated or standalone, whichever the pack says) must print the pack's revenue, total expenses,
     staff, finance and depreciation lines and the profits in ONE column, in one unit (crore, lakh or million). The year-ago
     column of the same table is read the same way.
Two independent sources agree or the company is not used (house rule): this file never adjusts a figure to fit.

  python3 engine/flow_filing.py probe [SYMBOL …]    which companies hold today (no files, no model call)
"""
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
SCALES = {"crore": 1.0, "lakh": 0.01, "million": 0.1}
OCR_PAGES = 16
NUM = re.compile(r"\(?-?\s?(?:\d{1,3}(?:,\d{2,3})+|\d+)(?:\.\d+)?\)?")
ROWS = {
    "revenue": r"(?:total\s+)?(?:revenue|income)\s+from\s+operations?",
    "other_income": r"other\s+income",
    "total_income": r"total\s+(?:income|revenue)(?!\s+tax)",
    "materials": r"cost\s+of\s+(?:raw\s+|the\s+)?(?:materials?|goods)|(?:raw\s+)?materials?\s+consumed|cost\s+of\s+(?:food|ingredients|services\s+and\s+materials)",
    "purchases": r"purchases?\s+of\s+(?:stock|traded|finished)|purchase\s+of\s+goods",
    "inventory": r"changes?\s+in\s+inventor|\(increase\)\s*/?\s*decrease\s+in\s+(?:inventor|stock)",
    "staff": r"employees?\s*'?s?\s+benefits?\s+(?:expenses?|cost)|staff\s+cost",
    "finance": r"finance\s+costs?|interest\s+(?:expense|cost)",
    "depreciation": r"depreciation",
    "total_expenses": r"total\s+expenses?",
    "pbt": r"profit\s*/?\s*(?:\(loss\))?\s*before\s+(?:tax|exceptional)",
    "tax": r"total\s+tax\s+expenses?|tax\s+expenses?",
    "net_profit": r"(?:net\s+)?profit\s*/?\s*(?:\(loss\))?\s*(?:for\s+the\s+(?:period|quarter|year)|after\s+tax)",
}


def pdf_link(page, quarter):
    """Screener's link to the filing of `quarter` ("Sep 2026"): the Raw PDF row, same order as the quarter columns"""
    import flow_facts
    head, _, _ = flow_facts.quarters(page)
    sec = page[page.find('id="quarters"'):]
    sec = sec[:sec.find("</section>")]
    row = next((tr for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", sec, re.S) if "Raw PDF" in tr), "")
    cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)[1:]
    if quarter not in head or len(cells) < len(head):
        return None
    m = re.search(r'href="([^"]+)"', cells[head.index(quarter)])
    return urllib.parse.urljoin(flow_facts.SITE, m.group(1)) if m else None


def download(url, timeout=60):
    """→ (bytes, final url)"""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*", "Referer": "https://www.screener.in/"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.geturl()


def pages(pdf):
    """the filing's text, one string per page; a scan is read with tesseract"""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "f.pdf"
        f.write_bytes(pdf)
        out = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True, timeout=120).stdout.split("\f")
        if sum(len(re.findall(r"\d[\d,]{2,}", p)) for p in out) > 200:
            return out, "text"
        subprocess.run(["pdftoppm", "-r", "200", "-gray", "-l", str(OCR_PAGES), str(f), f"{tmp}/p"], check=True, timeout=300)
        read = [subprocess.run(["tesseract", str(p), "-", "--psm", "6"], capture_output=True, text=True, timeout=180).stdout
                for p in sorted(Path(tmp).glob("p-*.pgm"))]
        return read, "ocr"


def main(argv):
    import json
    import flow_facts
    if not argv or argv[0] != "probe":
        print(__doc__)
        return 2
    out = Path("/tmp/flow-probe")
    out.mkdir(exist_ok=True)
    companies = json.loads((ROOT / "studio/flowviz/recall.json").read_text())["companies"]
    for c in companies:
        sym = c["symbol"]
        if argv[1:] and sym not in argv[1:]:
            continue
        try:
            p = flow_facts.pack(sym)
            if not p:
                print(f"{sym}: no pack")
                continue
            (out / f"{sym}.json").write_text(json.dumps(p))
            page = flow_facts.get(p["source"]["url"].split("#")[0])
            link = pdf_link(page, p["latest"])
            print(f"{sym}: pack {p['latest']} {p['basis']} · link {link}")
            data, final = download(link)
            (out / f"{sym}.url").write_text(final)
            text, how = pages(data)
            (out / f"{sym}.txt").write_text("\f".join(text))
            print(f"   {len(data) // 1024} KB {final[:140]} · {how} · {len(text)} pages · {sum(map(len, text))} chars")
        except Exception as e:  # noqa: BLE001 — a probe reports, never stops
            print(f"{sym}: {type(e).__name__} {str(e)[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
