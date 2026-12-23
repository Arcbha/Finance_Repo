import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image

import carousel
import seedance
import slide_review


class SlideReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_payment_needs_object(self):
        for line in ["Rico paid this.", "RICO PAID THIS", "They spent that much!"]:
            self.assertTrue(carousel.payment_problems([line]))
        self.assertFalse(carousel.payment_problems(["Rico paid this invoice.", "Rico paid for air freight."]))

    def test_blank_art(self):
        path = self.root / "art.png"
        for colour in ["white", "transparent"]:
            Image.new("RGBA", (100, 100), colour if colour == "white" else (0,0,0,0)).save(path)
            with self.assertRaisesRegex(carousel.SpecError, "slide 3: blank"):
                carousel.check_artwork(path, 3)
        path.write_bytes(b"broken")
        with self.assertRaisesRegex(carousel.SpecError, "unreadable"):
            carousel.check_artwork(path, 3)
        image = Image.new("RGB", (100, 100), "white")
        image.paste("red", (0, 0, 50, 50))
        image.save(path)
        carousel.check_artwork(path, 3)

    def test_the_combined_review_fills_the_record(self):
        """offline rehearsal 2026-12-23: every controller post failed `jobs.py done`, because only a planner ever wrote this file"""
        root = self.root / "midday-2026-12-21-v2"            # a test slug follows the edition's format like its original
        (root / "out").mkdir(parents=True)
        slides = [{"type": "cover", "clip": {"src": "loop.mp4"}}, {"type": "photo"}, {"type": "photo"}]
        (root / "carousel.json").write_text(json.dumps({"slides": slides}))
        for name in ["01.mp4", "02.png", "03.png"]:
            (root / "out" / name).write_bytes(b"fixture")
        review = {"what": "Belrise Industries fell 6.2% after a block deal.", "soWhat": "One seller moved it, not the business.",
                  "desk": {"rule": "Slide 2 names the company and prints its cited fall.",
                           "slide3": "A factory gate stands beside the deal size, and every line reads in full."},
                  "motion": {"review": "pass: the chain turns while the frame and ground stay still"}}
        (root / "cold-read.json").write_text(json.dumps(review))
        self.assertEqual(slide_review.from_review(root), [])
        # a second review of other slides has no word on the loop: the passing one in poster.json counts, a refused one never (E-184)
        import cold_read
        from unittest import mock
        motion = review.pop("motion")
        (root / "cold-read.json").write_text(json.dumps(review))
        with mock.patch.object(cold_read, "motion_part", return_value=(root, "")):
            (root / "poster.json").write_text(json.dumps({"motion": motion}))
            self.assertEqual(slide_review.from_review(root), [])
            (root / "poster.json").write_text(json.dumps({"motion": {"review": "fail: the chain leaves a hole beside the frame"}}))
            self.assertIn("motion1", slide_review.from_review(root)[0])
        review["motion"] = motion
        del review["desk"]["slide3"]
        (root / "cold-read.json").write_text(json.dumps(review))
        self.assertIn("slide3Visual", slide_review.from_review(root)[0])       # never invented

    def test_export_review(self):
        slides = [{"type":"cover","clip":{"src":"engine.mp4"}},{"type":"chart"},{"type":"photo"}]
        (self.root / "carousel.json").write_text(json.dumps({"slides":slides}))
        out = self.root / "out"
        out.mkdir()
        for name in ["01.mp4", "02.png", "03.png"]:
            (out / name).write_bytes(b"fixture")
        review = slide_review.template(self.root)
        self.assertIn("motion1", review)
        self.assertIn("slide3Visual", review)
        self.assertTrue(slide_review.problems(self.root))
        path = self.root / "slide-review.json"
        path.write_text(json.dumps(review))
        self.assertTrue(slide_review.problems(self.root))
        review.update(comparableFigures=True, proofKind="graph", proofEvidence="Bars show two quarters of freight costs in rupees.",
                      readerTakeaway="Shipping by air raised the supplier's costs.",
                      rulesApplied="The opening line names the air freight expense.",
                      slide3Visual="The crate stays visible above the full sentence.",
                      motion1="The fan turns and the housing stays fixed through the seam.")
        path.write_text(json.dumps(review))
        self.assertEqual(slide_review.problems(self.root), [])
        path.write_text(json.dumps(dict(review, proofKind="photo")))
        self.assertTrue(slide_review.problems(self.root))
        path.write_text(json.dumps(review))
        (out / "01.mp4").write_bytes(b"changed")
        self.assertTrue(slide_review.problems(self.root))

    def test_text_alone_cannot_be_signed_off_as_a_graph(self):
        slides = [{"type": "cover"}, {"type": "statement"}]
        (self.root / "carousel.json").write_text(json.dumps({"slides": slides}))
        self.assertIn("visual evidence", slide_review.problems(self.root)[0])

    def test_rigidity(self):
        self.assertIn("fixed axes", seedance.video_prompt("Fan spins."))
