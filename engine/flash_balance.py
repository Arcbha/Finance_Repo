#!/usr/bin/env python3
"""engine/flash_balance.py <balance.json> — the DeepSeek balance check before a Flash build (E-106, 2026-12-17).

On 2026-12-16 the balance ran out in the middle of postmarket's fix stage (HTTP 402): the post was left half-built and needed another
run, which paid for its discovery again. This reads the snapshot planner_studio_run.sh already takes (engine/provider_usage.py
deepseek) and compares it with studio/model-routing.json primary.economics:
  below min_balance_usd (0 since 2026-12-18, editor: "Remove 1 USD rule": only an empty balance, ≤ $0.01) → prints why, exit 3 (Flash unavailable: the Sol coordinator runs the build, as when the relay is down)
  below low_balance_usd  → prints a top-up note for the run note, exit 0
  otherwise / unreadable → prints nothing, exit 0 (an unreadable balance never stops a build)
Not a budget: nothing here limits what a running build spends.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(path):
    econ = (json.loads((ROOT / "studio/model-routing.json").read_text()).get("primary") or {}).get("economics") or {}
    try:
        bal = (json.loads(Path(path).read_text()).get("balance") or {})
        total, cur = float(bal["total"]), bal.get("currency", "USD")
    except (OSError, ValueError, KeyError, TypeError):
        return 0, ""
    if cur != "USD":
        total /= 7.2                       # a CNY balance, roughly in dollars (only the thresholds use it)
    low, floor = float(econ.get("low_balance_usd", 5)), float(econ.get("min_balance_usd", 0))
    if total < floor or total <= 0.01:
        return 3, f"DeepSeek balance ${total:.2f} is empty: top up DeepSeek (a build costs about $0.3–1.5 of Flash)"
    if total < low:
        return 0, f"DeepSeek balance low: ${total:.2f} left (top up below ${low:.2f} so no build runs out mid-way)"
    return 0, ""


if __name__ == "__main__":
    code, note = check(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
    if note:
        print(note)
    sys.exit(code)
