import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import flash_agent
import produce
import repair
import slide_build


class Production(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.spec = {"plannedBy": "editorial-coordinator", "slides": [
            {"type": "cover"}, {"type": "statement", "heading": "The news", "dek": "Why it matters.",
            "cite": "F01", "block": "para", "copy": []}, {"type": "end"}]}
        self.cj = self.d / "carousel.json"
        self.cj.write_text(json.dumps(self.spec))
        (self.d / "notes.md").write_text("F01")
        (self.d / "facts.json").write_text(json.dumps({"facts": [
            {"id": "F01", "text": "The news", "status": "OK"}]}))
        folder = patch.object(slide_build, "folder", return_value=self.d)
        folder.start()
        self.addCleanup(folder.stop)

    def test_plan_to_body_and_resume(self):
        reply = {"2": {"heading": "Overwrite", "dek": "Overwrite", "block": "rows",
                       "layout": "stack-bottom", "copy": ["The story."], "art": "A lamp",
                       "picture": {"subject": "lamp", "kind": "literal", "why": "light"}}}
        ask = Mock(return_value=(reply, {}))
        result = produce.structured_slides("demo", ask)
        self.assertEqual(result.status, "done", result.problems)
        body = json.loads(self.cj.read_text())["slides"][1]
        self.assertEqual([body[k] for k in ("type", "heading", "dek", "block", "copy")],
                         ["clip", "The news", "Why it matters.", "para", ["The story."]])
        self.assertEqual(produce.structured_slides("demo", ask).status, "skipped")
        ask.assert_called_once()

    def test_no_progress_preserves_plan_and_stops_across_resumes(self):
        ask = Mock(return_value=({}, {}))
        before = self.cj.read_bytes()
        self.assertEqual(produce.structured_slides("demo", ask).status, "failed")
        self.assertEqual(produce.structured_slides("demo", ask).status, "blocked")
        self.assertEqual(self.cj.read_bytes(), before)
        self.assertEqual(ask.call_count, 2)

    def test_missing_evidence_never_calls(self):
        (self.d / "facts.json").write_text('{"facts":[]}')
        ask = Mock()
        self.assertEqual(produce.structured_slides("demo", ask).status, "blocked")
        ask.assert_not_called()

    def test_interrupted_dispatch_never_repeats(self):
        with self.assertRaises(KeyboardInterrupt):
            produce.structured_slides("demo", Mock(side_effect=KeyboardInterrupt))
        self.assertEqual(produce.structured_slides("demo", None).status, "blocked")

    def test_regression(self):
        for after in ({"a", "b"}, {"Every figure cited"}, {"a", "b", "c"}):
            with self.assertRaises(repair.AuditFailed):
                repair.check_repair({"a", "b"}, after)
        repair.check_repair({"a", "b"}, {"b"})

    def test_failed_compose_cannot_pass_on_old_audit(self):
        with patch.object(repair.subprocess, "run", return_value=Mock(returncode=1)), patch.object(repair, "audit") as audit:
            with self.assertRaises(repair.AuditFailed):
                repair.compose_and_check("demo", [2], self.d, {})
            audit.assert_not_called()

    def test_cover_progress_requires_real_changes(self):
        d = self.d / "studio/posters/demo-cover"
        d.mkdir(parents=True)
        with patch.object(flash_agent, "ROOT", self.d):
            initial = flash_agent.cover_state("demo")
            (d / "audit.txt").write_text("new log")
            self.assertEqual(initial, flash_agent.cover_state("demo"))
            (d / "poster.html").write_text("new cover")
            self.assertNotEqual(initial, flash_agent.cover_state("demo"))

    def test_repair_preserves_editorial_copy(self):
        s = {"lockedCopy": {"heading": "Keep"}, "heading": "Keep", "copy": ["A long line."]}
        self.assertTrue(repair.check_patch(s, {"heading": "Different"}, "")[1])
        self.assertTrue(repair.check_patch(s, {"copy": []}, "")[1])
        self.assertFalse(repair.check_patch(s, {"copy": ["A line."]}, "")[1])

    def test_incomplete_report_cannot_clear_gates(self):
        (self.d / "audit.txt").write_text("FAIL — 1 gate(s)\n")
        with patch.object(repair.subprocess, "run", return_value=Mock(returncode=0)), patch.object(repair, "audit"):
            with self.assertRaises(repair.AuditFailed):
                repair.compose_and_check("demo", [2], self.d, {"a": "a"})

    def test_changing_commands_do_not_keep_cover_repair_alive(self):
        from test_flash_agent import scripted, run_agent, tool, done
        srv, bodies = scripted(lambda n, body: (200, tool(n, f"echo probe{n}") if n <= 10 else done()))
        try:
            run, rows = run_agent(srv, extra_env={"RM_FIX_WITHOUT_REPAIR": "1"},
                                  args=("--stage", "fix-cover-art", "--slug", "zz-test-cover-stall"))
            self.assertEqual(len(bodies), 8, run.stdout + run.stderr)
            self.assertIn("no new file content", run.stdout)
            self.assertNotEqual(run.returncode, 0)
        finally:
            srv.server_close()
