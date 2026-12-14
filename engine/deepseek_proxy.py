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
BUDGET = float(os.environ.get("RM_FLASH_BUDGET_USD") or ROUTE.get("budget_usd") or 0.20)   # editor 2026-12-10: Flash was planned at $0.20 a post, runs cost $0.60-0.68
FAMILY = edition_budget.family(os.getenv("SLUG", ""), os.getenv("KIND", ""))
TOKEN_LIMIT = edition_budget.POLICY["runs"].get(FAMILY)
LOCK = threading.Lock()
USAGE = {"requests": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "model": ROUTE["model"]}
HOP = {"host", "connection", "keep-alive", "transfer-encoding", "content-length", "authorization", "x-api-key", "accept-encoding"}


def spent():
    """estimated USD so far (uncached input + cached input + output at the routing file's per-million prices)"""
    return (USAGE["input"] * PRICE["input"] + USAGE["cache_read"] * PRICE["cache_read"] + USAGE["output"] * PRICE["output"]) / 1e6


def add(usage):
    if not isinstance(usage, dict):
        return
    with LOCK:
        USAGE["input"] += int(usage.get("input_tokens") or 0)
        USAGE["output"] += int(usage.get("output_tokens") or 0)
        USAGE["cache_read"] += int(usage.get("cache_read_input_tokens") or 0)
        USAGE["cache_write"] += int(usage.get("cache_creation_input_tokens") or 0)
        USAGE["est_usd"] = round(spent(), 4)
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
                over = spent() >= BUDGET or (TOKEN_LIMIT and edition_budget.total(USAGE) >= TOKEN_LIMIT)
                if not over:
                    USAGE["requests"] += 1
            if over:                               # hard cap: the run's Flash budget is spent — workers exit 2, the Sol coordinator takes over
                msg = json.dumps({"type": "error", "error": {"type": "budget_exceeded", "message":
                                  f"Flash limit reached: ${spent():.3f}/${BUDGET:.2f}, {edition_budget.total(USAGE)}/{TOKEN_LIMIT} tokens"}}).encode()
                self.send_response(402); self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(msg))); self.end_headers(); self.wfile.write(msg)
                return
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        headers.update({"x-api-key": KEY, "authorization": f"Bearer {KEY}", "content-length": str(len(body))})
        conn = HTTPSConnection(TARGET.hostname, TARGET.port or 443, timeout=600)
        conn.request(self.command, TARGET.path.rstrip("/") + self.path, body=body, headers=headers)
        r = conn.getresponse()
        self.send_response(r.status)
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
