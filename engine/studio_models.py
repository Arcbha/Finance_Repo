"""Build Codex agent definitions from the studio's current Claude role files."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def routing():
    return json.loads((ROOT / "studio/model-routing.json").read_text())


def build_agents(codex_home):
    import yaml

    config = routing()["groups"]["B"]
    includes = {}
    for path in sorted((ROOT / ".claude/agents").glob("*.md")):
        header, body = path.read_text().removeprefix("---\n").split("\n---\n", 1)
        role = yaml.safe_load(header)
        name = role["name"]
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or name in includes:
            raise ValueError(f"Invalid or repeated studio agent name: {name}")
        model = config["roles"][role["model"]]
        includes[name] = {
            "name": name,
            "description": role["description"],
            "model": model["model"],
            "model_reasoning_effort": model["effort"],
            "developer_instructions": (
                f"You are the {name} studio agent. Apply this role's playbook. "
                "References to Claude tools describe the equivalent Codex capability. "
                "Read referenced slash commands and skills from their repository files. "
                "Stay on the requested stage and return evidence of your work.\n\n" + body.strip()
            ),
        }
    output = codex_home / "agents"
    output.mkdir(parents=True, exist_ok=True)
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
        if re.search(r"usage.limit.reached|rate.limit.exceeded|hit your usage limit|out of credits", errors, re.I):
            snapshot = json.loads((directory / "codex-studio-usage.json").read_text())
            now = datetime.now(timezone.utc)
            resets = [datetime.fromisoformat(window["resets_at"]) for window in snapshot.get("windows", [])
                      if window.get("left") == 0 and window.get("resets_at")]
            retry = max((reset for reset in resets if reset > now), default=now + timedelta(hours=1))
            Path("/tmp/codex_studio_reset").write_text(retry.isoformat())
        elif re.search(r"401|invalid_grant|refresh_token|authentication", errors, re.I):
            print("Codex could not authenticate with the stored login.")
        else:
            print(f"Codex CLI exited with status {status}.")
        Path("/tmp/claude.txt").write_text(f"Group B Codex CLI exited with status {status}.")
    else:
        result = directory / "codex-studio-result.md"
        if result.is_file():
            Path("/tmp/claude.txt").write_text(result.read_text()[-400:])
    for name in ("codex-studio-result.md", "codex-studio-events.jsonl", "codex-studio.err"):
        (directory / name).unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("codex_home", type=Path)
    parser.add_argument("--result", nargs=2, metavar=("DIRECTORY", "STATUS"))
    args = parser.parse_args()
    if args.result is None:
        print(json.dumps(build_agents(args.codex_home), indent=2))
    else:
        directory, status = args.result
        record_result(args.codex_home, Path(directory), int(status))
