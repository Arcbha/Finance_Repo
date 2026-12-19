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
    slides = [{"n": 1, "component": "HOOK", "heading": "Nifty 50 closed at 25,728.55", "dek": "A calm Friday."}]
    for i in range(2, n):
        slides.append({"n": i, "component": "BODY 1", "cite": cite, "who": "Indian stock investors", "heading": f"Line {i}",
                       "dek": "For Indian stock investors, the index rose.", "block": "bullets", "items": ["a", "b"]})
    slides.append({"n": n, "component": "CTA"})
    return {"picks": [{"key": "n50cl", "why": "the close"}],
            "structure": {"HOOK": "Nifty 50 closed at 25,728.55", "LOCK-IN": {"type": "number", "text": "Line 2"},
                          "BODY 1": {"slides": [2], "insight": "x"}, "REHOOK 1": "Line 3", "BODY 2": {"slides": [3], "insight": "y"},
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
        self.assertTrue(ec.validate(plan(3), 4, NOTES)[0].startswith("slides must be"))
        p = plan(); p["slides"][1]["who"] = ""
        self.assertTrue(any("who" in x for x in ec.validate(p, 4, NOTES)))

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
            self.assertIn("LOCK-IN (number): Line 2", notes)

    def test_repair_round_then_stop_at_max_calls(self):
        slug = "postmarket-2099-01-02"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            replies = [json.dumps(plan(cite="nope")), json.dumps(plan())]
            seen = []

            def fake(text, provider, cfg, rows):
                seen.append(text)
                rows.append({"provider": provider})
                return replies.pop(0)
            with patch.object(ec, "call", fake), patch.object(ec, "record"), \
                    patch("preflight.check", return_value={}), patch("preflight.fix", return_value=[]):
                p, problems, calls = ec.plan_post(slug)
            self.assertEqual((calls, problems), (2, []))
            self.assertIn("cite 'nope'", seen[1])                          # the repair call names what failed
            self.assertEqual(json.loads((d / "carousel.json").read_text())["slides"][1]["cite"], "n50cl")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_no_notes_no_call(self):
        with patch.object(ec, "call") as c, self.assertRaises(SystemExit):
            ec.prompt_for("postmarket-1999-01-01")
        c.assert_not_called()


if __name__ == "__main__":
    unittest.main()
