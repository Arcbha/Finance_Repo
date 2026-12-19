"""engine/grammar.py — the slide grammar gates (E-101). Run: python3 -m pytest -q engine/test_grammar.py"""
import sys, tempfile, unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grammar as G  # noqa: E402


def blk(text, y0, fs=28, lines=1, color="rgb(0, 0, 0)", art=False):
    return {"text": text, "fs": fs, "lh": fs * 1.3, "color": color, "x0": 72, "x1": 900, "y0": y0, "y1": y0 + fs * 1.3 * lines, "lines": lines, "art": art}


def slide(n, blocks, pics=(), plates=()):
    return {"slide": n, "source": f"x#s{n}", "blocks": list(blocks), "pics": list(pics), "plates": list(plates)}


PIC = {"subject": "the NSE building", "kind": "market", "why": "the close is the market's"}


class GrammarTests(unittest.TestCase):
    def spec(self, **over):
        s = [{"type": "cover", "title": "Banks said no to the Fed.", "dek": "The US raised rates. Indian banks rose anyway."}]
        for i in range(2, 8):
            s.append({"type": "clip", "slot": "body", "heading": f"Heading {i}", "dek": "A short line that says why it matters.",
                      "block": "para", "copy": ["One idea."], "picture": {**PIC, "subject": f"subject {i}"}})
        s.append({"type": "end", "line": "Follow The Rupee Magazine", "follow": "own"})
        sp = {"slug": "x", "date": "2026-12-15", "slides": s}
        sp.update(over)
        return sp

    def run_(self, spec, res, slug="x"):
        return G.problems(slug, res=res, spec=spec)

    def test_header_band(self):
        P = self.run_(self.spec(), [slide(2, [blk("Act II · The close", 78), blk("The Rupee Magazine", 60)])])
        self.assertEqual(len(P["Header band"]), 1)
        self.assertIn("Act II", P["Header band"][0])

    def test_dek_required_and_short(self):
        sp = self.spec()
        del sp["slides"][2]["dek"]
        sp["slides"][3]["dek"] = "This is one very long sentence that goes on and on well past sixteen words so a child would lose it."
        P = self.run_(sp, [])
        self.assertTrue(any("slide 3: no `dek`" in x for x in P["Headline + dek"]))
        self.assertTrue(any("slide 4: a dek sentence" in x for x in P["Headline + dek"]))

    def test_paragraph_lines(self):
        P = self.run_(self.spec(), [slide(2, [blk("Nifty closed 25,941.95, up 222.50 points. That is a rise", 400, lines=5)])])
        self.assertEqual(len(P["Paragraphs"]), 1)

    def test_script_words_only(self):
        sp = self.spec()
        sp["slides"][2].update({"copy": ["Brent crude lost 6.5%."], "follow": {"text": "Follow The Rupee Magazine", "note": "the stage stays open on the numbers"}})
        P = self.run_(sp, [slide(3, [blk("Brent crude lost 6.5%.", 400), blk("the stage stays open on the numbers", 500), blk("Follow The Rupee Magazine", 600)])])
        self.assertEqual(len(P["Script words only"]), 1)
        self.assertIn("stage stays open", P["Script words only"][0])

    def test_body_block_and_close_format(self):
        sp = self.spec()
        sp["slides"][1].update({"slot": "data", "figures": [{"value": "25,941.95"}, {"value": "64,599.55"}]})
        P = self.run_(sp, [], slug="postmarket-2026-12-15")
        self.assertTrue(any("block: rows" in x for x in P["Body block"]))
        self.assertEqual(len(P["Close format"]), 2)
        sp["slides"][1].update({"block": "rows", "rows": [{"name": "Nifty 50", "value": "25,941.95"}, {"name": "Nifty Bank", "value": "64,599.55"}]})
        sp["slides"][5].update({"block": "numbered", "items": [{"value": "1", "text": "a"}] * 4})
        sp["slides"][6].update({"block": "bullets", "bullets": ["**a** b"] * 4})
        P = self.run_(sp, [], slug="postmarket-2026-12-15")
        self.assertEqual(P["Body block"], [])
        self.assertEqual(P["Close format"], [])

    def test_picture_plan(self):
        sp = self.spec()
        sp["slides"][3]["picture"] = {"subject": "cracked ice", "kind": "metaphor", "why": "fragile"}
        sp["slides"][4]["picture"] = dict(sp["slides"][2]["picture"])
        P = self.run_(sp, [])
        self.assertTrue(any("metaphor picture on a body slide" in x for x in P["Picture plan"]))
        self.assertTrue(any("same subject" in x for x in P["Picture plan"]))

    def test_sandwich(self):
        pic = {"src": "", "x0": 0, "y0": 0, "x1": 1080, "y1": 1350}
        P = self.run_(self.spec(), [slide(4, [], pics=[pic], plates=[{"x0": 0, "x1": 1080, "y0": 730, "y1": 1180}])])
        self.assertEqual(len(P["Picture sandwich"]), 1)
        P = self.run_(self.spec(), [slide(4, [], pics=[pic], plates=[{"x0": 0, "x1": 1080, "y0": 730, "y1": 1350}])])
        self.assertEqual(P["Picture sandwich"], [])

    def test_legibility(self):
        rng = np.random.default_rng(1)
        bare = np.full((G.H, G.W, 3), 245.0)
        bare[600:700, :, :] = rng.integers(0, 255, (100, G.W, 1))          # busy picture under the second line
        r = slide(2, [blk("calm line", 300), blk("busy line", 620)]); r["_bare"] = bare
        m = {x["text"]: x for x in G.legibility(r)}
        self.assertGreater(m["calm line"]["contrast"], 10)
        self.assertLess(m["calm line"]["busy"], 0.01)
        self.assertTrue(m["busy line"]["busy"] > G.BUSY_BODY or m["busy line"]["contrast"] < G.BODY_CONTRAST)

    def test_same_picture_crop(self):
        rng = np.random.default_rng(7)
        base = Image.fromarray(rng.integers(0, 255, (60, 48, 3), dtype=np.uint8)).resize((960, 1200), Image.BICUBIC)
        other = Image.fromarray(rng.integers(0, 255, (60, 48, 3), dtype=np.uint8)).resize((960, 1200), Image.BICUBIC)
        with tempfile.TemporaryDirectory() as t:
            a, c, o = Path(t, "a.png"), Path(t, "crop.png"), Path(t, "o.png")
            base.save(a); base.crop((200, 250, 880, 1100)).resize((960, 1200)).save(c); other.save(o)
            self.assertTrue(G.same_picture(a, c))
            self.assertFalse(G.same_picture(a, o))

    def test_applies_from_date(self):
        self.assertFalse(G.applies("postmarket-2026-12-11", {"date": "2026-12-11"}))
        self.assertTrue(G.applies("postmarket-2026-12-15", {}))


if __name__ == "__main__":
    unittest.main()
