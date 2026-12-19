"""Phase 7 P1 (2026-12-19): an interrupted stage resumes without repeating paid work or resetting its consumption counters.

· a stage killed mid-call (planner timeout, cancelled run) still writes its row: its calls and tokens are counted
· the post's spend is cumulative across runs (an interrupted run + the resumed run), so a resume never starts from $0
· paid art is never bought twice for the same name and brief: engine/test_seedream.py (reused, api.call_count == 1)
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import post_budget  # noqa: E402
from test_flash_agent import scripted, tool  # noqa: E402


class Recovery(unittest.TestCase):
    def test_killed_stage_keeps_its_counters(self):
        def reply(n, body):
            if n >= 2:
                time.sleep(3)
            return 200, tool(n, f"echo step {n}")
        srv, bodies = scripted(reply)
        with tempfile.TemporaryDirectory() as t:
            Path(t, "b.md").write_text("go")
            log = Path(t, "l.jsonl")
            env = {**os.environ, "RM_FLASH_RELAY": f"http://127.0.0.1:{srv.server_port}", "RM_FLASH_LOG": str(log)}
            p = subprocess.Popen([sys.executable, str(ROOT / "engine/flash_agent.py"), "--stage", "slides", "--slug", "",
                                  "--brief-file", str(Path(t, "b.md"))], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for _ in range(200):
                if len(bodies) >= 2:
                    break
                time.sleep(0.05)
            p.send_signal(signal.SIGTERM)
            out, _ = p.communicate(timeout=30)
            row = json.loads(log.read_text().splitlines()[-1])
        srv.shutdown()
        self.assertEqual(row["status"], "killed")
        self.assertEqual(row["turns"], 1)
        self.assertGreater(row["input"], 0)
        self.assertIn("stopped", out)

    def test_spend_is_cumulative_across_resumes(self):
        with tempfile.TemporaryDirectory() as t:
            def run(at, spend):
                return {"slug": "post-x", "at": at, "measurements": [{"model": "deepseek", "spend": spend, "requests": 10}]}
            Path(t, "2026-12.json").write_text(json.dumps({"runs": {"a": run("2026-12-19T10:00", 0.09),      # interrupted
                                                                    "b": run("2026-12-19T11:00", 0.05),      # resumed
                                                                    "c": {**run("2026-12-19T11:00", 1.0), "slug": "other"}}}))
            with patch.object(post_budget, "USAGE_DIR", Path(t)):
                self.assertAlmostEqual(post_budget.past("post-x"), 0.14)


if __name__ == "__main__":
    unittest.main()
