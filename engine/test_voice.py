import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import voice


class VoiceTest(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        voice.INBOX, voice.TEXT, voice.CARDS = self.t / "inbox", self.t / "text", self.t / "cards"
        voice.TEXT.mkdir(parents=True)
        (voice.TEXT / "p1.txt").write_text("Sensex sheds 900 points as foreign funds flee banking stocks\nRupee hits record low")

    def test_copy_guard(self):
        self.assertTrue(voice.copied("Foreign funds flee banking stocks today"))
        self.assertFalse(voice.copied("Overseas investors dumped lenders as the index fell"))
        self.assertFalse(voice.copied("as it is in the"))          # stopword runs never count
        ok, seen = voice.gate("x", ["Sensex sheds 900 points as funds exit"])
        self.assertFalse(ok)

    def test_card_quote_limit(self):
        self.assertTrue(voice.quoted_runs("Template like: foreign funds flee banking"))
        self.assertFalse(voice.quoted_runs("[Index] [hard verb] [points] as [actor] [verb] [sector]"))

    def test_rotate_keeps_pinned(self):
        for i, (d, pin) in enumerate([("2026-01-01", False), ("2026-01-01", True)]):
            p = voice.INBOX / f"u{i}"; p.mkdir(parents=True)
            (p / "meta.json").write_text(json.dumps({"id": f"u{i}", "date": d, "pinned": pin}))
        self.assertEqual(voice.rotate(35), 1)
        self.assertEqual([j["id"] for j in voice.items(False)], ["u1"])

    def test_empty_shelf_passes(self):
        (voice.TEXT / "p1.txt").unlink()
        self.assertTrue(voice.gate("x", ["anything at all here today"])[0])


if __name__ == "__main__":
    unittest.main()
