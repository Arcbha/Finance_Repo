#!/usr/bin/env python3
"""engine/claude_share.py [--since YYYY-MM-DD] [--last N] — how much Claude a post uses now that DeepSeek Flash builds and Claude
only writes the words (editor 2026-12-09: "Lets see how much we end up using claude").

Reads studio/carousel-usage.json (every build-now run's measurements) and prints, per run and in total: Claude tokens and 5-hour
session % split into words (storyteller, pop-wit, voice-coach), Opus (poster-artist, colorist) and anything else Claude did
(a Sonnet fallback coordinator); DeepSeek tokens/spend (the Flash coordinator + builder); Sol tokens; Seedream/Seedance spend.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORDS = set(json.loads((ROOT / "studio/model-routing.json").read_text()).get("words", {}).get("roles", []))


def bucket(m):
    model, role = m.get("model") or "", m.get("role") or ""
    if model in ("sonnet", "opus", "haiku", "claude-other"):
        if role in WORDS:
            return "claude·words"
        return "claude·opus" if model == "opus" else f"claude·{role or 'other'}"
    if model == "deepseek":
        return "flash·" + (role or "builder")
    if model in ("sol", "astra"):
        return model
    if model in ("seedream", "seedance"):
        return model
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-12-09")
    ap.add_argument("--last", type=int, default=0)
    a = ap.parse_args()
    runs = json.loads((ROOT / "studio/carousel-usage.json").read_text()).get("runs", {})
    rows = sorted((r for r in runs.values() if r["at"][:10] >= a.since), key=lambda r: r["at"])
    if a.last:
        rows = rows[-a.last:]
    total = defaultdict(lambda: {"tokens": 0, "pct": 0.0, "usd": 0.0})
    for r in rows:
        per = defaultdict(lambda: {"tokens": 0, "pct": 0.0, "usd": 0.0})
        for m in r.get("measurements", []):
            b = bucket(m)
            if not b:
                continue
            for d in (per[b], total[b]):
                d["tokens"] += int(m.get("tokens") or 0)
                d["pct"] += float(m.get("session_pct") or 0)
                d["usd"] += float(m.get("spend") or 0)
        claude = sum(v["tokens"] for k, v in per.items() if k.startswith("claude"))
        allt = sum(v["tokens"] for k, v in per.items() if k not in ("seedream", "seedance")) or 1
        print(f"{r['at'][:16]} {r['slug']:<28} {r.get('process', ''):<10} {r['status']:<8} Claude {claude:>10,} tok "
              f"({100 * claude / allt:4.1f} % of LLM tokens) · " +
              " · ".join(f"{k} {v['tokens']:,}" + (f" ({v["pct"]:.0f} % session)" if v["pct"] else "") + (f" ${v['usd']:.2f}" if v["usd"] else "")
                         for k, v in sorted(per.items())))
    if rows:
        claude = sum(v["tokens"] for k, v in total.items() if k.startswith("claude"))
        allt = sum(v["tokens"] for k, v in total.items() if k not in ("seedream", "seedance")) or 1
        print(f"\nTOTAL {len(rows)} run(s): Claude {claude:,} tokens = {100 * claude / allt:.1f} % of LLM tokens · "
              f"Claude session {sum(v['pct'] for k, v in total.items() if k.startswith('claude')):.0f} % · "
              f"Flash ${sum(v['usd'] for k, v in total.items() if k.startswith('flash')):.2f} · "
              f"images ${total['seedream']['usd'] + total['seedance']['usd']:.2f}")
    else:
        print(f"no runs since {a.since}")


if __name__ == "__main__":
    main()
