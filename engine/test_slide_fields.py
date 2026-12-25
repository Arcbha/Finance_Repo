"""P1 (O25): the engine fills layout, medium, palette and chrome colours — no plan-fields model stage."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402
import slide_fields as sf  # noqa: E402


def post(kinds, blocks):
    slides = [{"type": "cover", "poster": "x-cover"}]
    for k, b in zip(kinds, blocks):
        slides.append({"type": "clip", "block": b, "picture": {"subject": "s", "kind": k}})
    slides.append({"type": "end"})
    return slides


class Fill(unittest.TestCase):
    def setUp(self):
        self.old = sf.prev_cover_layout
        sf.prev_cover_layout = lambda slug: "centered-poster"
        # the rotation memory grows with every post (E-336): the cover check reads an empty one, not the live list
        self.reg, self.tmp = carousel.PALETTE_REG, tempfile.TemporaryDirectory()
        carousel.PALETTE_REG = Path(self.tmp.name) / "palettes.json"

    def tearDown(self):
        sf.prev_cover_layout = self.old
        carousel.PALETTE_REG = self.reg
        self.tmp.cleanup()

    def test_layouts_pass_rotation_and_keep_what_is_set(self):
        slides = post(["leader", "place", "metaphor", "market", "place", "metaphor"],
                      ["para", "bullets", "para", "numbered", "bullets", "para"])
        slides[3]["layout"] = "diagonal"
        sf.fill_layouts("x", slides)
        self.assertEqual(slides[3]["layout"], "diagonal")
        self.assertNotEqual(slides[0]["layout"], "centered-poster")          # ≠ the last post's cover
        probs, _ = carousel.layout_problems("x-no-such-post", slides)
        self.assertEqual(probs, [])
        self.assertNotIn("statement", [s["layout"] for s in slides])          # every slide has a picture

    def test_media_from_the_picture_plan_then_rebalanced(self):
        slides = post(["place"] * 6, ["para"] * 6)
        slides[1]["picture"]["medium"] = "engraving pass on an archive print"
        sf.fill_media(slides, False)
        self.assertEqual(slides[1]["medium"], "engraving")                   # the first medium named wins
        probs, _ = carousel.medium_problems(slides, False, True)
        self.assertEqual(probs, [])

    def test_series_cover_makes_every_slide_editor_art(self):
        slides = post(["leader", "place"], ["para", "bullets"])
        sf.fill_media(slides, True)
        self.assertEqual([s["medium"] for s in slides], ["editor-art", "photo", "editor-art", "editor-art"])   # a leader stays a photo

    def test_colours_only_from_the_colorist(self):
        d = Path(tempfile.mkdtemp())
        (d / "color.json").write_text(json.dumps({
            "slides": {"2": {"palette": {"ground": "#DDE7E9", "accent": "#9E2F22"}}, "3": {"ground": "#1B2A44", "type": "#F6E7B8"}},
            "chromeColors": {"wordmark": "#1B2A44", "swipe": "#123456"},
            "approved": ["#DDE7E9", "#9E2F22", "#1B2A44", "#F6E7B8"]}))
        slides = post(["place", "place", "place"], ["para", "para", "para"])
        sf.fill_colours(d, slides)
        sf.fill_chrome(d, slides)
        self.assertEqual(slides[1]["palette"], {"ground": "#DDE7E9", "accent": "#9E2F22"})
        self.assertEqual(slides[2]["palette"]["ground"], "#1B2A44")         # the {ground, type} plan shape
        self.assertEqual(slides[1]["chromeColors"]["wm"], "#1B2A44")          # ink on the light ground
        self.assertEqual(slides[2]["chromeColors"]["wm"], "#F6E7B8")          # the plan's own type on the dark ground
        self.assertEqual(slides[2]["chromeColors"]["wmBg"], "#1B2A44")
        hexes = {v for s in slides[1:3] for v in s["chromeColors"].values()}
        self.assertTrue(hexes <= {"#DDE7E9", "#9E2F22", "#1B2A44", "#F6E7B8", "#000000", "#FFFFFF"})   # #123456 never approved
        self.assertNotIn("palette", slides[3])                                # not in the plan → left for the colorist
        self.assertNotIn("palette", slides[0])                                # the cover's colours are its poster's


class CopyRules(unittest.TestCase):
    def test_a_figure_is_told_once(self):
        import os
        import editorial_coordinator as ec
        plan = {"slides": [{"n": 1, "heading": "Essar puts ₹8,000 crore inland"},
                           {"n": 2, "heading": "8,000 crore goes to Dadri"},                 # the cover's figure on slide 2: fails
                           {"n": 3, "heading": "A 40-berth port", "dek": "It moves 2.4% of 10 lines"},
                           {"n": 4, "heading": "Why ₹8,000 crore is a year of profit"},    # the cover's figure once, later: ok
                           {"n": 5, "heading": "2.4% again", "dek": "in 2026, for 10 years"},  # % repeated fails; 10, 2026 do not
                           {"n": 6, "heading": "Follow"}]}
        got = ec.told_twice(plan)
        self.assertEqual([g.split(":")[0] for g in got], ["slide 2", "slide 5"])
        os.environ["RM_COPY_RULES"] = "0"
        try:
            self.assertFalse(ec.copy_rules_on("x"))
            self.assertNotIn("yardstick", ec.prompt_for.__globals__["RULES"])        # the base rules stay as they were
        finally:
            del os.environ["RM_COPY_RULES"]


class Mend(unittest.TestCase):
    def test_brace_slips_are_mended_words_untouched(self):
        from json_mend import mend
        short = '{"a": {"opts": [{"id": "a", "ct": {"m": {"x": "b, c"}}, {"id": "c", "ct": {"m": {"x": "d"}}]}, "s": "t"}'
        got = mend("Here it is:\n" + short + "\nthanks")
        self.assertEqual([o["id"] for o in got["a"]["opts"]], ["a", "c"])
        self.assertEqual(got["s"], "t")
        self.assertEqual(mend('{"a": [1, 2'), {"a": [1, 2]})                 # cut off at the end
        self.assertIsNone(mend('{"a": nope}'))                                # a word problem is never guessed


class WorkflowBench(unittest.TestCase):
    def test_reads_the_audit_lines(self):
        import workflow_bench as wb
        got = wb.gates("✓ Layout rotation · ok · want x\n✗ Text contrast · 1 “Swipe” 3.4:1 · want AA\nnoise\n")
        self.assertEqual(got, {"Layout rotation": True, "Text contrast": False})


if __name__ == "__main__":
    unittest.main()
