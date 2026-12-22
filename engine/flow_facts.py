#!/usr/bin/env python3
"""engine/flow_facts.py — the flow reel's subject and P&L figures in Python, before the planner (token plan S8c, 2026-12-22).

flow-2026-12-22 failed after 167 Flash calls: its facts stage hit the 150-call cap writing its own PDF parsers (pypdf in
/tmp, 17× the same heredoc). The facts stage of 12-18/20/21 ran 236, 150 and 122 turns the same way. A flow reel's
figures are one quarterly P&L per ₹100 of revenue (looks A/B), so the engine does it:
  1. subject: studio/flowviz/recall.json (high-recall companies, FLOWVIZ §2), minus the last 30 days (topics.json) and
     today's failed attempt, today's headlines first, then the longest rested; a build note naming a listed company wins;
  2. figures: Screener's consolidated quarterly results + expense schedule (source 1), the latest quarter and the year-ago
     one, every line per ₹100 of revenue, the arithmetic checked (lines add up to the reported expenses);
  3. the planner is told the subject and the pack, and that the facts stage only CONFIRMS these figures against the
     company's own results filing (source 2, house rule), capped at 15 calls — the arithmetic is already done.
Switch: economics.budget.phases "9_flow_facts" (or phase_slugs). Off, a note naming no listed company, or any fetch/check
failing → nothing written and the planner runs the reel as before (never worse than today). Never raises.

  python3 engine/flow_facts.py run <flow-YYYY-MM-DD> <note-file>   the pack + the planner note (empty file = not handled)
  python3 engine/flow_facts.py pack <NSE symbol>                    print one company's pack (no files)
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
PHASE = "9_flow_facts"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
SITE = "https://www.screener.in"
CONFIRM_CALLS = 15
TOLERANCE = 0.02            # the expense lines may differ from the reported total by rounding only


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def num(s):
    s = str(s or "").replace("₹", "").replace("Cr", "").replace(",", "").replace("%", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def quarters(page):
    """Screener's quarterly table → (column labels, {row name: [values]}), the company id"""
    m = re.search(r'data-company-id="(\d+)"', page)
    sec = page[page.find('id="quarters"'):]
    sec = sec[:sec.find("</section>")]
    head, rows = [], {}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", sec, re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " ").strip()
                 for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)]
        if not cells:
            continue
        name = cells[0].rstrip(" +").strip()
        if not name and not head:
            head = cells[1:]
        elif name and name != "Raw PDF":
            rows[name] = [num(c) for c in cells[1:]]
    return head, rows, (m.group(1) if m else None)


def schedule(cid, parent, consolidated):
    """an expandable row's lines in ₹ crore: {line: {quarter: value}}"""
    q = "&consolidated=true" if consolidated else "&consolidated="
    data = json.loads(get(f"{SITE}/api/company/{cid}/schedules/?parent={parent}&section=quarters{q}"))
    out = {}
    for k, v in data.items():
        tips = v.get("tooltips") if isinstance(v, dict) else None
        vals = tips if isinstance(tips, dict) else {q_: x for q_, x in (v or {}).items() if q_ != "tooltips"}
        out[k.replace(" %", "").strip()] = {q_: num(x) for q_, x in vals.items()}
    return out


def pack(symbol):
    """one company's latest quarter and the year-ago quarter per ₹100 of revenue; None when the numbers don't hold"""
    for consolidated in (True, False):
        url = f"{SITE}/company/{urllib.parse.quote(symbol, safe='')}/" + ("consolidated/" if consolidated else "")
        try:
            head, rows, cid = quarters(get(url))
        except OSError:
            continue
        sales = rows.get("Sales") or rows.get("Revenue")
        if cid and head and sales and sales[-1]:
            break
    else:
        return None
    try:
        lines = schedule(cid, "Expenses", consolidated)
    except (OSError, ValueError):
        lines = {}
    out = {"symbol": symbol, "basis": "consolidated" if consolidated else "standalone", "unit": "₹ crore",
           "source": {"name": f"Screener.in · {symbol} · quarterly results ({'consolidated' if consolidated else 'standalone'})",
                      "url": url + "#quarters"}, "quarters": {}}
    for idx in (-1, -5):                         # the latest quarter, the same quarter a year ago
        if len(head) < -idx:
            continue
        q = head[idx]
        rev = sales[idx]
        if not rev:
            continue
        row = {k: (v[idx] if len(v) >= -idx else None) for k, v in rows.items()}
        exp = {k: d.get(q) for k, d in lines.items() if d.get(q) is not None}
        sumexp = sum(exp.values())
        if row.get("Expenses") and exp and abs(sumexp - row["Expenses"]) > TOLERANCE * row["Expenses"]:
            exp = {}                              # the lines don't add up to the reported expenses: total only
        per = lambda x: None if x is None else round(100 * x / rev, 1)  # noqa: E731
        out["quarters"][q] = {
            "revenue": rev, "expenses": row.get("Expenses"), "expense_lines": exp,
            "operating_profit": row.get("Operating Profit"), "other_income": row.get("Other Income"),
            "interest": row.get("Interest"), "depreciation": row.get("Depreciation"),
            "pbt": row.get("Profit before tax"), "net_profit": row.get("Net Profit"),
            "per_100": {"expenses": per(row.get("Expenses")), **{k: per(v) for k, v in exp.items()},
                        "operating_profit": per(row.get("Operating Profit")), "net_profit": per(row.get("Net Profit"))}}
    latest = out["quarters"].get(head[-1]) if head else None
    if not latest or latest["operating_profit"] is None or latest["expenses"] is None:
        return None
    if abs(latest["revenue"] - latest["expenses"] - latest["operating_profit"]) > 0.01 * latest["revenue"] + 2:
        return None                              # revenue − expenses ≠ operating profit: not a flow we can trust
    out["latest"] = head[-1]
    return out


def recent_subjects(today):
    t = json.loads((ROOT / "studio/flowviz/topics.json").read_text()) if (ROOT / "studio/flowviz/topics.json").is_file() else {}
    cut = (today - timedelta(days=30)).isoformat()
    return [p for p in t.get("posts") or [] if p.get("date", "") >= cut]


def headlines(today):
    out = []
    for f in ("candidates.json", "post-candidates.json"):
        p = ROOT / "news/morning" / str(today) / f
        if p.is_file():
            for c in json.loads(p.read_text()).get("candidates") or []:
                out += [c.get("headline") or ""] + list(c.get("titles") or [])
    return " · ".join(out)


def choose(today, note="", companies=None, recent=None, news=None):
    """the eligible companies in order: a note naming one first, then today's headlines, then the longest rested"""
    companies = companies if companies is not None else json.loads((ROOT / "studio/flowviz/recall.json").read_text())["companies"]
    recent = recent if recent is not None else recent_subjects(today)
    news = news if news is not None else headlines(today)
    used = " · ".join(p.get("subject") or "" for p in recent).lower()
    last = {}
    for p in recent:
        for c in companies:
            if any(w.lower() in (p.get("subject") or "").lower() for w in c["match"] + [c["name"]]):
                last[c["symbol"]] = p.get("date", "")
    hit = lambda c, text: any(re.search(r"\b" + re.escape(w.strip()) + r"\b", text, re.I) for w in c["match"])  # noqa: E731
    eligible = [c for c in companies if c["symbol"] not in last and c["name"].lower() not in used]
    if note.strip():
        named = [c for c in companies if hit(c, note)]
        return named[:1]                          # the editor's subject or nothing (the planner reads the note)
    return sorted(eligible, key=lambda c: (not hit(c, news), companies.index(c)))


def phase_on(slug):
    import post_budget
    return post_budget.phase_on(PHASE, slug)


def note_text(c, p):
    q = p["quarters"][p["latest"]]
    yq = next((k for k in p["quarters"] if k != p["latest"]), None)
    per = q["per_100"]
    lines = [f"{k} ₹{v}" for k, v in per.items() if v is not None and k not in ("expenses",)]
    ya = p["quarters"].get(yq, {}).get("per_100", {}) if yq else {}
    return (f"FLOW FACTS (engine/flow_facts.py, before dispatch): subject {c['name']} ({c['symbol']}), chosen from studio/flowviz/"
            f"recall.json (not used in 30 days" + (", in today's headlines" if c.get("_news") else "") + "). "
            f"Figures for {p['latest']} ({p['basis']}, ₹ crore) and per ₹100 of revenue are in studio/flowviz/<slug>/facts-pack.json "
            f"(source 1: {p['source']['url']}): revenue {q['revenue']:,.0f}, " + ", ".join(lines) +
            (f"; a year ago ({yq}): operating profit ₹{ya.get('operating_profit')}, net profit ₹{ya.get('net_profit')} per ₹100" if ya else "") +
            ". The arithmetic is done and checked. Do NOT run a topic stage or a research facts stage. Commission ONE confirm stage "
            f"(flash_agent.py --max-turns {CONFIRM_CALLS}): find the company's own results filing or investor presentation for {p['latest']} "
            "(source 2) and confirm these figures as printed there (rounding to ₹1 crore is fine), writing both sources into flow.json "
            "`sources` and notes.md; a figure the filing does not confirm is left off the reel. Then build, render and desk as usual. "
            "If the filing cannot be found within the cap, choose the next company in recall.json and say so in notes.md.")


def run(slug, note_path, note=""):
    Path(note_path).write_text("")
    m = re.fullmatch(r"flow-(\d{4}-\d{2}-\d{2})", slug or "")
    if not m or not phase_on(slug):
        return "not handled"
    today = date.fromisoformat(m.group(1))
    tried = []
    for c in choose(today, note)[:5]:
        try:
            p = pack(c["symbol"])
        except Exception as e:  # noqa: BLE001 — one company's page failing moves to the next
            p = None
            tried.append(f"{c['symbol']} {type(e).__name__}")
        if not p:
            tried.append(c["symbol"])
            continue
        c = dict(c, _news=bool(re.search("|".join(re.escape(w) for w in c["match"]), headlines(today), re.I)))
        d = ROOT / "studio/flowviz" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "facts-pack.json").write_text(json.dumps({"slug": slug, "at": datetime.now().isoformat(timespec="seconds"),
                                                       "subject": c["name"], **p}, indent=1, ensure_ascii=False) + "\n")
        text = note_text(c, p).replace("<slug>", slug)
        Path(note_path).write_text(text)
        return f"flow facts · {slug} · {c['name']} · {p['latest']} · source 1 Screener ({p['basis']})"
    return "no company's figures held (" + ", ".join(tried) + "): the planner runs the topic and facts stages"


def main(argv):
    if len(argv) >= 3 and argv[0] == "run":
        req = {}
        try:
            import os
            rid = os.environ.get("REQ", "")
            if rid:
                req = json.loads((ROOT / "studio/schedule/build" / f"{rid}.json").read_text())
        except (OSError, ValueError):
            pass
        try:
            print(run(argv[1], argv[2], (req.get("note") or "")[:400]))
        except Exception as e:  # noqa: BLE001 — never blocks the build
            Path(argv[2]).write_text("")
            print(f"flow_facts crashed ({type(e).__name__} {str(e)[:120]}): the planner runs the reel as before")
        return 0
    if len(argv) >= 2 and argv[0] == "pack":
        print(json.dumps(pack(argv[1]), indent=1, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
