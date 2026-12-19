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
        rep = spend_audit.audit("2026-12-19", 0.40, runs=self.RUNS, hist=[], benches=[], bench_measured=(0.0, 0))
        self.assertEqual((rep["failed-recovered"], rep["failed-wasted"], rep["repair"], rep["production"]), (0.11, 0.13, 0.04, 0.0))
        self.assertAlmostEqual(rep["unattributed"], 0.12)          # 22:00 IST is the next China day
        self.assertTrue(rep["alert"])
        ok = spend_audit.audit("2026-12-19", 0.285, runs=self.RUNS, hist=[], benches=[], bench_measured=(0.0, 0))
        self.assertFalse(ok["alert"])

    def test_balance_burn_refuses_a_day_with_a_top_up(self):
        start, end = spend_audit.window("2026-12-19")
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
