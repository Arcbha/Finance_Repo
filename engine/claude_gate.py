#!/usr/bin/env python3
"""engine/claude_gate.py <port file> — in a guarded trial, every request Claude Code makes is approved one by one before it leaves (E-672).

One launch of Claude Code is not one request: when an answer is cut off at its length it asks again, up to three times, each time with everything said so
far; it also repeats a failed request and tries other models. None of that can be priced from outside. So for a guarded trial engine/claude_run.sh
points it at this relay on the same machine (ANTHROPIC_BASE_URL). Each request is measured as it stands: a text token is at least one byte, a picture
is \u2308w/28\u2309 \u00d7 \u2308h/28\u2309 tokens and never over 4,784 (Anthropic's vision page, read 31 December 2026), and the answer is bounded by max_tokens, which is lowered to
what the post has left. What does not fit is answered here with an error and never sent. Counting a byte as a token is about three times too much for
plain words: a last reading of some 20,000 tokens was refused with 26,978 left (E-720). Only where the trial's limits say "count": true, a request that
would be refused is first counted by the provider (/v1/messages/count_tokens, free of charge); its count is called an estimate there, so 5% and EXTRA are added. The login passes through unread and is never written down.
Only /v1/messages is passed on.
"""
import base64
import json
import math
import sys
from datetime import datetime
from http.client import HTTPException, HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

import spend_guard

def upstream():
    return HTTPSConnection("api.anthropic.com", 443, timeout=300)


OUT, LEAST = 32_000, 6_000          # the longest answer asked for, and the shortest worth asking for (the longest of the four trials: 14,108)
PICTURE = 4_784
HOP = {"host", "connection", "keep-alive", "transfer-encoding", "content-length", "accept-encoding", "expect"}


def picture(block):
    try:
        from PIL import Image
        w, h = Image.open(BytesIO(base64.b64decode(block["source"]["data"]))).size
        return min(PICTURE, math.ceil(w / 28) * math.ceil(h / 28))
    except Exception:  # noqa: BLE001: unreadable here, so it counts at the most any picture can
        return PICTURE


def most_in(body):
    """the most input tokens this request can be"""
    pictures = 0

    def bare(x):
        nonlocal pictures
        if isinstance(x, dict):
            if x.get("type") in ("image", "document"):
                if x["type"] == "document" or (x.get("source") or {}).get("type") != "base64":
                    raise spend_guard.Stop("Not sent, claude: it carries something whose size can't be measured here")
                pictures += picture(x)
                return {"type": "image"}
            return {k: bare(v) for k, v in x.items()}
        return [bare(v) for v in x] if isinstance(x, list) else x
    text = json.dumps(bare({k: v for k, v in body.items() if k != "metadata"}), ensure_ascii=False)
    return len(text.encode()) + pictures + spend_guard.EXTRA


def counted(body, headers, most):
    """the provider's own count with its margin, never more than `most`; `most` itself when it gives none"""
    ask = {k: body[k] for k in ("model", "messages", "system", "tools", "tool_choice", "thinking") if k in body}
    conn = upstream()
    try:
        data = json.dumps(ask, ensure_ascii=False).encode()
        conn.request("POST", "/v1/messages/count_tokens", body=data, headers={**{k: v for k, v in headers.items() if k.lower() not in HOP}, "content-length": str(len(data))})
        r = conn.getresponse()
        n = json.loads(r.read()).get("input_tokens") if r.status == 200 else None
        return min(most, math.ceil(n * 1.05) + spend_guard.EXTRA) if isinstance(n, int) and not isinstance(n, bool) and n > 0 else most
    except (OSError, ValueError, AttributeError, HTTPException):
        return most
    finally:
        conn.close()


def approve(body, headers=None):
    """→ (id, body with an answer length that fits), or Stop"""
    if any("type" in t and t["type"] not in ("custom", None) for t in body.get("tools") or []):
        raise spend_guard.Stop("Not sent, claude: a tool that runs on the provider's side can't be priced beforehand")
    most, left = most_in(body), spend_guard.left()
    asked = min(int(body.get("max_tokens") or OUT), OUT)
    if headers is not None and left - most < min(LEAST, asked) and spend_guard.limits().get("count") is True:
        most = counted(body, headers, most)
    room = left - most
    out = min(asked, room)
    if out < min(LEAST, asked):
        out = asked                                     # refused below, with the numbers in the book
    think = body.get("thinking") or {}
    if think.get("type") == "enabled" and int(think.get("budget_tokens") or 0) >= out:
        body = {**body, "thinking": {**think, "budget_tokens": max(1024, out - 2048)}}
    return spend_guard.hold("claude", tokens=most + out, minutes=spend_guard.RUN + 1), {**body, "max_tokens": out}


def total(seen):
    """the tokens the provider reported, or None when the answer never ended"""
    return sum(seen.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")) if seen.get("ended") else None


def note(seen, event):
    kind = event.get("type")
    use = (event.get("message") or {}).get("usage") if kind == "message_start" else event.get("usage") if kind in ("message_delta", "message") else None
    for k, v in (use or {}).items():
        if isinstance(v, int):
            seen[k] = max(seen.get(k) or 0, v)          # each report is the count so far
    if kind in ("message_stop", "message"):
        seen["ended"] = True


class Gate(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def say(self, code, why):
        data = json.dumps({"type": "error", "error": {"type": "invalid_request_error", "message": why}}).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def do_GET(self):
        self.say(404, "only messages pass here")
    do_HEAD = do_GET

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        if self.path.split("?")[0] != "/v1/messages":
            return self.say(404, "only messages pass here")
        try:
            key, body = approve(json.loads(raw), self.headers)
        except spend_guard.Stop as exc:
            print(exc, file=sys.stderr, flush=True)
            return self.say(400, str(exc))
        except (ValueError, TypeError, AttributeError):
            return self.say(400, "this request can't be read, so it is not sent")
        self.passed(json.dumps(body, ensure_ascii=False).encode(), key)

    def passed(self, data, key):
        seen, open_ = {}, True

        def close():                                    # before its last words go on: Claude Code may leave, and this relay with it, right after them
            nonlocal open_
            if open_ and (n := total(seen)) is not None:
                open_ = False                           # an answer that never ended is never closed: it stays in the book at its full price
                spend_guard.settle(key, tokens=n)
        lim = spend_guard.limits()
        conn = upstream()
        try:
            conn.request("POST", self.path, body=data, headers={**{k: v for k, v in self.headers.items() if k.lower() not in HOP}, "content-length": str(len(data))})
            r = conn.getresponse()
            if r.status >= 400:
                seen["ended"] = r.status < 500 or r.status in (503, 529)          # refused or full before any answer began: free. Anything else: not known
                close()
            self.send_response(r.status)
            for k, v in r.getheaders():
                if k.lower() not in HOP:
                    self.send_header(k, v)
            self.send_header("transfer-encoding", "chunked")
            self.end_headers()
            buf, plain = b"", "event-stream" not in (r.getheader("content-type") or "")
            while chunk := r.read1(65536):
                if spend_guard.now() > datetime.fromisoformat(lim["stop"]):
                    raise ConnectionError("paid work has ended")
                buf += chunk
                if not plain:
                    *lines, buf = buf.split(b"\n")
                    for line in lines:
                        if line.startswith(b"data:"):
                            try:
                                note(seen, json.loads(line[5:]))
                            except ValueError:
                                pass
                    close()
                self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                self.wfile.flush()
            if plain:
                try:
                    note(seen, json.loads(buf))
                except ValueError:
                    pass
                close()
            self.wfile.write(b"0\r\n\r\n")
        finally:
            conn.close()
            self.close_connection = True


def main(argv):
    server = ThreadingHTTPServer(("127.0.0.1", 0), Gate)
    f = Path(argv[0])
    f.with_suffix(".new").write_text(str(server.server_port))
    f.with_suffix(".new").replace(f)
    server.serve_forever()


if __name__ == "__main__":
    main(sys.argv[1:])
