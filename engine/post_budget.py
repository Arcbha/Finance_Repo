#!/usr/bin/env python3
"""engine/post_budget.py — one DeepSeek budget per completed post (editor 2026-12-18, Phase 0).

Targets apply to the entire post, including revisions, retries and failed attempts.
Keep image spending separate. A balance delta can arrive late, so compare daily totals
and treat individual run deltas as provisional.

Production uses advisory tiers while enforce is false. The relay keeps accounting past both thresholds.
Benchmarks retain independent enforced limits.

  python3 engine/post_budget.py calibrate                 re-measure the price factor → studio/budget/calibration.json
  python3 engine/post_budget.py status <slug> [--live F]  spent so far, tier
  python3 engine/post_budget.py report [YYYY-MM] [--last N] [--json]   per post: DeepSeek billed/est · images · combined
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import edition_budget  # noqa: E402

USAGE_DIR = ROOT / "studio/model-usage"
CALIBRATION = ROOT / "studio/budget/calibration.json"
OPTIONAL_STAGE = re.compile(r"polish|extra|variant|explor|optional|taste|nice", re.I)


def config():
    econ = edition_budget.ECON or {}
    b = econ.get("budget") or {}
    return {"enforce": bool(b.get("enforce", True)), "ceiling": float(b.get("ceiling_usd", econ.get("target_post_usd", 0.20))),
            "essential_from": float(b.get("essential_from_usd", 0.12)), "margin": float(b.get("next_call_margin", 1.25))}


# the structured stages a controller trial post runs as one whole edition (token plan S2/S3, 2026-12-22)
CONTROLLER_PHASES = ("2_slide_build", "3_fact_pack", "4_cover_build", "7_blind_review")


def controller_trial(slug):
    """the post is named in studio/model-routing.json controller.trial_slugs (engine/produce.py runs it end to end)"""
    if not slug:
        return False
    try:
        c = json.loads((ROOT / "studio/model-routing.json").read_text()).get("controller") or {}
    except (OSError, ValueError):
        return False
    return slug in (c.get("trial_slugs") or [])


def phase_on(name, slug=None):
    """a phase switch in economics.budget.phases is on when its value starts with "on" (2026-12-18: Phases 2 and 3 are built
    behind switches and stay off until their measured reports). With a slug, the structured phases are also on for a
    controller trial post, so one edition runs the whole structured path while every other post keeps its switch
    (editor 2026-12-21: "Half bad post worse than one full bad post")."""
    econ = edition_budget.ECON or {}
    if str(((econ.get("budget") or {}).get("phases") or {}).get(name, "")).lower().startswith("on"):
        return True
    if slug and slug in ((((econ.get("budget") or {}).get("phase_slugs") or {}).get(name)) or []):
        return True                    # one phase for one named post (2026-12-22: the fact pack alone for premarket-2026-12-23)
    import edition_flow
    return (name in CONTROLLER_PHASES and controller_trial(slug)) or (name in edition_flow.PHASES and edition_flow.on(slug))


def factor():
    """the price factor for budget decisions: the DAYTIME rate (2026-12-18: DeepSeek bills about half from 16:30 to 00:30 UTC,
    full table price in the day; the old 0.57 average under-counted a daytime post — premarket-2026-12-18 $0.49 vs $0.77
    billed). The budget never under-counts, so it uses the larger of the two measured rates."""
    try:
        c = json.loads(CALIBRATION.read_text())
        f = float(c.get("enforce", c.get("factor")))
        return min(max(f, 0.5), 1.5)
    except (OSError, ValueError, KeyError, TypeError):
        return 1.0                     # no calibration yet: the table price


def calibrated(usage):
    return edition_budget.cost(usage or {}) * factor()


def _runs():
    out = []
    for f in sorted(USAGE_DIR.glob("*.json")):
        try:
            runs = json.loads(f.read_text()).get("runs") or {}
        except (OSError, ValueError):
            continue
        for key, r in runs.items():
            if isinstance(r, dict):
                out.append((key, r))
    return sorted(out, key=lambda kv: str(kv[1].get("at", "")))


def run_cost(run, f=None):
    """{deepseek, deepseek_billed, deepseek_est, images, calls} for one ledger run"""
    f = factor() if f is None else f
    ds = billed = est = images = 0.0
    calls, has_bill = 0, True
    for m in run.get("measurements") or []:
        model = str(m.get("model", ""))
        if model == "deepseek":
            e = edition_budget.cost(m.get("detail") or {}) * f
            est += e
            calls += int(m.get("requests") or 0)
            # the balance moves in whole cents and late: $0.00 for a run that sent requests is a bill not in yet, not a free run (E-230)
            if m.get("spend") is not None and (float(m["spend"]) > 0 or e == 0):
                billed += float(m["spend"])
                ds += float(m["spend"])
            else:
                has_bill = False
                ds += e
        elif model.startswith(("seedream", "seedance")) and m.get("spend") is not None:
            images += float(m["spend"])
    return {"deepseek": ds, "deepseek_billed": billed if has_bill else None, "deepseek_est": est, "images": images, "calls": calls}


def post_of(key, run):
    """the post a run worked on: receipts drop the "-v2" of a rebuild, its build request still names it (E-230)"""
    import run_report
    return run_report.post_of(key.rsplit(":", 1)[0], run, ROOT) or run.get("slug") or ""


def past(slug):
    """DeepSeek USD already spent on this post by finished runs (billed where measured)"""
    base = re.sub(r"-v\d+$", "", slug or "")
    return sum(run_cost(r)["deepseek"] for k, r in _runs() if r.get("slug") in (slug, base) and post_of(k, r) == slug)


def live_usage(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError, TypeError):
        return {}


def tier(spent, cfg=None):
    cfg = cfg or config()
    if not cfg["enforce"]:
        return "over-target" if spent >= cfg["ceiling"] else ("watch" if spent >= cfg["essential_from"] else "normal")
    if spent >= cfg["ceiling"]:
        return "stop"
    return "essential" if spent >= cfg["essential_from"] else "normal"


def essential_stage(stage):
    return not OPTIONAL_STAGE.search(stage or "")


def decide(spent, next_usd, essential, cfg=None):
    """(ok, why) for one more paid DeepSeek request"""
    cfg = cfg or config()
    if not cfg["enforce"]:
        return True, ""
    after = spent + next_usd * cfg["margin"]
    if after > cfg["ceiling"]:
        return False, (f"post budget: ${spent:.3f} of ${cfg['ceiling']:.2f} DeepSeek spent and the next request (~${next_usd:.3f}) "
                       "would pass the ceiling — no more paid DeepSeek on this post; the engine finishes it")
    if not essential and spent >= cfg["essential_from"]:
        return False, (f"post budget: ${spent:.3f} spent, past ${cfg['essential_from']:.2f} — essential work only; this optional "
                       "request is skipped")
    return True, ""


def request_estimate(chars, max_tokens):
    """a conservative USD estimate for one request: every input token uncached, the full output allowance"""
    p = edition_budget.PRICE
    return ((chars / 3.5) * p["input"] + int(max_tokens or 0) * p["output"]) / 1e6 * factor()


def offpeak(at):
    """DeepSeek's discount window, 16:30-00:30 UTC (a run is counted by when it ended)"""
    from datetime import datetime, timezone
    try:
        t = datetime.fromisoformat(str(at)).astimezone(timezone.utc)
    except ValueError:
        return False
    m = t.hour * 60 + t.minute
    return m >= 16 * 60 + 30 or m < 30


def calibrate(last=80, write=True, min_est=0.10):
    """billed ÷ table price, apart for daytime and off-peak runs; only runs of ≥ min_est (the balance reads in whole cents, so a
    $0.03 run's ratio is noise)"""
    rows = {"peak": [], "offpeak": []}
    for _, r in _runs():
        for m in r.get("measurements") or []:
            if m.get("model") == "deepseek" and m.get("spend") is not None and m.get("detail"):
                est = edition_budget.cost(m["detail"])
                if est >= min_est:
                    rows["offpeak" if offpeak(r.get("at")) else "peak"].append((float(m["spend"]), est))
    out = {"about": "DeepSeek billed (balance delta) ÷ table-price estimate, runs ≥ $%.2f (engine/post_budget.py calibrate); the "
                    "budget uses `enforce` = the larger rate, so it never under-counts" % min_est}
    for k, v in rows.items():
        v = v[-last:]
        if len(v) >= 3:
            out[k] = {"factor": round(sum(b for b, _ in v) / sum(e for _, e in v), 4), "runs": len(v),
                      "billed_usd": round(sum(b for b, _ in v), 2), "table_usd": round(sum(e for _, e in v), 2)}
    if "peak" not in out and "offpeak" not in out:
        return None
    # per-run bills swing 0.15–1.24× the estimate even in the day (the balance updates with a lag, so cost slides between
    # neighbouring runs); only a day's total is reliable. The budget therefore uses the table price or the 80th percentile of
    # recent daytime ratios, whichever is higher: it may stop a little early, it never lets a post run past its ceiling.
    peak_ratios = sorted(b / e for b, e in rows["peak"][-20:])
    p80 = peak_ratios[int(0.8 * (len(peak_ratios) - 1))] if peak_ratios else 1.0
    out["enforce"] = round(max(1.0, p80), 3)
    if write:
        CALIBRATION.parent.mkdir(parents=True, exist_ok=True)
        CALIBRATION.write_text(json.dumps(out, indent=1) + "\n")
    return out


def reconcile(days=7):
    """per day: the sum of the bills against the sum of the table estimates (a day's total is immune to the balance lag)"""
    by = {}
    for _, r in _runs():
        for m in r.get("measurements") or []:
            if m.get("model") == "deepseek" and m.get("detail"):
                d = by.setdefault(str(r.get("at", ""))[:10], [0.0, 0.0, 0])
                d[1] += edition_budget.cost(m["detail"])
                if m.get("spend") is not None:
                    d[0] += float(m["spend"])
                else:
                    d[2] += 1
    for day in sorted(by)[-days:]:
        b, e, miss = by[day]
        print(f"{day}  billed ${b:.2f}  table ${e:.2f}  ratio {b / e if e else 0:.2f}" + (f"  ({miss} run(s) without a bill)" if miss else ""))


POST_PREFIX = re.compile(r"^(premarket|postmarket|midday|evening|flow|stock|carousel|poster)-")


def report(month=None, last=None, as_json=False):
    posts = {}
    for key, r in _runs():
        if month and not str(r.get("at", "")).startswith(month):
            continue
        slug = post_of(key, r)
        c = run_cost(r)
        p = posts.setdefault(slug, {"slug": slug, "runs": 0, "deepseek": 0.0, "billed_runs": 0, "images": 0.0, "calls": 0,
                                    "status": "", "kind": r.get("kind")})
        p["runs"] += 1
        p["deepseek"] += c["deepseek"]
        p["billed_runs"] += c["deepseek_billed"] is not None
        p["images"] += c["images"]
        p["calls"] += c["calls"]
        p["status"] = r.get("status") or p["status"]
    rows = [p for p in posts.values() if POST_PREFIX.match(p["slug"]) and (p["deepseek"] or p["images"])]
    rows = rows[-last:] if last else rows
    cfg = config()
    if as_json:
        print(json.dumps(rows, indent=1))
        return rows
    print(f"{'post':34} runs  calls  DeepSeek  images  combined")
    for p in rows:
        flag = " over" if p["deepseek"] > cfg["ceiling"] else ""
        print(f"{p['slug'][:34]:34} {p['runs']:4} {p['calls']:6}  ${p['deepseek']:.3f}   ${p['images']:.3f}  ${p['deepseek'] + p['images']:.3f}{flag}")
    if rows:
        n = len(rows)
        ds = sum(p["deepseek"] for p in rows) / n
        im = sum(p["images"] for p in rows) / n
        within = sum(p["deepseek"] <= cfg["ceiling"] for p in rows)
        print(f"average a post: DeepSeek ${ds:.3f} · images ${im:.3f} · combined ${ds + im:.3f} · {within}/{n} within the "
              f"${cfg['ceiling']:.2f} DeepSeek threshold · target $0.08–0.12 · budget price factor {factor():.2f}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["calibrate", "status", "report", "reconcile"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--live")
    ap.add_argument("--last", type=int)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.cmd == "calibrate":
        out = calibrate()
        print(json.dumps(out) if out else "too few billed runs to calibrate")
    elif a.cmd == "status":
        live = live_usage(a.live) if a.live else {}
        spent = past(a.arg) + (calibrated(live) if live else 0)
        if live:
            print(f"This run: {int(live.get('requests') or 0)} DeepSeek request(s) · {edition_budget.total(live):,} tokens · "
                  f"about ${calibrated(live):.3f}")
        print(f"Whole post, every run so far — {a.arg}: DeepSeek ${spent:.3f} of ${config()['ceiling']:.2f} · tier {tier(spent)}")
    elif a.cmd == "reconcile":
        reconcile()
    else:
        report(a.arg, a.last, a.json)


if __name__ == "__main__":
    main()
