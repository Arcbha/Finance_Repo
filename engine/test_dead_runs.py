"""E-115: failed runs die, spend reconciles per billing day, the finishing gate finds the cover's Seedream path."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_now  # noqa: E402
import jobs  # noqa: E402
import seedream  # noqa: E402
import spend_audit  # noqa: E402


class Reap(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.old, jobs.JOBS = jobs.JOBS, self.dir

    def tearDown(self):
        jobs.JOBS = self.old

    def test_stale_dated_jobs_die_and_fresh_or_revived_ones_stay(self):
        now = datetime(2026, 12, 19, 18, tzinfo=timezone.utc)
        js = {"evening-2026-12-14": {"id": "evening-2026-12-14", "status": "blocked", "blocked": "budget", "history": []},
              "evening-2026-12-18": {"id": "evening-2026-12-18", "status": "blocked", "history": []},
              "midday-2026-12-10": {"id": "midday-2026-12-10", "status": "open", "dead_why": "stale", "history": []},
              "premarket-2026-12-11": {"id": "premarket-2026-12-11", "status": "done", "history": []},
              "rm-inbox-fix": {"id": "rm-inbox-fix", "status": "open", "history": []}}
        for j in js.values():
            (self.dir / f"{j['id']}.json").write_text(json.dumps(j))
        self.assertEqual(jobs.reap(js, now), ["evening-2026-12-14"])
        saved = json.loads((self.dir / "evening-2026-12-14.json").read_text())
        self.assertEqual(saved["status"], "dead")
        self.assertIn("stale", saved["dead_why"])


class DeadRequests(unittest.TestCase):
    def test_only_the_studios_own_retries_die(self):
        old = build_now.failed_runs
        build_now.failed_runs = lambda slug: 2
        try:
            self.assertIn("failed 2 runs", build_now.dead_reason({"by": "stall-retry", "slug": "x-2026-12-19"}))
            self.assertEqual(build_now.dead_reason({"by": "editor", "slug": "x-2026-12-19"}), "")
            self.assertEqual(build_now.dead_reason({"by": "auto-pick", "slug": "x-2026-12-19"}), "")
            self.assertTrue(build_now.dead_reason({"by": "editor"}, attempts_left=False))
        finally:
            build_now.failed_runs = old


class Reconcile(unittest.TestCase):
    RUNS = [("a:1", {"at": "2026-12-19T12:58:57+05:30", "slug": "m", "status": "failed", "phase": "first-build",
                     "measurements": [{"model": "deepseek", "spend": 0.11, "detail": {}}]}),
            ("b:1", {"at": "2026-12-19T14:45:53+05:30", "slug": "m", "status": "done", "phase": "cover-selection",
                     "action": "auto-pick-cover-selection", "measurements": [{"model": "deepseek", "spend": 0.04, "detail": {}}]}),
            ("c:1", {"at": "2026-12-19T09:18:56+05:30", "slug": "e", "status": "failed", "phase": "continuation",
                     "measurements": [{"model": "deepseek", "spend": 0.13, "detail": {}}]}),
            ("d:1", {"at": "2026-12-19T22:00:00+05:30", "slug": "n", "status": "done", "phase": "first-build",
                     "measurements": [{"model": "deepseek", "spend": 0.20, "detail": {}}]})]

    def test_china_day_buckets_and_alert(self):
        rep = spend_audit.audit("2026-12-19", 0.40, runs=self.RUNS, hist=[], benches=[], bench_measured=(0.0, 0), tz=spend_audit.CN)
        self.assertEqual((rep["failed-recovered"], rep["failed-wasted"], rep["repair"], rep["production"]), (0.11, 0.13, 0.04, 0.0))
        self.assertAlmostEqual(rep["unattributed"], 0.12)          # 22:00 IST is the next China day
        self.assertTrue(rep["alert"])
        ok = spend_audit.audit("2026-12-19", 0.285, runs=self.RUNS, hist=[], benches=[], bench_measured=(0.0, 0), tz=spend_audit.CN)
        ist = spend_audit.audit("2026-12-19", 0.48, runs=self.RUNS, hist=[], benches=[], bench_measured=(0.0, 0))
        self.assertEqual(ist["production"], 0.2)             # the IST day keeps the 22:00 IST run
        self.assertFalse(ok["alert"])

    def test_balance_burn_refuses_a_day_with_a_top_up(self):
        start, end = spend_audit.window("2026-12-19", spend_audit.CN)
        hist = [{"at": "2026-12-18T15:00:00Z", "total": "1.00"}, {"at": "2026-12-19T03:00:00Z", "total": "0.70"},
                {"at": "2026-12-19T15:30:00Z", "total": "0.50"}]
        self.assertEqual(spend_audit.balance_burn(hist, start, end)["burn"], 0.5)
        hist[-1]["total"] = "5.50"
        self.assertTrue(spend_audit.balance_burn(hist, start, end)["topup"])


class CoverSource(unittest.TestCase):
    def test_the_page_path_counts_as_the_seedream_source(self):
        root = Path(tempfile.mkdtemp())
        folder = root / "studio/posters/x-cover/assets/seedream"
        folder.mkdir(parents=True)
        (folder / "option-a.png").write_bytes(b"x")
        want = "studio/posters/x-cover/assets/seedream/option-a.png"
        for spec in ({"art": "assets/seedream/option-a.png"}, {"art": {"src": want}},
                     {"coverTest": {"base": "/" + want}}, {"seedreamAsset": want}):
            self.assertEqual(seedream.cover_source(root, spec, folder), want)
        self.assertIsNone(seedream.cover_source(root, {"art": "assets/hourglass-c.png"}, folder))


if __name__ == "__main__":
    unittest.main()


class RepairGuard(unittest.TestCase):
    """E-116: a corrective stage that leaves more failing gates than it found is rolled back to the last valid version"""

    def test_snapshot_and_roll_back(self):
        import flash_agent
        root = Path(tempfile.mkdtemp())
        old, flash_agent.ROOT = flash_agent.ROOT, root
        try:
            d = root / "studio/carousels/p"
            (d / "out").mkdir(parents=True)
            (d / "assets").mkdir()
            (d / "carousel.json").write_text('{"v": 1}')
            (d / "out/01.png").write_bytes(b"good")
            (d / "audit.txt").write_text("FAIL — 9 gate(s)")
            (d / "assets/pic.png").write_bytes(b"art")
            before = flash_agent.audit_fails("p")
            keep = flash_agent.snapshot("p")
            import time
            started = time.time() - 1
            (d / "carousel.json").write_text('{"v": 2}')
            (d / "out/01.png").write_bytes(b"half")
            (d / "out/09.png").write_bytes(b"new")
            (d / "audit.txt").write_text("FAIL — 11 gate(s)")
            after = flash_agent.audit_fails("p")
            self.assertEqual(flash_agent.guard_verdict(before, after, started), "rollback")
            self.assertEqual(flash_agent.guard_verdict(before, (8, after[1]), started), "")
            self.assertEqual(flash_agent.guard_verdict(before, (11, started - 5), started), "")   # no fresh audit: no verdict
            flash_agent.roll_back("p", keep)
            self.assertEqual((d / "carousel.json").read_text(), '{"v": 1}')
            self.assertEqual((d / "out/01.png").read_bytes(), b"good")
            self.assertFalse((d / "out/09.png").exists())
            self.assertEqual(flash_agent.audit_fails("p")[0], 9)
            # fewer gates but a NEW mandatory one: still rolled back
            self.assertEqual(flash_agent.guard_verdict((9, 0, {"Safe area"}), (5, started + 5, {"Safe area", "Text contrast"}), started), "rollback")
            self.assertEqual(flash_agent.guard_verdict((9, 0, {"Safe area"}), (5, started + 5, set()), started), "")
            self.assertTrue((d / "assets/pic.png").exists())
        finally:
            flash_agent.ROOT = old

    def test_which_stages_are_guarded(self):
        import flash_agent
        for stage in ("mandatory-fix", "cold-copy", "fix-copy", "repair", "revise-slides"):
            self.assertTrue(flash_agent.CORRECTIVE.search(stage), stage)
        for stage in ("facts", "slides-2-4", "cover-layout", "picks"):
            self.assertFalse(flash_agent.CORRECTIVE.search(stage), stage)


class SolCoordinatorHome(unittest.TestCase):
    """8C: the coordinator's Sol call runs in its own Codex home, access token only, and says why it failed"""

    def test_isolated_home_and_reason(self):
        import subprocess as sp
        import types
        import studio_role
        live = Path(tempfile.mkdtemp())
        (live / "auth.json").write_text(json.dumps({"tokens": {"access_token": "a" * 10, "refresh_token": "r" * 10}}))
        work = Path(tempfile.mkdtemp())
        fake = types.SimpleNamespace(env={"CODEX_HOME": str(live), "GH_TOKEN": "x"}, directory=work)
        seen = {}

        def run(cmd, **kw):
            home = Path(kw["env"]["CODEX_HOME"])
            seen["home"], seen["gh"] = home, "GH_TOKEN" in kw["env"]
            seen["auth"] = json.loads((home / "auth.json").read_text())
            return sp.CompletedProcess(cmd, 1, stdout='{"type":"turn.failed","error":{"message":"model busy"}}\n', stderr="")
        old_run, old_rec = studio_role.subprocess.run, studio_role.record_codex_turn
        studio_role.subprocess.run, studio_role.record_codex_turn = run, lambda *a, **k: None
        try:
            got = studio_role.RoleServer.run_coordinator_call(fake, json.dumps({"provider": "sol", "prompt": "plan"}))
        finally:
            studio_role.subprocess.run, studio_role.record_codex_turn = old_run, old_rec
        self.assertNotEqual(seen["home"], live)
        self.assertEqual(seen["auth"]["tokens"]["refresh_token"], "")
        self.assertFalse(seen["gh"])
        self.assertIn("model busy", got["error"])
        self.assertEqual(json.loads((live / "auth.json").read_text())["tokens"]["refresh_token"], "r" * 10)
        fake.env = {}
        self.assertIn("no Codex login", studio_role.RoleServer.run_coordinator_call(fake, json.dumps({"provider": "sol", "prompt": "p"}))["error"])


class CreativeDirector(unittest.TestCase):
    """Phase 8A: Opus answers once as data; the engine's own checks decide; one text-only repair carries only the problems"""
    SLUG = "postmarket-2026-12-18"

    def reply(self, ink="type"):
        import creative_director as cd
        color = json.loads((cd.ROOT / f"studio/posters/{self.SLUG}-cover/color.json").read_text())
        opt = lambda i, k: {"id": i, "kind": k, "title": "t", "idea": "i", "beats": "b", "alt": "x",
                            "art": {"prompt": "photo, no text, no letters, no logos"},
                            "label": {"text": "18 December · Close", "x": 60, "y": 150, "size": 28},
                            "claim": {"lines": ["Banks *rescued*"], "x": 60, "y": 222, "w": 760, "size": 96, "ink": "type"},
                            "dek": {"lines": ["Nifty still fell."], "x": 60, "y": 980, "w": 520, "size": 44, "ink": ink},
                            "coverTest": {"mode": "own", "artwork": {"offered": [], "chose": None, "why": "w",
                                                                     "taste": {"from": "x", "took": "y"}}},
                            "motion": {"action": "the boom swings slowly up and down in a steady repeating arc", "still": "text"}}
        return {"color": color, "cover_spec": {"options": [opt("a", "same-art"), opt("c", "wild")], "chosen": "a", "why": "w"},
                "strategy": "s"}

    def test_preflight_measures_the_type_before_any_purchase(self):
        """evening-2026-12-17 (C1): the spec check passed, but the claim set 1000 px wide in a 960 px block"""
        import cover_build
        try:
            from playwright.sync_api import sync_playwright  # noqa: F401
        except ImportError:
            self.skipTest("no browser")
        r = self.reply()
        spec, color = r["cover_spec"], r["color"]
        self.assertEqual(cover_build.preflight(spec, color, self.SLUG), [])
        spec["options"][0]["claim"]["lines"] = ["Three deals in six days."]
        bad = cover_build.preflight(spec, color, self.SLUG)
        self.assertTrue(any("a: claim — a line sets" in b for b in bad), bad)

    def test_judging_a_draft_never_marks_a_palette_used(self):
        """2026-12-19: problems() on a bench reply appended the post to studio/palettes/library.json's use list"""
        import creative_director as cd
        lib = cd.ROOT / "studio/palettes/library.json"
        if not (cd.ROOT / f"studio/carousels/{self.SLUG}/carousel.json").is_file() or not lib.is_file():
            self.skipTest("shipped post not in this checkout")
        before = lib.read_bytes()
        r = self.reply()
        r["color"] = {**r["color"], "seeds": {"from": "library", "used": ["p0016"], "how": "h"}}
        cd.problems(r, self.SLUG)
        self.assertEqual(lib.read_bytes(), before)

    def test_replay_repairs_once_and_passes(self):
        import creative_director as cd
        if not (cd.ROOT / f"studio/carousels/{self.SLUG}/carousel.json").is_file():
            self.skipTest("shipped post not in this checkout")
        bad, good = json.dumps(self.reply("#FF0000")), json.dumps(self.reply())
        reply, issues, calls, _ = cd.direct(self.SLUG, write=False, replies=[bad, good], context="test")
        self.assertEqual((issues, calls), ([], 2))
        self.assertIn("hex", " ".join(cd.problems(json.loads(bad), self.SLUG)))
        self.assertIn("cover_spec", cd.repair_prompt(json.loads(bad), ["x"]))

    def test_editor_picture_must_be_the_art_itself(self):
        import creative_director as cd
        r = self.reply()
        r["cover_spec"]["options"][0]["art"] = {"prompt": "reimagine, no text, no letters, no logos",
                                                "ref": ["studio/artwork/bm-x/01.jpg"]}
        self.assertFalse(any("Editor art kept" in p for p in cd.problems(r, self.SLUG)))     # taste only (chose null): allowed
        r["cover_spec"]["options"][0]["coverTest"]["artwork"]["chose"] = "studio/artwork/bm-x/01.jpg"   # the base: Essar's case
        self.assertTrue(any("Editor art kept" in p for p in cd.problems(r, self.SLUG)))
        del r["cover_spec"]["options"][1]["coverTest"]
        self.assertTrue(any("Artwork 60/40" in p for p in cd.problems(r, self.SLUG)))

    def test_engine_settles_the_bookkeeping(self):
        """C2: five repairs were spent on artwork.chose / mode for an editor picture already given as art.src"""
        import creative_director as cd
        r = self.reply()
        o = r["cover_spec"]["options"][0]
        o["art"] = {"src": "studio/artwork/bm-x/01.jpg"}
        self.assertEqual(len(cd.normalize(r)), 2)
        self.assertEqual((o["coverTest"]["artwork"]["chose"], o["coverTest"]["mode"]), ("studio/artwork/bm-x/01.jpg", "keep"))
        self.assertEqual(cd.normalize(r), [])

    def test_every_option_names_its_loop_motion(self):
        import creative_director as cd
        r = self.reply()
        r["cover_spec"]["options"][1]["motion"] = {"action": "zoom"}
        self.assertTrue(any(p.startswith("c: motion.action") for p in cd.problems(r, self.SLUG)))

    def test_brief_never_shows_the_posts_own_palette(self):
        import creative_director as cd
        self.assertNotEqual(cd.example_color(self.SLUG).get("theme"),
                            json.loads((cd.ROOT / f"studio/posters/{self.SLUG}-cover/color.json").read_text()).get("theme"))


class BlindReview(unittest.TestCase):
    """Phase 8 P1: the fresh read and the freshness naming in one blind call, separate verdicts"""

    def test_freshness_half_writes_its_own_verdict(self):
        import tempfile
        from unittest.mock import patch
        import cold_read
        import sameness
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "studio/carousels/x").mkdir(parents=True)
            got = {}
            with patch.object(cold_read, "ROOT", root), \
                 patch.object(sameness, "record", lambda slug, els: got.setdefault("els", els)), \
                 patch.object(sameness, "problems", lambda slug: [("Sameness review", True, "PASS", "")]):
                rows = cold_read.save_fresh("x", {"elements": ["sun disc; on a horizon", "coin stack"], "verdict": "PASS",
                                                  "resting_hits": [{"slide": 3, "element": "sun disc", "instead": "a map"}]}, "sonnet")
                md = (root / "studio/carousels/x/sameness.md").read_text()
            self.assertEqual(got["els"], "sun disc, on a horizon; coin stack")
            self.assertIn("Verdict: FAIL", md)                     # a resting hit fails whatever the reviewer's word
            self.assertEqual(rows[0][0], "Sameness review")
            rows = cold_read.save_fresh("x", {}, "sonnet")
            self.assertFalse(rows[0][1])

    def test_switch(self):
        import os
        from unittest.mock import patch
        import cold_read
        with patch.dict(os.environ, {"RM_BLIND_REVIEW": "1"}):
            self.assertTrue(cold_read.combined("anything"))
        with patch.dict(os.environ, {"RM_BLIND_REVIEW": "0"}):
            self.assertFalse(cold_read.combined("postmarket-2026-12-21"))


class RoundLimits(unittest.TestCase):
    """Phase 8 P0: at most two repair rounds and two reader rounds per run, counted in code"""

    def test_buckets_and_counts(self):
        import flash_agent as fa
        self.assertEqual(fa.round_bucket("cold-copy"), "reader")
        self.assertEqual(fa.round_bucket("fix-1"), "repair")
        self.assertEqual(fa.round_bucket("cover-a-fix"), "repair")
        self.assertIsNone(fa.round_bucket("slides-2-4"))
        with tempfile.TemporaryDirectory() as t:
            log = Path(t) / "flash-stages.jsonl"
            log.write_text("\n".join(json.dumps(r) for r in [
                {"stage": "fix-1", "turns": 30}, {"stage": "cold-copy", "turns": 8}, {"stage": "fix-2", "turns": 0},
                {"stage": "repair-words", "turns": 12}, {"stage": "slides", "turns": 40}]) + "\n")
            self.assertEqual(fa.rounds_spent("fix-cover", log), ("repair", 2))    # the empty fix-2 never ran a call
            self.assertEqual(fa.rounds_spent("cold-fix", log), ("reader", 1))
            self.assertEqual(fa.rounds_spent("slides-5-8", log), (None, 0))

    def test_third_round_is_refused(self):
        import os
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            log = Path(t) / "flash-stages.jsonl"
            log.write_text(json.dumps({"stage": "fix-1", "turns": 30}) + "\n" + json.dumps({"stage": "fix-2", "turns": 9}) + "\n")
            brief = Path(t) / "b.md"
            brief.write_text("x")
            r = subprocess.run([sys.executable, str(Path(__file__).parent / "flash_agent.py"), "--stage", "fix-3",
                                "--slug", "postmarket-2026-12-18", "--brief-file", str(brief)], capture_output=True, text=True,
                               env={**os.environ, "RM_FLASH_LOG": str(log), "RM_FIX_WITHOUT_REPAIR": "1", "DEEPSEEK_API_KEY": ""})
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("2 repair rounds already ran", r.stdout)


class SaturatedWindow(unittest.TestCase):
    def test_a_full_window_is_not_measured(self):
        import claude_cost as c
        w = lambda u, r="2026-12-19T22:00:00+00:00": {"session": {"left": 100 - u, "resets_at": r}}
        self.assertEqual(c.delta(w(100), w(100), "session"), (None, False))      # C3: "0 %" with a full window
        self.assertEqual(c.delta(w(40), w(43), "session"), (3.0, False))
        self.assertEqual(c.delta(w(100), w(2, "2026-12-20T03:00:00+00:00"), "session"), (2.0, True))


class CoverFigures(unittest.TestCase):
    """dry run 2026-12-19: the engine-built cover failed only on 'Figures cited' and 'Picture resolution'"""

    def test_figure_pattern_matches_the_gate(self):
        import cover_build
        import poster
        self.assertEqual(cover_build.FIG.pattern, poster.NUM.pattern)

    def test_cover_figures_cite_confirmed_facts(self):
        import cover_build
        slug = "evening-2026-12-19"
        if not (cover_build.ROOT / f"studio/carousels/{slug}/notes.md").is_file():
            self.skipTest("shipped post not in this checkout")
        o = {"claim": {"lines": ["Essar Ports goes *inland*."]}, "dek": {"lines": ["about ₹8,000 crore, by its own estimate."]}}
        cited, missing = cover_build.cite_figures(o, slug)
        self.assertEqual((list(cited), missing), (["₹8,000 cr"], []))   # the gate's own token (poster.NUM reads "cr" in "crore")
        o["dek"]["lines"] = ["about ₹9,100 crore"]
        self.assertEqual(cover_build.cite_figures(o, slug)[1], ["₹9,100 cr"])


class CreativeTrialRouting(unittest.TestCase):
    """the poster-artist role on a creative trial slug: one structured call, or the agent as before"""

    def _server(self):
        from types import SimpleNamespace
        return SimpleNamespace(slug="evening-2026-12-19", env={}, models={})

    def test_valid_answer_hands_the_planner_the_engine_steps(self):
        from unittest.mock import patch
        import creative_director
        import studio_role
        with patch.object(creative_director, "direct", lambda slug, **k: ({"color": {}}, [], 1, [])):
            got = studio_role.RoleServer.run_creative_director(self._server())
        self.assertIn("cover_build.py options evening-2026-12-19 --force", got["result"])

    def test_problems_or_errors_never_fall_back_to_the_agent(self):
        """PR 4 (plan of 2026-12-21: prohibit silent fallback): the step fails with its reason, the agent is never started"""
        from unittest.mock import patch
        import call_limits
        import creative_director
        import studio_role
        cls = studio_role.RoleServer
        with tempfile.TemporaryDirectory() as t, patch.object(call_limits, "FALLBACKS", Path(t) / "f.jsonl"):
            with patch.object(creative_director, "direct", lambda slug, **k: ({"color": {}}, ["x"], 2, [])):
                got = cls.run_creative_director(self._server())
            self.assertIn("jobs.py block evening-2026-12-19", got["error"])
            self.assertNotIn("retry_at", got)
            def boom(slug, **k):
                raise RuntimeError("limit")
            with patch.object(creative_director, "direct", boom):
                got = cls.run_creative_director(self._server())
            self.assertIn("limit", got["error"])
            self.assertEqual(got["provider"], "claude")            # a usage limit parks the build until the reset
            rows = [json.loads(x) for x in (Path(t) / "f.jsonl").read_text().splitlines()]
            self.assertEqual([r["allowed"] for r in rows], [False, False])

    def test_trial_list_starts_empty(self):
        import creative_director
        self.assertFalse(creative_director.trial("postmarket-2026-12-21"))


class StepLedger(unittest.TestCase):
    """CONTROLLER.md step contract: one row per structured step in the post's steps.jsonl; testing never writes it"""

    def test_record_report_and_testing(self):
        from unittest.mock import patch
        import step_result as sr
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "studio/carousels/p").mkdir(parents=True)
            with patch.object(sr, "ROOT", root):
                rows = [{"provider": "claude-opus", "rc": 0, "seconds": 80,
                         "usage": [{"attempts": [{"session_pct": 3.0, "tokens": {"total": 44000}}]}]},
                        {"provider": "sol", "rc": 1, "error": "x" * 40 + " token abcdefghijklmnopqrstuvwxyz0123456789ABCD"}]
                sr.record("p", sr.StepResult("creative", "done", calls=sr.claude_calls(rows[:1], "creative-director")))
                sr.record("p", sr.StepResult("plan", "failed", calls=sr.claude_calls(rows[1:], "coordinator"),
                                             problems=["slide 3: no cite"]))
                self.assertIsNone(sr.record("p", sr.StepResult("creative", "done", purpose="testing")))
                got = sr.rows("p")
                text = "\n".join(sr.report("p"))
            self.assertEqual([r["step"] for r in got], ["creative", "plan"])
            self.assertEqual(got[0]["calls"][0]["session_pct"], 3.0)
            self.assertNotIn("session_pct", got[1]["calls"][0])                 # unread is not zero
            self.assertNotIn("abcdefghijklmnopqrstuvwxyz", json.dumps(got))      # long tokens redacted
            self.assertIn("slide 3: no cite", text)
            with self.assertRaises(ValueError):
                sr.StepResult("x", "maybe")
