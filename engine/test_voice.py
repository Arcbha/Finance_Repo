import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import voice


class VoiceTest(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        for name in ("INBOX", "TEXT", "CARDS", "HEADLINES"):          # put back afterwards: the next test file read this one's pages
            self.addCleanup(setattr, voice, name, getattr(voice, name))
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

    def test_unread_upload_fails_without_ocr(self):
        p = voice.INBOX / "new"; p.mkdir(parents=True)
        (p / "meta.json").write_text(json.dumps({"id": "new", "date": "2026-12-09", "images": ["01.jpg"]}))
        orig = voice.ocr
        voice.ocr = lambda ids=None: (_ for _ in ()).throw(RuntimeError("OCR unavailable"))
        try:
            self.assertFalse(voice.gate("x", ["anything at all here today"])[0])
        finally:
            voice.ocr = orig

    def test_editor_headlines_offer_use_rest(self):
        voice.HEADLINES = self.t / "headlines.json"
        voice.HEADLINES.write_text(json.dumps({"headlines": [{"id": "h1", "text": "The rupee blinked first", "added": "2026-12-09"},
                                                             {"id": "h2", "text": "Banks pay you to wait", "added": "2026-12-09"}]}))
        self.assertEqual(voice.settle("post-a", "Today the rupee blinked first against the dollar"), ["h1"])
        h1 = voice.headlines()[0]
        self.assertTrue(voice.resting(h1, "post-b"))          # another post waits 30 days
        self.assertIsNone(voice.resting(h1, "post-a"))        # its own post keeps it
        self.assertFalse(voice.gate("x", ["The rupee blinked first"])[1].startswith("“"))  # our own words never trip the guard


if __name__ == "__main__":
    unittest.main()
