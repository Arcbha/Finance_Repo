#!/usr/bin/env python3
"""engine/deepseek_proxy.py <port> <usage.json> — a local relay for the DeepSeek Flash coordinator (editor 2026-12-09: "Flash does the
build and keep Claude only for words").

Claude Code runs as the coordinator with ANTHROPIC_BASE_URL=http://127.0.0.1:<port>; this relay forwards to DeepSeek's
Anthropic-compatible API (studio/model-routing.json `primary.base_url`) and adds the key itself, so the coordinator, its Bash and
anything a news article could talk it into never see DEEPSEEK_API_KEY (the same reason the role server holds the other keys).
It also adds up the tokens of every reply (streamed or not) into <usage.json>: {requests, input, output, cache_read, cache_write}.
"""
import json
import os
import sys
import threading
import edition_budget
import urllib.parse
from http.client import HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTE = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]
TARGET = urllib.parse.urlparse(ROUTE.get("base_url", "https://api.deepseek.com/anthropic"))
KEY = os.environ.pop("DEEPSEEK_API_KEY", "").strip()
PRICE = ROUTE.get("price_per_m") or {"input": 0.20, "cache_read": 0.02, "output": 0.30}
# Ceilings in dollars only (editor 2026-12-15: the raw-token caps built nothing). The post ceiling covers every run of this post
# today (a resume continues the same allowance, it never buys a fresh one); the day ceiling covers all Flash work.
SLUG = os.getenv("SLUG", "")
FAMILY = edition_budget.family(SLUG, os.getenv("KIND", ""))
POST_CAP = float(os.environ.get("RM_FLASH_BUDGET_USD") or (edition_budget.post_cap(FAMILY) if FAMILY else ROUTE.get("budget_usd") or 0.60))
BEFORE_POST = edition_budget.spent_today(slug=SLUG) if SLUG else 0.0
BEFORE_DAY = edition_budget.spent_today()
BUDGET = max(0.0, POST_CAP - BEFORE_POST)
LOCK = threading.Lock()
USAGE = {"requests": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "model": ROUTE["model"]}
HOP = {"host", "connection", "keep-alive", "transfer-encoding", "content-length", "authorization", "x-api-key", "accept-encoding"}


def spent():
    """estimated USD so far (uncached input + cached input + output at the routing file's per-million prices)"""
    return edition_budget.cost(USAGE)


def add(usage):
    if not isinstance(usage, dict):
        return
    with LOCK:
        USAGE["input"] += int(usage.get("input_tokens") or 0)
        USAGE["output"] += int(usage.get("output_tokens") or 0)
        USAGE["cache_read"] += int(usage.get("cache_read_input_tokens") or 0)
        USAGE["cache_write"] += int(usage.get("cache_creation_input_tokens") or 0)
        USAGE["est_usd"] = round(spent(), 4)
        USAGE["post_left_usd"] = round(BUDGET - spent(), 4)
        OUT.write_text(json.dumps(USAGE) + "\n")


def scan(event):
    """usage sits in message_start.message.usage (input side) and message_delta.usage (output side), or a plain reply's usage"""
    if not isinstance(event, dict):
        return
    if event.get("type") == "message_start":
        add((event.get("message") or {}).get("usage"))
    elif event.get("type") == "message_delta":
        u = dict(event.get("usage") or {})
        u.pop("input_tokens", None)          # already counted at message_start
        add(u)
    elif event.get("type") == "message":
        add(event.get("usage"))


class Relay(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _relay(self):
        body = self.rfile.read(int(self.headers.get("content-length") or 0))
        if self.command == "POST" and self.path.split("?")[0].endswith("/messages"):
            try:                                   # every model alias Claude Code sends becomes the routed Flash model
                j = json.loads(body)
                j["model"] = ROUTE["model"]
                body = json.dumps(j).encode()
            except ValueError:
                pass
            with LOCK:
                day_over = BEFORE_DAY + spent() >= edition_budget.day_cap()
                over = day_over or spent() >= BUDGET
                if not over:
                    USAGE["requests"] += 1
            if over:
                OUT.with_suffix(".exhausted").write_text("day" if day_over else "post")
                why = (f"daily Flash ceiling reached: ${BEFORE_DAY + spent():.2f}/${edition_budget.day_cap():.2f} today — parked until tomorrow"
                       if day_over else f"post Flash ceiling reached: ${BEFORE_POST + spent():.2f}/${POST_CAP:.2f} — resumes next run")
                msg = json.dumps({"type": "error", "error": {"type": "budget_exceeded", "message": why}}).encode()
                self.send_response(402); self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(msg))); self.end_headers(); self.wfile.write(msg)
                return
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        headers.update({"x-api-key": KEY, "authorization": f"Bearer {KEY}", "content-length": str(len(body))})
        conn = HTTPSConnection(TARGET.hostname, TARGET.port or 443, timeout=600)
        conn.request(self.command, TARGET.path.rstrip("/") + self.path, body=body, headers=headers)
        r = conn.getresponse()
        self.send_response(r.status)
        # how much of the post's ceiling is gone (0-1): flash_agent.py switches its workers to ship mode past ship_mode_at
        self.send_header("x-rm-budget-used", f"{min(1.0, (BEFORE_POST + spent()) / POST_CAP) if POST_CAP else 0:.3f}")
        stream = "text/event-stream" in (r.getheader("content-type") or "")
        for k, v in r.getheaders():
            if k.lower() not in HOP:
                self.send_header(k, v)
        if stream:
            self.send_header("transfer-encoding", "chunked")
            self.end_headers()
            buf = b""
            while True:
                chunk = r.read1(65536) if hasattr(r, "read1") else r.read(4096)
                if not chunk:
                    break
                self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                self.wfile.flush()
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if line.startswith(b"data:"):
                        try:
                            scan(json.loads(line[5:].strip()))
                        except ValueError:
                            pass
            self.wfile.write(b"0\r\n\r\n")
        else:
            data = r.read()
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            try:
                scan(json.loads(data))
            except ValueError:
                pass
            self.wfile.write(data)
        conn.close()

    do_POST = do_GET = _relay


if __name__ == "__main__":
    if not KEY:
        sys.exit("DeepSeek is not configured (DEEPSEEK_API_KEY).")
    OUT = Path(sys.argv[2])
    OUT.write_text(json.dumps(USAGE) + "\n")
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Relay).serve_forever()
