#!/usr/bin/env python3
"""engine/test_flash_agent.py — the lean Flash stage worker against a fake Anthropic-format relay (no key, no spend)."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Fake(BaseHTTPRequestHandler):
    calls = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Fake.calls.append(body)
        if len(Fake.calls) == 1:
            out = {"content": [{"type": "tool_use", "id": "t1", "name": "bash", "input": {"command": "echo flash-ok"}}],
                   "stop_reason": "tool_use", "usage": {"input_tokens": 900, "cache_read_input_tokens": 0, "output_tokens": 20}}
        else:
            out = {"content": [{"type": "text", "text": "DONE · nothing written · echo ran"}], "stop_reason": "end_turn",
                   "usage": {"input_tokens": 60, "cache_read_input_tokens": 900, "output_tokens": 12}}
        data = json.dumps(out).encode()
        self.send_response(200); self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)

    def log_message(self, *a):
        pass


class FlashAgentTests(unittest.TestCase):
    def test_tool_loop_report_and_log(self):
        server = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as tmp:
            brief, log = Path(tmp, "brief.md"), Path(tmp, "stages.jsonl")
            brief.write_text("Run echo and report.")
            env = dict(os.environ, RM_FLASH_RELAY=f"http://127.0.0.1:{server.server_port}", RM_FLASH_LOG=str(log))
            r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--stage", "t", "--role", "spacer",
                                "--brief-file", str(brief)], env=env, capture_output=True, text=True, timeout=60)
        server.shutdown()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("DONE", r.stdout)
        second = Fake.calls[1]["messages"]
        self.assertEqual(Fake.calls[0]["messages"], second[:1])            # append-only: the cached prefix is resent unchanged
        self.assertIn("flash-ok", json.dumps(second[-1]))
        self.assertIn("spacer", json.dumps(Fake.calls[0]).lower())          # the role's playbook went in with the brief

    def test_trim_keeps_recent_results(self):
        sys.path.insert(0, str(ROOT / "engine"))
        import flash_agent
        msgs = [{"role": "user", "content": "brief"}]
        for i in range(30):
            msgs.append({"role": "assistant", "content": [{"type": "tool_use", "id": f"t{i}", "name": "bash", "input": {}}]})
            msgs.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": "x" * 2500}]})
        for i in range(30, 60):
            msgs.append({"role": "assistant", "content": [{"type": "tool_use", "id": f"t{i}", "name": "bash", "input": {}}]})
            msgs.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": "x" * 2500}]})
        flash_agent.trim(msgs)
        self.assertLessEqual(flash_agent.size(msgs), flash_agent.TRIM_TO)
        self.assertEqual(msgs[-1]["content"][0]["content"], "x" * 2500)
        self.assertEqual(msgs[-19]["content"][0]["content"], "x" * 2500)          # the last 10 results stay whole
        self.assertTrue(msgs[2]["content"][0]["content"].startswith("x" * 160))   # an old one keeps its head
        before = json.dumps(msgs)
        flash_agent.trim(msgs)
        self.assertEqual(json.dumps(msgs), before)                                # under the line: no second cut, cache intact


class RepeatTests(unittest.TestCase):
    def test_repeated_call_gets_pointer_then_stops_as_stuck(self):
        bodies = []

        class Loop(BaseHTTPRequestHandler):
            def do_POST(self):
                bodies.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
                out = {"content": [{"type": "tool_use", "id": "t", "name": "bash", "input": {"command": "echo same"}}],
                       "stop_reason": "tool_use", "usage": {"input_tokens": 50, "output_tokens": 5}}
                data = json.dumps(out).encode()
                self.send_response(200); self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)

            def log_message(self, *a):
                pass
        srv = HTTPServer(("127.0.0.1", 0), Loop)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as t:
            brief = Path(t) / "b.md"; brief.write_text("go")
            r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--brief-file", str(brief)], capture_output=True,
                               text=True, env={**os.environ, "RM_FLASH_RELAY": f"http://127.0.0.1:{srv.server_port}", "RM_FLASH_LOG": str(Path(t) / "l.jsonl")})
        srv.shutdown()
        self.assertEqual(r.returncode, 1)
        self.assertIn("stuck", r.stdout)
        self.assertEqual(len(bodies), 5)                          # no budget cut it short: the loop guard did, at 5 asks
        last = json.dumps(bodies[2]["messages"][-1])
        self.assertIn("Same result as your earlier identical call", last)   # the re-read came back as a pointer
        self.assertNotIn("same\\n", last)
        self.assertNotIn("thinking", json.dumps(bodies[1]["messages"][1]))  # old reasoning is never replayed
        self.assertEqual(bodies[0].get("thinking", {}).get("type"), "enabled")
        self.assertEqual(bodies[1].get("thinking", {}).get("type"), "disabled")


class Cut(BaseHTTPRequestHandler):
    calls = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Cut.calls.append(body)
        out = ({"content": [{"type": "text", "text": "writing"}], "stop_reason": "max_tokens", "usage": {}} if len(Cut.calls) == 1
               else {"content": [{"type": "text", "text": "DONE · in pieces"}], "stop_reason": "end_turn", "usage": {}})
        data = json.dumps(out).encode()
        self.send_response(200); self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)

    def log_message(self, *a):
        pass


class CutReplyTests(unittest.TestCase):
    def test_cut_reply_is_retried_in_pieces(self):
        server = HTTPServer(("127.0.0.1", 0), Cut)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "b.md").write_text("Write the slides.")
            env = dict(os.environ, RM_FLASH_RELAY=f"http://127.0.0.1:{server.server_port}", RM_FLASH_LOG=str(Path(tmp, "l")))
            r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--brief-file", str(Path(tmp, "b.md"))],
                               env=env, capture_output=True, text=True, timeout=60)
        server.shutdown()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("smaller pieces", json.dumps(Cut.calls[1]["messages"][-1]))


class PackTests(unittest.TestCase):
    """E-096: the context pack goes at the top of the first message, and the stage row records calls, tools and spend"""
    def test_pack_in_brief_and_stage_row(self):
        Fake.calls = []
        server = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as tmp:
            brief, log = Path(tmp, "brief.md"), Path(tmp, "stages.jsonl")
            brief.write_text("Fix slide 2.")
            env = dict(os.environ, RM_FLASH_RELAY=f"http://127.0.0.1:{server.server_port}", RM_FLASH_LOG=str(log))
            car = sorted((ROOT / "studio/carousels").glob("*/carousel.json"))[-1].parent.name
            r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--stage", "t", "--slug", car,
                                "--brief-file", str(brief)], env=env, capture_output=True, text=True, timeout=60)
            row = json.loads(log.read_text().splitlines()[-1])
        server.shutdown()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        first = Fake.calls[0]["messages"][0]["content"]
        self.assertIn(f"Context pack · {car}", first)
        self.assertLess(first.index("Context pack"), first.index("Fix slide 2."))
        self.assertLess(len(first), 6000)
        self.assertEqual((row["turns"], row["tools"]), (2, 1))
        self.assertGreater(row["pack_chars"], 0)
        self.assertIn("est_usd", row)

    def test_pack_unknown_slug_is_empty(self):
        sys.path.insert(0, str(ROOT / "engine"))
        from flash_pack import pack
        self.assertEqual(pack("no-such-post-xyz"), "")


class Strict(BaseHTTPRequestHandler):
    """mimics the API rule behind E-103: thinking enabled + an assistant turn in the history without its thinking block = 400"""
    calls = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Strict.calls.append(body)
        stripped = any(m["role"] == "assistant" and not any(b.get("type") == "thinking" for b in m["content"])
                       for m in body["messages"])
        if body.get("thinking", {}).get("type") == "enabled" and stripped:
            data = b'{"error":{"type":"invalid_request_error","message":"thinking block missing"}}'
            self.send_response(400); self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)
            return
        n = len(Strict.calls)
        if n == 1:
            out = {"content": [{"type": "thinking", "thinking": "plan"},
                               {"type": "tool_use", "id": "a", "name": "bash", "input": {"command": "echo Error boom; exit 1"}}]}
        elif n == 2:
            out = {"content": [{"type": "tool_use", "id": "b", "name": "bash", "input": {"command": "echo fixed"}}]}
        else:
            out = {"content": [{"type": "text", "text": "DONE · fixed after a failure"}]}
        out.update({"stop_reason": "end_turn", "usage": {}})
        data = json.dumps(out).encode()
        self.send_response(200); self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)

    def log_message(self, *a):
        pass


class FailureMidLoopTests(unittest.TestCase):
    def test_a_failed_tool_never_turns_reasoning_back_on(self):
        server = HTTPServer(("127.0.0.1", 0), Strict)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "b.md").write_text("Run it, fix it.")
            env = dict(os.environ, RM_FLASH_RELAY=f"http://127.0.0.1:{server.server_port}", RM_FLASH_LOG=str(Path(tmp, "l")))
            r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--brief-file", str(Path(tmp, "b.md"))],
                               env=env, capture_output=True, text=True, timeout=60)
        server.shutdown()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("DONE", r.stdout)
        self.assertEqual(len(Strict.calls), 3)                                     # no 400 retries
        self.assertEqual(Strict.calls[0]["thinking"]["type"], "enabled")
        self.assertTrue(all(c["thinking"]["type"] == "disabled" for c in Strict.calls[1:]))
        self.assertIn("That step failed", json.dumps(Strict.calls[1]["messages"][-1]))


if __name__ == "__main__":
    unittest.main()
