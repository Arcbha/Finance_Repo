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


SPLIT = ("input", "cache_read", "cache_write", "output", "reasoning", "turns", "tool_calls", "minutes")


def split_of(measurements):
    """{bucket: {input, cache_read, cache_write, output, reasoning, turns, tool_calls, minutes, session_pct}} (7A, 2026-12-19)"""
    out = {}
    for m in measurements:
        b = bucket(m)
        if not b or b in ("seedream", "seedance"):
            continue
        d = out.setdefault(b, dict.fromkeys(SPLIT + ("session_pct",), 0))
        for k, v in {**(m.get("detail") or {}), **(m.get("attempt") or {})}.items():
            if k in SPLIT and isinstance(v, (int, float)):
                d[k] += v
        d["session_pct"] += float(m.get("session_pct") or 0)
    return out


def fmt(b, d):
    if not any(d[k] for k in SPLIT):
        return f"{b:<22} split not recorded (run before 7A)" + (f" · {d['session_pct']:.1f} % session" if d["session_pct"] else "")
    parts = [f"new {d['input']:,}", f"cached {d['cache_read']:,}"]
    parts += [f"cache-write {d['cache_write']:,}"] if d["cache_write"] else []
    parts += [f"out {d['output']:,}"] + ([f"reasoning {d['reasoning']:,}"] if d["reasoning"] else [])
    parts += [f"{d['turns']:.0f} turns"] if d["turns"] else []
    parts += [f"{d['tool_calls']:.0f} tool calls"] if d["tool_calls"] else []
    parts += [f"{d['minutes']:.0f} min"] if d["minutes"] else []
    parts += [f"{d['session_pct']:.1f} % session"] if d["session_pct"] else []
    return f"{b:<22} " + " · ".join(parts)


def detail_lines(r):
    return [fmt(b, d) for b, d in sorted(split_of(r.get("measurements", [])).items())]


def coordinator_rows(slug):
    p = ROOT / "studio/model-usage/coordinator.jsonl"
    if not p.is_file():
        return []
    out = []
    for line in p.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("slug") == slug:
            out.append(r)
    return out


def by_post(rows):
    posts = {}
    for r in rows:
        p = posts.setdefault(r["slug"], {"runs": 0, "statuses": [], "measurements": []})
        p["runs"] += 1
        p["statuses"].append(r.get("status", ""))
        p["measurements"] += r.get("measurements", [])
    for slug, p in posts.items():
        flash = sum(float(m.get("spend") or 0) for m in p["measurements"] if (bucket(m) or "").startswith("flash"))
        ms = p["measurements"]
        claude = sum(float(m.get("session_pct") or 0) for m in ms if (bucket(m) or "").startswith("claude"))
        codex = sum(int(m.get("tokens") or 0) for m in ms if m.get("model") in ("sol", "astra"))
        codex_pct = [float(m["session_pct"]) for m in ms if m.get("model") in ("sol", "astra", "codex-account") and m.get("session_pct") is not None]
        attempts = sum(1 for m in ms if m.get("attempt"))
        unread = sum(1 for m in ms if m.get("reading") == "unavailable")
        print(f"{slug:<28} {p['runs']} run(s) [{', '.join(p['statuses'])}] · Flash ${flash:.2f} · Claude {claude:.0f} % of a session · "
              f"Codex {codex:,} tok" + (f" ({sum(codex_pct):.0f} % of a session)" if codex_pct else "") +
              (f" · {attempts} measured attempt(s)" if attempts else "") + (f" · {unread} reading(s) unavailable" if unread else ""))
        co = coordinator_rows(slug)
        if co:              # calls / failures / fallbacks only: its tokens and session % are already in the measurements above
            print(f"      coordinator: {sum(r['calls'] for r in co)} call(s) in {len(co)} run(s) · "
                  f"{sum(r.get('failed', 0) for r in co)} failed · {sum(r.get('fallbacks', 0) for r in co)} fallback(s) · "
                  f"{sum(r.get('open_problems', 0) for r in co)} problem(s) left")
        for b, d in sorted(split_of(p["measurements"]).items()):
            if b.startswith(("claude", "codex", "sol")):
                print("      " + fmt(b, d))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-12-09")
    ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--detail", action="store_true", help="7A: per role new / cached / output tokens, turns, tool calls")
    ap.add_argument("--by-post", action="store_true", help="7A: every attempt of a post summed under its slug")
    a = ap.parse_args()
    runs = json.loads((ROOT / "studio/carousel-usage.json").read_text()).get("runs", {})
    rows = sorted((r for r in runs.values() if r["at"][:10] >= a.since), key=lambda r: r["at"])
    if a.last:
        rows = rows[-a.last:]
    if a.by_post:
        return by_post(rows)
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
        if a.detail:
            for line in detail_lines(r):
                print("      " + line)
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
