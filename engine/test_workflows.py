"""Every GitHub workflow must parse (2026-12-19: an unquoted `Accept: …` in a plain run line broke usage.yml and stopped every
balance reading until PR #375). GitHub reports a broken file only as a failed run with no jobs, so check it here."""
import unittest
from pathlib import Path

import yaml

FLOWS = sorted((Path(__file__).resolve().parents[1] / ".github/workflows").glob("*.yml"))


class Workflows(unittest.TestCase):
    def test_every_workflow_parses_with_jobs_and_triggers(self):
        self.assertTrue(FLOWS)
        for f in FLOWS:
            with self.subTest(f.name):
                d = yaml.safe_load(f.read_text())
                self.assertIsInstance(d, dict, f.name)
                self.assertTrue(d.get("jobs"), f"{f.name}: no jobs")
                self.assertTrue(d.get(True) or d.get("on"), f"{f.name}: no triggers")   # YAML 1.1 reads `on` as True
                for name, job in d["jobs"].items():
                    for step in job.get("steps") or []:
                        self.assertNotIsInstance(step.get("run", ""), dict, f"{f.name}/{name}: a run line parsed as a mapping")


if __name__ == "__main__":
    unittest.main()
