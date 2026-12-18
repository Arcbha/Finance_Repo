"""Phase 2 (engine/slide_build.py) and Phase 3 (engine/fact_pack.py) checks — no network, DeepSeek mocked."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import fact_pack  # noqa: E402
import slide_build  # noqa: E402

SLUG = "zz-slide-build-test"
FACTS = [{"id": "F01", "text": "Nasdaq +3.86% to 24,353.43 on 17 Dec", "status": "OK"},
         {"id": "F02", "text": "Micron fell about 8% after the close on 17 Dec", "status": "OK"},
         {"id": "F03", "text": "Nvidia +11% on 17 Dec", "status": "HOLD"}]


def good(n, layout, fact):
    return {"layout": layout, "kicker": "The set-up", "heading": fact, "dek": "For you, the tone of the open is set abroad.",
            "block": "bullets", "bullets": ["The open follows the US."], "picture": {"subject": "a lamp", "kind": "literal",
            "why": "the open"}, "art": "a glass lamp on grey seamless", "motif": "lamp"}


class SlideBuild(unittest.TestCase):
    def setUp(self):
        self.d = ROOT / "studio/carousels" / SLUG
        self.d.mkdir(parents=True, exist_ok=True)
        (self.d / "facts.json").write_text(json.dumps({"facts": FACTS}))
        self.spec = {"slug": SLUG, "kind": "premarket", "date": "2026-12-18", "slides": [
            {"type": "cover", "clip": {"src": "x.mp4"}},
            {"type": "clip", "slot": "data", "cite": "F01"},
            {"type": "clip", "slot": "explainer", "cite": "F02"},
            {"type": "end", "slot": "end"}]}
        (self.d / "carousel.json").write_text(json.dumps(self.spec))
        self.allowed = slide_build.layouts()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_valid_and_invalid(self):
        pack = slide_build.facts(SLUG)
        s = {**self.spec["slides"][1], **good(2, "stack-bottom", "Nasdaq rose 3.86% to 24,353.43 on 17 Dec.")}
        self.assertEqual(slide_build.problems(2, s, None, None, pack, self.allowed), [])
        bad = {**s, "heading": "Nasdaq rose 4.1% on 17 Dec."}
        self.assertTrue(any("not in this slide's fact rows" in p for p in slide_build.problems(2, bad, None, None, pack, self.allowed)))
        flipped = {**s, "heading": "Nasdaq fell -3.86% on 17 Dec."}
        self.assertTrue(slide_build.problems(2, flipped, None, None, pack, self.allowed))
        same = slide_build.problems(2, s, {"layout": "stack-bottom"}, None, pack, self.allowed)
        self.assertTrue(any("repeats the previous" in p for p in same))
        held = {**s, "cite": "F03", "heading": "Nvidia rose 11% on 17 Dec."}
        self.assertTrue(any("not verified" in p for p in slide_build.problems(2, held, None, None, pack, self.allowed)))

    def test_plan_reasks_only_failing_slides(self):
        asked = []

        def fake(msg):
            want = json.loads(msg.split("Slides to ")[1].split(":\n", 1)[1].split("\n\nVisual brief")[0])
            asked.append([w["n"] for w in want])
            if len(asked) == 1:
                return {"2": good(2, "stack-bottom", "Nasdaq rose 3.86% to 24,353.43 on 17 Dec."),
                        "3": good(3, "split-vertical", "Micron fell 12% after the close.")}, {"input_tokens": 10}
            return {"3": good(3, "split-vertical", "Micron fell about 8% after the close on 17 Dec.")}, {"output_tokens": 5}

        orig = slide_build.ask
        slide_build.ask = fake
        try:
            code = slide_build.plan(SLUG)
        finally:
            slide_build.ask = orig
        self.assertEqual(code, 0)
        self.assertEqual(asked, [[2, 3], [3]])
        spec = json.loads((self.d / "carousel.json").read_text())
        self.assertEqual(spec["slides"][2]["heading"], "Micron fell about 8% after the close on 17 Dec.")
        self.assertEqual(spec["slides"][0], self.spec["slides"][0])          # the cover is never touched
        row = json.loads((self.d / "stages.jsonl").read_text().splitlines()[-1])
        self.assertEqual((row["stage"], row["calls"], row["status"]), ("slide-build", 2, "ok"))

    def test_switch_off_refuses(self):
        r = subprocess.run([sys.executable, str(ROOT / "engine/slide_build.py"), "plan", SLUG], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Phase 2 is off", r.stderr)


class FactPack(unittest.TestCase):
    def test_dates_are_not_figures(self):
        figs = sorted("".join(x) for x in fact_pack.norm_figs("Nasdaq +3.86% to 24,354 on Thu 17 Dec 2026 at 6:33 IST; S&P 500 up"))
        self.assertEqual(figs, ["24354", "3.86%"])

    def test_two_sources_ok_one_hold_none_dropped(self):
        texts = {"S01": "Nasdaq rose 3.86% to 24,353.43 on Thursday.", "S02": "The Nasdaq gained 3.86% to 24,353.43.",
                 "S03": "Nvidia jumped 8.5%."}
        rows = {r["id"]: r["status"] for r in fact_pack.check([
            {"id": "F01", "text": "Nasdaq +3.86% to 24,353.43 on 17 Dec"}, {"id": "F02", "text": "Nvidia +11% on 17 Dec"},
            {"id": "F03", "text": "Nvidia +8.5%"}], texts)}
        self.assertEqual(rows, {"F01": "OK", "F02": "DROPPED", "F03": "HOLD"})


if __name__ == "__main__":
    unittest.main()
