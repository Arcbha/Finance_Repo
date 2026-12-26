"""Collect build-run measurements for the private RM Inbox analytics view."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import os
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


def codex_quota(before, after, *, pending=False):
    """A measured account delta from one completed five-hour quota window."""
    def window(snapshot):
        return next((item for item in snapshot.get("windows", []) if item.get("minutes") == 300), {})

    start, end = window(before), window(after)
    row = {"model": "codex-account", "session_pct": None, "reading": "pending" if pending else "unavailable"}
    if pending or not all(sample.get("resets_at") for sample in (start, end)):
        return row
    if start["resets_at"] != end["resets_at"]:
        return {**row, "reading": "window-reset"}
    if not all(type(sample.get("left")) in (int, float) and 0 <= sample["left"] <= 100 for sample in (start, end)):
        return row
    if end["left"] > start["left"]:
        return {**row, "reading": "quota-increased"}
    return {**row, "session_pct": round(start["left"] - end["left"], 2),
            "reading": "measured", "resets_at": end["resets_at"]}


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
        details = {}
        for name, item in attempt.get("models", {}).items():
            key = model_name(name) or "claude-other"
            model = models.setdefault(key, {"tokens": 0, "weight": 0})
            model["tokens"] += item["tokens"]
            model["weight"] += item.get("weight", 0)
            for k, v in (item.get("detail") or {}).items():
                details.setdefault(key, {}).setdefault(k, 0)
                details[key][k] += v
        total = attempt.get("session_pct") if not attempt.get("window_reset") else None
        measured = split_window(total, models, "claude-other")
        # 7A: the token split per model, and once per attempt its turns / minutes / account / outcome (never summed twice)
        measured = [{**row, **({"detail": details[row["model"]]} if row["model"] in details else {})} for row in measured]
        meta = {k: attempt[k] for k in ("turns", "requests", "minutes", "account", "outcome") if attempt.get(k) is not None}
        if measured and meta:
            measured[0] = {**measured[0], "attempt": meta}
        if attempt.get("role"):
            measured = [{**row, "role": attempt["role"]} for row in measured]
        rows.extend(measured)
    return rows


def cli_codex_turn(log, model):
    root = None
    tokens = None
    spawns = {}
    detail = {"input": 0, "cache_read": 0, "output": 0, "reasoning": 0, "turns": 0, "tool_calls": 0}
    for event in events(log):
        if event.get("type") == "thread.started":
            root = event.get("thread_id")
        if event.get("type") == "turn.completed":
            usage = event.get("usage", {})
            tokens = (tokens or 0) + token_count(usage, "input_tokens", "output_tokens")
            # 7A (2026-12-19): cached vs new input, output, reasoning, turns
            cached = int(usage.get("cached_input_tokens") or 0)
            detail["cache_read"] += cached
            detail["input"] += max(0, int(usage.get("input_tokens") or 0) - cached)
            detail["output"] += int(usage.get("output_tokens") or 0)
            detail["reasoning"] += int(usage.get("reasoning_output_tokens") or 0)
            detail["turns"] += 1
        item = event.get("item") or {}
        if event.get("type") == "item.completed" and item.get("type") in (
                "command_execution", "mcp_tool_call", "file_change", "web_search", "collab_tool_call"):
            detail["tool_calls"] += 1
        if (item.get("type") in ("collab_tool_call", "multi_agent_tool_call")
                and item.get("tool") in (None, "spawn_agent")):
            spawn = item.get("id") or f"unidentified-{len(spawns)}"
            receivers = item.get("receiver_thread_ids") or []
            if receivers:
                spawns[spawn] = receivers
            else:
                spawns.setdefault(spawn, [])
    return {"thread": root, "model": model_name(model), "tokens": tokens, "detail": detail,
            "workers": sorted({thread for group in spawns.values() for thread in group}),
            "workers_unknown": any(not group for group in spawns.values())}


def record_codex_turn(directory, log, model, role=None):
    row = cli_codex_turn(log, model)
    if role:
        row["role"] = role
    with (directory / "codex-usage-turns.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def rollout_tokens(home, roots, since):
    threads = {}
    for path in (home / "sessions").rglob("rollout-*.jsonl"):
        if path.stat().st_mtime < since:
            continue
        thread = parent = model = role = None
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
                        spawn = subagent.get("thread_spawn") or {}
                        parent = spawn.get("parent_thread_id")
                        role = payload.get("agent_role") or spawn.get("agent_role")
            if kind == "turn_context":
                model = model_name(payload.get("model") or "") or "codex-model-unknown"
            if kind == "event_msg" and payload.get("type") == "token_count":
                usage = (payload.get("info") or {}).get("total_token_usage") or {}
                cumulative = token_count(usage, "input_tokens", "output_tokens")
                if cumulative > total:
                    name = model or "codex-model-unknown"
                    weights[name] = weights.get(name, 0) + cumulative - total
                total = max(total, cumulative)
        if thread and sum(weights.values()) >= sum(threads.get(thread, (None, {}))[1].values()):
            threads[thread] = (parent, weights, role)

    def owning_root(thread):
        path = set()
        while thread and thread not in path:
            if thread in roots:
                return thread
            path.add(thread)
            thread = threads.get(thread, (None, {}))[0]

    found = {}
    for thread, (_, weights, role) in threads.items():
        root = owning_root(thread)
        if root is not None:
            found.setdefault(root, {})[thread] = (weights, role)
    return found


def capture_codex(directory, home, model, *, pending=False):
    events_path = directory / "codex-studio-events.jsonl"
    run = cli_codex_turn(events_path.read_text(errors="replace"), model) if events_path.exists() else None
    extra = directory / "codex-usage-turns.jsonl"
    turns = ([run] if run else []) + list(events(extra.read_text()) if extra.exists() else ())
    # A root can appear in both CLI logs and rollouts. Keep one CLI fallback per root.
    roots = {}
    unidentified = []
    for turn in turns:
        root = turn["thread"]
        if root is None:
            unidentified.append(turn)
        elif root not in roots or (turn["tokens"] or 0) >= (roots[root]["tokens"] or 0):
            roots[root] = turn
    prompt = directory / "codex-build-prompt.md"
    by_root = rollout_tokens(home, roots, prompt.stat().st_mtime if prompt.exists() else 0) if home is not None and roots else {}
    models = {}
    incomplete = not turns
    for turn in [*roots.values(), *unidentified]:
        seen = by_root.get(turn["thread"], {})
        children = [details for thread, details in seen.items() if thread != turn["thread"]]
        root_weights, root_role = seen.get(turn["thread"], ({}, None))
        if not root_weights and turn["tokens"] is not None:
            root_weights = {turn["model"] or "codex-model-unknown": turn["tokens"]}
        incomplete |= (not root_weights or bool(turn.get("workers_unknown", turn.get("spawned", False)))
                       or any(not seen.get(worker, ({}, None))[0] for worker in turn.get("workers", []))
                       or any(not weights for weights, _ in children))
        for weights, role in [(root_weights or {}, turn.get("role") or root_role), *children]:
            for name, tokens in weights.items():
                key = name, role
                models[key] = models.get(key, 0) + tokens
    rows = [{"model": name, "tokens": tokens, "session_pct": None, "tokens_partial": incomplete or pending,
             **({"role": role} if role else {})}
            for (name, role), tokens in models.items()]
    # 7A: each root turn's split rides on the first row of its role (once, never summed twice)
    split = {}
    for turn in [*roots.values(), *unidentified]:
        for k, v in (turn.get("detail") or {}).items():
            split.setdefault(turn.get("role"), {}).setdefault(k, 0)
            split[turn.get("role")][k] += v
    for role, d in split.items():
        row = next((r for r in rows if r.get("role") == role), rows[0] if rows else None)
        if row is not None and any(d.values()):
            row["attempt"] = d
    before = read_json(directory / "codex-before.json", {})
    after = read_json(directory / "codex-studio-usage.json", {})
    quota = codex_quota(before, after, pending=pending)
    if quota["reading"] == "measured" and models and not incomplete:
        quota["observed_models"] = sorted({name for name, _ in models})
    return rows + [quota]


def with_planner_turns(directory, rows):
    """+ the Sol sessions codex_run.sh logged in this run (engine/planner_studio_run.sh). Their own account readings replace the
    "unavailable" row that only said nobody had looked."""
    log = directory / "codex-run-log.jsonl"
    extra = [m for r in (events(log.read_text()) if log.is_file() else ()) for m in r.get("measurements") or []]
    if not extra:
        return rows
    return [r for r in rows if not (r.get("model") == "codex-account" and r.get("reading") in ("unavailable", "pending"))] + extra


def build_phase(request):
    kind = request["kind"]
    if kind == "revise":
        return "cover-selection" if request.get("note", "").startswith("Cover option ") else "revision"
    if kind in ("resume", "continue") or request.get("attempts", 1) > 1:
        return "continuation"
    if kind == "rate":
        return "rating"
    if kind == "study":
        return "reference-study"
    return "first-build"


def deepseek_measurement(before, after, tokens):
    start, end = before.get("balance") or {}, after.get("balance") or {}
    spend = None
    currency = start.get("currency")
    if currency and currency == end.get("currency"):
        delta = Decimal(start["total"]) - Decimal(end["total"])
        if delta >= 0:
            spend = float(delta)
    return {"model": "deepseek", "tokens": tokens, "spend": spend, "currency": currency}


def live_measurements(directory, cost, home=None, model="gpt-6.2-sol"):
    """What this run has used so far, for the analytics tab while the build is still going (editor 2026-12-04)."""
    rows = claude_measurements(cost or {})
    if home is not None:
        try:
            saved = read_json(directory / "codex-measurements.json")
            rows += with_planner_turns(directory, saved if saved is not None else capture_codex(directory, home, model, pending=True))
        except (OSError, ValueError, KeyError):
            pass
    deepseek = directory / "deepseek-measurements.jsonl"
    if deepseek.is_file():
        rows += list(events(deepseek.read_text()))
    from seedream import measurements
    return rows + measurements(directory)


def usage_action(request):
    source = request.get("by") or "studio"
    phase = build_phase(request)
    return request.get("action") or (f"{source}-{phase}" if source != "rm-inbox" else phase)


def story_title(slug, entries):
    """the post's own name: its preview's, else its subject's, else its story link's words. -v2 to -v7 of one day are different stories,
    so a failed one never takes a neighbour's name (E-520)"""
    own = next((e.get("title") for e in entries if e.get("kind") != "poster" and e.get("slug") == slug), "")
    subject = read_json(ROOT / "studio/carousels" / slug / "subject.json", {}) or {}
    words = re.sub(r"-?\d{6,}(\.\w+)?$|\.\w+$", "", str((subject.get("urls") or [""])[0]).rstrip("/").rsplit("/", 1)[-1]).replace("-", " ")
    return own or subject.get("title") or subject.get("subject") or (words[:1].upper() + words[1:] if " " in words else "") or slug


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
        format_name = kind if kind in {"poster", "menu", "study", "rate"} else "studio"

    codex = read_json(directory / "codex-measurements.json")
    if codex is None:
        from studio_models import routing
        home = os.environ.get("CODEX_HOME")
        codex = capture_codex(directory, Path(home) if home else None, routing()["coordinator"])
    measurements = claude_measurements(cost or {}) + with_planner_turns(directory, codex)
    deepseek = directory / "deepseek-measurements.jsonl"
    if deepseek.is_file():
        measurements += list(events(deepseek.read_text()))

    from seedream import measurements as image_measurements
    measurements += image_measurements(directory)

    path = ROOT / "studio/carousel-usage.json"
    ledger = read_json(path, {"version": 1, "runs": {}})
    cutoff = (datetime.now(timezone.utc) - timedelta(days=90)).timestamp()
    ledger["runs"] = {key: row for key, row in ledger["runs"].items()
                      if datetime.fromisoformat(row["at"]).timestamp() >= cutoff}
    key = f"{request_id}:{request.get('attempts', 1)}"
    phase = build_phase(request)
    source = request.get("by") or "studio"
    action = usage_action(request)
    receipt = {
        "at": request["finished"], "slug": family_slug, "title": story_title(slug, index.get("carousels", [])),
        "kind": format_name, "process": kind, "action": action, "source": source, "phase": phase,
        "status": request["status"], "measurements": measurements,
    }
    for field in ("retry_of", "reference_actions", "origin_request"):
        if request.get(field):
            receipt[field] = request[field]
    from token_ledger import stamp          # which engine and which switches made this post (Archit 2026-12-24)
    receipt.update(stamp(ROOT, slug))
    from usage_report import save_receipt
    save_receipt(ROOT, key, receipt)
    if format_name not in {"carousel", "reel"} and not any(row.get("model") in ("seedream", "seedance") for row in measurements):
        return
    ledger["runs"][key] = receipt
    path.write_text(json.dumps(ledger, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("home", type=Path)
    parser.add_argument("model")
    args = parser.parse_args()
    rows = capture_codex(args.directory, args.home, args.model)
    output = args.directory / "codex-measurements.json"
    pending = output.with_suffix(".tmp")
    pending.write_text(json.dumps(rows))
    pending.replace(output)
