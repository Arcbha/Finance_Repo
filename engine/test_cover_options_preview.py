"""premarket-2026-12-23-v9 (2026-12-23): the first live controller run bought both covers, then parked nowhere — the pick stage's
`carousel.py --options` read slide 1's "poster", which only cover_build finish sets, and said "no cover options". The offline
rehearsal writes the pick itself, so it never ran this branch."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import carousel


class CoverOptionsPreviewTest(unittest.TestCase):
    def test_options_shown_before_the_cover_is_finished(self):
        with tempfile.TemporaryDirectory() as t:
            root, slug = Path(t), "premarket-2099-01-01"
            post = root / "studio/carousels" / slug
            post.mkdir(parents=True)
            (post / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover", "title": "A claim"}]}))
            (root / "studio/previews").mkdir(parents=True)
            concepts = root / "studio/posters" / f"{slug}-cover" / "concepts"
            concepts.mkdir(parents=True)
            (concepts / "concepts.json").write_text(json.dumps({"chosen": "c", "concepts": [
                {"id": "a", "kind": "same-art", "src": f"studio/posters/{slug}-cover/concepts/a.jpg"},
                {"id": "c", "kind": "wild", "src": f"studio/posters/{slug}-cover/concepts/c.jpg"}]}))
            with patch.object(carousel, "ROOT", root):
                carousel.options_preview(slug)
            entry, = json.loads((root / "studio/previews/index.json").read_text())["carousels"]
        self.assertEqual(entry["audit"], "CHOOSE")
        self.assertEqual([o["id"] for o in entry["coverOptions"]["options"]], ["a", "c"])
        self.assertTrue(entry["slides"][0]["src"].endswith("/c.jpg"))       # the studio's pick shows first

    def test_no_cover_slide_still_none(self):
        self.assertIsNone(carousel.cover_options({"slides": [{"type": "text"}]}, "x"))


if __name__ == "__main__":
    unittest.main()
