#!/usr/bin/env python3
"""engine/claude_stream.py <messages.json> [claude args …] — one Claude Code process, a fixed list of user messages, no tools.

Why (2026-12-22, ChatGPT's audit of PR 433: "one invocation does not guarantee one model inference"): the Sonnet review opened every
picture with the Read tool, so one invocation was several model requests, and its "read the facts only after your reading" order was
only a sentence in the prompt. Here the pictures travel inside the message (no Read turn) and message 2 is written to the process
only after message 1 has been answered: the reviewer cannot see the facts before its blind reading exists.

messages.json: [{"text": "…", "images": [{"label": "Slide 1", "path": "/abs/01.png"}]}, …], and per message optionally "fresh" / "reading"
               (a conversation of its own that is handed the answer before it, engine/small_review.py)
stdout: one JSON object in the shape of `claude -p --output-format json` (result, usage, modelUsage, num_turns, total_cost_usd,
is_error), so engine/claude_run.sh and engine/claude_cost.py read it unchanged, plus
  results    the reply to each message, in order (result = the last one)
  requests   how many model requests were really made (distinct assistant message ids)
Exit code: claude's own; an error reply stops the list (the next message is never sent).
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

MEDIA = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def user_message(msg):
    content = []
    for im in msg.get("images") or []:
        p = Path(im["path"])
        if im.get("label"):
            content.append({"type": "text", "text": im["label"]})
        content.append({"type": "image", "source": {"type": "base64", "media_type": MEDIA[p.suffix.lower()],
                                                    "data": base64.b64encode(p.read_bytes()).decode()}})
    content.append({"type": "text", "text": msg["text"]})
    return {"type": "user", "message": {"role": "user", "content": content}}


def converse(messages, args, binary="claude"):
    """→ (combined reply, exit code). A message marked "fresh" starts a new conversation, which does not read the pictures of the one
    before again; one marked "reading" carries that conversation's last answer at its end (engine/small_review.py)."""
    for m in messages:
        user_message(m)                          # a missing picture fails before any call
    groups = []
    for m in messages:
        if not groups or m.get("fresh"):
            groups.append([])
        groups[-1].append(m)
    whole, rc = None, 0
    for group in groups:
        if whole and group[0].get("reading"):
            group = [{**group[0], "text": group[0]["text"] + "\n\n=== YOUR BLIND READING ===\n" + whole["result"]}, *group[1:]]
        reply, rc = conversation(group, args, binary)
        whole = joined(whole, reply) if whole else reply
        if rc or whole["is_error"]:
            break
    return whole, rc


def added(a, b):
    """two usage blocks as one: numbers added, blocks inside them the same way, anything else as the later one says"""
    out = dict(a or {})
    for k, v in (b or {}).items():
        old = out.get(k)
        number = isinstance(v, (int, float)) and not isinstance(v, bool)
        if k in ("contextWindow", "maxOutputTokens"):
            out[k] = v
        elif number and isinstance(old, (int, float)):
            out[k] = old + v
        else:
            out[k] = added(old, v) if isinstance(v, dict) and isinstance(old, dict) else v
    return out


def joined(a, b):
    """the replies of two conversations as one, every token of both in it once"""
    return {**a, **b, "results": a["results"] + b["results"], "requests": a["requests"] + b["requests"], "num_turns": a["num_turns"] + b["num_turns"],
            "usage": added(a.get("usage"), b.get("usage")), "modelUsage": added(a.get("modelUsage"), b.get("modelUsage")),
            "total_cost_usd": (a.get("total_cost_usd") or 0) + (b.get("total_cost_usd") or 0)}


def conversation(messages, args, binary):
    payloads = [json.dumps(user_message(m), ensure_ascii=False) for m in messages]      # a missing picture fails before any call
    proc = subprocess.Popen([binary, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", *args],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    ids, results, last, turns = set(), [], {}, 0
    try:
        for payload in payloads:
            proc.stdin.write(payload + "\n")
            proc.stdin.flush()
            got = None
            for line in proc.stdout:
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if ev.get("type") == "assistant":
                    ids.add((ev.get("message") or {}).get("id"))
                elif ev.get("type") == "result":
                    got = ev
                    break
            if got is None:                      # the process ended without an answer
                break
            last, turns = got, turns + int(got.get("num_turns") or 0)
            results.append(got.get("result") or "")
            if got.get("is_error"):
                break
    except BrokenPipeError:
        pass
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
    rc = proc.wait()
    done = len(results) == len(payloads) and not last.get("is_error")
    reply = {**last, "result": results[-1] if results else "", "results": results, "requests": len(ids - {None}), "num_turns": turns,
             "is_error": not done}
    return reply, rc if rc or done else 1


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    reply, rc = converse(json.loads(Path(argv[1]).read_text()), argv[2:])
    print(json.dumps(reply, ensure_ascii=False))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
