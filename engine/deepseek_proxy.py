#!/usr/bin/env python3
"""engine/deepseek_proxy.py <port> <usage.json> — a local relay for the DeepSeek Flash coordinator (editor 2026-12-09: "Flash does the
build and keep Claude only for words").

Claude Code runs as the coordinator with ANTHROPIC_BASE_URL=http://127.0.0.1:<port>; this relay forwards to DeepSeek's
Anthropic-compatible API (studio/model-routing.json `primary.base_url`) and adds the key itself, so the coordinator, its Bash and
anything a news article could talk it into never see DEEPSEEK_API_KEY (the same reason the role server holds the other keys).
It also adds up the tokens of every reply (streamed or not) into <usage.json>: {requests, input, output, cache_read, cache_write,
failed: {status: count}}. requests = every one sent; failed = those among them that came back as an error or not at all (E-616).
The post budget (editor 2026-12-18, engine/post_budget.py): when enforcement is enabled and SLUG set, every request is checked before it is sent: the post's
spend in earlier runs (billed) + this run's (calibrated) + a reservation for every request in flight + this request's conservative
estimate. Past the ceiling, or an optional request (header x-rm-essential: 0) past the essential mark, the relay answers HTTP 402
{"error": {"type": "budget_exhausted"}} without calling DeepSeek, so no worker or prompt can spend past the post's budget.
"""
import json
import os
import sys
import threading
import edition_budget
import post_budget
import spend_guard
import urllib.parse
from http.client import HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTE = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]
TARGET = urllib.parse.urlparse(ROUTE.get("base_url", "https://api.deepseek.com/anthropic"))
KEY = os.environ.pop("DEEPSEEK_API_KEY", "").strip()
PRICE = ROUTE.get("price_per_m") or {"input": 0.20, "cache_read": 0.02, "output": 0.30}
LOCK = threading.Lock()
USAGE = {"requests": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "model": ROUTE["model"]}
SLUG = os.environ.get("SLUG", "")
PAST = post_budget.past(SLUG) if SLUG else 0.0          # finished runs of this post (first build, picks, revisions, retries)
RESERVED = [0.0]                                         # requests in flight (the relay is threaded)
HOP = {"host", "connection", "keep-alive", "transfer-encoding", "content-length", "authorization", "x-api-key", "accept-encoding"}


def spent():
    """estimated USD so far (uncached input + cached input + output at the routing file's per-million prices)"""
    return edition_budget.cost(USAGE)


ONE = threading.local()                                  # what the request on this thread was billed for (engine/spend_guard.py)


def add(usage):
    if not isinstance(usage, dict):
        return
    ONE.got = [*getattr(ONE, "got", []), usage]
    with LOCK:
        USAGE["input"] += int(usage.get("input_tokens") or 0)
        USAGE["output"] += int(usage.get("output_tokens") or 0)
        USAGE["cache_read"] += int(usage.get("cache_read_input_tokens") or 0)
        USAGE["cache_write"] += int(usage.get("cache_creation_input_tokens") or 0)
        USAGE["est_usd"] = round(spent(), 4)
        OUT.write_text(json.dumps(USAGE) + "\n")


def failed(why):
    """a request the provider answered with an error, or not at all: counted beside the billed tokens, never as one of them"""
    with LOCK:
        USAGE.setdefault("failed", {})
        USAGE["failed"][str(why)] = USAGE["failed"].get(str(why), 0) + 1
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

    def _refuse(self, why):
        data = json.dumps({"type": "error", "error": {"type": "budget_exhausted", "message": why}}).encode()
        self.send_response(402)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _relay(self):
        body = self.rfile.read(int(self.headers.get("content-length") or 0))
        hold, held, ONE.got, ONE.status = 0.0, None, [], None
        if self.command == "POST" and self.path.split("?")[0].endswith("/messages"):
            max_tokens = 0
            try:                                   # every model alias Claude Code sends becomes the routed Flash model
                j = json.loads(body)
                j["model"] = ROUTE["model"]
                max_tokens = int(j.get("max_tokens") or 0)
                body = json.dumps(j).encode()
            except ValueError:
                pass
            if SLUG:                               # the post budget (editor 2026-12-18)
                est = post_budget.request_estimate(len(body), max_tokens)
                essential = self.headers.get("x-rm-essential", "1") != "0"
                with LOCK:
                    spent = PAST + post_budget.calibrated(USAGE) + RESERVED[0]
                    cfg = post_budget.config()
                    if SLUG.startswith("bench-"):
                        cfg["enforce"] = True
                        if SLUG.startswith("bench-morning-"):
                            cfg["ceiling"] = 0.05
                    USAGE["budget_tier"] = post_budget.tier(spent, cfg)
                    ok, why = post_budget.decide(spent, est, essential, cfg)
                    if ok:
                        RESERVED[0] += est
                        hold = est
                if not ok:
                    USAGE["refused"] = USAGE.get("refused", 0) + 1
                    OUT.write_text(json.dumps(USAGE) + "\n")
                    return self._refuse(why)
            try:                                   # a guarded trial: this request's whole price is approved first; a token is at least one byte
                most = len(body) + spend_guard.EXTRA
                held = spend_guard.hold("deepseek", post_budget.request_estimate(3.5 * most, max_tokens), most + max_tokens, 11)
            except spend_guard.Stop as exc:
                with LOCK:
                    RESERVED[0] = max(0.0, RESERVED[0] - hold)
                return self._refuse(str(exc))
            with LOCK:
                USAGE["requests"] += 1               # written when it leaves: one that ends in a server error was never in the receipts
                OUT.write_text(json.dumps(USAGE) + "\n")
        try:
            self._forward(body)
        except OSError as e:                          # no answer at all: a cut line or a time-out
            failed(type(e).__name__)
            raise
        finally:
            if held and (ONE.got or (ONE.status or 0) >= 400):          # no answer: it stays in the book at its full price
                mine = {k: sum(int(u.get(n) or 0) for u in ONE.got) for k, n in (("input", "input_tokens"), ("output", "output_tokens"),
                        ("cache_read", "cache_read_input_tokens"), ("cache_write", "cache_creation_input_tokens"))}
                spend_guard.settle(held, post_budget.calibrated(mine), sum(mine.values()))
            if hold:
                with LOCK:
                    RESERVED[0] = max(0.0, RESERVED[0] - hold)

    def _forward(self, body):
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP and k.lower() != "x-rm-essential"}
        headers.update({"x-api-key": KEY, "authorization": f"Bearer {KEY}", "content-length": str(len(body))})
        conn = HTTPSConnection(TARGET.hostname, TARGET.port or 443, timeout=600)
        conn.request(self.command, TARGET.path.rstrip("/") + self.path, body=body, headers=headers)
        r = conn.getresponse()
        ONE.status = r.status
        if r.status >= 400:
            failed(r.status)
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
