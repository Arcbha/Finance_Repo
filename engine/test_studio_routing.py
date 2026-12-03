"""Group C activation, model assignment, and external provider handoff checks."""
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import tomllib
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_now
import studio_builder
import studio_models
import studio_role


class StudioRoutingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.queue = self.root / "studio/schedule/build"
        self.queue.mkdir(parents=True)
        shutil.copyfile(studio_models.ROOT / "studio/model-routing.json", self.root / "studio/model-routing.json")

    def test_default_switches_at_ist_date(self):
        self.assertEqual(build_now.default_provider(date(2026, 12, 3)), "codex")
        self.assertEqual(build_now.default_provider(date(2026, 12, 4)), "hybrid")
        self.assertEqual(build_now.default_provider(date(2026, 12, 5)), "hybrid")

    def test_standard_editions_use_new_default_and_resumes_keep_provider(self):
        with patch.object(build_now, "ROOT", self.root), patch.object(build_now, "Q", self.queue), \
             patch.object(build_now, "default_provider", return_value="hybrid"):
            for kind in ("premarket", "postmarket", "menu", "midday", "evening", "carousel", "poster", "reel"):
                self.assertEqual(build_now.request_provider({"kind": kind, "slug": "test"}), "hybrid")
            for provider in ("codex", "hybrid", "claude"):
                self.assertEqual(build_now.request_provider({"kind": "premarket", "slug": "test",
                                                             "status": "limited", "provider": provider}), provider)
            (self.queue / "build-1-test.json").write_text('{"started":"yesterday","provider":"codex"}')
            self.assertEqual(build_now.request_provider({"kind": "resume", "slug": "test"}), "codex")

    def test_group_c_registers_only_sol_roles_and_keeps_group_b_reversible(self):
        studio_models.build_agents(self.root, "B")
        self.assertEqual(tomllib.loads((self.root / "agents/poster-artist.toml").read_text())["model"],
                         "gpt-6.2-astra")
        definitions = studio_models.role_definitions()
        matrix = studio_models.role_matrix("C", definitions)
        assignments = studio_models.build_agents(self.root, "C")
        self.assertEqual(set(assignments), {name for name, role in definitions.items() if role["model"] == "sonnet"})
        self.assertEqual(set(assignments.values()), {"gpt-6.2-sol"})
        self.assertEqual({path.stem for path in (self.root / "agents").glob("*.toml")}, set(assignments))
        self.assertEqual(matrix["poster-artist"], {"provider": "claude", "model": "opus"})
        self.assertEqual(matrix["builder"], {"provider": "deepseek", "model": "deepseek-flash"})
        self.assertIn("builder", studio_models.build_agents(self.root, "B"))

    def test_broker_records_roles_and_parks_limited_opus(self):
        path = self.root / "roles.sock"
        reset = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        opus_failure = studio_role.RoleFailure("limited", reset)
        with patch.dict(os.environ, {"RM_STUDIO_ROLE_SOCKET": str(path), "KEY_SECRET": "test"}), \
             patch.object(studio_role, "run_opus", side_effect=[opus_failure, "chosen cover"]) as opus, \
             patch.object(studio_role, "run_builder", return_value="rendered reel") as builder, \
             studio_role.RoleServer(path, "test", {}) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                self.assertEqual(studio_role.call_role_server("ping", ""), {"ready": True})
                self.assertIn("error", studio_role.call_role_server("colorist", "choose palette"))
                self.assertEqual(studio_role.call_role_server("poster-artist", "cover")["retry_at"], reset)
                with patch.dict(os.environ, {"RUNNER_TEMP": str(self.root)}):
                    request = {"slug": "test", "provider": "hybrid", "status": "running"}
                    build_now.finish_codex(request, "success", True, "PASS", "", "")
                self.assertEqual(request["status"], "limited")
                self.assertEqual(studio_role.call_role_server("poster-artist", "cover")["model"], "opus")
                self.assertEqual(studio_role.call_role_server("builder", "render")["model"], "deepseek-flash")
            finally:
                server.shutdown()
                thread.join()
        marker = json.loads((self.root / "studio-group-c-result.json").read_text())
        self.assertEqual(marker["models"], {"poster-artist": "opus", "builder": "deepseek-flash"})
        self.assertEqual(marker["failures"], {})
        self.assertEqual(opus.call_args.args[3], "opus")
        self.assertEqual(builder.call_args.args[3], "deepseek-flash")
        self.assertNotIn("KEY_SECRET", builder.call_args.args[-1])

    def test_opus_waits_for_the_later_window_on_each_account(self):
        now = datetime.now(timezone.utc)
        main_reset = now + timedelta(hours=3)
        outlook_reset = now + timedelta(days=2)
        readings = {
            "main": {"session": {"left": 100}, "weekly": {"left": 0, "resets_at": main_reset.isoformat()}},
            "B": {"session": {"left": 100}, "weekly": {"left": 0, "resets_at": outlook_reset.isoformat()}},
        }
        state = {"accounts": {"main": {"retry_at": main_reset.isoformat()},
                              "B": {"retry_at": (now + timedelta(hours=1)).isoformat()}}}
        with patch("accounts._readings", return_value=readings), patch("accounts.load", return_value=state):
            self.assertEqual(studio_role.opus_retry_at({"KEY_SECRET": "test", "CLAUDE_TOKEN_B": "test"}),
                             (main_reset + timedelta(minutes=2)).isoformat())

    def test_flash_reads_an_allowed_artifact_and_preserves_section_length(self):
        reel = self.root / "studio/reels/test"
        reel.mkdir(parents=True)
        (reel / "shotlist.json").write_text('{"shots":[]}')
        tool = {"id": "1", "type": "function",
                "function": {"name": "reel_builder", "arguments": '{"operation":"read","path":"shotlist.json"}'}}
        responses = [
            {"model": "deepseek-flash", "choices": [{"finish_reason": "tool_calls",
              "message": {"role": "assistant", "content": None, "tool_calls": [tool]}}]},
            {"model": "deepseek-flash", "choices": [{"finish_reason": "stop", "message": {"content": "done"}}]},
        ]
        role = studio_models.role_definitions()["builder"]
        with patch.object(studio_builder, "deepseek_request", side_effect=responses) as api:
            self.assertEqual(studio_builder.run_builder(self.root, "test", role, "deepseek-flash", "build", {}), "done")
            self.assertEqual(api.call_args.args[1]["messages"][-1]["content"], '{"shots":[]}')
        with patch.object(studio_builder.subprocess, "run") as run:
            studio_builder.builder_tool(self.root, "test", {}, "final", until=5.5)
            self.assertEqual(run.call_args.args[0][-3:], ["--allow-estimate", "--until", "5.5"])
        with self.assertRaises(ValueError):
            studio_builder.builder_tool(self.root, "test", {}, "read", path="../../.env")


if __name__ == "__main__":
    unittest.main()
