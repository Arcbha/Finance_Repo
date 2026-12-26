"""Studio routing: Sol coordinates, Opus does poster-artist and colorist, DeepSeek builds."""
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

    def test_every_request_uses_the_one_studio_route(self):
        for kind in ("premarket", "postmarket", "menu", "midday", "evening", "carousel", "poster", "reel",
                     "revise", "resume", "continue", "rate"):
            for provider in (None, "claude", "codex", "hybrid", "codex-deepseek"):
                self.assertEqual(build_now.request_provider(
                    {"kind": kind, "slug": "test", "status": "limited", "provider": provider}), "studio")

    def test_only_poster_artist_and_colorist_use_opus(self):
        definitions = studio_models.role_definitions()
        self.assertEqual({name for name, role in definitions.items() if role["model"] == "opus"},
                         {"poster-artist", "colorist"})
        matrix = studio_models.role_matrix(definitions)
        assignments = studio_models.build_agents(self.root)
        words = set(studio_models.routing()["words"]["roles"])      # editor 2026-12-09: Claude writes the words
        self.assertEqual(set(assignments), {name for name, role in definitions.items() if role["model"] == "sonnet"} - words)
        for name in words:
            self.assertEqual(matrix[name], {"provider": "claude", "model": "sonnet", "words": True})
        self.assertEqual(set(assignments.values()), {"gpt-6.2-sol"})
        self.assertEqual({path.stem for path in (self.root / "agents").glob("*.toml")}, set(assignments))
        for name in ("poster-artist", "colorist"):
            self.assertEqual(matrix[name], {"provider": "claude", "model": "opus",
                                            "rate_limit_fallback": "gpt-6.2-astra"})
        self.assertEqual(matrix["builder"], {"provider": "claude", "model": "haiku"})   # editor 2026-12-17: Haiku does Flash's work

    def test_carousel_uses_one_cover_call_and_sol_owns_revisions(self):
        with patch.object(studio_role, "ROOT", self.root), \
             patch.object(studio_role, "run_opus", return_value="cover and palette") as opus:
            with studio_role.RoleServer(self.root / "role.sock", "test", {}, "carousel") as server:
                result = server.run_role("poster-artist", "Make the cover")
                self.assertEqual(result["model"], "opus")
                self.assertIn(studio_role.CAROUSEL_COVER, opus.call_args.args[4])
                self.assertEqual(server.run_role("poster-artist", "Retry"), result)
                self.assertIn("error", server.run_role("colorist", "Pick a palette"))
            carousel = self.root / "studio/carousels/test"
            carousel.mkdir(parents=True)
            (carousel / "cover-strategy.md").write_text("Saved direction")
            with studio_role.RoleServer(self.root / "resume.sock", "test", {"poster-artist": "opus"}, "resume") as server:
                reply = server.run_role("poster-artist", "Resume build")
                self.assertIn("Reuse", reply["result"])
            with studio_role.RoleServer(self.root / "revise.sock", "test", {}, "revise") as server:
                self.assertIn("error", server.run_role("poster-artist", "Revise the cover"))
            opus.assert_called_once()

    def test_broker_records_roles_and_parks_limited_opus(self):
        path = self.root / "roles.sock"
        reset = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        opus_failure = studio_role.RoleFailure("limited", reset)
        with patch.dict(os.environ, {"RM_STUDIO_ROLE_SOCKET": str(path), "KEY_SECRET": "test"}), \
             patch.object(studio_role, "run_opus", side_effect=[opus_failure, "chosen cover", "rendered reel"]) as opus, \
             patch.object(studio_role, "usage_snapshot", return_value={}), \
             patch.object(studio_role, "run_builder", return_value="rendered reel") as builder, \
             studio_role.RoleServer(path, "test", {}) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                self.assertEqual(studio_role.call_role_server("ping", ""), {"ready": True})
                self.assertIn("error", studio_role.call_role_server("director", "write the shot list"))
                self.assertEqual(studio_role.call_role_server("poster-artist", "cover")["retry_at"], reset)
                with patch.dict(os.environ, {"RUNNER_TEMP": str(self.root)}):
                    request = {"slug": "test", "provider": "studio", "status": "running"}
                    (self.queue / "r.json").write_text(json.dumps(request))
                    with patch.object(build_now, "Q", self.queue), patch.object(build_now, "output_of", return_value=(True, "PASS", "")), \
                         patch.object(build_now, "_record_cost"), patch.object(carousel_usage, "record"), \
                         patch.object(build_now, "wj", side_effect=lambda path, data: path.write_text(json.dumps(data))):
                        build_now.finish("r", "success")
                    request = json.loads((self.queue / "r.json").read_text())
                self.assertEqual(request["status"], "limited")
                self.assertEqual(studio_role.call_role_server("poster-artist", "cover")["model"], "opus")
                self.assertEqual(studio_role.call_role_server("builder", "render")["model"], "haiku")
            finally:
                server.shutdown()
                thread.join()
        marker = json.loads((self.root / "studio-roles-result.json").read_text())
        self.assertEqual(marker["models"], {"poster-artist": "opus", "builder": "haiku"})
        self.assertEqual(marker["failures"], {})
        self.assertEqual(opus.call_args_list[1].args[3], "opus")
        self.assertEqual(opus.call_args.args[3], "haiku")                      # the reel builder now runs on Claude Haiku
        self.assertNotIn("KEY_SECRET", opus.call_args.args[-1])
        builder.assert_not_called()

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

    def test_opus_check_tolerates_small_helper_models_only(self):
        opus = {"inputTokens": 100, "outputTokens": 900, "costUSD": 9.5}
        self.assertTrue(studio_role.opus_dominant({"claude-opus-5-5": opus}))
        self.assertTrue(studio_role.opus_dominant({"claude-opus-5-5": opus, "claude-haiku-5-5": {"costUSD": 0.2}}))
        self.assertFalse(studio_role.opus_dominant({"claude-opus-5-5": {"costUSD": 1}, "claude-sonnet-5-5": {"costUSD": 9}}))
        self.assertFalse(studio_role.opus_dominant({"claude-sonnet-5-5": {"costUSD": 1}}))
        self.assertTrue(studio_role.opus_dominant({}))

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

    def test_codex_quota_stays_at_account_level_and_tokens_are_deduplicated(self):
        def event(kind, payload):
            return {"type": kind, "payload": payload}

        def cli(thread, tokens, spawned=False):
            rows = [{"type": "thread.started", "thread_id": thread},
                    {"type": "turn.completed", "usage": {"input_tokens": tokens}}]
            if spawned:
                rows.append({"item": {"type": "collab_tool_call", "tool": "spawn_agent",
                                      "receiver_thread_ids": ["worker"]}})
            return "\n".join(map(json.dumps, rows))

        def sample(left):
            return json.dumps({"windows": [{"minutes": 300, "left": left, "resets_at": "2026-12-04T13:00:00+00:00"}]})

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            logs = root / "sessions"
            logs.mkdir()
            (root / "codex-build-prompt.md").touch()
            (root / "codex-studio-events.jsonl").write_text(cli("coordinator", 100, True))
            carousel_usage.record_codex_turn(root, cli("fallback", 100), "gpt-6.2-astra")
            carousel_usage.record_codex_turn(root, cli("fallback", 100), "gpt-6.2-astra")
            (root / "codex-before.json").write_text(sample(80))
            (root / "codex-studio-usage.json").write_text(sample(60))
            first = carousel_usage.capture_codex(root, root, "gpt-6.2-sol")
            self.assertEqual(first[-1]["session_pct"], 20)
            self.assertNotIn("observed_models", first[-1])
            self.assertTrue(first[0]["tokens_partial"])
            (logs / "rollout-worker.jsonl").write_text("\n".join(map(json.dumps, [
                event("session_meta", {"id": "worker", "source": {"subagent": {"thread_spawn": {"parent_thread_id": "coordinator"}}}}),
                event("turn_context", {"model": "gpt-6.2-astra"}),
                event("event_msg", {"type": "token_count", "info": {"total_token_usage": {"input_tokens": 200}}}),
                event("event_msg", {"type": "token_count", "info": {"total_token_usage": {"input_tokens": 200}}}),
            ])))
            rows = carousel_usage.capture_codex(root, root, "gpt-6.2-sol")
            self.assertEqual({row["model"]: row.get("tokens") for row in rows}, {"sol": 100, "astra": 300, "codex-account": None})
            self.assertEqual({row["model"]: row["session_pct"] for row in rows}, {"sol": None, "astra": None, "codex-account": 20})
            self.assertEqual(rows[-1]["observed_models"], ["astra", "sol"])
            self.assertEqual(carousel_usage.capture_codex(root, root, "gpt-6.2-sol", pending=True)[-1]["reading"], "pending")

    def test_codex_quota_requires_two_readings_in_the_same_window(self):
        def snapshot(left, reset="2026-12-04T13:00:00+00:00"):
            return {"windows": [{"minutes": 300, "left": left, "resets_at": reset}]}

        for after, reason in [
            ({}, "unavailable"),
            (snapshot(60, None), "unavailable"),
            (snapshot(60, "2026-12-04T18:00:00+00:00"), "window-reset"),
            (snapshot(85), "quota-increased"),
        ]:
            with self.subTest(reason=reason):
                row = carousel_usage.codex_quota(snapshot(80), after)
                self.assertEqual(row["reading"], reason)
                self.assertIsNone(row["session_pct"])
        row = carousel_usage.codex_quota(snapshot(80), snapshot(80))
        self.assertEqual((row["reading"], row["session_pct"]), ("measured", 0))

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
            self.assertEqual([run["phase"] for run in runs.values()], ["first-build", "continuation"])
            self.assertEqual(carousel_usage.build_phase({"kind": "revise", "note": "Cover option a"}), "cover-selection")
            self.assertEqual(carousel_usage.build_phase({"kind": "revise", "note": "Update slide 3"}), "revision")

    def test_a_story_never_takes_the_title_of_another_story_of_its_day(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(carousel_usage, "ROOT", Path(temp)):
            entries = [{"slug": "midday-2026-12-25-v4", "title": "Baanganga Gold"}, {"slug": "midday-2026-12-25-v7", "title": "A poster", "kind": "poster"}]
            post = Path(temp) / "studio/carousels/midday-2026-12-25-v7"
            post.mkdir(parents=True)
            self.assertEqual(carousel_usage.story_title("midday-2026-12-25-v4", entries), "Baanganga Gold")
            self.assertEqual(carousel_usage.story_title("midday-2026-12-25-v7", entries), "midday-2026-12-25-v7")
            (post / "subject.json").write_text(json.dumps({"title": "", "urls": ["https://x.test/a/wind-turbine-duty-relief-11798090977053.html"]}))
            self.assertEqual(carousel_usage.story_title("midday-2026-12-25-v7", entries), "Wind turbine duty relief")

    def test_deepseek_keeps_currency_and_does_not_infer_spend_from_a_top_up(self):
        before = {"balance": {"currency": "USD", "total": "3.20"}}
        after = {"balance": {"currency": "USD", "total": "3.15"}}
        self.assertEqual(carousel_usage.deepseek_measurement(before, after, 800)["spend"], .05)
        self.assertIsNone(carousel_usage.deepseek_measurement(after, before, 800)["spend"])


if __name__ == "__main__":
    unittest.main()


class CodexExhausted(unittest.TestCase):
    def test_spent_window_reports_its_reset(self):
        from datetime import datetime, timedelta, timezone
        later = (datetime.now(timezone.utc) + timedelta(hours=3)).isoformat()
        self.assertEqual(studio_models.codex_exhausted({"windows": [{"left": 0, "resets_at": later}]})[:13], later[:13])
        self.assertIsNone(studio_models.codex_exhausted({"windows": [{"left": 35, "resets_at": later}]}))
        self.assertIsNone(studio_models.codex_exhausted({}))

    def test_fallback_is_claude_haiku(self):      # #325 (2026-12-17): the Sol fallback coordinator is Claude Haiku
        route = studio_models.routing()["coordinator_fallback"]
        self.assertEqual((route["provider"], route["model"], route["account_policy"]), ("claude", "haiku", "weekly-left"))


class FlashFirstTests(unittest.TestCase):
    def premarket_prompt(self, mode):
        import studio_prompt
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "engine").symlink_to(studio_prompt.ROOT / "engine")
            req = root / "studio/schedule/build/test.json"
            req.parent.mkdir(parents=True)
            req.write_text(json.dumps({"slug": "test", "kind": "premarket"}))
            with patch.object(studio_prompt, "ROOT", root), patch.dict(os.environ, REQ="test", SLUG="test", KIND="premarket"):
                return studio_prompt.build("/dev/null", mode)

    def test_primary_is_flash_and_prompt_keeps_words_on_claude(self):
        import os, studio_prompt
        self.assertEqual(studio_models.routing()["primary"]["provider"], "deepseek")
        text = self.premarket_prompt("deepseek")
        self.assertIn("DeepSeek Flash coordinator", text)
        self.assertIn("WORDS ARE CLAUDE'S", text)
        self.assertIn("studio_role.py run storyteller", text)

    def test_planner_mode_briefs_flash_and_keeps_opus_on_the_role_server(self):
        import os, studio_prompt
        primary = studio_models.routing()["primary"]
        self.assertEqual(primary["mode"], "planner")
        self.assertEqual(primary["planner_order"], ["sol", "claude-sonnet"])     # editor 2026-12-17: Sol first, Sonnet when Sol is full
        text = self.premarket_prompt("planner")
        self.assertIn("engine/flash_agent.py --stage", text)
        self.assertIn("copy_lines.py test", text)
        self.assertIn("colorist, poster-artist", text)
        self.assertNotIn(Path(studio_models.ROOT / "engine/prompts/seedream-art.md").read_text()[:200], text)  # workers read it
        self.assertLess(len(text), 30000)
