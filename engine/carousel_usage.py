"""Collect build-run measurements for the private RM Inbox analytics view."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CAROUSELS = {"carousel", "premarket", "midday", "postmarket", "evening"}


def read_json(path, default=None):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def events(lines):
    for line in lines.splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            continue


def model_name(name):
    name = name.lower()
    for prefix in ("opus", "sonnet", "haiku"):
        if prefix in name:
            return prefix
    for prefix in ("astra", "sol"):
        if re.search(rf"(?:^|-){prefix}(?:-|$)", name):
            return prefix
    return "deepseek" if "deepseek" in name else None


def token_count(usage, *keys):
    return sum(max(0, int(usage.get(key) or 0)) for key in keys)


def window_delta(before, after):
    def window(snapshot):
        return next((item for item in snapshot.get("windows", []) if item.get("minutes") == 300), {})

    start, end = window(before), window(after)
    if start.get("left") is None or end.get("left") is None:
        return None
    if start.get("resets_at") and end.get("resets_at") and start["resets_at"] != end["resets_at"]:
        return None
    return max(0, round(start["left"] - end["left"], 2))


def split_window(total, models, unknown):
    if not models:
        return [{"model": unknown, "session_pct": total, "tokens": None}] if total is not None else []
    use_cost = all(item.get("weight", 0) > 0 for item in models.values())
    weights = {model: item["weight"] if use_cost else item["tokens"] for model, item in models.items()}
    if total is not None and (len(models) == 1 or sum(weights.values()) > 0):
        denom = sum(weights.values()) or 1
        if len(models) == 1:
            weights = dict.fromkeys(models, denom)
        return [{"model": model, "tokens": row["tokens"],
                 "session_pct": round(total * weights[model] / denom, 3), "allocated": len(models) > 1}
                for model, row in models.items()]
    return [{"model": model, "tokens": row["tokens"], "session_pct": None} for model, row in models.items()] + (
        [{"model": unknown, "session_pct": total, "tokens": None}] if total is not None else [])


def claude_measurements(cost):
    rows = []
    for attempt in cost.get("attempts", []):
        models = {}
        for name, item in attempt.get("models", {}).items():
            model = models.setdefault(model_name(name) or "claude-other", {"tokens": 0, "weight": 0})
            model["tokens"] += item["tokens"]
            model["weight"] += item.get("weight", 0)
        total = attempt.get("session_pct") if not attempt.get("window_reset") else None
        rows.extend(split_window(total, models, "claude-other"))
    return rows


def cli_codex_turn(log, model):
    root = None
    tokens = None
    spawned = False
    for event in events(log):
        if event.get("type") == "thread.started":
            root = event.get("thread_id")
        if event.get("type") == "turn.completed":
            tokens = (tokens or 0) + token_count(event.get("usage", {}), "input_tokens", "output_tokens")
        if (event.get("item") or {}).get("type") in ("collab_tool_call", "multi_agent_tool_call"):
            spawned = True
    return {"thread": root, "model": model_name(model), "tokens": tokens, "spawned": spawned}


def record_codex_turn(directory, log, model):
    row = cli_codex_turn(log, model)
    with (directory / "codex-usage-turns.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def rollout_tokens(home, roots, since):
    threads = {}
    for path in (home / "sessions").rglob("rollout-*.jsonl"):
        if path.stat().st_mtime < since:
            continue
        thread = parent = model = None
        total = 0
        weights = {}
        for event in events(path.read_text(errors="replace")):
            payload = event.get("payload") or {}
            kind = event.get("type")
            if kind == "session_meta":
                thread = payload.get("id")
                source = payload.get("source")
                if isinstance(source, dict):
                    subagent = source.get("subagent")
                    if isinstance(subagent, dict):
                        parent = (subagent.get("thread_spawn") or {}).get("parent_thread_id")
            if kind == "turn_context":
                model = model_name(payload.get("model") or "")
            if kind == "event_msg" and payload.get("type") == "token_count":
                usage = (payload.get("info") or {}).get("total_token_usage") or {}
                cumulative = token_count(usage, "input_tokens", "output_tokens")
                if cumulative > total and model:
                    weights[model] = weights.get(model, 0) + cumulative - total
                total = max(total, cumulative)
        if thread:
            threads[thread] = (parent, weights)

    def owning_root(thread):
        path = set()
        while thread and thread not in path:
            if thread in roots:
                return thread
            path.add(thread)
            thread = threads.get(thread, (None, {}))[0]

    found = {}
    for thread, (_, weights) in threads.items():
        root = owning_root(thread)
        if root is not None:
            found.setdefault(root, {})[thread] = weights
    return found


def capture_codex(directory, home, model):
    turn = cli_codex_turn((directory / "codex-studio-events.jsonl").read_text(errors="replace"), model)
    additional = directory / "codex-usage-turns.jsonl"
    turns = [turn, *(events(additional.read_text()) if additional.exists() else [])]
    since = (directory / "codex-build-prompt.md").stat().st_mtime
    by_root = rollout_tokens(home, {row["thread"] for row in turns if row["thread"]}, since)
    models = {}
    unobserved_workers = False
    for row in turns:
        seen = by_root.get(row["thread"], {})
        children = [weights for thread, weights in seen.items() if thread != row["thread"] and weights]
        unobserved_workers |= row["spawned"] and not children
        primary = seen.get(row["thread"]) or ({row["model"]: row["tokens"]} if row["model"] and row["tokens"] else {})
        for weights in [primary, *children]:
            for name, tokens in weights.items():
                models.setdefault(name, {"tokens": 0})["tokens"] += tokens
    before = read_json(directory / "codex-before.json", {})
    after = read_json(directory / "codex-studio-usage.json", {})
    delta = window_delta(before, after)
    if unobserved_workers and delta is not None:
        rows = split_window(None, models, "codex-other") + [{"model": "codex-other", "session_pct": delta, "tokens": None}]
    else:
        rows = split_window(delta, models, "codex-other")
    (directory / "codex-measurements.json").write_text(json.dumps(rows))


def deepseek_measurement(before, after, tokens):
    start, end = before.get("balance") or {}, after.get("balance") or {}
    spend = None
    currency = start.get("currency")
    if currency and currency == end.get("currency"):
        delta = Decimal(start["total"]) - Decimal(end["total"])
        if delta >= 0:
            spend = float(delta)
    return {"model": "deepseek", "tokens": tokens, "spend": spend, "currency": currency}


def record(request_id, request, directory, cost):
    slug = request["slug"]
    kind = request["kind"]
    index = read_json(ROOT / "studio/previews/index.json", {})
    from previews import family
    family_slug = family(slug)
    entry = next((entry for entry in index.get("carousels", [])
                  if entry.get("kind") != "poster" and family(entry["slug"]) == family_slug), {})
    if kind in CAROUSELS or entry or (ROOT / "studio/carousels" / slug).is_dir():
        format_name = "carousel"
    elif kind == "reel" or (ROOT / "studio/reels" / slug).is_dir():
        format_name = "reel"
    else:
        return

    measurements = claude_measurements(cost or {}) + read_json(directory / "codex-measurements.json", [])
    deepseek = directory / "deepseek-measurements.jsonl"
    if deepseek.is_file():
        measurements += list(events(deepseek.read_text()))
    if request.get("provider") == "codex-deepseek":
        before = read_json(directory / "codex-before.json", {})
        after = read_json(directory / "codex-after.json", {})
        delta = window_delta(before, after)
        if delta is not None:
            measurements.append({"model": "sol", "session_pct": delta, "tokens": None})
        if (directory / "legacy-deepseek-after.json").exists():
            reply = read_json(directory / "deepseek-build.json", {})
            from claude_cost import tokens_of
            tokens = tokens_of(directory / "deepseek-build.json")[0].get("total") if reply else None
            measurements.append(deepseek_measurement(
                read_json(directory / "legacy-deepseek-before.json", {}),
                read_json(directory / "legacy-deepseek-after.json", {}), tokens,
            ))

    path = ROOT / "studio/carousel-usage.json"
    ledger = read_json(path, {"version": 1, "runs": {}})
    cutoff = (datetime.now(timezone.utc) - timedelta(days=90)).timestamp()
    ledger["runs"] = {key: row for key, row in ledger["runs"].items()
                      if datetime.fromisoformat(row["at"]).timestamp() >= cutoff}
    ledger["runs"][f"{request_id}:{request.get('attempts', 1)}"] = {
        "at": request["finished"], "slug": family_slug, "title": entry.get("title") or family_slug,
        "kind": format_name, "status": request["status"], "measurements": measurements,
    }
    path.write_text(json.dumps(ledger, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("home", type=Path)
    parser.add_argument("model")
    args = parser.parse_args()
    capture_codex(args.directory, args.home, args.model)
