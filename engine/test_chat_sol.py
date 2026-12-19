"""The chat and the Top 5 brief run on Codex Sol (editor 2026-12-04), never on Claude."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chat

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"


class ChatOnSolTests(unittest.TestCase):
    def run_chat(self, text, returncode, reply):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            thread = root / "t"
            thread.mkdir()
            message = thread / "m-1.json"
            message.write_text(json.dumps({"id": "m-1", "thread": "t", "text": text, "added": "2026-12-04T10:00:00+05:30",
                                           "status": "running"}))
            calls = []

            def fake(cmd, **kwargs):
                calls.append(cmd)
                Path(cmd[3]).write_text(reply)
                return subprocess.CompletedProcess(cmd, returncode, "", "")

            with patch.object(chat, "ROOT", root), patch.object(chat, "CHAT", root), \
                 patch.object(chat, "prompt_for", return_value="Test prompt"), patch.object(chat.subprocess, "run", side_effect=fake), \
                 patch.object(chat, "snapshot", return_value={}), patch.object(chat, "changed_files", return_value=[]):
                chat.run("m-1")
            ledger = next((root / "studio/model-usage").glob("*.json"))
            receipt, = json.loads(ledger.read_text())["runs"].values()
            self.assertEqual(receipt["action"], "chat-send")
            return json.loads(message.read_text()), calls

    def test_reply_comes_from_sol_with_effort_by_difficulty(self):
        saved, calls = self.run_chat("hi", 0, "Hello.")
        self.assertEqual((saved["status"], saved["model"], saved["reply"]), ("done", "gpt-6.2-sol", "Hello."))
        self.assertEqual(calls[0][:2], ["bash", "engine/codex_run.sh"])
        self.assertEqual(calls[0][-1], "low")

    def test_login_failure_is_not_a_limit(self):
        saved, calls = self.run_chat("hi", 1, "Codex could not authenticate with the stored login. private diagnostic")
        self.assertEqual(saved["status"], "failed")
        self.assertIn("CODEX_AUTH_JSON", saved["reply"])
        self.assertNotIn("private diagnostic", str(saved))
        self.assertFalse(Path(calls[0][3]).exists())

    def test_usage_limit_parks_the_message(self):
        saved, _ = self.run_chat("hi", 75, "Codex usage limit reached.")
        self.assertEqual(saved["status"], "limited")

    def test_no_claude_runner_in_the_two_workflows(self):
        # market-now's Top 5 was DeepSeek's job; from 2026-12-17 the editor moved every Flash job to Claude Haiku ("Whatever
        # Deepseek was doing get it done via Haiku"), so it may hold Claude tokens — only for engine/flash_run.sh's worker, Sol after
        for name in ("chat.yml", "market-now.yml"):
            text = (WORKFLOWS / name).read_text()
            self.assertIn("engine/codex_run.sh" if name == "market-now.yml" else "engine/chat.py run", text)
            self.assertNotIn("claude_run.sh", text, f"{name} runs Claude directly")
            if name == "chat.yml":
                for needle in ("CLAUDE_TOKEN", "anthropic-ai/claude-code"):
                    self.assertNotIn(needle, text, f"{name} still uses Claude: {needle}")
            else:
                self.assertLess(text.index("engine/flash_run.sh"), text.index("engine/codex_run.sh"))


if __name__ == "__main__":
    unittest.main()
