import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

import carousel


class DailyNewsSlidesTests(unittest.TestCase):
    def test_uses_submitted_order_and_rejects_duplicate_pixels(self):
        items = [
            {"headline": "First story", "content": "First story's details.", "visual": "infographic"},
            {"headline": "Next story", "content": "Next story's details.", "visual": "background"},
        ]
        with TemporaryDirectory() as temp, patch.object(carousel, "ROOT", Path(temp)):
            root = Path(temp)
            meta = root / "news/inbox/test/meta.json"
            meta.parent.mkdir(parents=True)
            meta.write_text(json.dumps({"newsSlides": items}))
            directory = root / "studio/carousels/test"
            assets = directory / "assets"
            assets.mkdir(parents=True)
            for name, color in [("first.png", "blue"), ("second.png", "green")]:
                art = Image.new("RGB", (10, 10), color)
                art.paste("white", (0, 0, 5, 5))
                art.save(assets / name)
            spec = {"slides": [
                {"type": "cover", "title": "The day in markets"},
                {"type": "news", "visual": "infographic", "image": str((assets / "first.png").relative_to(root))},
                {"type": "news", "visual": "background", "image": str((assets / "second.png").relative_to(root))},
            ]}
            (directory / "carousel.json").write_text(json.dumps(spec))
            _, _, slides, theme = carousel.load("test")
            self.assertEqual([s["title"] for s in slides[1:]], [item["headline"] for item in items])
            for n, (slide, item) in enumerate(zip(slides[1:], items), 2):
                page = carousel.slide_html(slide, n, len(slides), carousel.THEMES[theme])
                self.assertIn(item["headline"], page)
                self.assertIn(".png", page)
            (assets / "second.png").write_bytes((assets / "first.png").read_bytes())
            with self.assertRaisesRegex(carousel.SpecError, "slide 3: its visual repeats"):
                carousel.load("test")

    def test_rejects_empty_and_overlong_editions(self):
        with TemporaryDirectory() as temp, patch.object(carousel, "ROOT", Path(temp)):
            meta = Path(temp) / "news/inbox/test/meta.json"
            meta.parent.mkdir(parents=True)
            for items in ([], [{}] * 8):
                meta.write_text(json.dumps({"newsSlides": items}))
                with self.assertRaisesRegex(carousel.SpecError, "1–7 stories"):
                    carousel.news_items("test")
