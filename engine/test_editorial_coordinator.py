"""Phase 7 P1B: the structured editorial coordinator — off by default, shape-checked, merged, repaired in ≤ max_calls calls."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import editorial_coordinator as ec  # noqa: E402

NOTES = """# Notes
| figure | NSE | Yahoo | key |
|---|---|---|---|
| Nifty 50 close | 25,728.55, +0.27% | 25,728.55 | `n50cl` |
| Nifty Bank | 63,909.60, +0.52% | 63,909.60 | `nbnk` |
"""


def plan(n=4, cite="n50cl"):
    pic = {"subject": "the NSE trading floor", "kind": "place", "why": "where it happened"}
    slides = [{"n": 1, "component": "HOOK", "heading": "Nifty 50 closed at 25,728.55", "dek": "A calm Friday.", "picture": pic}]
    for i in range(2, n):
        slides.append({"n": i, "component": "CLOSING" if i == n - 1 else "BODY 1", "cite": cite if i == 2 else "nbnk",
                       "who": "Indian stock investors", "heading": f"Point {chr(64 + i)}" if i != 2 else "Nifty 50 rose 0.27%",
                       "dek": "For Indian stock investors, the index rose.", "block": "bullets", "items": ["a", "b"], "picture": pic})
    slides.append({"n": n, "component": "CTA"})
    return {"picks": [{"key": "n50cl", "why": "the close"}, {"key": "nbnk", "why": "banks"}, {"key": "n50cl2", "why": "x"}][:2]
            + [{"key": "nbnk", "why": "again"}],
            "structure": {"HOOK": "Nifty 50 closed at 25,728.55", "LOCK-IN": {"type": "proof", "text": "Nifty 50 rose 0.27%"},
                          "BODY 1": {"slides": [2], "insight": "x"}, "REHOOK 1": "Point C", "BODY 2": {"slides": [3], "insight": "y"},
                          "CTA": "Follow for Monday's open"},
            "slides": slides, "follow": {"slide3": "Follow The Rupee Magazine for Monday's open", "last": "See Monday's open with us"},
            "caption": "A calm Friday."}


class Coordinator(unittest.TestCase):
    def test_off_by_default(self):
        self.assertFalse(ec.config()["enabled"])
        self.assertEqual(ec.planner("postmarket-2026-12-18"), "")

    def test_validate_names_shape_problems(self):
        self.assertEqual(ec.validate(plan(), 4, NOTES), [])
        bad = ec.validate(plan(cite="nope"), 4, NOTES)
        self.assertTrue(any("cite 'nope'" in p for p in bad))
        self.assertIn("cite 'n50'", " ".join(ec.validate(plan(cite="n50"), 4, NOTES)))   # a substring of a key is not a key
        self.assertTrue(ec.validate(plan(3), 4, NOTES)[0].startswith("slides: must be"))
        p = plan(); p["slides"][1]["who"] = ""
        self.assertTrue(any("who" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["slides"][1]["dek"] = "It rose 0.31% for Indian stock investors."
        self.assertTrue(any("numbers not in fact `n50cl`: ['0.31%']" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["slides"][2]["picture"] = {}
        self.assertTrue(any("slide 3: picture plan" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["slides"][2]["component"] = "BODY 2"
        self.assertTrue(any("CLOSING" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["picks"].append({"key": "vix", "why": "x"})
        self.assertTrue(any(x.startswith("picks") for x in ec.validate(p, 4, NOTES)))

    def test_merge_writes_words_and_structure(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "notes.md").write_text(NOTES + "\n## Structure\nHOOK: old\n")
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover", "poster": "p"}, {"type": "clip", "layout": "x"},
                                                                    {"type": "clip"}, {"type": "end", "line": "old"}]}))
            ec.merge("postmarket-2099-01-01", plan(), d)
            spec = json.loads((d / "carousel.json").read_text())
            self.assertEqual(spec["slides"][0]["poster"], "p")             # structure the builders own is kept
            self.assertEqual(spec["slides"][1]["layout"], "x")
            self.assertEqual(spec["slides"][0]["title"], "Nifty 50 closed at 25,728.55")
            self.assertIn("25,728.55", spec["slides"][1]["fact"])          # the cited notes line becomes the fact
            self.assertEqual(spec["slides"][2]["follow"], "Follow The Rupee Magazine for Monday's open")
            self.assertEqual(spec["slides"][-1]["line"], "See Monday's open with us")
            notes = (d / "notes.md").read_text()
            self.assertNotIn("HOOK: old", notes)
            self.assertIn("LOCK-IN (proof): Nifty 50 rose 0.27%", notes)

    def test_repair_round_then_stop_at_max_calls(self):
        slug = "postmarket-2099-01-02"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            fixed = plan()["slides"][1]
            replies = [json.dumps(plan(cite="nope")), json.dumps({"slides": [fixed]})]      # the repair sends slide 2 only
            seen = []

            def fake(text, provider, cfg, rows):
                seen.append(text)
                rows.append({"provider": provider})
                return replies.pop(0)
            with patch.object(ec, "call", fake), patch.object(ec, "record"), \
                    patch("preflight.check", return_value={}), patch("preflight.fix", return_value=[]):
                p, problems, calls, _ = ec.plan_post(slug)
            self.assertEqual((calls, problems), (2, []))
            self.assertIn("cite 'nope'", seen[1])                          # the repair call names what failed
            self.assertEqual(json.loads((d / "carousel.json").read_text())["slides"][1]["cite"], "n50cl")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_recorded_responses_replay_offline(self):
        for run in sorted(ec.BENCH.glob("*/responses")):
            for slug, want, got in ec.regression(run.parent):
                if (ROOT / "studio/carousels" / slug).is_dir():
                    self.assertEqual(got, want, f"{run.parent.name} {slug}")

    def test_benchmark_leaves_production_untouched(self):
        slug = "postmarket-2099-01-03"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        before = {f: (ROOT / f).read_bytes() for f in ec.MUTABLE if (ROOT / f).is_file()}
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            with tempfile.TemporaryDirectory() as t, patch.object(ec, "BENCH", Path(t)), \
                    patch.object(ec, "call", lambda *a: json.dumps(plan(cite="nope"))), patch.object(ec, "record") as rec:
                summary = ec.bench([slug], "r1")
                report = json.loads((Path(t) / "r1/report.json").read_text())
            self.assertEqual(summary["verdict"], "FAIL")                      # failed checks never read as success
            self.assertEqual(report["posts"][0]["verdict"], "FAIL")
            self.assertGreater(report["posts"][0]["unsupported_figures"], 0)
            self.assertEqual(json.loads((d / "carousel.json").read_text())["slides"][1], {"type": "clip"})   # the post untouched
            self.assertFalse((ROOT / "studio/carousels" / f"{slug}-bench").exists())
            self.assertEqual(before, {f: (ROOT / f).read_bytes() for f in ec.MUTABLE if (ROOT / f).is_file()})
            self.assertTrue(all(c.args[-1] == "benchmark" for c in rec.call_args_list))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_no_notes_no_call(self):
        with patch.object(ec, "call") as c, self.assertRaises(SystemExit):
            ec.prompt_for("postmarket-1999-01-01")
        c.assert_not_called()


if __name__ == "__main__":
    unittest.main()


class Signs(unittest.TestCase):
    def test_minus_glyphs_match_but_signs_never_flip(self):
        import edition
        f = ec.fact_with_values("| close ₹349.80 (−4.19%) · up 0.27% | `x` |")
        have = set(edition.NUMBER.findall(f))
        self.assertTrue({"-4.19%", "−4.19%", "4.19%", "0.27%"} <= have)
        self.assertFalse({"-0.27%", "−0.27%"} & have)
        self.assertIn("+0.27%", have)                                     # "up 0.27%"
        have = set(edition.NUMBER.findall(ec.fact_with_values("| down ~33% in 2026 · rose 2% on Friday | `y` |")))
        self.assertTrue({"-33%", "−33%", "+2%"} <= have)
        self.assertFalse({"-2%", "+33%"} & have)                          # never the opposite direction


class NoDuplicateCopy(unittest.TestCase):
    def test_draft_skips_when_the_coordinator_wrote_the_words(self):
        import edition
        spec = {"plannedBy": "editorial-coordinator", "slides": [
            {"type": "cover", "title": "Nifty 50 closed at 25,728.55", "dek": "A calm Friday."},
            {"type": "clip", "fact": "x", "heading": "Nifty 50 rose 0.27%", "dek": "For you."}, {"type": "end"}]}
        with patch.object(edition, "request_copy", side_effect=AssertionError("a second words call")):
            self.assertEqual(edition.draft("postmarket-2099-01-04", spec, NOTES), {})
