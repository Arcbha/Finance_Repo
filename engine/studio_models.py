"""Build Codex agent definitions from the studio's current Claude role files."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def routing():
    return json.loads((ROOT / "studio/model-routing.json").read_text())


def role_definitions():
    import yaml

    roles = {}
    for path in sorted((ROOT / ".claude/agents").glob("*.md")):
        header, body = path.read_text().removeprefix("---\n").split("\n---\n", 1)
        role = yaml.safe_load(header)
        name = role["name"]
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or name in roles:
            raise ValueError(f"Invalid or repeated studio agent name: {name}")
        roles[name] = {**role, "instructions": body.strip()}
    return roles


def role_matrix(roles):
    """role → route. The words roles (editor 2026-12-09: "Flash does the build and keep Claude only for words") run on Claude
    whatever their frontmatter says; every other role follows its `model:` class."""
    data = routing()
    config, words = data["roles"], data.get("words") or {}
    word_route = {key: value for key, value in words.items() if key != "roles"}
    return {name: dict(word_route, words=True) if name in words.get("roles", []) else config[role["model"]]
            for name, role in roles.items()}


def allowed_models(route):
    return {route["model"], route.get("rate_limit_fallback")} - {None}


def build_agents(codex_home):
    roles = role_definitions()
    matrix = role_matrix(roles)
    includes = {}
    for name, role in roles.items():
        model = matrix[name]
        if model["provider"] != "codex":
            continue
        includes[name] = {
            "name": name,
            "description": role["description"],
            "model": model["model"],
            "model_reasoning_effort": model["effort"],
            "developer_instructions": (
                f"You are the {name} studio agent. Apply this role's playbook. "
                "References to Claude tools describe the equivalent Codex capability. "
                "Read referenced slash commands and skills from their repository files. "
                "Stay on the requested stage and return evidence of your work.\n\n" + role["instructions"]
            ),
        }
    output = codex_home / "agents"
    output.mkdir(parents=True, exist_ok=True)
    for name in matrix.keys() - includes.keys():
        # A persistent self-hosted Codex home may still hold definitions for roles that moved to Opus or DeepSeek.
        (output / f"{name}.toml").unlink(missing_ok=True)
    for name, data in includes.items():
        (output / f"{name}.toml").write_text("".join(
            f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
            for key, value in data.items()
        ))
    return {name: agent["model"] for name, agent in includes.items()}


def report_agent_models(codex_home, since, expected):
    seen = set()
    for rollout in (codex_home / "sessions").rglob("rollout-*.jsonl"):
        if rollout.stat().st_mtime < since:
            continue
        role = None
        for line in rollout.read_text(errors="replace").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            payload = event.get("payload") or {}
            if event.get("type") == "session_meta":
                source = payload.get("source")
                spawn = ((source.get("subagent") or {}).get("thread_spawn") or {}) if isinstance(source, dict) else {}
                role = payload.get("agent_role") or spawn.get("agent_role")
            if event.get("type") == "turn_context" and role in expected:
                model = payload.get("model")
                if isinstance(model, str) and re.fullmatch(r"[a-zA-Z0-9_.-]+", model):
                    seen.add((role, model))
    for role, model in sorted(seen):
        print(f"Codex role: {role} used {model}")
    return seen


CODEX_LIMIT = re.compile(r"usage.limit.reached|rate.limit.(?:exceeded|reached)|hit your usage limit|out of credits", re.I)


def codex_retry_at(snapshot):
    now = datetime.now(timezone.utc)
    resets = [datetime.fromisoformat(window["resets_at"]) for window in snapshot.get("windows", [])
              if window.get("left") == 0 and window.get("resets_at")]
    return max((reset for reset in resets if reset > now), default=now + timedelta(hours=1)).isoformat()


def codex_exhausted(snapshot):
    """the reset time (ISO) when a Codex quota snapshot shows a window at 0 % left that has not reset yet, else None —
    build-now then skips Sol and starts the Claude Sonnet fallback at once (editor 2026-12-07)"""
    now = datetime.now(timezone.utc)
    for window in snapshot.get("windows", []):
        if window.get("left") == 0 and window.get("resets_at") and datetime.fromisoformat(window["resets_at"]) > now:
            return codex_retry_at(snapshot)
    return None


def record_result(codex_home, directory, status):
    events = []
    for line in (directory / "codex-studio-events.jsonl").read_text(errors="replace").splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    for event in events:
        item = event.get("item") or {}
        if item.get("type") in ("collab_tool_call", "multi_agent_tool_call"):
            print(f"Codex agent tool: {item.get('tool')} ({item.get('status')})")
    expected = json.loads((directory / "studio-agent-models.json").read_text())
    since = (directory / "codex-build-prompt.md").stat().st_mtime
    mismatches = [(role, model) for role, model in report_agent_models(codex_home, since, expected)
                  if model != expected[role]]
    if mismatches and status == 0:
        Path("/tmp/claude.txt").write_text("A named studio agent used the wrong Codex model.")
        raise SystemExit("A named studio agent used the wrong Codex model.")
    if status:
        errors = " ".join(json.dumps(event) for event in events if event.get("type") in ("error", "turn.failed"))
        errors += (directory / "codex-studio.err").read_text(errors="replace")
        if CODEX_LIMIT.search(errors):
            snapshot = json.loads((directory / "codex-studio-usage.json").read_text())
            Path("/tmp/codex_studio_reset").write_text(codex_retry_at(snapshot))
        elif re.search(r"401|invalid_grant|refresh_token|authentication", errors, re.I):
            print("Codex could not authenticate with the stored login.")
            Path("/tmp/codex_auth_failed").write_text("1\n")    # build_now.py finish names the real cause, not "a usage limit"
            # a dead Codex login is a Sol outage: hand the build to the Claude Sonnet coordinator (engine/claude_studio_run.sh)
            # instead of failing the post. The reset is far out so "all Claude limited" parks on the Claude reset, not on Sol.
            from datetime import datetime, timedelta, timezone
            Path("/tmp/codex_studio_reset").write_text(
                (datetime.now(timezone.utc) + timedelta(hours=12)).strftime("%Y-%m-%dT%H:%M:%S+00:00"))
        else:
            print(f"Codex CLI exited with status {status}.")
        Path("/tmp/claude.txt").write_text(f"Codex CLI exited with status {status}.")
    else:
        result = directory / "codex-studio-result.md"
        if result.is_file():
            Path("/tmp/claude.txt").write_text(result.read_text()[-400:])
    for name in ("codex-studio-result.md", "codex-studio-events.jsonl", "codex-studio.err"):
        (directory / name).unlink(missing_ok=True)


def kept_creative(slug):
    """the cover call an earlier run of this controller post finished and this run kept (midday test 29: every stage done, and the
    build still read "poster-artist stage did not complete", E-197)"""
    d = ROOT / "studio/carousels" / str(slug)
    try:
        kept = json.loads((d / ".produce-creative.json").read_text()).get("status") == "done"
        rows = [json.loads(line) for line in (d / "steps.jsonl").read_text().splitlines() if line.strip()]
    except (OSError, ValueError):
        return False
    row = next((r for r in reversed(rows) if r.get("step") == "creative"), {})
    if kept and row.get("status") == "done" and any("opus" in str(c.get("model")) for c in row.get("calls") or []):
        return True
    # an answer refused once and accepted later by today's checks (E-530) leaves the failed step as the newest row: the paid reply that
    # stands says who made the cover. midday-2026-12-26-v5 had passed everything, and its build still read failed (E-552)
    import paid_calls
    paid = sorted((r for r in paid_calls.load(d).values() if r.get("step") == "creative" and r.get("status") == "answered"), key=lambda r: r.get("at") or "")
    return bool(kept and paid and "opus" in str(paid[-1].get("provider")))


def verify_roles(directory, request_id, kind):
    state_path = directory / "studio-roles-result.json"
    request = json.loads((ROOT / "studio/schedule/build" / f"{request_id}.json").read_text())
    state = (json.loads(state_path.read_text()) if state_path.is_file()
             else {"models": request.get("role_models_used", {})})
    if state.get("error"):
        raise SystemExit(state["error"])
    required = {
        "premarket": "poster-artist", "postmarket": "poster-artist", "midday": "poster-artist",
        "evening": "poster-artist", "carousel": "poster-artist", "poster": "poster-artist", "reel": "builder",
    }.get(kind)
    if request.get("cover_only"):
        required = "poster-artist"
    from seedream import ImageError, verify_build
    try:
        verify_build(ROOT, request, directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        detail = str(exc) if isinstance(exc, ImageError) else "Seedream artwork or its provenance is missing."
        state_path.write_text(json.dumps({**state, "error": detail}))
        raise SystemExit(detail) from None
    if required and state["models"].get(required) not in allowed_models(role_matrix(role_definitions())[required]) and not (
            required == "poster-artist" and required not in state["models"] and kept_creative(request.get("slug"))):
        error = f"The assigned {required} stage did not complete."
        state_path.write_text(json.dumps({**state, "error": error}))
        raise SystemExit(error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("codex_home", type=Path)
    parser.add_argument("--result", nargs=2, metavar=("DIRECTORY", "STATUS"))
    parser.add_argument("--codex-exhausted", metavar="SNAPSHOT", help="print the reset time and exit 0 if Sol's quota is spent")
    parser.add_argument("--verify-roles", nargs=3, metavar=("DIRECTORY", "REQUEST", "KIND"))
    args = parser.parse_args()
    if args.verify_roles is not None:
        directory, request_id, kind = args.verify_roles
        verify_roles(Path(directory), request_id, kind)
    elif args.codex_exhausted is not None:
        try:
            when = codex_exhausted(json.loads(Path(args.codex_exhausted).read_text()))
        except (OSError, ValueError):
            when = None
        if when:
            print(when)
        raise SystemExit(0 if when else 1)
    elif args.result is None:
        print(json.dumps(build_agents(args.codex_home), indent=2))
    else:
        directory, status = args.result
        record_result(args.codex_home, Path(directory), int(status))
