import unittest

from poster import cover_type_problems


class CoverTypographyTests(unittest.TestCase):
    spec = {"for": "carousel-cover", "created": "2026-12-06", "size": [1080, 1350]}

    def test_reports_hairlines_crop_and_headline_dominance(self):
        title = [{"l": 38, "r": 1020, "t": 120, "b": 580, "family": "Display", "bridge": .6}]
        issues = cover_type_problems(self.spec, {"title": title})
        for name in ("54 px", "32%", "hairlines"):
            self.assertTrue(any(name in issue for issue in issues), issues)

    def test_accepts_phone_readable_title(self):
        title = [{"l": 72, "r": 1000, "t": 124, "b": 446, "family": "Editorial", "bridge": 1.6}]
        self.assertEqual(cover_type_problems(self.spec, {"title": title}), [])

    def test_non_latin_does_not_need_a_latin_crossbar(self):
        title = [{"l": 72, "r": 1000, "t": 124, "b": 446, "family": "Mukta", "bridge": None}]
        self.assertEqual(cover_type_problems(self.spec, {"title": title}), [])


if __name__ == "__main__":
    unittest.main()
