#!/usr/bin/env python3
"""engine/market_gate.py — the market-data gate before any model is called (P0-B task 2, 2026-12-21).

Plain HTTP reads of the session closes (engine/second_source.closes: the Yahoo chart API for ^NSEI and ^BSESN, the requested
completed session only, never a latest quote) decide whether a pre-/post-market edition can start. Zero model calls.

  post-market   needs TODAY's completed session for Nifty 50 and Sensex. Tries at 16:00, 16:30, 17:30 and 19:00 IST (Archit
                2026-12-21); a run before 16:00 waits for 16:00. Missing → the request parks until the next rung (build-now's
                "limited" + retry_at, the same retry the usage limits use); missing at 19:00 → the job blocks with the reason,
                no automatic rerun.
  pre-market    needs the PREVIOUS market day's completed session. Mode from studio/model-routing.json market_gate.modes
                (default "observe": the result is recorded in market-gate.json and the run note, never a stop).

  market_gate.py gate <kind> <slug>     exit 0 go · 75 parked (retry time in /tmp/codex_studio_reset) · 1 blocked
  market_gate.py check <kind> [--date YYYY-MM-DD]   prints the verdict as JSON, changes nothing
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
IST = ZoneInfo("Asia/Kolkata")
LADDER = (time(16, 0), time(16, 30), time(17, 30), time(19, 0))
NEED = ("Nifty 50", "Sensex")
DEFAULT_MODES = {"postmarket": "enforce", "premarket": "observe"}


def modes() -> dict:
    try:
        r = json.loads((ROOT / "studio/model-routing.json").read_text())
    except (OSError, ValueError):
        r = {}
    return {**DEFAULT_MODES, **((r.get("market_gate") or {}).get("modes") or {})}


def holidays() -> set[str]:
    try:
        import schedule
        return schedule.holidays()
    except Exception:  # noqa: BLE001
        return set()


def market_day(d: date, hol: set[str] | None = None) -> bool:
    return d.weekday() < 5 and d.isoformat() not in (holidays() if hol is None else hol)


def previous_market_day(d: date, hol: set[str] | None = None) -> date:
    hol = holidays() if hol is None else hol
    d -= timedelta(days=1)
    while not market_day(d, hol):
        d -= timedelta(days=1)
    return d


def session_for(kind: str, now: datetime, hol: set[str] | None = None) -> date:
    today = now.astimezone(IST).date()
    return today if kind == "postmarket" else previous_market_day(today, hol)


SYMBOLS = {"Nifty 50": "^NSEI", "Sensex": "^BSESN"}


def read_close(name: str, day: date, fetch=None) -> dict:
    """one index's completed session from the Yahoo chart API, or ValueError naming exactly what was wrong.
    22 Dec 2026: the generic reader said only 'no 21 Dec row'. Known quirk handled: the newest daily row can carry a null close
    while meta.regularMarketPrice holds it — used only when meta.regularMarketTime is on that day at or after 15:30 IST."""
    import urllib.parse
    import morning
    fetch = fetch or morning.fetch
    sym = SYMBOLS[name]
    t0 = int(datetime.combine(day - timedelta(days=7), time(0, 0), IST).timestamp())
    t1 = int(datetime.combine(day + timedelta(days=2), time(0, 0), IST).timestamp())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym, safe='')}"
           f"?interval=1d&period1={t0}&period2={t1}")
    raw = json.loads(fetch(url))
    res = ((raw.get("chart") or {}).get("result") or [None])[0]
    if not res:
        raise ValueError(f"no chart result ({json.dumps((raw.get('chart') or {}).get('error'))[:100]})")
    meta = res.get("meta") or {}
    if meta.get("symbol") != sym:
        raise ValueError(f"chart answered for {meta.get('symbol')!r}, not {sym}")
    stamps = res.get("timestamp") or []
    closes = (((res.get("indicators") or {}).get("quote") or [{}])[0]).get("close") or []
    rows = {}
    for t, c in zip(stamps, closes):
        rows[datetime.fromtimestamp(t, IST).date()] = c
    prev = [c for d_, c in sorted(rows.items()) if d_ < day and c]
    close = rows.get(day)
    how = "daily row"
    if not close:
        mt = meta.get("regularMarketTime")
        mtime = datetime.fromtimestamp(mt, IST) if mt else None
        if mtime and mtime.date() == day and mtime.time() >= time(15, 30) and meta.get("regularMarketPrice"):
            close, how = float(meta["regularMarketPrice"]), "meta close (row was null)"
        else:
            seen = ", ".join(f"{d_:%d %b}={'null' if c is None else round(c, 2)}" for d_, c in sorted(rows.items())[-3:])
            raise ValueError(f"no {day:%d %b} close (last rows: {seen or 'none'}; market time "
                             f"{mtime:%d %b %H:%M} IST)" if mtime else f"no {day:%d %b} close (last rows: {seen or 'none'})")
    if not prev:
        raise ValueError("no previous close to compare")
    return {"url": url, "date": day.isoformat(), "name": name, "close": f"{close:.2f}",
            "change": f"{100 * (close / prev[-1] - 1):+.2f}%", "how": how}


def fetch_closes(day: date, names=NEED) -> dict:
    """one read per index; a failed read raises with its reason"""
    got, errors = {}, []
    for name in names:
        try:
            got[name] = read_close(name, day)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{name}: {type(exc).__name__} {str(exc)[:160]}")
    if errors and not got:
        raise RuntimeError("; ".join(errors))
    return got


def next_rung(now: datetime) -> datetime | None:
    local = now.astimezone(IST)
    for t in LADDER:
        at = datetime.combine(local.date(), t, IST)
        if at > local + timedelta(minutes=1):
            return at
    return None


def check(kind: str, now: datetime | None = None, fetch=fetch_closes, hol: set[str] | None = None) -> dict:
    now = now or datetime.now(IST)
    day = session_for(kind, now, hol)
    out = {"kind": kind, "session": day.isoformat(), "checked": now.astimezone(IST).isoformat(timespec="minutes"),
           "mode": modes().get(kind, "observe"), "model_calls": 0}
    local = now.astimezone(IST)
    if kind == "postmarket" and local.time() < LADDER[0]:
        out.update(ok=False, why=f"before {LADDER[0]:%H:%M} IST: the post-market edition starts at 16:00",
                   retry_at=datetime.combine(local.date(), LADDER[0], IST).isoformat(timespec="seconds"))
        return out
    try:
        got = fetch(day)
    except Exception as exc:  # noqa: BLE001
        got, out["error"] = {}, f"{type(exc).__name__}: {str(exc)[:160]}"
    missing = [n for n in NEED if n not in got]
    out["closes"] = {n: {k: q[k] for k in ("close", "change", "date")} for n, q in got.items()}
    out["ok"] = not missing
    if missing:
        out["why"] = f"no completed {day:%d %b} session yet for {', '.join(missing)}"
        nr = next_rung(now) if kind == "postmarket" else None
        if nr:
            out["retry_at"] = nr.isoformat(timespec="seconds")
    return out


def record(slug: str, res: dict) -> None:
    d = ROOT / "studio/carousels" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "market-gate.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")


def gate(kind: str, slug: str, now: datetime | None = None, fetch=fetch_closes) -> int:
    if kind not in ("premarket", "postmarket"):
        return 0
    import edition_clock
    (ROOT / "studio/carousels" / slug).mkdir(parents=True, exist_ok=True)
    res = check(kind, edition_clock.moment(slug, now), fetch)          # a past day's post is judged on its own day (E-170)
    record(slug, res)
    if res["ok"]:
        closes = ", ".join(f"{k} {v['close']}" for k, v in res["closes"].items())
        print(f"market data: {res['session']} closes in — {closes}")
        return 0
    if res["mode"] != "enforce":
        print(f"market data (observe only): {res['why']} — the run continues")
        return 0
    if res.get("retry_at"):
        Path("/tmp/codex_studio_reset").write_text(res["retry_at"] + "\n")
        Path("/tmp/planner_parked").touch()          # the Claude fallback step stays out
        Path("/tmp/market_wait").write_text(res["why"] + "\n")
        print(f"market data: {res['why']} — parked until {res['retry_at'][11:16]} IST, no model called")
        return 75
    import jobs
    why = f"MARKET DATA: {res['why']} by 19:00 IST — no model was called; check NSE, then Retry in RM Inbox"
    try:
        j = jobs.load(slug)
        j["status"] = "blocked"; j["blocked"] = why
        jobs.history(j, "blocked", why); jobs.save(j, f"job {slug}: market data missing")
    except SystemExit:
        pass
    Path("/tmp/claude.txt").write_text(why + "\n")
    print(why)
    return 1


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[0] == "gate":
        return gate(argv[1], argv[2])
    if len(argv) >= 2 and argv[0] == "check":
        now = None
        if "--date" in argv:
            d = date.fromisoformat(argv[argv.index("--date") + 1])
            now = datetime.combine(d, time(19, 30) if argv[1] == "postmarket" else time(6, 45), IST)
        print(json.dumps(check(argv[1], now), indent=1, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
