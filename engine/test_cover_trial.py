import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import build_now
import cover_build
import cover_trial


class CoverTrial(unittest.TestCase):
    def test_request_scope(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            with patch.object(build_now, "Q", folder), patch.object(cover_trial, "QUEUE", folder):
                build_now.request("trial", "premarket", cover_trial=True)
                f = next(folder.glob("*.json"))
                req = json.loads(f.read_text())
                with patch.dict(os.environ, REQ=f.stem, SLUG="trial"):
                    self.assertFalse(cover_trial.active("trial"))
                    f.write_text(json.dumps(dict(req, status="running")))
                    self.assertTrue(cover_trial.active("trial"))
                    self.assertIn("cover-spec.json", cover_trial.planner("trial"))
                    self.assertFalse(cover_trial.active("unrelated"))
                    f.write_text(json.dumps(dict(req, status="done")))
                    self.assertFalse(cover_trial.active("trial"))
                with self.assertRaises(SystemExit):
                    build_now.request("trial", "menu", cover_trial=True)

    def test_timeout_cannot_buy_again(self):
        with tempfile.TemporaryDirectory() as d, patch.object(cover_build, "ROOT", Path(d)), \
                patch.object(cover_trial, "active", return_value=True), \
                patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([],1,"","timeout")) as runner:
            cover_build.folder("trial").mkdir(parents=True)
            for oid in ("a", "c"):
                with self.assertRaises(SystemExit):
                    cover_build.picture("trial", {"id":oid,"art":{"prompt":"test"}})
            self.assertEqual(runner.call_count, 1)
