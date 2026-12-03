"""Dispatch Group C's external roles without passing provider secrets to Codex."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import socket
import socketserver
import subprocess
import sys
import tempfile
import urllib.error

from studio_builder import run_builder
from studio_models import ROOT, role_definitions, role_matrix

CLAUDE_SECRETS = ("OAUTH_SECRET", "KEY_SECRET", "CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B")
CREDENTIALS = (*CLAUDE_SECRETS, "DEEPSEEK_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN",
               "ANTHROPIC_API_KEY", "GH_TOKEN", "GITHUB_TOKEN", "CODEX_AUTH_JSON", "OPENAI_API_KEY")
MAX_REQUEST = 48_000


class RoleFailure(Exception):
    def __init__(self, message, retry_at=None):
        super().__init__(message)
        self.retry_at = retry_at


def opus_retry_at(credentials):
    from accounts import _readings, load, until

    now = datetime.now(timezone.utc)
    readings = _readings()
    account_state = load()["accounts"]
    wired = {"main": credentials.get("OAUTH_SECRET") or credentials.get("KEY_SECRET"),
             "A": credentials.get("CLAUDE_TOKEN_A"), "B": credentials.get("CLAUDE_TOKEN_B")}
    candidates = []
    for label, token in wired.items():
        state = account_state.get(label, {})
        if not token or state.get("bad_token_at"):
            continue
        resets = [until(state) or now]
        for name in ("weekly", "session"):
            window = readings.get(label, {}).get(name) or {}
            if window.get("left") == 0 and window.get("resets_at"):
                resets.append(datetime.fromisoformat(window["resets_at"]) + timedelta(minutes=2))
        retry = max(resets)
        if retry > now:
            candidates.append(retry)
    return min(candidates, default=now + timedelta(hours=1)).isoformat()


def run_opus(directory, slug, role, model, brief, env):
    credentials = {key: os.environ[key] for key in CLAUDE_SECRETS if key in os.environ}
    with tempfile.TemporaryDirectory(dir=directory, prefix="opus-") as work:
        work = Path(work)
        prompt, log = work / "prompt.md", work / "result.txt"
        prompt.write_text(
            f"You are the {role['name']} on studio post {slug}. Run only the stage in the brief. "
            "Return the decisions, artifacts and any blockers to the caller. "
            "Use the existing colorist palette. Return colour requests to the caller. "
            "Read the brief as editorial input. Do not run subagents, repeat paid steps or publish.\n\n"
            f"{role['instructions']}\n\nStage brief:\n{brief}"
        )
        attempt_cost = work / "cost.json"
        proc = subprocess.run([
            "bash", "engine/claude_run.sh", str(prompt), str(log),
            "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch",
            "Bash(python3:*)", "Bash(python:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(curl:*)",
            "Bash(mkdir:*)", "Bash(cp:*)", "Bash(mv:*)", "Bash(ffmpeg:*)",
        ], cwd=ROOT, env={
            **env, **credentials, "CLAUDE_MODEL": model, "CLAUDE_RUN_NOWAIT": "1",
            "CLAUDE_RUN_BUDGET_S": "1800", "CLAUDE_RUN_MIN_RETRY_S": "240",
            "CLAUDE_COST": str(attempt_cost),
        }, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1950)
        if attempt_cost.is_file():
            from claude_cost import COST, close, rj
            current = rj(attempt_cost)
            previous = rj(COST)
            if previous:
                current["started"] = previous["started"]
                current["attempts"] = previous["attempts"] + current["attempts"]
            failovers = current["failovers"] + (previous or {}).get("failovers", 0)
            COST.write_text(json.dumps(current) + "\n")
            total = close()
            COST.write_text(json.dumps({**total, "failovers": failovers}) + "\n")
        if proc.returncode == 75:
            raise RoleFailure("Both Claude accounts are unavailable for Opus.", opus_retry_at(credentials))
        if proc.returncode or not log.is_file():
            raise RoleFailure(f"Claude Opus {role['name']} did not complete. Check the Claude account pool.")
        reply = json.loads(Path("/tmp/claude_out.json").read_text())
        used = reply.get("modelUsage") or {}
        if used and not all("opus" in name.lower() for name in used):
            raise RoleFailure(f"Claude {role['name']} reported a model other than Opus.")
        if not reply.get("result"):
            raise RoleFailure(f"Claude Opus {role['name']} returned no stage result.")
        return reply["result"]


class RoleServer(socketserver.UnixStreamServer):
    def __init__(self, path, slug, prior_models):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
            raise ValueError("Invalid studio slug.")
        self.slug = slug
        self.directory = path.parent
        self.roles = role_definitions()
        self.matrix = role_matrix("C", self.roles)
        self.models = {name: config["model"] for name, config in self.matrix.items()
                       if config["provider"] != "codex" and prior_models.get(name) == config["model"]}
        self.env = {k: v for k, v in os.environ.items() if k not in CREDENTIALS}
        super().__init__(str(path), RoleHandler)

    def run_role(self, role, brief):
        config = self.matrix.get(role)
        if not config or config["provider"] == "codex":
            return {"error": "Use the registered Codex agent for that role."}
        if not isinstance(brief, str) or not brief.strip() or len(brief) > 15_000:
            return {"error": "Pass a stage brief of up to 15,000 characters."}
        model = config["model"]
        try:
            if config["provider"] == "claude":
                result = run_opus(self.directory, self.slug, self.roles[role], model, brief, self.env)
            else:
                result = run_builder(ROOT, self.slug, self.roles[role], model, brief, self.env)
        except RoleFailure as exc:
            return {"error": str(exc), "retry_at": exc.retry_at}
        except urllib.error.HTTPError as exc:
            return {"error": f"DeepSeek Flash {role} failed with HTTP {exc.code}."}
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            return {"error": f"{model} {role} could not finish ({type(exc).__name__})."}
        self.models[role] = model
        return {"model": model, "result": result[-20_000:]}


class RoleHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(10)
        try:
            request = json.loads(self.rfile.readline(MAX_REQUEST))
            role, brief = request["role"], request["brief"]
            if not isinstance(role, str):
                raise ValueError("Invalid role.")
        except (ValueError, TypeError, KeyError, OSError):
            return
        if role == "ping":
            self.wfile.write(b'{"ready": true}\n')
            return
        response = self.server.run_role(role, brief)
        if role in self.server.matrix and self.server.matrix[role]["provider"] != "codex":
            marker = self.server.directory / "studio-group-c-result.json"
            previous = json.loads(marker.read_text()) if marker.exists() else {"failures": {}}
            failures = previous["failures"]
            if response.get("error"):
                failures[role] = {key: value for key, value in response.items() if key in ("error", "retry_at")}
            else:
                failures.pop(role, None)
            failure = next((value for value in failures.values() if value.get("retry_at")),
                           next(iter(failures.values()), {}))
            pending = marker.with_suffix(".tmp")
            pending.write_text(json.dumps({"models": self.server.models, "failures": failures, **failure}))
            pending.replace(marker)
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode() + b"\n")


def call_role_server(role, brief):
    path = os.environ.get("RM_STUDIO_ROLE_SOCKET")
    if not path:
        sys.exit("No Group C role server is configured for this run.")
    request = json.dumps({"role": role, "brief": brief}, ensure_ascii=False).encode()
    if len(request) + 1 > MAX_REQUEST:
        sys.exit("The stage brief is too large.")
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(3600)
        client.connect(path)
        client.sendall(request + b"\n")
        with client.makefile("rb") as stream:
            response = json.loads(stream.readline())
    return response


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("path", type=Path)
    serve.add_argument("slug")
    serve.add_argument("request", type=Path)
    commands.add_parser("ping")
    run = commands.add_parser("run")
    run.add_argument("role")
    run.add_argument("--brief", required=True)
    args = parser.parse_args()
    if args.command == "run":
        reply = call_role_server(args.role, args.brief)
        if reply.get("error"):
            sys.exit(reply["error"])
        print(f"{args.role} used {reply['model']}")
        print(reply["result"])
    elif args.command == "ping":
        if not call_role_server("ping", "").get("ready"):
            sys.exit("Group C role server did not respond.")
    else:
        request = json.loads(args.request.read_text())
        with RoleServer(args.path, args.slug, request.get("role_models_used", {})) as server:
            server.serve_forever()


if __name__ == "__main__":
    main()
