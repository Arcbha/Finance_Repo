#!/usr/bin/env python3
"""engine/test_flash_agent.py — the lean Flash stage worker against a fake Anthropic-format relay (no key, no spend)."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import unittest.mock
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["RM_WORKERS"] = "deepseek"      # these tests exercise the Flash loop (kept as the switch-back path); Haiku tests set "claude"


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
        after = flash_agent.trim(msgs)
        self.assertLessEqual(after, flash_agent.CONTEXT_CHARS * 0.6)              # deep enough: no forced hand-over
        self.assertEqual(msgs[-1]["content"][0]["content"], "x" * 2500)
        k = flash_agent.KEEP_RECENT
        self.assertEqual(msgs[-(2 * k - 1)]["content"][0]["content"], "x" * 2500)  # the last KEEP_RECENT results stay whole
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


def scripted(reply):
    """a fake relay whose reply is reply(n, body) for the n-th request (1-based); records every body"""
    bodies = []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["content-length"])))
            bodies.append(body)
            code, out = reply(len(bodies), body)
            data = json.dumps(out).encode()
            self.send_response(code); self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)

        def log_message(self, *a):
            pass
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, bodies


def run_agent(srv, brief="go", extra_env=None, args=()):
    with tempfile.TemporaryDirectory() as t:
        Path(t, "b.md").write_text(brief)
        env = {**os.environ, "RM_FLASH_RELAY": f"http://127.0.0.1:{srv.server_port}", "RM_FLASH_LOG": str(Path(t, "l.jsonl")),
               **(extra_env or {})}
        r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--stage", "s", "--slug", "", *args,
                            "--brief-file", str(Path(t, "b.md"))], env=env, capture_output=True, text=True, timeout=120)
        rows = [json.loads(l) for l in Path(t, "l.jsonl").read_text().splitlines()] if Path(t, "l.jsonl").is_file() else []
    srv.shutdown()
    return r, rows


def tool(n, command):
    return {"content": [{"type": "tool_use", "id": f"u{n}", "name": "bash", "input": {"command": command}}],
            "stop_reason": "tool_use", "usage": {"input_tokens": 100, "output_tokens": 10}}


def done(text="DONE · finished"):
    return {"content": [{"type": "text", "text": text}], "stop_reason": "end_turn", "usage": {"input_tokens": 10, "output_tokens": 5}}


class SafeguardTests(unittest.TestCase):
    """Phase 7 P0 (2026-12-19): emergency stop, idle stop, research kept apart from planning, observed kind limits"""
    def test_emergency_stop(self):
        srv, bodies = scripted(lambda n, body: (200, tool(n, f"echo step {n}")))
        r, rows = run_agent(srv, extra_env={"RM_FLASH_EMERGENCY": "12"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("emergency stop", r.stdout)
        self.assertEqual(len(bodies), 12)
        self.assertTrue(rows[-1]["blocked"])

    def test_idle_stop_before_the_repeat_guard(self):
        srv, bodies = scripted(lambda n, body: (200, tool(n, "echo a" if n % 2 else "echo b")))
        r, rows = run_agent(srv, extra_env={"RM_FLASH_IDLE": "4"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("no new file and no new call for 4 calls", r.stdout)
        self.assertEqual(len(bodies), 6)

    def test_research_and_planning_refused(self):
        srv, bodies = scripted(lambda n, body: (200, done()))
        r, _ = run_agent(srv, args=("--stage", "facts-plan"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("mixes research and planning", r.stdout)
        self.assertEqual(bodies, [])

    def test_kind_limit_is_observed_not_enforced(self):
        def reply(n, body):
            return 200, (done() if n > 18 else tool(n, f"echo pick {n}"))
        srv, bodies = scripted(reply)
        r, rows = run_agent(srv, args=("--stage", "picks"), extra_env={"RM_FLASH_SAFEGUARDS": "observe"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(rows[-1]["kind"], "selection")
        self.assertFalse(rows[-1]["over_limit"])
        srv, bodies = scripted(lambda n, body: (200, done() if n > 25 else tool(n, f"echo pick {n}")))
        r, rows = run_agent(srv, args=("--stage", "picks"), extra_env={"RM_FLASH_SAFEGUARDS": "observe"})
        self.assertEqual(r.returncode, 0)
        self.assertTrue(rows[-1]["over_limit"])
        self.assertIn("observed, not stopped", r.stderr)


class LoopGuardTests(unittest.TestCase):
    """Phase 7 P1: the same failure 3 times stops a stage; research and plan stay apart whatever the stage is called"""
    def test_same_failure_three_times(self):
        cmd = "python3 -c 'raise SystemExit(\"FAIL Spacing slide 3\")' # {}"
        srv, bodies = scripted(lambda n, body: (200, tool(n, cmd.format(n))))
        r, rows = run_agent(srv)
        self.assertEqual(r.returncode, 1)
        self.assertIn("the same failure 3 times", r.stdout)
        self.assertEqual(len(bodies), 3)

    def test_research_then_plan_refused_under_any_name(self):
        sys.path.insert(0, str(ROOT / "engine"))
        import flash_agent as fa
        base = ROOT / "studio/carousels/x-test"
        fa.STAGE.update(kinds=[], wrote=set())
        self.assertIsNone(fa.role_guard(base / "notes.md"))
        self.assertIn("separate stage", fa.role_guard(base / "carousel.json"))
        fa.STAGE.update(kinds=["facts"], wrote=set())
        self.assertIn("refused", fa.role_guard(base / "carousel.json"))
        fa.STAGE.update(kinds=["repairs"], wrote={"notes.md"})
        self.assertIsNone(fa.role_guard(base / "carousel.json"))
        fa.STAGE.update(kinds=[], wrote=set())
        self.assertIsNone(fa.role_guard(base / "carousel.json"))
        self.assertIn("refused", fa.role_guard(base / "notes.md"))
        self.assertIsNone(fa.role_guard(ROOT / "studio/posters/x/notes.md"))


class HandoverTests(unittest.TestCase):
    """E-106: a long stage moves to a fresh context every HANDOVER_CALLS calls and keeps working — never a stop"""
    def test_long_stage_hands_over_and_finishes(self):
        def reply(n, body):
            last = json.dumps(body["messages"][-1])
            if "HAND-OVER:" in last:
                return 200, done("HANDOVER · slides 2-4 done · next: slide 5 header")
            if n >= 30:
                return 200, done()
            return 200, tool(n, f"echo step {n}")
        srv, bodies = scripted(reply)
        r, rows = run_agent(srv, "Fix every slide.", {"RM_FLASH_HANDOVER": "10"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        fresh = [b for b in bodies[1:] if len(b["messages"]) == 1]
        self.assertGreaterEqual(len(fresh), 2)                                      # handed over (twice by call 30)
        first = fresh[0]["messages"][0]["content"]
        self.assertIn("Fix every slide.", first)                                    # the brief survives
        self.assertIn("Hand-over 1", first)
        self.assertIn("slides 2-4 done", first)                                     # the worker's own note survives
        self.assertEqual(fresh[0].get("thinking", {}).get("type"), "enabled")      # a fresh context may reason again (valid: no turns)
        self.assertTrue(all(len(b["messages"]) <= 2 * 10 + 2 for b in bodies))     # the history never outgrows a segment
        self.assertGreaterEqual(rows[-1]["handovers"], 2)

    def test_deep_trim_cuts_the_workers_own_old_commands(self):
        sys.path.insert(0, str(ROOT / "engine"))
        import flash_agent
        msgs = [{"role": "user", "content": "brief"}]
        for i in range(80):
            msgs.append({"role": "assistant", "content": [{"type": "text", "text": "n" * 400},
                                                          {"type": "tool_use", "id": f"t{i}", "name": "bash", "input": {"command": "c" * 900}}]})
            msgs.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": "x" * 300}]})
        self.assertGreater(flash_agent.size(msgs), flash_agent.CONTEXT_CHARS)      # results alone could never get it back down
        before = flash_agent.size(msgs)
        after = flash_agent.trim(msgs)
        self.assertLess(after, before * 0.5)                                       # the old trim got this to ~0.9 × before
        self.assertIn("older call trimmed", msgs[1]["content"][1]["input"]["command"])
        self.assertEqual(msgs[-2]["content"][1]["input"]["command"], "c" * 900)    # recent calls stay whole


class GateGuardTests(unittest.TestCase):
    """E-106: a gate failing 3 audits in a row inside one stage is sent back to the planner (a loop guard, not a cap)"""
    def test_same_gate_three_audits_is_sent_back(self):
        audit = "printf '\\342\\234\\227 Header contrast · s2 · want 4.5\\n[1 failing gate(s)]\\n'; echo {n}"
        def reply(n, body):
            if "SEND BACK" in json.dumps(body["messages"][-1]):
                return 200, done("DONE · SEND BACK: Header contrast — tried 3 grounds")
            return 200, tool(n, audit.format(n=n)) if n < 8 else done()
        srv, bodies = scripted(reply)
        r, rows = run_agent(srv)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("SEND BACK", r.stdout)
        self.assertEqual(len(bodies), 4)                                            # 3 audits, then the guard spoke
        self.assertEqual(rows[-1]["sent_back"], ["Header contrast (s2)"])


class GateKeyTests(unittest.TestCase):
    def test_progress_on_slides_is_a_new_key(self):
        sys.path.insert(0, str(ROOT / "engine"))
        from flash_agent import failing_gates
        self.assertIsNone(failing_gates("exit 0\nrendered 8 slides"))
        a = failing_gates("✗ Spacing · s2 12px, s5 9px · want 24\n[1 failing gate(s)]")
        b = failing_gates("✗ Spacing · s5 9px · want 24\n[1 failing gate(s)]")
        self.assertEqual(a, {"Spacing (s2,s5)"})
        self.assertNotEqual(a, b)


class RowAlwaysWrittenTests(unittest.TestCase):
    """E-106: a 402 (balance empty) still leaves its stage row and says what to do"""
    def test_402_writes_row_and_explains(self):
        def reply(n, body):
            if n == 1:
                return 200, tool(n, "echo one")
            return 402, {"error": {"message": "Insufficient Balance"}}
        srv, _ = scripted(reply)
        r, rows = run_agent(srv)
        self.assertEqual(r.returncode, 2)
        self.assertIn("balance is empty", r.stdout)
        self.assertEqual(rows[-1]["status"], "no-balance")
        self.assertEqual(rows[-1]["turns"], 1)
        self.assertEqual(rows[-1]["input"], 100)


class PackDoneTests(unittest.TestCase):
    def test_pack_lists_finished_work_and_reader_material(self):
        sys.path.insert(0, str(ROOT / "engine"))
        from flash_pack import pack
        car = next(p.parent.name for p in sorted((ROOT / "studio/carousels").glob("*/notes.md"))[::-1]
                   if (p.parent / "carousel.json").is_file())
        facts = pack(car, "facts")
        self.assertIn("Already done on disk", facts)
        self.assertIn("notes.md (", facts)
        self.assertIn("Reader material", pack(car, "desk", "desk-editor"))
        self.assertNotIn("Reader material", pack(car, "fix-1", "builder"))


class BalanceTests(unittest.TestCase):
    def test_thresholds(self):
        sys.path.insert(0, str(ROOT / "engine"))
        import flash_balance
        with tempfile.TemporaryDirectory() as t:
            f = Path(t, "b.json")
            # editor 2026-12-18 "Remove 1 USD rule": $0.40 builds on Flash; only an empty balance hands over
            for total, code, word in (("0.00", 3, "empty"), ("0.40", 0, "low"), ("3", 0, "low"), ("50", 0, None)):
                f.write_text(json.dumps({"balance": {"currency": "USD", "total": total}}))
                c, note = flash_balance.check(f)
                self.assertEqual(c, code)
                self.assertTrue((word in note) if word else note == "")
            f.write_text("{}")
            self.assertEqual(flash_balance.check(f), (0, ""))                     # unreadable never stops a build


class HaikuWorkerTests(unittest.TestCase):
    """editor 2026-12-17: the worker stages run on Claude Haiku through the role server's `worker` job"""
    def _serve(self, path, reply):
        import socket
        got = []
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(path); srv.listen(1)

        def loop():
            conn, _ = srv.accept()
            with conn, conn.makefile("rb") as r:
                got.append(json.loads(r.readline()))
                conn.sendall(json.dumps(reply).encode() + b"\n")
            srv.close()
        threading.Thread(target=loop, daemon=True).start()
        return got

    def _run(self, reply):
        with tempfile.TemporaryDirectory() as t:
            sock = str(Path(t, "r.sock"))
            got = self._serve(sock, reply)
            Path(t, "b.md").write_text("Fix slide 5.")
            env = {**os.environ, "RM_STUDIO_ROLE_SOCKET": sock, "RM_FLASH_LOG": str(Path(t, "l.jsonl")), "RM_WORKERS": "claude"}
            r = subprocess.run([sys.executable, str(ROOT / "engine/flash_agent.py"), "--stage", "fix", "--slug", "",
                                "--role", "spacer", "--brief-file", str(Path(t, "b.md"))], env=env, capture_output=True,
                               text=True, timeout=60)
            row = json.loads(Path(t, "l.jsonl").read_text().splitlines()[-1])
        return r, row, got

    def test_stage_goes_to_the_worker_and_logs_a_row(self):
        r, row, got = self._run({"model": "haiku", "result": "DONE · slide 5 fixed", "num_turns": 7,
                                 "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 900}})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(got[0]["role"], "worker")
        job = json.loads(got[0]["brief"])
        self.assertEqual(job["stage"], "fix")
        self.assertIn("Fix slide 5.", job["prompt"])
        self.assertIn("spacer", job["prompt"].lower())                       # the role playbook still goes in
        self.assertEqual((row["worker"], row["turns"], row["cache_read"]), ("claude-haiku", 7, 900))

    def test_claude_limit_is_exit_2_with_a_row(self):
        r, row, _ = self._run({"error": "Both Claude accounts are unavailable for haiku.", "retry_at": "2026-12-17T10:00:00+00:00"})
        self.assertEqual(r.returncode, 2)
        self.assertIn("BLOCKED", r.stdout)
        self.assertEqual(row["status"], "limited")

    def test_routing_and_model_check(self):
        sys.path.insert(0, str(ROOT / "engine"))
        import flash_agent
        from studio_role import family_dominant
        with unittest.mock.patch.dict(os.environ, {"RM_WORKERS": ""}):
            # editor 2026-12-17 evening: back to DeepSeek Flash after the Haiku day cost 26–31M Claude tokens a post
            self.assertEqual(flash_agent.worker_route()["provider"], "deepseek")
        with unittest.mock.patch.dict(os.environ, {"RM_WORKERS": "claude"}):
            self.assertEqual(flash_agent.worker_route()["provider"], "claude")        # the Haiku path stays as a switch
        self.assertTrue(family_dominant({"claude-haiku-4-5": {"inputTokens": 99}, "claude-sonnet-x": {"inputTokens": 1}}, "haiku"))
        self.assertFalse(family_dominant({"claude-sonnet-x": {"inputTokens": 99}}, "haiku"))
        routing = json.loads((ROOT / "studio/model-routing.json").read_text())
        self.assertEqual(routing["roles"]["haiku"], {"provider": "claude", "model": "haiku"})
        self.assertEqual(routing["words"]["model"], "sonnet")                 # the other models keep their jobs
        self.assertEqual(routing["roles"]["opus"]["model"], "opus")


if __name__ == "__main__":
    unittest.main()
