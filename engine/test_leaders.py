import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import leaders


class LeaderTests(unittest.TestCase):
    def post(self, notes, strategy="", car=None):
        d = Path(tempfile.mkdtemp())
        (d / "notes.md").write_text(notes)
        if strategy:
            (d / "cover-strategy.md").write_text(strategy)
        if car is not None:
            (d / "carousel.json").write_text(json.dumps(car))
        return d

    def test_tata_story_without_face_fails_strategy_and_gate(self):
        d = self.post("# Tata Sons v. RBI — the listing fight", "Cover: a storybook garden keeper, cows, no real person.")
        ok, why = leaders.strategy(d)
        self.assertFalse(ok); self.assertIn("Noel Tata", why)
        applies, ok, _ = leaders.check(d)
        self.assertTrue(applies); self.assertFalse(ok)

    def test_strategy_naming_the_face_passes(self):
        d = self.post("# Tata Sons listing", "Cover: N Chandrasekaran, real photo, duotone, cut out over the board table.")
        self.assertTrue(leaders.strategy(d)[0])

    def test_reasoned_none_passes(self):
        d = self.post("# Reliance in the Nifty's top weights", "No leader face: index-weight roundup, the company is one of ten names here")
        self.assertTrue(leaders.strategy(d)[0])

    def test_face_name_alone_matches(self):
        self.assertEqual([g["name"] for g in leaders.hits("Mukesh Ambani says")], ["Reliance"])

    def test_no_false_hits(self):
        self.assertEqual(leaders.hits("SAIL OFS: the data, the floor price, an eternal question; hola"), [])

    def test_recorded_photo_passes_gate(self):
        d = self.post("Adani Ports results", car={"leaderFace": {"person": "Karan Adani", "slide": 1, "photo": "assets/k.jpg", "source": "https://x"}})
        (d / "assets").mkdir(); (d / "assets/k.jpg").write_bytes(b"x")
        self.assertTrue(leaders.check(d)[1])


if __name__ == "__main__":
    unittest.main()
