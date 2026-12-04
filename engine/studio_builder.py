"""Run the existing builder role with DeepSeek Flash and its reel-scoped tools."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from provider_usage import deepseek_request

ARTIFACTS = {"assets.json", "shotlist.json", "build/timeline.json", "audit/style.txt"}
EDITABLE = {"assets.json", "shotlist.json"}
TOOL = {
    "type": "function",
    "function": {
        "name": "reel_builder",
        "description": "Read or write an allowed artifact, or run a fixed reel engine stage.",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["read", "write", "assets", "compile", "stills", "final", "audit"]},
                "path": {"type": "string", "description": "Relative artifact path for read or write"},
                "contents": {"type": "string", "description": "Complete JSON for a write"},
                "until": {"type": "number", "description": "End time in seconds for a section preview"},
                "times": {"type": "string", "description": "Comma-separated seconds for one to four stills"},
            },
            "required": ["operation"],
        },
    },
}


def builder_tool(root, slug, env, operation, path="", contents="", times="", until=None):
    reel = root / "studio/reels" / slug
    reel_root = (root / "studio/reels").resolve()
    if not reel.resolve().is_relative_to(reel_root):
        raise ValueError("The reel directory is outside Studio.")
    if operation in ("read", "write"):
        if path not in (ARTIFACTS if operation == "read" else EDITABLE):
            raise ValueError("Artifact is outside the builder role.")
        target = (reel / path).resolve()
        if not target.is_relative_to(reel.resolve()):
            raise ValueError("Artifact is outside the current reel.")
        if operation == "read":
            with target.open() as stream:
                return stream.read(60_000)
        data = json.loads(contents)
        if not isinstance(data, (list, dict)) or len(contents) > 180_000:
            raise ValueError("Expected a reel JSON array or object.")
        with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
            pending = Path(temporary) / target.name
            pending.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
            pending.replace(target)
        return f"Updated {path}."

    stages = {
        "assets": ["assets.py", slug],
        "compile": ["compile.py", slug],
        "stills": ["render.py", slug, "stills", times],
        "final": ["render.py", slug, "final", "--allow-estimate"],
        "audit": ["style_audit.py", slug],
    }
    if operation == "stills" and not re.fullmatch(r"\d{1,3}(?:\.\d+)?(?:,\d{1,3}(?:\.\d+)?){0,3}", times):
        raise ValueError("Pass one to four comma-separated still times in seconds.")
    script, *args = stages[operation]
    if operation == "final" and until is not None:
        if not 0 < float(until) <= 180:
            raise ValueError("Invalid preview end time.")
        args += ["--until", str(float(until))]
    proc = subprocess.run([sys.executable, f"engine/{script}", *args], cwd=root, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)
    return f"Exit {proc.returncode}\n{proc.stdout[-8000:]}"


def run_builder(root, slug, role, model, brief, env, observe=None):
    system = (
        role["instructions"] +
        "\n\nUse reel_builder for each engine step. Stop if assets fail. The calling colorist or "
        "critic checks the still images visually. Return their paths for that review. For a "
        "full or partial preview say which steps passed or failed. Use estimated timing when real timing "
        "does not exist. Respect the section end time in the brief. For a section preview, return the "
        "still paths before rendering if the caller requests a pre-render review. Use only the current reel."
    )
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": f"Reel: {slug}\n{brief}"}]
    for _ in range(20):
        response = deepseek_request("/chat/completions", {
            "model": model, "thinking": {"type": "disabled"}, "max_tokens": 8192,
            "messages": messages, "tools": [TOOL],
        })
        if observe:
            observe(response.get("usage") or {})
        if response.get("model") != model:
            raise ValueError("DeepSeek returned a different model.")
        choice = response["choices"][0]
        message = choice["message"]
        calls = message.get("tool_calls", [])
        if not calls:
            if choice["finish_reason"] != "stop" or not message.get("content"):
                raise ValueError("DeepSeek did not complete the builder turn.")
            return message["content"]
        if len(calls) > 8 or sum(len(m.get("content") or "") for m in messages) > 300_000:
            raise ValueError("DeepSeek builder exceeded its tool budget.")
        messages.append({key: message[key] for key in ("role", "content", "tool_calls") if key in message})
        for call in calls:
            try:
                function = call["function"]
                if function["name"] != "reel_builder":
                    raise ValueError("Unknown builder tool.")
                output = builder_tool(root, slug, env, **json.loads(function["arguments"]))
            except (KeyError, OSError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
                output = f"Builder tool error: {exc}"
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": output})
    raise ValueError("DeepSeek builder reached its tool-turn limit.")
