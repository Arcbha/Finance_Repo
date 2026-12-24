"""PR 4 (plan of 2026-12-21): Sol plans, Opus makes both cover options in one call + at most one repair, Sonnet reviews in one
call; the limits live in engine/call_limits.py and no step falls back silently. Offline: no provider is called."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import call_limits  # noqa: E402
import cold_read  # noqa: E402
import creative_director  # noqa: E402
import editorial_coordinator as ec  # noqa: E402
import studio_role  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
POST = "evening-2026-12-21"          # a real post with carousel.json + notes.md (read only)


class Isolated(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        p = patch.object(call_limits, "FALLBACKS", self.tmp / "fallbacks.jsonl")
        p.start()
        self.addCleanup(p.stop)

    def fallbacks(self):
        f = self.tmp / "fallbacks.jsonl"
        return [json.loads(x) for x in f.read_text().splitlines()] if f.is_file() else []


class Limits(Isolated):
    def test_caps_are_code_and_config_only_lowers_them(self):
        self.assertEqual({k: v.max_calls for k, v in call_limits.LIMITS.items()}, {"plan": 2, "creative": 2, "review": 1})
        self.assertEqual(call_limits.cap("plan", 10), 2)
        self.assertEqual(call_limits.cap("plan", 2), 2)
        self.assertEqual(call_limits.cap("creative", "x"), 2)

    def test_guard_refuses_the_call_past_the_cap(self):
        g = call_limits.Guard("p", "creative")
        g.before_call("claude-opus")
        g.before_call("claude-opus")
        with self.assertRaises(call_limits.LimitReached):
            g.before_call("claude-opus")
        with self.assertRaises(call_limits.FallbackRefused):
            call_limits.Guard("p", "review").before_call("claude-opus")     # Sonnet's step never runs on Opus

    def test_turn_cap_violation_is_kept(self):
        g = call_limits.Guard("p", "plan")
        self.assertIsNone(g.after_call({"num_turns": 1}))
        self.assertIn("2 turns", g.after_call({"num_turns": 2}))

    def test_only_the_planner_fallback_is_allowed_and_both_are_recorded(self):
        g, h = call_limits.Guard("p", "plan"), call_limits.Guard("p", "creative")
        g.fallback("sol", "claude-sonnet", "limit")
        with self.assertRaises(call_limits.FallbackRefused):
            h.fallback("claude-opus", "poster-artist agent", "3 problems")
        self.assertEqual(self.fallbacks(), [])                       # nothing written until a production step persists
        call_limits.persist(g)
        call_limits.persist(h)
        self.assertEqual([(r["step"], r["allowed"]) for r in self.fallbacks()], [("plan", True), ("creative", False)])

    def test_structured_calls_carry_a_turn_cap_and_no_fail_retry(self):
        self.assertEqual(call_limits.call_env("plan"), {"CLAUDE_RUN_MAX_TURNS": "1", "CLAUDE_RUN_NO_FAIL_RETRY": "1"})
        self.assertEqual(call_limits.call_env("creative", vision=True)["CLAUDE_RUN_MAX_TURNS"], "6")
        self.assertIn('--max-turns "$CLAUDE_RUN_MAX_TURNS"', (ROOT / "engine/claude_run.sh").read_text())


class CreativeDirector(Isolated):
    def test_at_most_two_calls_then_the_step_fails(self):
        n = []

        def fake(text, sheets, log_rows, model="opus", local_env=None, **_):
            n.append(sheets)
            log_rows.append({"provider": "claude-opus", "rc": 0, "usage": [{"num_turns": 2}]})
            return "no json here"
        with patch.object(creative_director, "brief", lambda slug: ("brief", ["a.jpg"])), \
                patch.object(creative_director, "call", fake):
            reply, issues, calls, _ = creative_director.direct(POST, write=False, context="bench")
        self.assertEqual(calls, 2)
        self.assertEqual(n, [["a.jpg"], []])            # the repair is text only: no second look at the sheets
        self.assertTrue(issues)
        self.assertIsNone(reply)


class Planner(Isolated):
    def test_sol_limit_moves_to_sonnet_loudly_with_one_correction(self):
        seen = []

        def fake(text, provider, cfg, log_rows):
            seen.append(provider)
            log_rows.append({"provider": provider, "rc": 75 if provider == "sol" else 0, "usage": []})
            if provider == "sol":
                raise RuntimeError("limit")
            return "not json"
        cfg = {"enabled": False, "editions": [], "max_calls": 9, "trial_slugs": [], "order": ["sol", "claude-sonnet"],
               "claude_model": "sonnet"}
        with patch.object(ec, "call", fake), patch.object(ec, "config", lambda: cfg):
            plan, problems, calls, _ = ec.plan_post(POST, write=False, context="bench")
            self.assertEqual(self.fallbacks(), [])                   # a bench never writes the production ledger
            with patch.object(ec, "record") as rec:
                seen.clear()
                ec.plan_post(POST, write=False)
        self.assertEqual(rec.call_args.kwargs["fallbacks"][0]["to"], "claude-sonnet")
        self.assertEqual(seen, ["sol", "claude-sonnet", "claude-sonnet"])   # config 9 → an unanswered call, then one plan + one correction
        self.assertEqual(calls, 2)
        self.assertTrue(rec.call_args.kwargs["fallbacks"][0]["allowed"])

    def test_a_fallback_the_rules_do_not_name_is_refused(self):
        def fake(text, provider, cfg, log_rows):
            log_rows.append({"provider": provider, "rc": 1, "usage": []})
            raise RuntimeError("claude-sonnet failed (exit 1)")
        cfg = {"enabled": False, "editions": [], "max_calls": 3, "trial_slugs": [], "order": ["claude-sonnet", "sol"],
               "claude_model": "sonnet"}
        with patch.object(ec, "call", fake), patch.object(ec, "config", lambda: cfg), patch.object(ec, "record") as rec:
            with self.assertRaises(call_limits.FallbackRefused):
                ec.plan_post(POST, write=False)
        self.assertEqual([f["allowed"] for f in rec.call_args.kwargs["fallbacks"]], [False])
        self.assertIn("no fallback", rec.call_args.args[3][0])

    def test_planner_paragraph_blocks_instead_of_planning_by_agent(self):
        with patch.object(ec, "enabled", lambda slug, spec=None: True):
            text = ec.planner(POST)
        self.assertIn(f"jobs.py block {POST}", text)
        self.assertNotIn("plan as before", text)


class Review(Isolated):
    def post(self):
        d = self.tmp / "studio/carousels" / POST
        (d / "out").mkdir(parents=True)
        (d / "out/01.png").write_bytes(b"png")
        (d / "desk.md").write_text("# Desk\n\n## Final\n\nPASS\n")
        return d

    def final(self, d):
        """what jobs.py done reads: the last '## Final' section, its last PASS / n fixes"""
        import re
        fin = (d / "desk.md").read_text().rsplit("## Final", 1)[1]
        return re.findall(r"\bPASS\b|\b\d+ fix(?:es)?\b|\bfixes\b", fin)[-1], bool(re.search(r"Cold read:\s*PASS", fin))

    def test_desk_pass_needs_reader_pass_and_backed_figures(self):
        d = self.post()
        good = {"figures": [{"slide": 3, "figure": "15.46%", "fact": "F12", "ok": True}], "fixes": [], "voice": "PASS",
                "verdict": "PASS", "why": "holds"}
        with patch.object(cold_read, "ROOT", self.tmp):
            self.assertEqual(cold_read.save_desk(POST, good, [])[0], True)
            self.assertEqual(self.final(d), ("PASS", True))
            cold_read.save_desk(POST, good, ["reader score 3 < 4"])
            self.assertEqual(self.final(d), ("1 fix", False))
            bad = {**good, "figures": [{"slide": 2, "figure": "21.5%", "fact": "none", "ok": False}]}
            ok, fixes = cold_read.save_desk(POST, bad, [])
            self.assertFalse(ok)
            self.assertIn("21.5%", fixes[0]["change"])
            self.assertEqual(self.final(d), ("1 fix", True))
            cold_read.save_desk(POST, None, [])
            self.assertEqual(self.final(d)[0], "1 fix")              # no desk part is never a PASS

    def test_desk_pack_is_read_after_the_blind_parts(self):
        with patch.object(cold_read, "fresh_part", lambda slug: "\n\nPART 2 — freshness"), \
                patch.object(cold_read, "frames", lambda d: [ROOT / "studio/carousels" / POST / "out/01.png"]), \
                patch.object(cold_read, "desk_pack", lambda slug: ROOT / "studio/carousels" / POST / "desk-pack.md"):
            text = cold_read.brief(POST, both=True)
        self.assertLess(text.index("PART 2"), text.index("PART 3"))
        self.assertNotIn("Confirmed facts", text)                     # the facts sit in the file, not the prompt
        self.assertIn("desk-pack.md", text.split("PART 3")[1])

    def test_review_is_one_read_only_sonnet_call(self):
        got = {}

        def fake(directory, name, model, text, env, tools=None, budget=0, detail=None, own_tmp=False):
            got.update(model=model, tools=tools, env=env, text=text)
            return '{"what": "x"}'
        server = SimpleNamespace(slug=POST, env={}, models={})
        with patch.object(studio_role, "run_claude", fake):
            reply = studio_role.RoleServer.run_review(server, "Read studio/carousels/x.png")
        self.assertEqual((got["model"], got["tools"]), ("sonnet", ["Read"]))
        self.assertEqual(got["env"]["CLAUDE_RUN_MAX_TURNS"], "16")
        self.assertIn(str(ROOT / "studio/carousels/x.png"), got["text"])
        self.assertEqual(reply["model"], "sonnet")


if __name__ == "__main__":
    unittest.main()


class Targets(unittest.TestCase):
    """Archit 2026-12-21: per-stage targets, tracked (flagged), never a stop; regression vs comparable editions"""

    def row(self, step, n, pct=None, provider="claude", status="done"):
        return {"step": step, "status": status,
                "calls": [{"provider": provider, **({"session_pct": pct} if pct is not None else {})} for _ in range(n)]}

    def test_over_target_flags(self):
        self.assertEqual(call_limits.flags(self.row("creative", 2, 2.0)), [])
        got = call_limits.flags(self.row("creative", 3, 3.0))
        self.assertEqual(got, ["over-target: creative 3 model call(s) > 2", "over-target: creative 9.0 % > 5.0 %"])
        self.assertEqual(call_limits.flags(self.row("plan", 1, 4.0, "codex")), ["over-target: plan 4.0 % > 3.0 %"])
        seedream = {"step": "cover", "status": "done", "calls": [{"provider": "seedream"}] * 2}
        self.assertEqual(call_limits.flags(seedream), [])                    # image purchases are not model calls
        self.assertEqual(call_limits.flags(self.row("review", 1)), [])      # unmeasured % is never read as over (or zero)

    def test_regression_against_comparable_editions(self):
        base = [self.row("repair", 2), self.row("repair", 2), self.row("repair", 3)]
        self.assertEqual(call_limits.flags(self.row("repair", 4), base), ["regression: repair 4 calls vs median 2 of 3 comparable editions"])
        self.assertEqual(call_limits.flags(self.row("repair", 4), base[:2]), [])   # too few to compare

    def test_record_writes_flags_and_scorecard_reads_them(self):
        import step_result as sr
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            d = root / "studio/carousels/premarket-2099-01-02"
            d.mkdir(parents=True)
            (d / "audit.txt").write_text("PASS\n")
            (d / "desk.md").write_text("## Final\nVOICE PASS\nFinal verdict: REVISE\n")
            with patch.object(sr, "ROOT", root):
                row = sr.record(d.name, sr.StepResult("creative", "done", calls=[sr.call("claude", "creative-director",
                                                                                         session_pct=3.0)] * 3))
                sr.record(d.name, sr.StepResult("creative", "done", calls=[sr.call("claude", "creative-director",
                                                                                   session_pct=2.0)]))
                sc = sr.scorecard(d.name)
                text = "\n".join(sr.scorecard_lines(d.name))
        self.assertEqual(row["flags"], ["over-target: creative 3 model call(s) > 2", "over-target: creative 9.0 % > 5.0 %"])
        self.assertEqual((sc["first_steps"], sc["retries"], sc["audit"], sc["desk"]), (1, 1, "PASS", "REVISE"))
        self.assertEqual(sc["providers"]["claude"]["calls"], 4)
        self.assertIn("⚑ over-target", text)
