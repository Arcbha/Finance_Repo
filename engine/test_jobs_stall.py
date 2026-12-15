import json, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jobs


def job(id_, why, mins_ago=90, where="github"):
    at = (datetime.now(timezone.utc) - timedelta(minutes=mins_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": id_, "status": "blocked", "where": where, "blocked": why, "updated": at, "stage": "copy-5-8"}


class StallRetryTests(unittest.TestCase):
    def setUp(self):
        self.old = jobs.BUILD
        jobs.BUILD = Path(tempfile.mkdtemp())
        self.today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def tearDown(self):
        jobs.BUILD = self.old

    def run_(self, js, reqs=()):
        return jobs.worker_stall_retry({j["id"]: j for j in js}, list(reqs))

    def test_worker_limit_is_retried_once_per_checkpoint(self):
        j = job(f"premarket-{self.today}", "Flash hit 25 turns on 3 stages. Needs the Sol coordinator.")
        self.assertEqual(self.run_([j]), 1)
        req = json.loads(next(jobs.BUILD.glob("*.json")).read_text())
        self.assertEqual((req["kind"], req["by"]), ("resume", "stall-retry"))
        self.assertEqual(self.run_([j], [req]), 0)                       # pending already
        req["status"] = "failed"
        self.assertEqual(self.run_([j], [req]), 0)                       # same checkpoint: not again

    def test_hard_budget_is_never_a_turn_retry(self):
        for stop in ("Flash hit its token cap after 30 turns", "stage budget spent. Needs the Sol coordinator."):
            self.assertEqual(self.run_([job(f"midday-{self.today}", stop)]), 0)

    def test_editor_questions_and_fresh_or_old_blocks_wait(self):
        self.assertEqual(self.run_([job(f"midday-{self.today}", "COVER OPTIONS midday: two covers; Flash budget")]), 0)
        self.assertEqual(self.run_([job(f"midday-{self.today}", "Flash hit its call cap", mins_ago=5)]), 0)
        self.assertEqual(self.run_([job("midday-2026-12-01", "Flash hit its call cap")]), 0)
        self.assertEqual(self.run_([job(f"evening-{self.today}", "Flash hit its call cap", where="chat")]), 0)


if __name__ == "__main__":
    unittest.main()
