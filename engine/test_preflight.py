"""Phase 7E: preflight finds spec-only problems before any render; a financial one blocks jobs.py done even with --force."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import carousel  # noqa: E402
import preflight  # noqa: E402


class Preflight(unittest.TestCase):
    def test_known_bad_post(self):
        got = preflight.check("midday-2026-12-19")
        if got is None:
            self.skipTest("post not in this checkout")
        self.assertIn("Edition copy", got)
        self.assertIn("Follow on slide 3", got)
        self.assertTrue(preflight.financial(got))

    def test_financial_filter(self):
        self.assertEqual(preflight.financial({"Type case": ["slide 2: 'X'"], "Edition copy": ["slide 3: name the affected group"]}), [])
        self.assertEqual(len(preflight.financial({"Edition copy": ["slide 2: numbers outside fact ['15']"]})), 1)

    def test_a_name_in_the_facts_keeps_its_capitals(self):
        import preflight
        notes = "| F07 | Aditya Infotech (CP Plus) is up 552%. | (compare: 7% below) |\n| F09 | INDO-MIM faces an expiry (IT). |"
        self.assertEqual(preflight.notes_names(notes), ["CP Plus", "INDO-MIM"])

    def test_market_acronyms(self):
        self.assertFalse(carousel.allcaps("FTSE Russell adds the stock", ()))
        self.assertTrue(carousel.allcaps("BUY THIS NOW", ()))

    def test_missing_post(self):
        self.assertIsNone(preflight.check("no-such-post-1999-01-01"))


class BudgetBlock(unittest.TestCase):
    def test_advisory_budget_block_refused(self):
        jobs = ROOT / "studio/jobs"
        jid = "test-preflight-block-1999-01-01"
        f = jobs / f"{jid}.json"
        f.write_text(json.dumps({"id": jid, "status": "open", "stage": "start", "history": []}))
        try:
            r = subprocess.run([sys.executable, "engine/jobs.py", "block", jid, "BUDGET: past the $0.20 ceiling"],
                               cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("advisory", r.stderr)
            self.assertEqual(json.loads(f.read_text())["status"], "open")
        finally:
            f.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
