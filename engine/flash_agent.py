#!/usr/bin/env python3
"""engine/flash_agent.py — one DeepSeek Flash work stage in a small, fresh context (editor 2026-12-09: "Claude/Codex should delegate
jobs to Deepseek … sonnet doing minimal actual code reading … it just passes intention and plan with very well worded instructions
to DS who actually does all the work" · "fix the re-read and re-cache … it shouldnt be consuming this much", E-093).

Why not Claude Code on DeepSeek (the 2026-12-09 first try): every tool call re-sent its whole history plus the auto-loaded
CLAUDE.md/AGENTS.md (~350 k tokens by the end; 248 calls = 86 M cached tokens, $0.52). Here a stage starts from a ~1 k-token system
prompt + the planner's brief, tool output is capped, and old tool output is trimmed once the context passes CONTEXT_CHARS. The
history is append-only between trims, so DeepSeek's prefix cache still hits on every call.

  python3 engine/flash_agent.py --stage copy --role storyteller --brief-file /tmp/brief.md
  python3 engine/flash_agent.py --prompt-file /tmp/prompt.md            (a whole small job, e.g. Market Now's Top 5)

Talks to engine/deepseek_proxy.py (RM_FLASH_RELAY, default http://127.0.0.1:8787), which holds the key. Prints the stage report
(≤ 1,500 chars) and appends {stage, turns, tokens…} to $RUNNER_TEMP/flash-stages.jsonl. Exit 0 done · 1 failed · 2 relay down.
"""
import argparse
import collections
import edition_budget
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELAY = os.environ.get("RM_FLASH_RELAY", "http://127.0.0.1:8787")
TOOL_OUT = 2500            # chars of one tool result kept (head + tail)
READ_LINES = 150           # most lines one read returns
CONTEXT_CHARS = 100_000    # ≈ 25 k tokens: past this, older tool output is cut back to TRIM_TO in ONE pass
TRIM_TO = 55_000           # (E-098: at 40 k with a cut every call the worker kept only its last 4 results, forgot what it had read,
                           # re-read it until the call cap, and every cut broke the prefix cache; cached input costs 1/10)
KEEP_RECENT = 10            # tool results that are never trimmed

SYSTEM = """You are a DeepSeek Flash worker in The Rupee Magazine studio (repo: {root}). You do ONE stage, exactly as the planner's
brief says, then stop. Work like a careful production engineer:
- Every call re-sends this whole conversation, so calls are the cost. Start from the context pack at the top of the brief (folder,
  files, colour tokens, slides, failing gates: never re-discover them). Put independent reads/greps/commands in ONE reply as
  several tool calls, and chain shell steps with && in one command, instead of one call per step.
- Read narrowly: `grep` for the section you need, then `read` that range. Never read a whole file over 300 lines; never re-read a
  file you already read in this stage unless it changed. Prefer one command that prints a short answer over a long dump.
- Audit output: never read audit.txt; run `python3 engine/audit_digest.py <slug>` (only the failing gates, one line each).
- Never re-read to check: an `edit` answers with the changed lines; a repeated identical read/grep/command answers with a pointer
  to the earlier result still above. Read what you need once, keep it in mind, then act.
- Write big files in pieces: one `edit` per slide or block, never one huge `write` (a reply is cut at 6 k tokens and the
  write is lost). Never rewrite a whole file to change part of it.
- Run the checks the brief names and fix what fails (at most 3 rounds), then report.
- House rules that always hold: colours only from the post's color.json (the colorist's); no SVG/canvas-drawn figures, faces or
  scenes (pictures are pixels); never name or show the news source; every figure on screen has two sources in notes.md; Inter for body
  text; checkpoint with `python3 engine/jobs.py stage …` when the brief says so; never spend paid credits except the Seedream /
  Seedance / role calls the brief asks for.
- Final answer (no tool call): a report of at most 12 lines: DONE or BLOCKED · files written (paths) · checks run with result ·
  anything the planner must decide. No preamble.
{role}"""

TOOLS = [
    {"name": "bash", "description": "Run a shell command in the repo root. Output is capped; keep it short (grep, head, python -c).",
     "input_schema": {"type": "object", "properties": {"command": {"type": "string"}, "timeout": {"type": "integer"}},
                      "required": ["command"]}},
    {"name": "read", "description": f"Read lines of a file (1-based offset, at most {READ_LINES} lines).",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "offset": {"type": "integer"},
                                                       "limit": {"type": "integer"}}, "required": ["path"]}},
    {"name": "grep", "description": "ripgrep a pattern; returns matching lines with numbers (capped).",
     "input_schema": {"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string"},
                                                       "glob": {"type": "string"}}, "required": ["pattern"]}},
    {"name": "write", "description": "Create or overwrite a file with the given content.",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                      "required": ["path", "content"]}},
    {"name": "edit", "description": "Replace one exact, unique occurrence of old with new in a file.",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "old": {"type": "string"},
                                                       "new": {"type": "string"}}, "required": ["path", "old", "new"]}},
]


def cap(text):
    text = text if isinstance(text, str) else str(text)
    if len(text) <= TOOL_OUT:
        return text
    return text[:1700] + f"\n… [{len(text) - 2500} chars cut — narrow the command] …\n" + text[-800:]


def inside(path):
    p = (ROOT / path).resolve() if not os.path.isabs(path) else Path(path).resolve()
    allowed = [ROOT, Path(os.environ.get("RUNNER_TEMP", "/tmp")).resolve(), Path("/tmp").resolve()]
    if not any(p == a or a in p.parents for a in allowed):
        raise ValueError(f"{path} is outside the repo and temp folders")
    return p


def run_tool(name, args):
    try:
        if name == "bash":
            t = max(5, min(int(args.get("timeout") or 300), 900))
            r = subprocess.run(args["command"], shell=True, cwd=ROOT, capture_output=True, text=True, timeout=t)
            return cap(f"exit {r.returncode}\n{r.stdout}{r.stderr}")
        if name == "read":
            lines = inside(args["path"]).read_text(errors="replace").splitlines()
            off = max(1, int(args.get("offset") or 1))
            lim = max(1, min(int(args.get("limit") or READ_LINES), READ_LINES))
            body = "\n".join(f"{i}\t{l}" for i, l in enumerate(lines[off - 1:off - 1 + lim], off))
            more = f"\n[{len(lines)} lines total]" if off - 1 + lim < len(lines) else ""
            return cap(body + more)
        if name == "grep":
            cmd = ["rg", "-n", "--no-heading", "-m", "40", args["pattern"], args.get("path") or "."]
            if args.get("glob"):
                cmd[1:1] = ["-g", args["glob"]]
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
            return cap(r.stdout or "no match")
        if name == "write":
            p = inside(args["path"])
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(args["content"])
            return f"wrote {p} ({len(args['content'])} chars)"
        if name == "edit":
            p = inside(args["path"])
            s = p.read_text()
            n = s.count(args["old"])
            if n != 1:
                return f"edit failed: old text found {n} times (must be exactly once)"
            at = s.index(args["old"])
            s = s.replace(args["old"], args["new"])
            p.write_text(s)
            # the changed lines come back, so the worker never re-reads the file to check its own edit (2026-12-15)
            first = s.count("\n", 0, at) + 1
            lines = s.splitlines()[max(0, first - 2):first + args["new"].count("\n") + 1]
            return cap(f"edited {p.name}; now lines {max(1, first - 1)}-{first + args['new'].count(chr(10)) + 1}:\n" + "\n".join(lines))
        return f"unknown tool {name}"
    except subprocess.TimeoutExpired:
        return "timed out — split the command"
    except Exception as exc:          # noqa: BLE001 — every tool error goes back to the model as text
        return f"error: {type(exc).__name__}: {exc}"


THINK_PARAM = [True]   # False once the API refuses the `thinking` field: then every call runs at the model's default


def call(messages, system, max_tokens=6000, *, draft_only=False, think=True):
    """one Flash call. think=False asks for no reasoning. Reasoning is valid only on a stage's FIRST call: once an assistant tool_use
    turn is in the history without its thinking block (old reasoning is never replayed), a thinking-enabled request is refused with
    HTTP 400 (E-103, 2026-12-16: every post of the day blocked the first time a tool failed mid-stage and thinking came back on)"""
    if any(m.get("role") == "assistant" for m in messages):
        think = False                    # the guard: never enable reasoning inside a running tool loop
    payload = {"model": "deepseek-flash", "max_tokens": max_tokens, "system": system,
               **({} if draft_only else {"tools": TOOLS}), "messages": messages}
    attempts = 1 if draft_only else 4
    for attempt in range(attempts):
        if THINK_PARAM[0] and not draft_only:
            payload["thinking"] = {"type": "enabled", "budget_tokens": 4000} if think else {"type": "disabled"}
        else:
            payload.pop("thinking", None)
        body = json.dumps(payload).encode()
        try:
            req = urllib.request.Request(RELAY + "/v1/messages", data=body, headers={
                "content-type": "application/json", "anthropic-version": "2023-06-01", "x-api-key": "relay"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as exc:
            try:
                why = exc.read().decode("utf-8", "replace")[:600]
            except Exception:            # noqa: BLE001
                why = ""
            why = why or str(exc.msg or "")
            print(f"Flash HTTP {exc.code}: {why}", file=sys.stderr)       # the reason, so a 400 is never opaque again
            exc.msg = f"{exc.msg} · {why[:300]}"
            if exc.code == 400 and THINK_PARAM[0] and payload.get("thinking", {}).get("type") == "enabled":
                think = False            # retry the same call with reasoning switched off explicitly
                continue
            if exc.code == 400 and THINK_PARAM[0] and "thinking" in payload and "thinking" in why.lower():
                THINK_PARAM[0] = False   # this API does not take the field at all: drop it and send again at once
                continue
            if draft_only or (exc.code < 500 and exc.code != 429):
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == attempts - 1:
                raise
        time.sleep(4 * (attempt + 1))
    raise RuntimeError("DeepSeek did not answer")


def size(messages):
    return sum(len(json.dumps(m["content"])) for m in messages)


def trim(messages, target=TRIM_TO, keep=KEEP_RECENT):
    """cut the oldest tool results down to a short head (keep the last KEEP_RECENT whole) until the history is back under TRIM_TO:
    one cut per CONTEXT_CHARS − TRIM_TO of new work, so the cache breaks rarely and the worker still sees what each old call was"""
    results = [(i, j) for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], list)
               for j, b in enumerate(m["content"]) if b.get("type") == "tool_result"]
    total = size(messages)
    for i, j in results[:-keep]:
        if total <= target:
            break
        b = messages[i]["content"][j]
        old = b.get("content") if isinstance(b.get("content"), str) else json.dumps(b.get("content"))
        if old.endswith("[older output trimmed]"):
            continue
        new = old[:160] + " … [older output trimmed]"
        if len(new) < len(old):
            b["content"] = new
            total -= len(json.dumps(old)) - len(json.dumps(new))


def role_text(role):
    if not role:
        return ""
    f = ROOT / ".claude/agents" / f"{role}.md"
    if not re.fullmatch(r"[a-z][a-z0-9-]*", role) or not f.is_file():
        raise SystemExit(f"no agent file for role {role}")
    body = f.read_text().split("\n---\n", 1)[-1].strip()
    return f"\nYou act as the studio's {role}. Its playbook (follow it; read the files it names only as the brief needs):\n" + body[:4500]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="job")
    ap.add_argument("--role")
    ap.add_argument("--brief-file")
    ap.add_argument("--prompt-file")
    # no call or dollar caps (editor 2026-12-15: "remove all gates/budget"); --max-turns only if a caller asks for one
    ap.add_argument("--max-turns", type=int, default=0)
    ap.add_argument("--out")
    ap.add_argument("--slug", default=os.environ.get("SLUG", ""))   # context pack (engine/flash_pack.py); --slug '' turns it off
    a = ap.parse_args()
    brief = Path(a.brief_file or a.prompt_file or "/dev/stdin").read_text()
    system = SYSTEM.format(root=ROOT, role=role_text(a.role))
    ctx = ""
    if a.slug and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", a.slug):
        try:
            sys.path.insert(0, str(ROOT / "engine"))
            from flash_pack import pack
            ctx = pack(a.slug, a.stage)
        except Exception as exc:      # noqa: BLE001 — a missing pack never stops a stage
            ctx = ""
            print(f"(no context pack: {exc})", file=sys.stderr)
    messages = [{"role": "user", "content": f"Stage: {a.stage}\n\n" + (ctx + "\n\n## Brief\n" if ctx else "") + brief}]
    used = {"input": 0, "output": 0, "cache_read": 0}
    thinking, tools_run, think_calls, pointers = 0, 0, 0, 0
    report, status, turns, nudged = "", "failed", 0, 0
    compacted = 0
    think = True          # reasoning on the first call only (E-103: re-enabling it mid-loop is a 400)
    seen = {}             # (tool, input) → times asked: a worker stuck on one call is told so, then stopped as stuck
    results_by_key = {}   # (tool, input, output) → the tool_result block holding it (for the re-read pointer)
    trail = []            # every call, short: the stage row keeps the most repeated and the last few (why a stage stalled)
    touched = []
    try:
        while not a.max_turns or turns < a.max_turns:
            if size(messages) > CONTEXT_CHARS:      # one rare trim: every cut re-sends the history uncached, so cut seldom and deep
                before = size(messages)
                edition_budget.compact(messages)
                trim(messages)
                compacted += max(0, before - size(messages))
            r = call(messages, system, think=think)
            turns += 1
            think_calls += think
            u = r.get("usage") or {}
            used["input"] += int(u.get("input_tokens") or 0)
            used["output"] += int(u.get("output_tokens") or 0)
            used["cache_read"] += int(u.get("cache_read_input_tokens") or 0)
            content = r.get("content") or []
            thinking += sum(len(b.get("thinking") or "") for b in content if b.get("type") == "thinking")
            # old reasoning is never replayed: drop it from the previous reply (only the tail of the prefix changes)
            for m in reversed(messages):
                if m["role"] == "assistant":
                    m["content"] = [b for b in m["content"] if b.get("type") not in ("thinking", "redacted_thinking")] \
                        or [{"type": "text", "text": "(working)"}]
                    break
            messages.append({"role": "assistant", "content": content})
            calls = [b for b in content if b.get("type") == "tool_use"]
            if r.get("stop_reason") == "max_tokens" and nudged < 3:     # 2026-12-10: a cut reply lost a whole carousel.json write
                nudged += 1
                messages[-1]["content"] = [b for b in content if b.get("type") == "text"] or [{"type": "text", "text": "(cut)"}]
                messages.append({"role": "user", "content": "Your reply was cut at the token limit and nothing was run. Do the same "
                                 "work in smaller pieces: one edit per slide or block, then continue."})
                think = False
                continue
            if not calls and not "".join(b.get("text", "") for b in content).strip() and nudged < 3:
                nudged += 1
                messages.append({"role": "user", "content": "Write your report now (DONE or BLOCKED, files, checks)."})
                think = False
                continue
            if not calls:
                report = "\n".join(b.get("text", "") for b in content if b.get("type") == "text").strip()
                status = "done"
                break
            results, failed, stuck = [], False, None
            tools_run += len(calls)
            for b in calls:
                inp = b.get("input") or {}
                out = run_tool(b["name"], inp)
                trail.append(f"{b['name']}: {str(inp.get('command') or inp.get('path') or inp.get('pattern') or '')[:70]}")
                if b["name"] in ("write", "edit") and not out.startswith("edit failed"):
                    touched.append(str(inp.get("path", "")))
                    results_by_key.clear()          # files changed: earlier reads may be stale
                failed = failed or out.startswith(("edit failed", "error:", "timed out")) or \
                    bool(re.match(r"exit [1-9]", out) and re.search(r"Traceback|Error|FAIL", out))
                ask = (b["name"], json.dumps(inp, sort_keys=True))
                seen[ask] = seen.get(ask, 0) + 1
                prev = results_by_key.get(ask + (out,))
                block = {"type": "tool_result", "tool_use_id": b["id"], "content": out}
                if prev is not None and not str(prev.get("content", "")).endswith("[older output trimmed]"):
                    # a re-read: the same answer is still in the context, so send a pointer, not the text again (21 % of calls)
                    block["content"] = ("Same result as your earlier identical call, still above in this conversation — nothing "
                                        "changed. Use it; do not repeat this call.")
                    pointers += 1
                else:
                    results_by_key[ask + (out,)] = block
                results.append(block)
                if seen[ask] >= 5:
                    stuck = trail[-1]
            messages.append({"role": "user", "content": results})
            if stuck:          # not a budget: the worker is going round in circles and more calls will not change that
                report = (f"BLOCKED: stage {a.stage} is stuck — it asked for the same thing 5 times ({stuck}). The brief needs a "
                          "different approach, not another run.")
                break
            if max(seen.values()) == 3:
                messages[-1]["content"].append({"type": "text", "text": "You have made one of these calls 3 times. Its answer "
                                                "will not change: take a different step or report."})
            if failed:         # no reasoning mid-loop (E-103): ask for one visible line of diagnosis instead
                messages[-1]["content"].append({"type": "text", "text": "That step failed. In one line say why, then fix it."})
            think = False
        else:
            files = ", ".join(dict.fromkeys(f for f in touched if f)) or "none"
            report = f"BLOCKED: stage {a.stage} reached --max-turns {a.max_turns}. Files changed: {files}."
    except (urllib.error.URLError, RuntimeError, ConnectionError) as exc:
        print(f"Flash relay unavailable: {exc}", file=sys.stderr)
        sys.exit(2)
    report = report[-1500:] or "BLOCKED: no report"
    est = round((used["input"] * 0.20 + used["cache_read"] * 0.02 + used["output"] * 0.30) / 1e6, 4)
    row = {"stage": a.stage, "role": a.role, "status": status, "turns": turns, "tools": tools_run, **used, "est_usd": est,
           "thinking_chars": thinking, "pack_chars": len(ctx), "compacted_chars": compacted, "think_calls": think_calls, "pointers": pointers,
           "repeats": [f"{n}× {c}" for c, n in collections.Counter(trail).most_common(5) if n > 1], "last_calls": trail[-6:], "blocked": report.startswith("BLOCKED"),
           "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    log = Path(os.environ.get("RM_FLASH_LOG") or Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "flash-stages.jsonl")
    with log.open("a") as f:
        f.write(json.dumps(row) + "\n")
    if a.out:
        Path(a.out).write_text(report)
    print(report)
    print(f"[flash {a.stage}: {turns} calls · {used['input'] + used['cache_read']:,} in ({used['cache_read']:,} cached) · "
          f"{used['output']:,} out]")
    sys.exit(0 if status == "done" and not report.startswith("BLOCKED") else 1)


if __name__ == "__main__":
    main()
