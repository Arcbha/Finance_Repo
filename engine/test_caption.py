import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import caption


class CaptionTests(unittest.TestCase):
    def test_credits_and_paths_go_story_stays(self):
        t = ("Gold's bounce comes with a Fed bill.\n\nThe Fed decides next. Photo: Warren Buffett, Wikimedia Commons. Not advice.\n"
             "Statue artwork: the editor's supplied image (studio/editor-assets/x.webp)\nhttps://commons.wikimedia.org/wiki/File:x.jpg")
        c = caption.clean(t)
        self.assertEqual(c, "Gold's bounce comes with a Fed bill.\n\nThe Fed decides next. Not advice.")
        self.assertEqual(caption.problems(c), [])

    def test_letter_per_line_is_removed_and_flagged(self):
        t = "Why did big funds rush in at ₹148?\nT\nR\nM\n2\n0"
        self.assertTrue(any("one-character" in p for p in caption.problems(t)))
        self.assertEqual(caption.clean(t), "Why did big funds rush in at ₹148?")

    def test_label_and_long_hooks_fail(self):
        self.assertTrue(any("label" in p for p in caption.problems("SAIL offer for sale: the floor was ₹148.")))
        self.assertTrue(any("chars" in p for p in caption.problems("x " * 80 + ".")))
        self.assertEqual(caption.problems(""), ["no caption"])


if __name__ == "__main__":
    unittest.main()
