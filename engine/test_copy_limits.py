import re
import unittest

import copy_bench
import slide_build


class CopyLimits(unittest.TestCase):
    def test_visible_block(self):
        slide = dict(heading="Opening bell", dek="Markets rise", block="bullets",
                     bullets=["Banks gain"], copy=["Opening bell", "Markets rise", "Banks gain"])
        self.assertEqual(slide_build.visible_words(slide), 6)
        self.assertEqual(slide_build.slide_word_limit(slide), 38)
        self.assertEqual(slide_build.slide_word_limit(dict(slide, slot="proof")), 50)

    def test_saved_audit_limits(self):
        count = 0
        for slug in copy_bench.DEFAULT:
            spec = slide_build.load(slug)
            audit = (slide_build.folder(slug) / "audit.txt").read_text()
            line = next(x for x in audit.splitlines() if "words/limit per slide" in x)
            limits = dict(re.findall(r"(\d+):\d+/(\d+)", line))
            for n in slide_build.open_slides(spec, overwrite=True):
                self.assertEqual(slide_build.slide_word_limit(spec["slides"][n-1]), int(limits[str(n)]), (slug, n))
                count += 1
        self.assertEqual(count, 47)

    def test_locked_body_never_expands_limit(self):
        s = dict(slot="proof", lockedCopy={"heading":"Keep"}, shippedWords=32)
        self.assertEqual(slide_build.copy_limit(s), 32)
        self.assertEqual(slide_build.copy_limit(dict(s, shippedWords=62)), 50)
        self.assertEqual(slide_build.copy_limit(dict(s, shippedWords=0)), 50)
