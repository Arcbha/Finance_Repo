#!/usr/bin/env python3
"""engine/market_now.py — the "Top 5 now" button (editor, 2026-11-25: "an easy button that launches a Claude Code
instruction to fetch the top 5 news / generate 5 points for the current market").

RM Inbox → Plan → "Top 5 now" commits studio/schedule/now/<stem>.json = {"mode": "brief", "note", "added", "status": "pending"}.
.github/workflows/market-now.yml sees it, gathers the news (engine/morning.py), runs Claude Code headless with
engine/prompts/market-now.md, and commits news/morning/<date>/brief-<HHMM>.{json,md}; the request gets "status": done|failed.

    python3 engine/market_now.py request [--note "…"]     make a request (from the chat; RM Inbox writes the same file)
    python3 engine/market_now.py prepare                  CI: pick the newest pending request → GITHUB_OUTPUT (id, date, hhmm, phase, note, out)
    python3 engine/market_now.py finish <id> <exit code>  CI: validate the brief, render the .md, mark the request done/failed
    python3 engine/market_now.py show [<path>]            print a brief (default: the newest)
    python3 engine/market_now.py audit <path>             re-check a brief: every figure on two allowed sources (writes it back)
"""
import json, os, re, sys
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
NOW = ROOT / "studio/schedule/now"
MORNING = ROOT / "news/morning"
IST = ZoneInfo("Asia/Kolkata")


def holidays():
    p = ROOT / "studio/schedule/market-holidays.json"
    out = set()
    if p.exists():
        for v in json.loads(p.read_text()).values():
            if isinstance(v, list):
                out |= set(v)
    return out


def phase(t):
    if t.weekday() >= 5 or t.date().isoformat() in holidays():
        return "closed"
    if t.time() < time(9, 15):
        return "pre-open"
    if t.time() <= time(15, 30):
        return "live"
    return "post-close"


def wj(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def request(note=""):
    t = datetime.now(IST)
    stem = f"now-{t:%Y%m%d-%H%M%S}"
    wj(NOW / f"{stem}.json", {"mode": "brief", "note": note, "added": t.isoformat(timespec="seconds"), "status": "pending", "by": "chat"})
    print(f"✓ requested {stem} — push to main and the market-now Action runs it")


def prepare():
    t = datetime.now(IST)
    reqs = sorted(NOW.glob("*.json"), reverse=True)
    pend = [p for p in reqs if json.loads(p.read_text()).get("status", "pending") == "pending"]
    if not pend:                                            # workflow_dispatch with no file → make one
        request("run from GitHub Actions")
        pend = sorted(NOW.glob("*.json"), reverse=True)[:1]
    p = pend[0]
    r = json.loads(p.read_text())
    for older in pend[1:]:                                  # one run answers every waiting tap
        o = json.loads(older.read_text()); o.update(status="merged", answered_by=p.stem); wj(older, o)
    out = f"news/morning/{t:%Y-%m-%d}/brief-{t:%H%M}.json"
    r.update(status="running", started=t.isoformat(timespec="seconds"), result=out)
    wj(p, r)
    vals = {"id": p.stem, "date": f"{t:%Y-%m-%d}", "hhmm": f"{t:%H:%M}", "phase": phase(t), "note": (r.get("note") or "").replace("\n", " ")[:300], "out": out}
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            for k, v in vals.items():
                f.write(f"{k}={v}\n")
    print(json.dumps(vals))


def render(b):
    lines = [f"# Market now · {b.get('date')} {b.get('time_ist')} IST · {b.get('market_phase')}", "", f"**{b.get('headline', '')}**", ""]
    for n, pt in enumerate(b.get("points", []), 1):
        a = pt.get("audit") or {}
        flag = "" if not a else (" ✓ two sources" if a.get("status") == "two-source" else
                                 " ⚠ check: " + ", ".join(filter(None, [("one source for " + ", ".join(a.get("single_source", []))) if a.get("single_source") else "",
                                                                         ("not Mint/ET/primary: " + ", ".join(a.get("outside_sources", []))) if a.get("outside_sources") else ""])))
        lines += [f"{n}. **{pt.get('title')}** — {pt.get('what')}{flag}", f"   Why it matters: {pt.get('why')}"]
        if pt.get("watch"):
            lines.append(f"   Watch: {', '.join(pt['watch'])}")
        lines += [f"   - {s.get('outlet')}: {s.get('url')}" for s in pt.get("sources", [])] + [""]
    return "\n".join(lines) + "\n"


def check(b):
    errs = []
    pts = b.get("points")
    if not isinstance(pts, list) or len(pts) != 5:
        errs.append(f"needs exactly 5 points, got {len(pts) if isinstance(pts, list) else 'none'}")
    for i, pt in enumerate(pts or [], 1):
        for k in ("title", "what", "why"):
            if not str(pt.get(k, "")).strip():
                errs.append(f"point {i}: missing {k}")
        if not pt.get("sources"):
            errs.append(f"point {i}: no sources")
        if re.search(r"\b(buy|sell|accumulate)\b.{0,20}\b(call|rating|now|this)\b", f"{pt.get('what')} {pt.get('why')}", re.I) and "brokerage" not in str(pt).lower():
            errs.append(f"point {i}: reads like a buy/sell call")
    if not str(b.get("headline", "")).strip():
        errs.append("missing headline")
    return errs


def audit(b):
    """every figure in a point's 'what' must appear on two of its sources (different sites); sources must be allowed domains"""
    import importlib.util
    from urllib.parse import urlparse
    spec = importlib.util.spec_from_file_location("article", ROOT / "engine/article.py")
    article = importlib.util.module_from_spec(spec); spec.loader.exec_module(article)
    allowed = json.loads((ROOT / "studio/schedule/morning.json").read_text()).get("allowed_domains", [])
    cache = {}
    def text(u):
        if u not in cache:
            try:
                d, _ = article.read(u)
                cache[u] = (" ".join(d["paragraphs"]) + " " + d["headline"] + " " + d["summary"]).replace(",", "")
            except Exception:
                cache[u] = None
        return cache[u]
    site = lambda u: ".".join(urlparse(u).netloc.lower().removeprefix("www.").split(".")[-3:]) if "indiatimes" in u else urlparse(u).netloc.lower().removeprefix("www.")
    for pt in b.get("points", []):
        srcs = [s.get("url", "") for s in pt.get("sources", [])]
        bad = [u for u in srcs if not any(urlparse(u).netloc.lower().endswith(d) for d in allowed)]
        figs = sorted({n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*\.?\d*", pt.get("what", "")) if len(n.replace(",", "").rstrip(".")) >= 3})
        single, unread = [], [u for u in srcs if text(u) is None]
        for f in figs:
            sites = {site(u) for u in srcs if text(u) and f in text(u)}
            if len(sites) < 2:
                single.append(f)
        pt["audit"] = {"status": "two-source" if not single and not bad else "check", "single_source": single,
                       "outside_sources": bad, "unreadable": unread}
    b["audited"] = datetime.now(IST).isoformat(timespec="minutes")
    return b


def finish(rid, code):
    p = NOW / f"{rid}.json"
    r = json.loads(p.read_text())
    out = ROOT / r["result"]
    err = None
    if not out.exists():
        said = ""
        log = os.environ.get("CLAUDE_LOG")
        if log and Path(log).exists():
            said = " ".join(Path(log).read_text(errors="ignore").split())[-300:]
        if re.search(r"401|invalid_grant|refresh_token|authentication|login", said, re.I):
            err = (f"Codex couldn't sign in: “{said}”. The CODEX_AUTH_JSON secret is wrong or expired — refresh it in "
                   "Finance_Repo → Settings → Secrets and variables → Actions → CODEX_AUTH_JSON.")
        elif re.search(r"usage limit|limit reached|rate.?limit|resets?", said, re.I):
            err = f"Codex's usage limit was reached (“{said[-120:]}”). Tap Top 5 now again after it resets."
        else:
            err = (f"Codex finished without writing the brief" + (f": “{said}”" if said else "") + ". Tap again; if it repeats, "
                   "open the market-now run in GitHub → Actions.")
    else:
        try:
            b = json.loads(out.read_text())
            errs = check(b)
            if errs:
                err = "The brief failed its check: " + "; ".join(errs[:4])
            else:
                try:
                    b = audit(b)
                    out.write_text(json.dumps(b, indent=2, ensure_ascii=False) + "\n")
                except Exception as e:
                    print(f"(audit skipped: {e})")
                out.with_suffix(".md").write_text(render(b))
        except json.JSONDecodeError as e:
            err = f"The brief isn't valid JSON ({e})."
    r.update(status="failed" if err else "done", finished=datetime.now(IST).isoformat(timespec="seconds"))
    if err:
        r["error"] = err
    wj(p, r)
    try:
        from usage_report import save_codex_calls
        save_codex_calls(ROOT, os.environ.get("RM_CODEX_USAGE_LOG"), f"brief:{rid}", {
            "at": r["finished"], "kind": "brief", "slug": rid, "title": "Top 5 now",
            "process": "market-brief", "source": r.get("by") or "studio",
            "action": r.get("action") or ("top-five-now" if r.get("by") == "rm-inbox" else "market-brief"),
            "phase": "brief", "status": r["status"],
        })
    except (OSError, ValueError, KeyError) as exc:
        print(f"· market brief usage recording failed: {type(exc).__name__}")
    print(("✗ " + err) if err else f"✓ {r['result']}")
    sys.exit(1 if err else 0)


def show(path=None):
    p = Path(path) if path else max(MORNING.glob("*/brief-*.json"), default=None)
    if not p:
        sys.exit("no brief yet")
    print(render(json.loads(Path(p).read_text())))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "audit":
        pth = Path(a[1]); b = audit(json.loads(pth.read_text())); pth.write_text(json.dumps(b, indent=2, ensure_ascii=False) + "\n")
        pth.with_suffix(".md").write_text(render(b)); print(render(b)); sys.exit(0)
    if not a or a[0] not in ("request", "prepare", "finish", "show"):
        sys.exit(__doc__)
    if a[0] == "request":
        request(a[a.index("--note") + 1] if "--note" in a else "")
    elif a[0] == "prepare":
        prepare()
    elif a[0] == "finish":
        finish(a[1], a[2] if len(a) > 2 else "?")
    else:
        show(a[1] if len(a) > 1 else None)
