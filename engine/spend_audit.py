#!/usr/bin/env python3
"""engine/spend_audit.py — DeepSeek spend reconciled per billing day, split by purpose (editor 2026-12-19, E-115).

GPT's review of 19 Dec: the dashboard showed $0.85 while the repo recorded $0.69 (18.8 % unreconciled) and $0.42 of the $0.69 sat on
"failed" runs. Three causes, each handled here:
  · the billing day: the dashboard draws days in the browser's local time (IST here: 19 Dec's 23:30 bar holds the evening run of
    23:02–23:59 IST), so the default window is the IST day; `--tz cn` gives China days (UTC+8) if a reading needs them. Runs
    are placed by the time they finished, so a run across midnight lands on the later day;
  · spend outside the production ledger: benchmark workflows (copy-bench, coordinator-bench, provider trials) use the same key;
  · "failed" mixed two things: a run that died at a finishing gate whose work then shipped (recovered) and a run that produced
    nothing (wasted). Only the wasted part is waste.

  python3 engine/spend_audit.py day [YYYY-MM-DD] [--dashboard USD] [--tz ist|cn] [--write] [--json]
  python3 engine/spend_audit.py week [YYYY-MM-DD]     the 7 days ending that day (default yesterday), with every dashboard
                                                       reading in studio/model-usage/reconcile/dashboard.json ({day: USD})
No price recalibration from one evening (GPT review 2026-12-19): the week's billed ÷ estimated ratio is printed, never applied.

Buckets: production (first builds and continuations that finished) · repair (revise, fix, resume, cover selection) ·
failed-recovered · failed-wasted · testing (benchmark runs that day) · unattributed = reference − the rest.
Reference = --dashboard when given, else the balance burn from the usage-deepseek history (only when no top-up that day).
Alert when |unattributed| > 5 % of the reference or $0.02, whichever is larger. Run figures are balance deltas in whole cents
and can land late; a day's total is what reconciles (post_budget.py). The $0.20 a post stays advisory.
"""
import argparse
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "studio/model-usage/reconcile"
CN = timezone(timedelta(hours=8))
IST = timezone(timedelta(hours=5, minutes=30))
ZONES = {"ist": IST, "cn": CN}
REPAIR = re.compile(r"revise|fix|repair|resume|retry|stall|cover-selection|auto-pick|continue", re.I)
BENCH_WORKFLOWS = ("copy-bench.yml", "postmarket-provider-trial.yml")   # coordinator-bench spends no DeepSeek
VARIANCE_PCT, VARIANCE_USD = 0.05, 0.02


def window(day, tz=IST):
    start = datetime.fromisoformat(day).replace(tzinfo=tz)
    return start, start + timedelta(days=1)


def at(run):
    try:
        t = datetime.fromisoformat(str(run.get("at", "")))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone(timedelta(hours=5, minutes=30)))


def deepseek_of(run):
    import post_budget
    c = post_budget.run_cost(run)
    return c["deepseek"], c["deepseek_billed"] is not None


def bucket(run, shipped):
    status = str(run.get("status", ""))
    how = " ".join(str(run.get(k, "")) for k in ("phase", "action", "source", "process"))
    if status == "failed":
        return "failed-recovered" if run.get("slug") in shipped else "failed-wasted"
    return "repair" if REPAIR.search(how) else "production"


def classify(runs, start, end):
    """{bucket: {usd, runs:[…]}} for the runs that finished inside [start, end)"""
    shipped = {r.get("slug") for _, r in runs if r.get("status") == "done"}
    out = {b: {"usd": 0.0, "runs": []} for b in ("production", "repair", "failed-recovered", "failed-wasted")}
    unbilled = 0
    for key, r in runs:
        t = at(r)
        if not t or not (start <= t < end):
            continue
        usd, billed = deepseek_of(r)
        if not usd:
            continue
        unbilled += not billed
        b = bucket(r, shipped)
        out[b]["usd"] += usd
        out[b]["runs"].append({"run": key, "slug": r.get("slug"), "usd": round(usd, 3), "billed": billed,
                               "status": r.get("status"), "phase": r.get("phase")})
    return out, unbilled


def bench_runs(start, end):
    """benchmark workflow runs that started that day (each spends from the same DeepSeek key); [] when gh cannot answer"""
    out = []
    for wf in BENCH_WORKFLOWS:
        try:
            raw = subprocess.run(["gh", "api", f"repos/{{owner}}/{{repo}}/actions/workflows/{wf}/runs?per_page=50",
                                  "--jq", ".workflow_runs[] | [.id, .run_started_at, .conclusion] | @tsv"],
                                 cwd=ROOT, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if raw.returncode:
            return None
        for line in raw.stdout.splitlines():
            rid, started, concl = (line.split("\t") + ["", ""])[:3]
            t = datetime.fromisoformat(started.replace("Z", "+00:00")) if started else None
            if t and start <= t < end:
                out.append({"workflow": wf, "run": rid, "started": started, "conclusion": concl})
    return out


def bench_usd(day):
    """measured benchmark spend reported on the bench branches for that day (None where unmetered)"""
    total, n = 0.0, 0
    for branch, pattern in (("bench", f"bench/{day}"),):
        try:
            names = subprocess.run(["git", "ls-tree", "-r", "--name-only", f"origin/{branch}"], cwd=ROOT,
                                   capture_output=True, text=True, timeout=30).stdout.split()
        except (OSError, subprocess.TimeoutExpired):
            continue
        for name in names:
            if not name.endswith(".json") or (pattern and not name.startswith(pattern)):
                continue
            try:
                d = json.loads(subprocess.run(["git", "show", f"origin/{branch}:{name}"], cwd=ROOT,
                                              capture_output=True, text=True, timeout=30).stdout)
            except ValueError:
                continue
            if not isinstance(d, dict) or (not pattern and not str(d.get("at", d.get("started", ""))).startswith(day)):
                continue
            v = d.get("billed_usd") if d.get("billed_usd") is not None else d.get("balance_delta_usd")
            if not (isinstance(v, (int, float)) and v > 0):
                # a small bench moves the balance by less than a cent (or it is read before the bill lands): its own per-call
                # estimate is a better figure than zero (2026-12-19 reconciliation)
                v = sum(float(r.get("est_usd") or 0) for r in d.get("results") or [] if isinstance(r, dict)) or None
            if isinstance(v, (int, float)) and v > 0:
                total += float(v)
                n += 1
    return total, n


def balance_burn(history, start, end):
    """{burn, topup} from balance snapshots [{at, total}] — burn is None when a top-up (a rise) happened that day"""
    pts = []
    for p in history or []:
        try:
            pts.append((datetime.fromisoformat(p["at"].replace("Z", "+00:00")), float(p["total"])))
        except (KeyError, ValueError, TypeError):
            continue
    pts.sort()
    before = [v for t, v in pts if t <= start]
    inside = [v for t, v in pts if start < t <= end]
    if not before or not inside:
        return {"burn": None, "topup": False, "why": "no balance snapshots around the day boundary"}
    seq = [before[-1], *inside]
    topup = any(b > a + 0.005 for a, b in zip(seq, seq[1:]))
    if topup:
        return {"burn": None, "topup": True, "why": "a top-up that day: give the dashboard figure with --dashboard"}
    return {"burn": round(seq[0] - seq[-1], 2), "topup": False}


def history():
    try:
        raw = subprocess.run(["git", "show", "origin/usage-deepseek:usage.json"], cwd=ROOT, capture_output=True,
                             text=True, timeout=30).stdout
        return json.loads(raw).get("history") or []
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return []


def audit(day, dashboard=None, runs=None, hist=None, benches=None, bench_measured=None, tz=IST):
    import post_budget
    start, end = window(day, tz)
    runs = post_budget._runs() if runs is None else runs
    buckets, unbilled = classify(runs, start, end)
    benches = bench_runs(start, end) if benches is None else benches
    test_usd, test_n = bench_usd(day) if bench_measured is None else bench_measured
    bal = balance_burn(history() if hist is None else hist, start, end)
    reference = dashboard if dashboard is not None else bal["burn"]
    known = sum(b["usd"] for b in buckets.values()) + test_usd
    rep = {"day": day, "billing_window": f"{start.isoformat()} → {end.isoformat()}",
           **{k: round(v["usd"], 3) for k, v in buckets.items()},
           "testing": round(test_usd, 3), "testing_runs": benches, "testing_unmetered": (len(benches or []) - test_n)
           if benches is not None else None,
           "recorded": round(known, 3), "reference": reference,
           "reference_source": "dashboard" if dashboard is not None else ("balance" if bal["burn"] is not None else None),
           "balance": bal, "runs_without_a_bill": unbilled,
           "runs": {k: v["runs"] for k, v in buckets.items()}}
    if reference is not None:
        gap = round(reference - known, 3)
        rep["unattributed"] = gap
        rep["alert"] = abs(gap) > max(VARIANCE_PCT * reference, VARIANCE_USD)
    else:
        rep["unattributed"], rep["alert"] = None, None
    return rep


def show(rep):
    print(f"DeepSeek · {rep['day']} · {rep['billing_window']}")
    for k in ("production", "repair", "failed-recovered", "failed-wasted", "testing"):
        print(f"  {k:17} ${rep[k]:.3f}")
    if rep.get("testing_runs"):
        print(f"  ({len(rep['testing_runs'])} benchmark run(s); {rep['testing_unmetered']} without a measured bill)")
    print(f"  recorded          ${rep['recorded']:.3f}")
    if rep["reference"] is None:
        print(f"  reference         none ({rep['balance'].get('why')})")
    else:
        flag = "  ALERT: over 5 % / $0.02" if rep["alert"] else "  ok"
        print(f"  reference         ${rep['reference']:.2f} ({rep['reference_source']})")
        print(f"  unattributed      ${rep['unattributed']:.3f}{flag}")
    if rep["runs_without_a_bill"]:
        print(f"  {rep['runs_without_a_bill']} run(s) carry an estimate, not a bill")


DASHBOARD = OUT / "dashboard.json"


def week(end, tz=IST):
    """seven daily audits ending `end`; dashboard readings from DASHBOARD where the editor gave them"""
    readings = json.loads(DASHBOARD.read_text()) if DASHBOARD.is_file() else {}
    last = datetime.fromisoformat(end).date()
    days = [(last - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    import post_budget
    runs, hist = post_budget._runs(), history()
    reps = [audit(d, readings.get(d), runs=runs, hist=hist, tz=tz) for d in days]
    est = billed = 0.0
    for _, r in runs:
        t = at(r)
        if t and days[0] <= t.astimezone(tz).date().isoformat() <= days[-1]:
            c = post_budget.run_cost(r, 1.0)
            if c["deepseek_billed"] is not None and c["deepseek_est"]:
                billed, est = billed + c["deepseek_billed"], est + c["deepseek_est"]
    print(f"{'day':10} {'prod':>6} {'repair':>6} {'f-rec':>6} {'f-waste':>7} {'test':>5} {'recorded':>8} {'reference':>9} {'gap':>7}")
    for r in reps:
        ref = "—" if r["reference"] is None else f"{r['reference']:.2f}"
        gap = "—" if r["unattributed"] is None else f"{r['unattributed']:+.2f}" + ("!" if r["alert"] else "")
        topup = " top-up" if r["balance"].get("topup") else ""
        print(f"{r['day']:10} {r['production']:6.2f} {r['repair']:6.2f} {r['failed-recovered']:6.2f} {r['failed-wasted']:7.2f} "
              f"{r['testing']:5.2f} {r['recorded']:8.2f} {ref:>9} {gap:>7}{topup}")
    tot = {k: sum(r[k] for r in reps) for k in ("production", "repair", "failed-recovered", "failed-wasted", "testing", "recorded")}
    print("week       " + " ".join(f"{k} ${v:.2f}" for k, v in tot.items()))
    if est:
        print(f"billed ÷ table estimate on runs with a bill: {billed / est:.2f} (information only — never applied from fewer than 7 days)")
    return reps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["day", "week"])
    ap.add_argument("day", nargs="?")
    ap.add_argument("--dashboard", type=float)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--tz", choices=sorted(ZONES), default="ist")
    a = ap.parse_args()
    tz = ZONES[a.tz]
    day = a.day or (datetime.now(tz) - timedelta(days=1)).date().isoformat()
    if a.cmd == "week":
        reps = week(day, tz)
        return 2 if any(r["alert"] for r in reps) else 0
    rep = audit(day, a.dashboard, tz=tz)
    if a.write:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{day}.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1)) if a.json else show(rep)
    return 2 if rep["alert"] else 0


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT / "engine"))
    sys.exit(main())
