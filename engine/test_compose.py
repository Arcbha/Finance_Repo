"""engine/compose.py, engine/autofix.py, engine/stage_report.py (2026-12-17: the engine builds the slide pages and fixes the
mechanical gates, so workers stop paying for page builders and gate-by-gate fix loops)."""
import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import autofix, compose, stage_report

COLOR = {"chosen_by": "colorist", "accent": "#D2402F", "accent_text": "#AE2A20", "counter": "#3B6A90", "ground": ["#F5EAE7", "#EBDAD6"],
         "base": "#F5EAE7", "type": "#22171B", "type_soft": "#5E4D51", "hairline": "rgba(34,23,27,0.16)", "gain": "#22694E", "loss": "#AE2A20",
         "slides": {"5": {"ground": "#A92A22", "type": "#FBF7F2"}}, "avoid": ["#123456"]}


class ComposeTests(unittest.TestCase):
    def test_every_colour_is_the_colorists(self):
        ok = set(compose.approved(COLOR))
        self.assertNotIn("#123456", ok)                                  # 'avoid' is not an approval
        for n in (2, 5):
            T = compose.tokens(COLOR, {"palette": {"ground": COLOR["slides"].get(str(n), {}).get("ground", "#F5EAE7"), "accent": "#D2402F"}}, n)
            for k in ("ground", "ink", "soft", "accent", "follow"):
                self.assertIn(T[k], ok, k)
            self.assertGreaterEqual(compose.contrast(T["ink"], T["ground"]), 4.5)
            self.assertGreaterEqual(compose.contrast(T["follow"], T["ground"]), 4.5)
            cc = compose.chrome_colors({"palette": {"ground": T["ground"]}}, n, COLOR)
            self.assertTrue(set(cc.values()) <= ok)

    def test_layouts_map_to_distinct_compositions(self):
        import carousel
        self.assertTrue(set(compose.COMPOSITION) <= carousel.LAYOUTS)
        self.assertGreaterEqual(len(set(compose.COMPOSITION.values())), 8)

    def test_section_keeps_header_band_and_words_on_ground(self):
        d = Path(tempfile.mkdtemp()); (d / "build").mkdir()
        s = {"type": "clip", "layout": "split-vertical", "block": "rows", "heading": "Every index down.", "dek": "Breadth was weak.",
             "rows": [{"name": "Nifty 50", "value": "25,647", "change": "down 0.96%"}], "palette": {"ground": "#F5EAE7", "accent": "#D2402F"}}
        h = compose.section(s, 2, 8, COLOR, d)
        self.assertIn('class="g page cz top"', h)                       # rows never squeezed into a 560 px column
        self.assertIn("g-plate", h)
        self.assertNotIn("letter-spacing:.", h)
        end = compose.section({"type": "end", "layout": "centered-poster", "line": "Follow for the close.", "cta": "Follow The Rupee Magazine."}, 8, 8, COLOR, d)
        self.assertIn("RM Logo", end); self.assertNotIn("Swipe", end)

    def test_cover_and_video_slides_are_left_alone(self):
        self.assertFalse(compose.composable({"type": "cover", "poster": "x"}, 1, 8))
        self.assertFalse(compose.composable({"type": "clip", "clip": {"src": "a.mp4"}}, 4, 8))
        self.assertFalse(compose.composable({"type": "clip", "compose": False}, 4, 8))
        self.assertTrue(compose.composable({"type": "clip", "frame": 0}, 4, 8))


class AutofixTests(unittest.TestCase):
    def test_slide_numbers_from_gate_lines(self):
        self.assertEqual(autofix.slides_in("✗ Header contrast (pixels) · 2 “The Rupee Magazi” rgb(251, 247, 242) 1.1:1; 6 “The Rupee Magazi” 1.1:1 · want x"), [2, 6])
        self.assertEqual(autofix.slides_in("✗ Spacing · slide 7: blocks overlap (-102 px) — “Set-up” / “07 / 08” · want no 1: 2:"), [7])
        self.assertEqual(autofix.slides_in("✗ Paragraphs · slide 3: a 4-line paragraph; slide 5: x · want ≤ 3"), [3, 5])


class StageReportTests(unittest.TestCase):
    def test_long_stage_flagged_and_summed(self):
        old = stage_report.ROOT
        stage_report.ROOT = Path(tempfile.mkdtemp())
        try:
            d = stage_report.ROOT / "studio/carousels/midday-x"; d.mkdir(parents=True)
            (d / "stages.jsonl").write_text("\n".join(json.dumps(r) for r in [
                {"stage": "fix-1", "turns": 646, "est_usd": 1.32, "run": "r1"}, {"stage": "facts", "turns": 30, "est_usd": 0.02, "run": "r1"}]))
            lines, summary = stage_report.report("midday-x")
            self.assertIn("676 Flash calls", summary); self.assertIn("fix-1 646 calls", summary)
            self.assertIn("← long stage", lines[1])
        finally:
            stage_report.ROOT = old


if __name__ == "__main__":
    unittest.main()


def test_a_leader_is_named_with_the_photo():
    """the review could not tell whose photo slide 5 of premarket-2026-12-23 showed"""
    import compose
    import grammar
    pic = "studio/carousels/x/assets/leader-anil-agarwal.jpg"
    assert compose.who_is_it(pic) == "Anil Agarwal · Vedanta"
    assert compose.who_is_it("assets/seedream/ship.png") == "" and compose.who_is_it(None) == ""
    assert {"anil", "agarwal", "vedanta"} <= grammar.public_tokens({"heading": "A buyback", "seedreamAssets": [pic]})
