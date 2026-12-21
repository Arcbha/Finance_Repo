"""PR 5 (plan of 2026-12-21): production quality on the Claude track, offline. Cover checks before any purchase (the
premarket-2026-12-21 cover, R1), repairs that add failures are rejected, the review waits for a fresh audit PASS, and the
engine's financial verdict stands beside any model's."""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cold_read  # noqa: E402
import cover_quality  # noqa: E402
import creative_director  # noqa: E402

COLOR = {"ground": ["#F9FAFC"], "base": "#F9FAFC", "type": "#141B26", "type_soft": "#465063", "accent_text": "#AE3426",
         "scrim": "rgba(249,250,252,0.92)", "pale": "#E6E8EC"}


def option(**over):
    o = {"id": "a", "kind": "same-art",
         "label": {"text": "21 December · Open", "x": 60, "y": 150, "size": 28, "ink": "type_soft"},
         "claim": {"lines": ["Wall Street", "rallied", "again"], "x": 60, "y": 222, "w": 900, "size": 96, "ink": "type",
                   "emph": "accent_text"},
         "dek": {"lines": ["US shares extended their rally on Friday."], "x": 60, "y": 1000, "w": 900, "size": 44, "ink": "type"}}
    for k, v in over.items():
        o[k] = {**o[k], **v} if isinstance(v, dict) and isinstance(o.get(k), dict) else v
    return {"options": [o], "chosen": "a"}


class CoverBeforePurchase(unittest.TestCase):
    def test_a_clean_cover_passes(self):
        self.assertEqual(cover_quality.problems(option(), COLOR), [])

    def test_premarket_21_cover_is_caught(self):
        """R1: four lines at 100 px, the dek 18 px under the claim"""
        spec = option(claim={"lines": ["US shares", "extended", "their rally", "again"], "size": 100},
                      dek={"y": 222 + 400 + 18})
        got = cover_quality.problems(spec, COLOR)
        self.assertTrue(any("Type ladder" in p and "100" in p for p in got), got)
        self.assertTrue(any("Spacing — claim → dek gap 18" in p for p in got), got)
        fixed = option(claim={"lines": ["US shares", "extended", "their rally", "again"], "size": 96},
                       dek={"y": 222 + 384 + 40})
        self.assertEqual(cover_quality.problems(fixed, COLOR), [])

    def test_printing_text_and_missing_content(self):
        got = cover_quality.problems(option(dek={"lines": [["Follow The Rupee Magazine"]]}), COLOR)
        self.assertTrue(any("must be a string (got list)" in p for p in got), got)
        got = cover_quality.problems(option(dek={"lines": ["['Follow The Rupee Magazine for the next US close.']"]}), COLOR)
        self.assertTrue(any("reads like code" in p for p in got), got)
        spec = option()
        del spec["options"][0]["dek"]
        self.assertIn("a: Missing content — no dek", cover_quality.problems(spec, COLOR))

    def test_contrast_floor(self):
        got = cover_quality.problems(option(dek={"ink": "pale"}), COLOR)
        self.assertTrue(any(p.startswith("a: Contrast — dek ink 'pale'") for p in got), got)

    def test_side_by_side_blocks_need_no_stacking_gap(self):
        spec = option(label={"x": 700, "y": 222, "w": 300})
        spec["options"][0]["claim"]["w"] = 560
        self.assertEqual(cover_quality.problems(spec, COLOR), [])

    def test_the_creative_answer_runs_these_checks(self):
        import inspect
        src = inspect.getsource(creative_director.problems)
        self.assertLess(src.index("cover_quality.problems"), src.index("cover_build.preflight"))


class RepairNeverMakesItWorse(unittest.TestCase):
    def test_a_repair_that_adds_a_failure_is_rejected(self):
        first = {"v": 1}
        worse = {"v": 2}
        found = {1: ["a: claim 100 px off the ladder"], 2: ["a: claim 96 px off the ladder", "a: dek ink 'pale' too faint"]}
        with patch.object(creative_director, "brief", lambda slug: ("b", [])), \
                patch.object(creative_director, "extract", lambda raw: json.loads(raw)), \
                patch.object(creative_director, "normalize", lambda got: []), \
                patch.object(creative_director, "problems", lambda got, slug: found[got["v"]]):
            reply, issues, calls, _ = creative_director.direct("x", write=False, context="bench",
                                                               replies=[json.dumps(first), json.dumps(worse)])
        self.assertEqual((reply, issues, calls), (first, found[1], 2))

    def test_a_repair_that_only_shrinks_the_list_is_kept(self):
        found = {1: ["a: claim 100 px", "a: dek 40 px"], 2: ["a: dek 41 px"]}
        with patch.object(creative_director, "brief", lambda slug: ("b", [])), \
                patch.object(creative_director, "extract", lambda raw: json.loads(raw)), \
                patch.object(creative_director, "normalize", lambda got: []), \
                patch.object(creative_director, "problems", lambda got, slug: found[got["v"]]):
            reply, issues, _, _ = creative_director.direct("x", write=False, context="bench",
                                                           replies=[json.dumps({"v": 1}), json.dumps({"v": 2})])
        self.assertEqual((reply, issues), ({"v": 2}, found[2]))


class ReviewWaitsForTheAudit(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.d = self.root / "studio/carousels/premarket-2099-01-02"
        (self.d / "out").mkdir(parents=True)
        (self.d / "carousel.json").write_text("{}")
        (self.d / "out/01.png").write_bytes(b"png")
        import step_result
        for mod in (cold_read, step_result):
            p = patch.object(mod, "ROOT", self.root)
            p.start()
            self.addCleanup(p.stop)

    def audit(self, text, age=0):
        a = self.d / "audit.txt"
        a.write_text(text)
        t = time.time() + age
        os.utime(a, (t, t))

    def test_audit_gate(self):
        self.assertIn("no audit.txt", cold_read.audit_gate(self.d)[0])
        self.audit("FAIL · 7 gates")
        self.assertIn("not PASS", cold_read.audit_gate(self.d)[0])
        self.audit("PASS", age=-60)
        self.assertIn("older than the exports", cold_read.audit_gate(self.d)[0])
        self.audit("PASS", age=10)
        self.assertEqual(cold_read.audit_gate(self.d), [])

    def test_combined_review_makes_no_call_before_the_audit_passes(self):
        self.audit("FAIL · 5 gates")
        with patch.object(cold_read, "combined", lambda slug: True), \
                patch.dict(os.environ, {"RM_STUDIO_ROLE_SOCKET": "/nonexistent.sock"}), \
                patch("socket.socket", side_effect=AssertionError("a paid call")):
            self.assertEqual(cold_read.run(self.d.name), 4)
        rows = [json.loads(x) for x in (self.d / "steps.jsonl").read_text().splitlines()]
        self.assertEqual(rows[-1]["status"], "blocked")

    def test_engine_verdicts_override_a_desk_pass(self):
        (self.d / "desk.md").write_text("")
        desk = {"figures": [], "fixes": [], "voice": "PASS", "verdict": "PASS", "why": "fine"}
        ok, _ = cold_read.save_desk(self.d.name, desk, [], gates=["Edition copy: numbers outside fact rows: 21.5%"])
        self.assertFalse(ok)
        fin = (self.d / "desk.md").read_text().rsplit("## Final", 1)[1]
        self.assertIn("Engine (independent of this review)", fin)
        self.assertTrue(fin.rstrip().endswith("Verdict: 1 fix"))


if __name__ == "__main__":
    unittest.main()
