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
import signal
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
# Context size (E-106, 2026-12-17). Every call re-sends the stage's history, so a stage's cost grows with the SQUARE of its calls.
# 2026-12-16 (no call cap since E-102): stages ran 200-646 calls, the history grew to ~70 k tokens, and the old trim (tool results
# only) could not get back under its target, so it fired on every call and broke the prefix cache each time: $7.95 in a day.
CONTEXT_CHARS = 90_000     # ≈ 25 k tokens: past this, ONE deep trim (results AND the worker's own old commands/text) down to TRIM_TO
TRIM_TO = 36_000           # deep, so the next trim is ~20 calls away (each trim re-sends the tail uncached; cached input costs 1/10)
KEEP_RECENT = 8            # tool results (and their calls) that are never trimmed
HANDOVER_CALLS = int(os.environ.get("RM_FLASH_HANDOVER") or edition_budget.ECON.get("handover_calls") or 50)  # fresh context every N calls: the work goes on, never a stop
FIX_STAGE = re.compile(r"^(fix|repair)", re.I)   # editor 2026-12-18 (Phase 1): repairs are the engine's (engine/repair.py) first
FIX_TURNS = 40             # a worker fix stage after the engine repair: one targeted pass, never the 344-call loop of 2026-12-18
ESSENTIAL = ["1"]          # x-rm-essential on every request of this stage (engine/post_budget.py: optional work stops at $0.12 only under enforcement)
GATE_ROUNDS = 3            # a gate failing this many audits in a row inside one stage goes back to the planner (loop guard)
READER_ROLES = {"freshness", "desk-editor", "cold-reader", "critic", "voice-coach"}
# Phase 7 P0 (2026-12-19): per-kind call limits (observed, then enforced), an enforced emergency stop, an idle stop, and research
# kept apart from planning (evening-2026-12-18: one "facts-plan" stage ran 555 calls, $0.317) — studio/model-routing.json
SAFE = edition_budget.ECON.get("stage_safeguards") or {}
KINDS = [("repairs", r"^(fix|repair)|[-_](fix|repair)\b"), ("cover", r"cover|poster|\bart\b|^art[-_]"),
         ("facts", r"fact|research|verif|source"), ("planning", r"plan|outline|storyboard"),
         ("selection", r"pick|shortlist|menu|select|candidate"), ("slides", r"slide|copy|layout|compose|words|body")]


def stage_kinds(stage):
    """every kind a stage name claims, in priority order (the first is the kind whose limit applies)"""
    return [k for k, rx in KINDS if re.search(rx, stage or "", re.I)]


def tool_round(calls):
    """Compare entire tool rounds, ignoring request ids and shell timeout changes."""
    batch = []
    for b in calls:
        if b["name"] not in ("read", "grep", "bash"):
            return None
        args = dict(b.get("input") or {})
        if b["name"] == "bash":
            args.pop("timeout", None)
        batch.append((b["name"], json.dumps(args, sort_keys=True)))
    return tuple(batch) or None


def reason_for_stage(stage, trial):
    """Only skip first-turn thinking for narrowly named mechanical stages."""
    if not trial:
        return True
    tokens = set(re.findall(r"[a-z]+", (stage or "").lower()))
    mechanical = {"spacing", "contrast", "render", "export", "layout", "typography", "resize"}
    return not (tokens & mechanical and tokens <= mechanical | {"cover", "slide", "slides", "fix", "repair"})


def safeguards(stage):
    """(kind, observed limit, emergency calls, idle calls, enforce?)"""
    kinds = stage_kinds(stage)
    kind = kinds[0] if kinds else None
    env = os.environ.get
    return (kind, (SAFE.get("limits") or {}).get(kind), int(env("RM_FLASH_EMERGENCY") or SAFE.get("emergency_calls") or 150),
            int(env("RM_FLASH_IDLE") or SAFE.get("idle_calls") or 25), (env("RM_FLASH_SAFEGUARDS") or SAFE.get("mode")) == "enforce")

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


STAGE = {"kinds": [], "wrote": set()}    # this stage's kinds and the post files it has written (research vs plan)


def role_guard(p):
    """research and planning stay separate stages whatever the stage is called (Phase 7 P1): a stage that wrote the facts
    (notes.md) may not then write the plan (carousel.json), and a facts stage never writes the plan"""
    if "repairs" in STAGE["kinds"] or p.parent.parent.name != "carousels":
        return None
    if p.name == "carousel.json" and ("facts" in STAGE["kinds"] or "notes.md" in STAGE["wrote"]):
        return ("refused: this stage gathered the facts (notes.md); the plan (carousel.json) is a separate stage that reads "
                "notes.md. Report DONE with the facts now.")
    if p.name == "notes.md" and "carousel.json" in STAGE["wrote"] and "repairs" not in STAGE["kinds"]:
        return "refused: this stage wrote the plan; new facts are a separate facts stage. Report what is missing instead."
    STAGE["wrote"].add(p.name)
    return None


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
        if name in ("write", "edit"):
            refused = role_guard(inside(args["path"]))
            if refused:
                return refused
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


REQUEST_ATTEMPTS = [0]  # includes transport retries; distinct from completed turns
THINK_PARAM = [True]   # False once the API refuses the `thinking` field: then every call runs at the model's default


class BudgetStop(Exception):
    """the relay refused a request: the post's DeepSeek budget (engine/post_budget.py) is spent for this kind of work"""


def call(messages, system, max_tokens=6000, *, draft_only=False, think=True, trial=False):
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
        elif THINK_PARAM[0] and not think:
            # an engine call that asks for JSON only (slide_build, fact_pack, repair): reasoning switched off explicitly —
            # left to the API default it spent all 4,000 output tokens thinking and returned no JSON (copy bench 2026-12-18)
            payload["thinking"] = {"type": "disabled"}
        else:
            payload.pop("thinking", None)
        body = json.dumps(payload).encode()
        try:
            req = urllib.request.Request(RELAY + "/v1/messages", data=body, headers={
                "content-type": "application/json", "anthropic-version": "2023-06-01", "x-api-key": "relay",
                "x-rm-essential": ESSENTIAL[0]})
            REQUEST_ATTEMPTS[0] += 1
            # The local relay waits 600 s upstream. Never overlap a still-running request.
            with urllib.request.urlopen(req, timeout=620 if trial else 300) as r:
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
                if exc.code == 402 and "budget_exhausted" in why:
                    try:
                        msg = json.loads(why).get("error", {}).get("message", why)
                    except ValueError:
                        msg = why
                    raise BudgetStop(msg) from None
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            if trial and isinstance(getattr(exc, "reason", exc), TimeoutError):
                raise RuntimeError("Flash timeout, upstream completion unknown. No automatic replay.") from exc
            if attempt == attempts - 1:
                raise
        time.sleep(4 * (attempt + 1))
    raise RuntimeError("DeepSeek did not answer")


def size(messages):
    return sum(len(json.dumps(m["content"])) for m in messages)


def trim(messages, target=TRIM_TO, keep=KEEP_RECENT):
    """one deep cut, rarely (E-106): the oldest tool results go to a 160-char head, then the worker's own old commands, write/edit
    payloads and notes go to a short head too (the files are on disk), all outside the last KEEP_RECENT exchanges. Returns the size
    after the cut; a history that still cannot get under CONTEXT_CHARS × 0.6 is handed over to a fresh context by the caller."""
    edition_budget.compact(messages)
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
    # the worker's own side: in 2026-12-16's long stages its commands and notes were the floor the old trim never touched
    cut = max(1, len(messages) - 2 * keep)
    for m in messages[1:cut]:
        if total <= target:
            break
        if m["role"] != "assistant" or not isinstance(m["content"], list):
            continue
        for b in m["content"]:
            if b.get("type") == "text" and len(b.get("text", "")) > 160:
                before = len(json.dumps(b["text"]))
                b["text"] = b["text"][:120] + " …"
                total -= before - len(json.dumps(b["text"]))
            elif b.get("type") == "tool_use":
                for k, v in list((b.get("input") or {}).items()):
                    if isinstance(v, str) and len(v) > 200:
                        before = len(json.dumps(v))
                        b["input"][k] = v[:140] + " … [older call trimmed]"
                        total -= before - len(json.dumps(b["input"][k]))
    return size(messages)


HANDOVER_ASK = ("HAND-OVER: this stage continues in a fresh context now (the conversation is getting long and every call re-sends "
                "it). Make no tool call. Write a hand-over of at most 12 lines for yourself: what is DONE, the files you changed, "
                "the facts you found that you still need (exact values, paths, line numbers), what failed and why, and the NEXT "
                "step. Start with 'HANDOVER'.")


def handover_note(reply, touched, trail, n):
    """the worker's own hand-over (or, when it would not write one, the trail) plus what the engine knows for certain"""
    text = "\n".join(b.get("text", "") for b in (reply or {}).get("content") or [] if b.get("type") == "text").strip()
    files = ", ".join(dict.fromkeys(f for f in touched if f)) or "none yet"
    lines = [f"## Hand-over {n} (same stage, fresh context: continue from here, do not redo finished work)",
             (text[-2000:] if text else "(no note written) Last calls: " + " | ".join(trail[-8:])),
             f"Files you changed in this stage: {files}",
             "The context pack above is fresh (it re-reads the files and the latest failing gates). Re-read a file only if you "
             "must change it."]
    return "\n".join(lines)


GATE_LINE = re.compile(r"^\s*✗\s*(.+)$", re.M)


def failing_gates(out):
    """{gate name + its failing slides} from an audit/digest output (lines starting ✗), or None when the output is not an audit.
    Keyed by the slides too, so a gate that moves from s2,s5 to s5 is progress and its count starts again."""
    if "✗" not in out and "failing gate" not in out:
        return None
    keys = set()
    for line in GATE_LINE.findall(out):
        name = re.split(r" · |:", line, maxsplit=1)[0].strip()[:70]
        slides = sorted(set(re.findall(r"\bs(\d{1,2})\b", line)), key=int)
        keys.add(name + (f" (s{',s'.join(slides)})" if slides else ""))
    return keys


def role_text(role):
    if not role:
        return ""
    f = ROOT / ".claude/agents" / f"{role}.md"
    if not re.fullmatch(r"[a-z][a-z0-9-]*", role) or not f.is_file():
        raise SystemExit(f"no agent file for role {role}")
    body = f.read_text().split("\n---\n", 1)[-1].strip()
    reader = ("\nYou are a READER in this stage (E-106): look once, judge, write your verdict file and report. The pictures and "
              "the reader material are in the context pack; do not rebuild, re-render or fix slides yourself (fixes go to the "
              "planner in your report). A review is about 10-25 calls.\n") if role in READER_ROLES else ""
    return reader + f"\nYou act as the studio's {role}. Its playbook (follow it; read the files it names only as the brief needs):\n" + body[:4500]


def context_pack(slug, stage, role):
    if not (slug and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", slug)):
        return ""
    try:
        sys.path.insert(0, str(ROOT / "engine"))
        from flash_pack import pack
        return pack(slug, stage, role or "")
    except Exception as exc:      # noqa: BLE001 — a missing pack never stops a stage
        print(f"(no context pack: {exc})", file=sys.stderr)
        return ""


def opening(stage, ctx, brief, hand=""):
    return {"role": "user", "content": f"Stage: {stage}\n\n" + (ctx + "\n\n## Brief\n" if ctx else "") + brief
            + (f"\n\n{hand}" if hand else "")}


def worker_route():
    """studio/model-routing.json primary.workers (editor 2026-12-17: "Whatever Deepseek was doing get it done via Haiku")"""
    forced = os.environ.get("RM_WORKERS")     # "deepseek" | "claude": a one-run override (tests, a manual switch-back)
    if forced == "deepseek":
        return {"provider": "deepseek", "model": "deepseek-flash"}
    route = dict(edition_budget._ROUTE.get("workers") or {"provider": "deepseek", "model": "deepseek-flash"})
    if forced == "claude":
        route = {"provider": "claude", "model": route.get("model") if route.get("provider") == "claude" else "haiku"}
    return route


CLAUDE_WORKER = """You are a build worker (Claude {model}) in The Rupee Magazine studio. You do ONE stage, exactly as the planner's brief
says, then stop. Use your tools directly; work like a careful production engineer:
- Start from the context pack at the top of the brief (folder, files, colour tokens, slides, failing gates): never re-discover it.
- Read narrowly (grep, then the range you need); never read audit.txt — run `python3 engine/audit_digest.py <slug>`.
- Edit files in place, one slide or block at a time; never rewrite a whole file to change part of it.
- Run the checks the brief names and fix what fails, at most 3 rounds per gate; a gate still failing after 3 audits → stop on it
  and report 'SEND BACK: <gate> — what you tried, why it still fails' so the planner re-plans it.
- House rules that always hold: colours only from the post's color.json (the colorist's); no SVG/canvas-drawn figures, faces or
  scenes (pictures are pixels); never name or show the news source; every figure on screen has two sources in notes.md; Inter for
  body text; checkpoint with `python3 engine/jobs.py stage …` when the brief says so; never spend paid credits except the Seedream /
  Seedance / role calls the brief asks for; never use subagents.
- Final answer: a report of at most 12 lines: DONE or BLOCKED · files written (paths) · checks run with result · anything the
  planner must decide. No preamble.
{role}"""


def run_claude_stage(a, brief, ctx, route):
    """the stage on Claude (Haiku) through the run's role server, which holds the Claude accounts; one stage row as for Flash"""
    sys.path.insert(0, str(ROOT / "engine"))
    model = route.get("model", "haiku")
    text = CLAUDE_WORKER.format(model=model, role=role_text(a.role)) + "\n\n" + opening(a.stage, ctx, brief)["content"]
    report, status, exit_code, detail = "", "failed", 1, {}
    t0 = time.time()
    try:
        if not os.environ.get("RM_STUDIO_ROLE_SOCKET"):
            raise RuntimeError("no role server in this run (it holds the Claude accounts)")
        from studio_role import call_role_server
        reply = call_role_server("worker", json.dumps({"stage": a.stage, "prompt": text}, ensure_ascii=False))
        if reply.get("error"):
            report = f"BLOCKED: Claude {model} could not run stage {a.stage}: {reply['error']}"
            status, exit_code = ("limited" if reply.get("retry_at") else "failed"), 2
        else:
            report = str(reply.get("result") or "").strip() or "BLOCKED: no report"
            detail = reply
            status = "done"
            exit_code = 0 if not report.startswith("BLOCKED") else 1
    except (OSError, ValueError, RuntimeError, SystemExit) as exc:
        report = f"BLOCKED: Claude {model} worker unavailable: {exc}"
        status, exit_code = "relay-down", 2
    finally:
        u = detail.get("usage") or {}
        row = {"stage": a.stage, "slug": a.slug, "round": round_bucket(a.stage), "role": a.role, "status": status, "worker": f"claude-{model}", "turns": detail.get("num_turns"),
               "input": int(u.get("input_tokens") or 0), "output": int(u.get("output_tokens") or 0),
               "cache_read": int(u.get("cache_read_input_tokens") or 0), "cache_write": int(u.get("cache_creation_input_tokens") or 0),
               "est_usd": 0, "api_equivalent_usd": detail.get("cost_usd"), "pack_chars": len(ctx),
               "minutes": round((time.time() - t0) / 60, 1), "blocked": report.startswith("BLOCKED"),
               "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        log = Path(os.environ.get("RM_FLASH_LOG") or Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "flash-stages.jsonl")
        try:
            with log.open("a") as f:
                f.write(json.dumps(row) + "\n")
        except OSError:
            pass
        report = report[-1500:]
        if a.out:
            Path(a.out).write_text(report)
        print(report)
        print(f"[{model} {a.stage}: {row['turns'] or '?'} turns · {row['input'] + row['cache_read'] + row['cache_write']:,} in · "
              f"{row['output']:,} out · {row['minutes']} min · Claude plan usage]")
    sys.exit(exit_code)


CORRECTIVE = re.compile(r"fix|repair|correct|cold|mandatory|revis|polish", re.I)
# Phase 8 P0 (2026-12-19, target "at most 2 repair attempts"): rounds per run, counted from this run's stage rows. The prompts
# already say "at most two rounds"; evening-2026-12-19 still ran a chain of corrective stages. Two buckets, as the prompts have
# two loops: audit repairs (audit + freshness + desk findings, one round each) and the fresh reader's word fixes.
ROUND_BUCKETS = (("reader", re.compile(r"cold|reader", re.I)), ("repair", CORRECTIVE))


def round_bucket(stage):
    return next((name for name, rx in ROUND_BUCKETS if rx.search(stage or "")), None)


def rounds_spent(stage, log):
    """corrective stages of this stage's bucket already run in this run (rows with at least one call)"""
    bucket = round_bucket(stage)
    if not bucket or not log.is_file():
        return bucket, 0
    n = 0
    for line in log.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("turns") and round_bucket(r.get("stage")) == bucket:
            n += 1
    return bucket, n
SNAP_SKIP = {"assets", "build", "concepts", "cold-read"}
FAIL_COUNT = re.compile(r"FAIL — (\d+) gate")


def mandatory_gates():
    try:
        return json.loads((ROOT / "studio/audit-classes.json").read_text()).get("mandatory") or []
    except (OSError, ValueError):
        return []


def audit_fails(slug):
    """(failing gates, audit.txt mtime, the failing mandatory gates) of the post's last audit, or (None, 0, set())"""
    f = ROOT / "studio/carousels" / slug / "audit.txt"
    try:
        text = f.read_text()
    except OSError:
        return None, 0, set()
    m = FAIL_COUNT.search(text)
    names = {line[1:].split(" · ")[0].strip() for line in text.splitlines() if line.startswith("✗")}
    critical = {n for n in names if any(n.startswith(g) for g in mandatory_gates())}
    return (int(m.group(1)) if m else 0 if "PASS" in text else None), f.stat().st_mtime, critical


def cover_state(slug):
    """Changing shell commands and freshly generated audit logs are not cover edits."""
    import hashlib
    root = ROOT / "studio"
    d = root / "posters" / f"{slug}-cover"
    files = [d / name for name in ("poster.json", "poster.html", "color.json", "cover-spec.json")]
    files.append(root / "carousels" / slug / "carousel.json")
    return tuple(hashlib.sha256(p.read_bytes()).digest() if p.is_file() else None for p in files)


def snapshot(slug):
    """GPT review 2026-12-19 (E-116): a corrective stage works on the live post, so keep the last valid version first — every file
    of the carousel and its cover except the bought pictures (assets/, concepts/), which a repair never deletes"""
    import shutil
    import tempfile
    keep = Path(tempfile.mkdtemp(prefix=f"snap-{slug}-"))
    for folder in (ROOT / "studio/carousels" / slug, ROOT / "studio/posters" / f"{slug}-cover"):
        if not folder.is_dir():
            continue
        for f in folder.rglob("*"):
            rel = f.relative_to(folder)
            if f.is_file() and rel.parts[0] not in SNAP_SKIP:
                dest = keep / folder.name / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest)
    return keep


def roll_back(slug, keep):
    """put the snapshot back; files the stage added to out/ go (a half-written export must not ship)"""
    import shutil
    for folder in (ROOT / "studio/carousels" / slug, ROOT / "studio/posters" / f"{slug}-cover"):
        saved = keep / folder.name
        if not saved.is_dir():
            continue
        out = folder / "out"
        if out.is_dir():
            for f in out.iterdir():
                if f.is_file() and not (saved / "out" / f.name).is_file():
                    f.unlink()
        for f in saved.rglob("*"):
            if f.is_file():
                dest = folder / f.relative_to(saved)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest)


def guard_verdict(before, after, started):
    """"rollback" when a corrective stage, on an audit it ran itself, left more failing gates than it found OR any mandatory gate
    failing that did not fail before (GPT review 2026-12-19: a new critical failure is never traded for fewer small ones)"""
    n0, _, crit0 = (tuple(before) + (set(),))[:3]
    n1, t1, crit1 = (tuple(after) + (set(),))[:3]
    if n0 is None or n1 is None or t1 <= started:
        return ""
    return "rollback" if n1 > n0 or (set(crit1) - set(crit0)) else ""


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
    import post_budget
    ESSENTIAL[0] = "1" if post_budget.essential_stage(a.stage) else "0"
    if FIX_STAGE.match(a.stage) and a.slug:
        # editor 2026-12-18 (Phase 1): the engine repairs first; a worker fix stage only takes what engine/repair.py hands on
        hand = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / f"repair-{a.slug}.json"
        stale = hand.is_file() and json.loads(hand.read_text()).get("audit_failed")
        if stale and os.environ.get("RM_FIX_WITHOUT_REPAIR") != "1":
            print(f"BLOCKED: the last audit did not finish ({stale}) — fix the audit first; a fix stage on a stale gate list "
                  "chases gates that may not fail.")
            sys.exit(1)
        if not hand.is_file() and os.environ.get("RM_FIX_WITHOUT_REPAIR") != "1":
            print(f"BLOCKED: run `python3 engine/repair.py {a.slug}` first — the engine fixes what it can for free and lists what is "
                  "left for a worker (it writes the hand-on this stage needs).")
            sys.exit(1)
        a.max_turns = min(a.max_turns or FIX_TURNS, FIX_TURNS)
    looks = a.role in ("freshness", "cold-reader") or re.search(r"fresh(ness)?|cold[-_]?read|motion[-_]?review|loop[-_]?review", a.stage, re.I)
    if looks and a.slug and worker_route().get("provider") == "deepseek":
        import cold_read
        if cold_read.combined(a.slug):       # 2026-12-23: tests 9-10 spent ~80 calls here; Flash cannot see a picture
            print(f"BLOCKED: stage '{a.stage}' judges pictures and Flash cannot see them. The one Sonnet call does the fresh read, "
                  f"freshness, desk and loop review together: python3 engine/cold_read.py run {a.slug}")
            sys.exit(1)
    if {"facts", "planning"} <= set(stage_kinds(a.stage)):
        print(f"BLOCKED: stage '{a.stage}' mixes research and planning. Run the facts stage first (it writes notes.md), then a "
              "separate planning stage that reads notes.md (Phase 7, 2026-12-19: one facts-plan stage ran 555 calls).")
        sys.exit(1)
    log_path = Path(os.environ.get("RM_FLASH_LOG") or Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "flash-stages.jsonl")
    bucket, spent = rounds_spent(a.stage, log_path) if a.slug else (None, 0)
    max_rounds = int(os.environ.get("RM_MAX_ROUNDS") or SAFE.get("max_rounds") or 2)
    if bucket and spent >= max_rounds and os.environ.get("RM_MORE_ROUNDS") != "1":
        print(f"BLOCKED: {spent} {bucket} rounds already ran in this run (at most {max_rounds}, Phase 8 target). Do not start "
              f"another: finish with `jobs.py done {a.slug} --force --note \"<the gates or lines still open>\"`, or block the job "
              "for the editor. A larger change goes back to the plan, not to a third round.")
        sys.exit(1)
    kind, limit, emergency, idle_calls, enforce = safeguards(a.stage)
    STAGE["kinds"] = stage_kinds(a.stage)
    guard = None
    if a.slug and CORRECTIVE.search(a.stage) and os.environ.get("RM_REPAIR_GUARD") != "0":
        guard = (snapshot(a.slug), audit_fails(a.slug), time.time())
    import flash_contain                      # P0-C (2026-12-21): a trial post never runs an unrestricted Flash loop
    trial = bool(a.slug) and flash_contain.applies(a.slug)
    if trial:
        limit = flash_contain.trial_limit(a.stage, limit, (SAFE.get("limits") or {}).get("repairs"))
    enforce = enforce or trial
    if trial:                                 # 2026-12-22: tighter per-kind caps on a trial post (facts: 10 calls)
        cap = (flash_contain.config().get("kind_limits") or {}).get(kind)
        if cap:
            limit = min(limit or cap, cap)
    if enforce and limit:
        a.max_turns = min(a.max_turns or limit, limit)
    brief = Path(a.brief_file or a.prompt_file or "/dev/stdin").read_text()
    if trial:
        refused = flash_contain.admit(a.slug, a.stage, brief)
        if refused:
            print(refused)
            sys.exit(1)
    system = SYSTEM.format(root=ROOT, role=role_text(a.role))
    ctx = context_pack(a.slug, a.stage, a.role)
    if trial and set(stage_kinds(a.stage)) == {"facts"} and not CORRECTIVE.search(a.stage):
        from trial_start import leads
        ctx += leads(a.slug, brief)
    route = worker_route()
    if route.get("provider") == "claude":
        run_claude_stage(a, brief, ctx, route)
    messages = [opening(a.stage, ctx, brief)]
    used = {"input": 0, "output": 0, "cache_read": 0}
    thinking, tools_run, think_calls, pointers = 0, 0, 0, 0
    report, status, turns, nudged = "", "failed", 0, 0
    compacted, trims, handovers, seg_calls, need_handover = 0, 0, 0, 0, False
    initial_think = think = reason_for_stage(a.stage, trial)
    seen = {}             # (tool, input) → times asked: a worker stuck on one call is told so, then stopped as stuck
    results_by_key = {}   # (tool, input, output) → the tool_result block holding it (for the re-read pointer)
    trail = []            # every call, short: the stage row keeps the most repeated and the last few (why a stage stalled)
    touched = []
    gate_runs, gates_sent_back = {}, set()   # gate → failing audits in a row in this stage (E-106 loop guard)
    watch_cover = a.slug and CORRECTIVE.search(a.stage) and "cover" in a.stage.lower()
    if watch_cover:
        last_cover, idle_cover = cover_state(a.slug), 0
    last_batch = repeated = None
    start_attempts = REQUEST_ATTEMPTS[0]
    idle, over_limit = 0, False              # calls with no new file and no new call · past the kind's observed limit
    fails = collections.deque(maxlen=5)      # the last failing results: the same failure 3 times in 5 is a loop, not progress
    exit_code = 1

    def on_term(signum, _frame):                 # the planner's timeout or a cancelled run still leaves its stage row (E-106)
        raise SystemExit(f"stopped by signal {signum}")
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, on_term)

    def count(r):
        nonlocal thinking
        u = r.get("usage") or {}
        used["input"] += int(u.get("input_tokens") or 0)
        used["output"] += int(u.get("output_tokens") or 0)
        used["cache_read"] += int(u.get("cache_read_input_tokens") or 0)
        thinking += sum(len(b.get("thinking") or "") for b in r.get("content") or [] if b.get("type") == "thinking")

    try:
        while not a.max_turns or turns < a.max_turns:
            if seg_calls >= HANDOVER_CALLS or need_handover:
                # a fresh context for the same stage (E-106): one call for the note, then the pack + brief + note, nothing else
                last = messages[-1]
                if isinstance(last["content"], str):
                    last["content"] = [{"type": "text", "text": last["content"]}]
                last["content"].append({"type": "text", "text": HANDOVER_ASK})
                r = call(messages, system, trial=trial, think=False)
                turns += 1
                count(r)
                handovers += 1
                ctx = context_pack(a.slug, a.stage, a.role)
                messages = [opening(a.stage, ctx, brief, handover_note(r, touched, trail, handovers))]
                results_by_key.clear()
                seg_calls, need_handover, think = 0, False, initial_think
                continue
            if size(messages) > CONTEXT_CHARS:      # one rare, deep trim: every cut re-sends the tail uncached
                before = size(messages)
                after = trim(messages)
                trims += 1
                compacted += max(0, before - after)
                need_handover = after > CONTEXT_CHARS * 0.6     # the floor is too high to trim: hand over on the next round
            if turns >= emergency:
                files = ", ".join(dict.fromkeys(f for f in touched if f)) or "none"
                report = (f"BLOCKED: stage {a.stage} reached the {emergency}-call emergency stop. Files changed: {files}. Re-plan the "
                          "rest as smaller stages from what is on disk; do not re-run this brief.")
                break
            if limit and turns == limit and not over_limit:
                over_limit = True
                print(f"[flash {a.stage}: past the {kind} safeguard of {limit} calls (observed, not stopped)]", file=sys.stderr)
            r = call(messages, system, trial=trial, think=think)
            turns += 1
            seg_calls += 1
            think_calls += think
            count(r)
            content = r.get("content") or []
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
            signature = tool_round(calls) if trial else None
            if signature and signature == repeated:
                report = f"BLOCKED: {a.stage} repeated an unchanged tool round twice. Third execution skipped."
                break
            raw_outputs = []
            tools_run += len(calls)
            progress = False
            audits = []
            reads = {}
            for b in calls:
                inp = b.get("input") or {}
                # Only share identical reads within one batch. Shell commands can mutate files.
                if trial and b["name"] in ("read", "grep"):
                    key = tool_round([b])
                    if key not in reads:
                        reads[key] = run_tool(b["name"], inp)
                    else:
                        tools_run -= 1
                    out = reads[key]
                else:
                    reads.clear()
                    out = run_tool(b["name"], inp)
                raw_outputs.append(out)
                trail.append(f"{b['name']}: {str(inp.get('command') or inp.get('path') or inp.get('pattern') or '')[:70]}")
                if b["name"] in ("write", "edit") and not out.startswith("edit failed"):
                    touched.append(str(inp.get("path", "")))
                    results_by_key.clear()          # files changed: earlier reads may be stale
                if b["name"] == "bash":
                    g = failing_gates(out)
                    if g is not None:
                        audits.append(g)
                failed = failed or out.startswith(("edit failed", "error:", "timed out")) or \
                    bool(re.match(r"exit [1-9]", out) and re.search(r"Traceback|Error|FAIL", out))
                ask = (b["name"], json.dumps(inp, sort_keys=True))
                seen[ask] = seen.get(ask, 0) + 1
                progress = progress or seen[ask] == 1 or (b["name"] in ("write", "edit") and not out.startswith("edit failed"))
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
                bad = out.startswith(("edit failed", "error:", "timed out", "refused:")) or \
                    bool(re.match(r"exit [1-9]", out) and re.search(r"Traceback|Error|FAIL|✗", out))
                if bad:
                    sig = re.sub(r"\d+", "#", out[:160])
                    fails.append(sig)
                    if fails.count(sig) >= 3 and not stuck:
                        stuck = f"the same failure 3 times: {out[:90]!r}"
            if trial:
                batch = (signature, raw_outputs) if signature else None
                repeated = signature if batch and batch == last_batch else None
                if repeated:
                    # Allow one change of direction before another identical shell round.
                    results.append({"type": "text", "text": "Unchanged repeated round. Use the results above, "
                                    "change approach or finish now. Do not poll."})
                last_batch = batch
            messages.append({"role": "user", "content": results})
            if audits:          # the gate loop guard (E-106): 646 calls on one fix stage on 2026-12-16 chased the same gates
                failing = set().union(*audits)
                gate_runs = {g: gate_runs.get(g, 0) + 1 for g in failing}
                back = sorted(g for g, n in gate_runs.items() if n >= GATE_ROUNDS and g not in gates_sent_back)
                if back:
                    gates_sent_back.update(back)
                    messages[-1]["content"].append({"type": "text", "text": (
                        f"These gates have failed {GATE_ROUNDS} audits in a row in this stage: {'; '.join(back)}. Stop working "
                        "on them: finish the other gates, then report them as 'SEND BACK: <gate> — what you tried, why it still "
                        "fails' so the planner re-plans them.")})
            if watch_cover:
                current = cover_state(a.slug)
                idle_cover = idle_cover + 1 if current == last_cover else 0
                last_cover = current
                if idle_cover >= 8:
                    stuck = "no new file content in the cover or carousel after 8 turns"
            idle = 0 if progress else idle + 1
            if idle >= idle_calls and not stuck:
                stuck = f"no new file and no new call for {idle} calls"
            if stuck:          # not a budget: the worker is going round in circles and more calls will not change that
                why = stuck if stuck.startswith(("no new file", "the same failure")) else f"it asked for the same thing 5 times ({stuck})"
                report = (f"BLOCKED: stage {a.stage} is stuck — {why}. The brief needs a different approach, not another run.")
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
        exit_code = 0 if status == "done" and not report.startswith("BLOCKED") else 1
    except BudgetStop as exc:
        files = ", ".join(dict.fromkeys(f for f in touched if f)) or "none"
        report = (f"BUDGET: {exc}. Stage {a.stage} stopped cleanly; files changed: {files}. Do not brief another Flash stage for "
                  "this work and do not do it yourself: finish with the engine (compose, repair, render, audit) or report what is left.")
        status, exit_code = "budget", 4
    except (urllib.error.URLError, RuntimeError, ConnectionError) as exc:
        code = getattr(exc, "code", None)
        if code == 402:
            report = ("BLOCKED: DeepSeek balance is empty (HTTP 402 Insufficient Balance). Top up DeepSeek, then resume; "
                      f"files changed so far: {', '.join(dict.fromkeys(f for f in touched if f)) or 'none'}.")
            try:                      # P0-B (2026-12-21): a trial post waits for the top-up; nobody does Flash's work instead
                import provider_ready
                if provider_ready.hold(a.slug):
                    provider_ready.wait(a.slug, f"DeepSeek HTTP 402 in stage {a.stage}")
                    report += (" The job is now waiting-provider (trial post): stop the run here; do not brief another stage and do "
                               "not do this work yourself or hand it to another model.")
            except Exception as exc2:  # noqa: BLE001
                print(f"provider_ready: {exc2}", file=sys.stderr)
        print(f"Flash relay unavailable: {exc}", file=sys.stderr)
        status, exit_code = ("no-balance" if code == 402 else "relay-down"), 2
    except SystemExit as exc:
        status, exit_code = "killed", 1
        report = report or f"BLOCKED: stage {a.stage} was stopped ({exc}). Files changed: " + \
            (", ".join(dict.fromkeys(f for f in touched if f)) or "none")
    finally:
        # always one row, even on a 402, a crash or the planner's timeout (2026-12-16: $1.62 of the day had no stage row)
        rolled = ""
        if guard:
            after = audit_fails(a.slug)
            if guard_verdict(guard[1], after, guard[2]):
                roll_back(a.slug, guard[0])
                new = sorted(set(after[2]) - set(guard[1][2]))
                rolled = f"{guard[1][0]}→{after[0]}" + (f" new mandatory: {', '.join(new)}" if new else "")
                report = (f"ROLLED BACK: stage {a.stage} left {after[0]} failing gates where it found {guard[1][0]}"
                          + (f" and broke mandatory gate(s) {', '.join(new)}" if new else "") + "; the last valid "
                          "version is restored (audit.txt included). Do not brief the same fix again: hand the listed gates to "
                          "the engine (repair.py) or report them. " + report)[:1500]
                status, exit_code = "rolled-back", 1
        report = report[-1500:] or "BLOCKED: no report"
        est = round(edition_budget.cost(used), 4)
        row = {"stage": a.stage, "slug": a.slug, "round": bucket and f"{bucket} {spent + 1}", "role": a.role, "status": status, "turns": turns, "tools": tools_run, **used, "est_usd": est,
               "requests_attempted": REQUEST_ATTEMPTS[0] - start_attempts, "thinking_chars": thinking, "pack_chars": len(ctx), "compacted_chars": compacted, "think_calls": think_calls,
               "pointers": pointers, "trims": trims, "handovers": handovers, "sent_back": sorted(gates_sent_back),
               "repeats": [f"{n}× {c}" for c, n in collections.Counter(trail).most_common(5) if n > 1], "last_calls": trail[-6:],
               "blocked": report.startswith(("BLOCKED", "ROLLED")), "rolled_back": rolled, "kind": kind, "limit": limit, "over_limit": over_limit or bool(limit and turns > limit),
               "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        log = Path(os.environ.get("RM_FLASH_LOG") or Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "flash-stages.jsonl")
        try:
            with log.open("a") as f:
                f.write(json.dumps(row) + "\n")
        except OSError as exc:
            print(f"(stage row not written: {exc})", file=sys.stderr)
        if a.out:
            Path(a.out).write_text(report)
        print(report)
        print(f"[flash {a.stage}: {turns} calls · {used['input'] + used['cache_read']:,} in ({used['cache_read']:,} cached) · "
              f"{used['output']:,} out · ${est:.3f}" + (f" · {handovers} hand-over(s)" if handovers else "") + "]")
        if turns > 120 or est > 0.15:
            print(f"[flash {a.stage}: long stage ({turns} calls, ${est:.3f}) — split it next time]")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
