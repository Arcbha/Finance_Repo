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
import carousel_usage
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
        self.assertEqual(matrix["poster-artist"], {"provider": "claude", "model": "opus",
                                                   "rate_limit_fallback": "gpt-6.2-astra"})
        self.assertEqual(matrix["builder"], {"provider": "deepseek", "model": "deepseek-flash"})
        self.assertIn("builder", studio_models.build_agents(self.root, "B"))

    def test_broker_records_roles_and_parks_limited_opus(self):
        path = self.root / "roles.sock"
        reset = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        opus_failure = studio_role.RoleFailure("limited", reset)
        with patch.dict(os.environ, {"RM_STUDIO_ROLE_SOCKET": str(path), "KEY_SECRET": "test"}), \
             patch.object(studio_role, "run_opus", side_effect=[opus_failure, "chosen cover"]) as opus, \
             patch.object(studio_role, "usage_snapshot", return_value={}), \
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

    def test_only_claude_quota_limits_trigger_astra_and_a_new_post_prefers_opus(self):
        reset = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        blocked = studio_role.RoleFailure("pool limited", reset, "claude")
        with studio_role.RoleServer(self.root / "fallback.sock", "test", {}) as server, \
             patch.object(studio_role, "run_opus", side_effect=[blocked, "new post cover"]) as opus, \
             patch.object(studio_role, "run_astra", return_value="fallback cover") as astra:
            self.assertEqual(server.run_role("poster-artist", "phase A")["model"], "gpt-6.2-astra")
            self.assertEqual(server.run_role("poster-artist", "phase B")["model"], "gpt-6.2-astra")
            self.assertEqual(opus.call_count, 1)
            self.assertEqual(astra.call_count, 2)
            with studio_role.RoleServer(self.root / "fresh.sock", "new-post", {}) as fresh:
                self.assertEqual(fresh.run_role("poster-artist", "phase A")["model"], "opus")
            self.assertEqual(astra.call_count, 2)

        with studio_role.RoleServer(self.root / "auth.sock", "test", {}) as server, \
             patch.object(studio_role, "run_opus", side_effect=studio_role.RoleFailure("auth failed")), \
             patch.object(studio_role, "run_astra") as astra:
            self.assertEqual(server.run_role("poster-artist", "cover")["error"], "auth failed")
            astra.assert_not_called()

    def test_both_limits_park_until_earliest_reset(self):
        now = datetime.now(timezone.utc)
        claude_reset = (now + timedelta(hours=1)).isoformat()
        astra_reset = (now + timedelta(hours=2)).isoformat()
        with studio_role.RoleServer(self.root / "both.sock", "test", {}) as server, \
             patch.object(studio_role, "run_opus", side_effect=studio_role.RoleFailure("pool limited", claude_reset, "claude")), \
             patch.object(studio_role, "run_astra", side_effect=studio_role.RoleFailure("both", astra_reset, "codex")):
            result = server.run_role("poster-artist", "cover")
            self.assertEqual(result["retry_at"], claude_reset)
            self.assertEqual(result["provider"], "both")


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


class CarouselUsageTests(unittest.TestCase):
    def test_claude_splits_only_measured_percentage_and_keeps_reset_tokens(self):
        cost = {"attempts": [
            {"session_pct": 12, "models": {"claude-opus": {"tokens": 200, "weight": 3},
                                          "claude-sonnet": {"tokens": 200, "weight": 1}}},
            {"session_pct": 30, "window_reset": True, "models": {"claude-opus": {"tokens": 300}}},
            {"session_pct": 5},
        ]}
        rows = carousel_usage.claude_measurements(cost)
        self.assertEqual([row["session_pct"] for row in rows], [9, 3, None, 5])
        self.assertEqual(rows[-1]["model"], "claude-other")
        self.assertEqual(rows[2]["tokens"], 300)

    def test_codex_cli_and_rollout_allocate_once_and_detect_unknown_workers(self):
        def event(kind, payload):
            return {"type": kind, "payload": payload}

        def cli(thread, tokens, spawned=False):
            rows = [{"type": "thread.started", "thread_id": thread},
                    {"type": "turn.completed", "usage": {"input_tokens": tokens}}]
            if spawned:
                rows.append({"item": {"type": "collab_tool_call"}})
            return "\n".join(map(json.dumps, rows))

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            logs = root / "sessions"
            logs.mkdir()
            (root / "codex-build-prompt.md").touch()
            (root / "codex-studio-events.jsonl").write_text(cli("coordinator", 100, True))
            carousel_usage.record_codex_turn(root, cli("fallback", 100), "gpt-6.2-astra")
            (root / "codex-before.json").write_text('{"windows":[{"minutes":300,"left":80}]}')
            (root / "codex-studio-usage.json").write_text('{"windows":[{"minutes":300,"left":60}]}')
            carousel_usage.capture_codex(root, root, "gpt-6.2-sol")
            first = json.loads((root / "codex-measurements.json").read_text())
            self.assertEqual(first[-1]["model"], "codex-other")
            (logs / "rollout-worker.jsonl").write_text("\n".join(map(json.dumps, [
                event("session_meta", {"id": "worker", "source": {"subagent": {"thread_spawn": {"parent_thread_id": "coordinator"}}}}),
                event("turn_context", {"model": "gpt-6.2-astra"}),
                event("event_msg", {"type": "token_count", "info": {"total_token_usage": {"input_tokens": 200}}}),
                event("event_msg", {"type": "token_count", "info": {"total_token_usage": {"input_tokens": 200}}}),
            ])))
            carousel_usage.capture_codex(root, root, "gpt-6.2-sol")
            rows = json.loads((root / "codex-measurements.json").read_text())
            self.assertEqual({row["model"]: row["session_pct"] for row in rows}, {"sol": 5, "astra": 15})

    def test_retry_attempts_have_distinct_keys_and_reprocessing_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(carousel_usage, "ROOT", Path(temp)):
            studio = Path(temp) / "studio"
            studio.mkdir()
            at = datetime.now(timezone.utc).isoformat()
            request = {"kind": "premarket", "slug": "premarket-day", "finished": at, "status": "limited"}
            carousel_usage.record("req", request, Path(temp), {})
            carousel_usage.record("req", {**request, "attempts": 2, "status": "done"}, Path(temp), {})
            carousel_usage.record("req", {**request, "attempts": 2, "status": "done"}, Path(temp), {})
            runs = json.loads((studio / "carousel-usage.json").read_text())["runs"]
            self.assertEqual(list(runs), ["req:1", "req:2"])

    def test_deepseek_keeps_currency_and_does_not_infer_spend_from_a_top_up(self):
        before = {"balance": {"currency": "USD", "total": "3.20"}}
        after = {"balance": {"currency": "USD", "total": "3.15"}}
        self.assertEqual(carousel_usage.deepseek_measurement(before, after, 800)["spend"], .05)
        self.assertIsNone(carousel_usage.deepseek_measurement(after, before, 800)["spend"])


if __name__ == "__main__":
    unittest.main()
