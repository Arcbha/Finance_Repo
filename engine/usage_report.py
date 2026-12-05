"""Durable model-usage receipts and date-range reports in India Standard Time."""
import argparse
from collections import defaultdict
from datetime import date, datetime
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
IST = ZoneInfo("Asia/Kolkata")


def read(path):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return {}


def local_day(stamp):
    return datetime.fromisoformat(stamp).astimezone(IST).date()


def save_receipt(root, key, receipt):
    month = local_day(receipt["at"]).strftime("%Y-%m")
    path = root / "studio/model-usage" / f"{month}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    ledger = read(path) or {"version": 1, "runs": {}}
    ledger["runs"][key] = receipt
    if any(row.get("model") == "seedream" for row in receipt.get("measurements", [])):
        from seedream import budget
        ledger["seedream_budget"] = {
            "usd": budget(os.environ.get("SEEDREAM_MONTHLY_BUDGET_USD")),
            "tokens": budget(os.environ.get("SEEDREAM_MONTHLY_TOKEN_BUDGET")),
        }
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(ledger, ensure_ascii=False, separators=(",", ":")) + "\n")
    pending.replace(path)


def save_codex_calls(root, log, key, receipt):
    # Each call has its own quota window and outcome, including escalation calls.
    missing = {"measurements": [{"model": "codex-account", "session_pct": None, "reading": "unavailable"}]}
    calls = []
    if log and Path(log).exists():
        for line in Path(log).read_text().splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                calls.append(row if isinstance(row, dict) and isinstance(row.get("measurements"), list) else missing)
            except json.JSONDecodeError:
                calls.append(missing)
    calls = calls or [missing]
    for index, call in enumerate(calls, 1):
        phase = "escalation" if index > 1 else receipt["phase"]
        save_receipt(root, f"{key}:{index}", {**receipt, **call, "phase": phase})


def add_measurement(metric, row, legacy):
    metric["samples"] += 1
    if row.get("tokens") is not None:
        metric["tokens"] = metric.get("tokens", 0) + row["tokens"]
    metric["partial_tokens"] = bool(metric.get("partial_tokens") or row.get("tokens_partial"))
    if row.get("reading"):
        counts = metric.setdefault("readings", {})
        counts[row["reading"]] = counts.get(row["reading"], 0) + 1
    if row.get("session_pct") is not None:
        unit = "estimated_pct" if row.get("allocated") else "legacy_pct" if legacy else "quota_pct"
        metric[unit] = round(metric.get(unit, 0) + row["session_pct"], 3)
        metric["quota_samples"] = metric.get("quota_samples", 0) + 1
    if row.get("spend") is not None and row.get("currency"):
        amounts = metric.setdefault("observed_spend", {})
        currency = row["currency"]
        amounts[currency] = round(amounts.get(currency, 0) + row["spend"], 8)


def report(root, start, end):
    if end < start:
        raise ValueError("End date must be on or after start date.")
    studio = root / "studio"
    runs = read(studio / "carousel-usage.json").get("runs", {})
    for path in sorted((studio / "model-usage").glob("*.json")):
        if start.strftime("%Y-%m") <= path.stem <= end.strftime("%Y-%m"):
            runs.update(read(path).get("runs", {}))

    groups = defaultdict(lambda: {"runs": 0, "models": {}})
    totals = {}
    for run in runs.values():
        if not start <= local_day(run["at"]) <= end:
            continue
        key = (run.get("action", "legacy"), run.get("process", run["kind"]), run.get("phase", "historical"),
               tuple(sorted(set(run.get("reference_actions", [])))))
        group = groups[key]
        group["runs"] += 1
        for row in run.get("measurements", []):
            model = row["model"]
            role = row.get("role")
            metric = group["models"].setdefault((model, role), {"model": model, "samples": 0, **({"role": role} if role else {})})
            add_measurement(metric, row, key[0] == "legacy")
            total = totals.setdefault(model, {"model": model, "samples": 0})
            add_measurement(total, row, key[0] == "legacy")
    return {"from_ist": str(start), "through_ist": str(end),
            "model_totals": [totals[model] for model in sorted(totals)], "groups": [
        {"action": action, "process": process, "phase": phase, "runs": values["runs"],
         **({"reference_actions": list(refs)} if refs else {}), "models": list(values["models"].values())}
        for (action, process, phase, refs), values in sorted(groups.items())
    ]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    parser.add_argument("--compare", nargs=2, type=date.fromisoformat, metavar=("START", "END"))
    args = parser.parse_args()
    try:
        output = [report(ROOT, args.start, args.end)]
        if args.compare:
            output.append(report(ROOT, *args.compare))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=False, indent=2))
