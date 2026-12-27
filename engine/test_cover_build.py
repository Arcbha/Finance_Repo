"""Phase 4 (engine/cover_build.py) — the cover spec, words kept off the art, no paid picture for a failing spec. No network."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import cover_build  # noqa: E402

COLOR = {"chosen_by": "colorist", "base": "#EDEDE9", "ground": ["#EDEDE9"], "type": "#17191E", "type_soft": "#55595F",
         "loss": "#A8231A", "plate": "#F7F7F4"}


def option(oid, kind):
    return {"id": oid, "kind": kind, "title": "t", "idea": "i", "beats": "b", "art": {"prompt": "a lamp, no text, no letters"},
            "label": {"text": "2 January · Open", "x": 60, "y": 150, "size": 28, "ink": "type_soft"},
            "claim": {"lines": ["Chips surged.", "Nifty may *rise*."], "x": 60, "y": 222, "w": 700, "size": 96, "emph": "loss"},
            "dek": {"lines": ["Micron's outlook fell short."], "x": 60, "y": 1100, "w": 800, "size": 44}}


class CoverBuild(unittest.TestCase):
    def setUp(self):
        self.spec = {"options": [option("a", "same-art"), option("c", "wild")], "chosen": "a"}

    def test_a_good_spec_passes(self):
        self.assertEqual(cover_build.problems(self.spec, COLOR, "premarket"), [])

    def test_spec_problems(self):
        bad = json.loads(json.dumps(self.spec))
        a = bad["options"][0]
        a["claim"]["lines"] = ["Chips surged overnight and India's open points up while Micron warns everybody today."]
        a["claim"]["ink"] = "#FF0000"                       # a hex, not a colorist token
        a["dek"]["y"] = 1300                                # into the footer
        a["label"]["text"] = "Today"
        bad["options"][1]["kind"] = "push"
        why = " | ".join(cover_build.problems(bad, COLOR, "premarket"))
        for want in ("claim 13 words", "not a color.json token", "leaves the safe frame", "date label", "want one each of"):
            self.assertIn(want, why)

    def balloon(self, top):
        """a plain sky with one big round subject starting at `top`, as option a of premarket-2026-12-23"""
        im = Image.new("RGB", (1080, 1350), "#D9D0EE")
        ImageDraw.Draw(im).ellipse((335, top, 845, top + 520), fill="#EF6248")
        o = option("a", "same-art")
        o["claim"].update(lines=["Nifty wakes up", "after a *fall*"], y=220, w=966, size=124)
        o["dek"].update(lines=["Nifty closed down 0.38% at 25,465.20.", "Today starts from that lower close."], y=508, w=960)
        return o, im

    def test_words_on_the_subject_move_off_it_before_any_plate(self):
        """the dek's white box hid the balloon's top, and the animation was bought and then refused (E-143)"""
        o, im = self.balloon(554)
        notes = cover_build.settle(o, im, COLOR)
        self.assertIn("moved up", notes[0])
        self.assertFalse(any(o[k].get("plate") for k in ("label", "claim", "dek")), notes)
        self.assertGreaterEqual(554 + o["art"]["shift"], o["dek"]["y"] + 2 * 53 + cover_build.AIR - 12)     # air between them
        self.assertEqual(cover_build.problems({"options": [o, option("c", "wild")], "chosen": "a"}, COLOR, "premarket"), [])
        html = cover_build.page(o, COLOR, "x.png", "t")
        self.assertEqual(html.count('id="art"'), 1)
        self.assertIn("scaleY(-1)", html)                                # the sky above goes on in its own pixels
        self.assertIn(f'top:{o["art"]["shift"]}px', html)

    def test_new_words_leave_the_picture_where_its_clip_was_filmed(self):
        """shorter words would do with less room: the picture stays, so the bought clip still fits it (midday-2026-12-17-v2, E-343)"""
        import copy
        import tempfile
        from pathlib import Path
        first, im = self.balloon(554)
        plain = copy.deepcopy(first)
        cover_build.settle(first, im, COLOR)
        was = first["art"]["shift"]
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            self.assertEqual(cover_build.standing(d, "x.png"), 0)
            (d / "poster.html").write_text(cover_build.page(first, COLOR, "x.png", "t"))
            self.assertEqual((cover_build.standing(d, "x.png"), cover_build.standing(d, "another.png")), (was, 0))
        shorter = copy.deepcopy(plain)
        shorter["dek"].update(lines=["Nifty closed down 0.38%."])
        free = copy.deepcopy(shorter)
        cover_build.settle(free, im, COLOR)
        self.assertLess(free["art"].get("shift") or 0, was)               # what moved the picture away from its clip
        shorter["art"] = {**(shorter.get("art") or {}), "shift": was}
        cover_build.settle(shorter, im, COLOR)
        self.assertEqual(shorter["art"]["shift"], was)
        self.assertFalse(any(shorter[k].get("plate") for k in ("label", "claim", "dek")))
        longer = copy.deepcopy(plain)                                     # words that no longer clear it there still find their place
        longer["art"] = {**(longer.get("art") or {}), "shift": 12}
        cover_build.settle(longer, im, COLOR)
        self.assertEqual(longer["art"]["shift"], was)

    def test_a_subject_that_fills_the_frame_keeps_the_plate(self):
        o, im = self.balloon(250)
        was = [o[k]["y"] for k in ("label", "claim", "dek")]
        cover_build.settle(o, im, COLOR)
        self.assertEqual([o[k]["y"] for k in ("label", "claim", "dek")], was)
        self.assertEqual((o["dek"].get("plate"), o["art"].get("shift")), ("plate", None))

    def test_a_calm_cover_is_left_as_the_artist_set_it(self):
        o, im = self.balloon(700)
        self.assertEqual(cover_build.settle(o, im, COLOR), [])
        self.assertEqual(o["dek"]["y"], 508)

    def test_small_type_a_hair_over_the_line_takes_the_darker_ink(self):
        """4.6:1 passed on one machine and failed the pixel gate on GitHub (E-155)"""
        o, _ = self.balloon(700)
        im = Image.new("RGB", (1080, 1350), "#D6CDEB")
        notes = cover_build.settle(o, im, COLOR)
        self.assertEqual((o["label"].get("ink"), len(notes)), ("type", 1), notes)

    def test_words_never_sit_on_art(self):
        flat = Image.new("RGB", (1080, 1350), "#EDEDE9")
        o = option("a", "same-art")
        self.assertEqual(cover_build.settle(o, flat, COLOR), [])
        crossed = flat.copy()
        ImageDraw.Draw(crossed).line((100, 200, 400, 420), fill="#000000", width=4)      # an antenna through the claim
        o = option("a", "same-art")
        notes = cover_build.settle(o, crossed, COLOR)
        self.assertEqual(o["claim"].get("plate"), "plate", notes)
        dark = Image.new("RGB", (1080, 1350), "#16379C")                                     # a dark flat ground
        o = option("a", "same-art")
        cover_build.settle(o, dark, COLOR)
        self.assertNotIn("plate", o["dek"])
        self.assertIn(o["dek"]["ink"], ("plate", "base", "white"))                           # a light approved ink

    def test_label_checked_in_the_ink_it_renders(self):
        # premarket-2026-12-22 test 2: settle checked the label in `type`, page() drew it in `type_soft` → 4.0:1 on pink art
        pink = Image.new("RGB", (1080, 1350), "#F2A1B4")
        color = dict(COLOR, type="#17191E", type_soft="#5E4766")
        o = option("a", "same-art")
        del o["label"]["ink"]
        cover_build.settle(o, pink, color)
        self.assertNotEqual(o["label"].get("ink", "type_soft"), "type_soft")

    def test_emphasis_ink_must_read_too(self):
        # premarket-2026-12-22 test 2: the claim read in `type`, its *word* in `loss` was 2.9:1 on fuchsia silk
        silk = Image.new("RGB", (1080, 1350), "#C8577F")
        o = option("a", "same-art")
        notes = cover_build.settle(o, silk, COLOR)
        self.assertNotEqual(o["claim"].get("emph"), "loss", notes)

    def test_no_picture_bought_for_a_failing_spec(self):
        d = ROOT / "studio/posters/zz-cover-build-test-cover"
        d.mkdir(parents=True, exist_ok=True)
        try:
            bad = json.loads(json.dumps(self.spec))
            bad["options"][0]["claim"]["size"] = 40
            (d / "cover-spec.json").write_text(json.dumps(bad))
            (d / "color.json").write_text(json.dumps(COLOR))
            calls = []
            orig = subprocess.run
            subprocess.run = lambda *a, **k: calls.append(a) or subprocess.CompletedProcess(a, 0, "{}", "")
            try:
                self.assertEqual(cover_build.options("zz-cover-build-test"), 3)
                self.assertEqual(cover_build.finish("zz-cover-build-test"), 3)
            finally:
                subprocess.run = orig
            self.assertEqual(calls, [])
            self.assertEqual(json.loads((d / "cover-spec.json").read_text()), bad)          # the artist's spec is never rewritten
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_single_option_records_only_one_purchase(self):
        import tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp, patch.object(cover_build, "ROOT", Path(temp)):
            d = cover_build.folder("trial")
            asset = d / "assets/seedream/option-a.png"
            asset.parent.mkdir(parents=True)
            (d / "cover-spec.json").write_text(json.dumps(self.spec))
            (d / "color.json").write_text(json.dumps(COLOR))
            def fake(cmd, **kwargs):
                if cmd[1].endswith("seedream.py"):
                    Image.new("RGB", (1080, 1350), "#EDEDE9").save(asset)
                    receipt = {"path": str(asset.relative_to(temp)), "usage": {"spend": 0.035}}
                    return subprocess.CompletedProcess(cmd, 0, json.dumps(receipt), "")
                return subprocess.CompletedProcess(cmd, 0)
            with patch.object(subprocess, "run", side_effect=fake):
                self.assertEqual(cover_build.finish("trial"), 0)
                self.assertEqual(cover_build.finish("trial"), 0)
            receipt = json.loads((d / "cover-image-trial.jsonl").read_text())
            self.assertEqual(receipt["estimated_usd"], 0.035)
            self.assertTrue((d / "poster.html").is_file())

    def test_switch_off_refuses(self):
        r = subprocess.run([sys.executable, str(ROOT / "engine/cover_build.py"), "options", "zz-none"], capture_output=True, text=True)
        self.assertIn("Phase 4 is off", r.stderr)


    def test_a_label_without_a_width_gets_the_one_it_needs(self):
        """"20 December" needs 184 px and our estimate gave 182: smaller type only made the estimate smaller (E-380)"""
        spec = {"options": [{"id": "a", "kind": "same-art", "title": "t", "label": {"text": "20 December", "x": 60, "y": 760, "size": 28},
                             "claim": {"lines": ["NSE now counts"], "x": 60, "y": 828, "w": 960, "size": 96}}]}
        self.assertEqual(cover_build.preflight(spec, COLOR, fit=True), [])
        self.assertEqual(spec["options"][0]["label"]["size"], 28)

    def test_preflight_fits_a_wrapping_dek_by_code(self):
        """premarket-2026-12-22 test 6: a 2-line dek in a 700 px block wrapped "a / cheaper / global"; the fit pass sizes it down
        so every given line sets on one line, and the check then passes (no model call)."""
        spec = {"options": [option("c", "wild")]}
        spec["options"][0]["dek"] = {"lines": ["For gold investors in India, a cheaper", "global price tells only part of the story."],
                                     "x": 60, "y": 1020, "w": 700, "size": 44}
        bad = cover_build.preflight(json.loads(json.dumps(spec)), COLOR)
        if not bad:
            self.skipTest("no browser here")
        self.assertTrue(any("wrap" in b or "px wide" in b for b in bad), bad)
        self.assertEqual(cover_build.preflight(spec, COLOR, fit=True), [])
        self.assertLess(spec["options"][0]["dek"]["size"], 44)
        self.assertGreaterEqual(spec["options"][0]["dek"]["size"], cover_build.MIN_SIZE["dek"])

    def test_a_claim_too_tall_is_set_again_by_code(self):
        """premarket-2026-12-23, live: five lines at 124 px (620 px as a block, 647 px as letters, E-607) stopped the 7:00 post after two Opus calls (E-136)"""
        spec = {"options": [option("c", "wild")]}
        spec["options"][0]["claim"].update(lines=["US chips", "fell.", "Your", "portfolio", "*felt it.*"], x=60, y=222, w=600, size=124)
        spec["options"][0]["dek"] = {"lines": ["AMD fell 8%."], "x": 60, "y": 1000, "w": 600, "size": 44}
        before = json.loads(json.dumps(spec))
        bad = cover_build.preflight(spec, COLOR)
        if not bad:
            self.skipTest("no browser here")
        self.assertIn("647 px tall", " ".join(bad))
        ladder = lambda s: [] if s["options"][0]["claim"]["size"] in (96, 118, 128, 140) else ["c: off the ladder"]      # noqa: E731
        self.assertEqual(cover_build.fit_type(spec, COLOR, None, ladder), [])
        words = lambda s: " ".join(s["options"][0]["claim"]["lines"]).replace("*", "")      # noqa: E731
        self.assertEqual(words(spec), words(before))
        self.assertLessEqual(len(spec["options"][0]["claim"]["lines"]), 4)
        refused = json.loads(json.dumps(before))
        self.assertEqual(cover_build.fit_type(refused, COLOR, None, lambda s: ["c: no"]), bad)
        self.assertEqual(refused, before)                      # nothing passed: the answer stays as Opus gave it

    def test_restacked_moves_the_blocks_with_the_claim(self):
        """test 50 (midday-2026-12-17-v2, E-242): a claim set again on 4 lines at 96 px ran into the dek 36 px under it"""
        o = option("a", "same-art")
        o["claim"].update(lines=["a b", "c d", "e f"], y=222)
        o["dek"]["y"] = 546
        four = {**o["claim"], "lines": ["a", "b c", "d e", "f"]}
        cands = list(cover_build.restacked(o, four))
        self.assertEqual(cands[0]["dek"]["y"], 546)                         # first as Opus placed it
        self.assertEqual(cands[1]["dek"]["y"], 642)                         # then the dek 96 px lower, its gap kept
        self.assertEqual(cands[1]["label"]["y"], 150)                       # the label above stays
        self.assertEqual(len(cands), 2)                                     # pulled up, the label would enter the 124 px band
        low = option("c", "wild")
        low["claim"].update(lines=["a b", "c d", "e f"], y=806)
        low["label"]["y"], low["dek"]["y"] = 738, 1128
        c = list(cover_build.restacked(low, {**low["claim"], "lines": ["a", "b c", "d e", "f"]}))
        self.assertEqual(len(c), 2)                                         # the dek can't go lower: no push-down setting
        self.assertEqual((c[1]["claim"]["y"], c[1]["label"]["y"], c[1]["dek"]["y"]), (710, 642, 1128))
        self.assertEqual(len(list(cover_build.restacked(o, {**o["claim"], "lines": ["a b c", "d e f"]}))), 1)    # shorter: as it is

    def test_a_four_line_claim_pushes_the_dek_down(self):
        """test 50: "Manappuram Finance lends / against a moving / gold price" fits only on 4 lines at 96 px; the dek moves with it"""
        spec = {"options": [option("a", "same-art"), option("c", "wild")]}
        for o in spec["options"]:
            o["claim"].update(lines=["Manappuram Finance lends", "against a moving", "*gold* price"], w=960, size=96)
            o["dek"].update(y=546, w=960)
        spec["options"][1]["claim"]["y"], spec["options"][1]["label"]["y"], spec["options"][1]["dek"]["y"] = 806, 738, 1128
        bad = cover_build.preflight(json.loads(json.dumps(spec)), COLOR)
        if not bad:
            self.skipTest("no browser here")
        ladder = lambda s: [f"{o['id']}: off the ladder" for o in s["options"] if o["claim"]["size"] not in (96, 118, 128, 140)]  # noqa: E731
        self.assertEqual(cover_build.fit_type(spec, COLOR, None, ladder), [])
        a, c = spec["options"]
        self.assertGreaterEqual(a["dek"]["y"], a["claim"]["y"] + len(a["claim"]["lines"]) * a["claim"]["size"])
        self.assertGreaterEqual(c["dek"]["y"], c["claim"]["y"] + len(c["claim"]["lines"]) * c["claim"]["size"])

    def test_a_fitted_option_is_kept_when_the_other_fails(self):
        """test 50: fit_type threw away an option it had fitted because the other still failed; now only the other is asked"""
        spec = {"options": [option("a", "same-art"), option("c", "wild")]}
        for o in spec["options"]:
            o["claim"].update(lines=["US chips", "fell.", "Your", "portfolio", "*felt it.*"], w=600, size=124)
            o["dek"]["y"] = 1000
        if not cover_build.preflight(json.loads(json.dumps(spec)), COLOR):
            self.skipTest("no browser here")
        only_a = lambda s: [] if s["options"][0]["id"] == "a" and len(s["options"]) == 1 else ["c: refused"]    # noqa: E731
        left = cover_build.fit_type(spec, COLOR, None, only_a)
        self.assertTrue(left and all(x.startswith("c:") for x in left), left)
        self.assertLessEqual(len(spec["options"][0]["claim"]["lines"]), 4)                  # a kept as fitted

    def test_a_box_too_narrow_for_its_dek_grows_when_smaller_type_is_refused(self):
        """E-520: a dek 22 px wider than its box asked Opus a second time (9,500 tokens), with half the cover free beside it"""
        spec = {"options": [option("a", "same-art")]}
        spec["options"][0]["dek"].update(lines=["Shares must be in your", "account by 30 December."], w=470, size=44, x=60)
        if not cover_build.preflight(json.loads(json.dumps(spec)), COLOR):
            self.skipTest("no browser here")
        full = lambda s: [f"{o['id']}: dek too small" for o in s["options"] if o["dek"]["size"] < 44]  # noqa: E731
        self.assertEqual(cover_build.fit_type(spec, COLOR, None, full), [])
        self.assertTrue(spec["options"][0]["dek"]["size"] == 44 and spec["options"][0]["dek"]["w"] > 470)

    def test_a_comma_after_a_figure_is_no_part_of_it(self):
        """E-520: "regains ₹3,000," was refused as a figure no fact holds"""
        self.assertEqual(cover_build.cover_figures({"claim": {"lines": ["Bosch regains ₹3,000,", "still *down* over 6%"]}}), ["₹3,000", "6%"])
        import creative_director
        self.assertTrue(creative_director.says_what_changed("Scripbox Wealth Managers privately files to go public"))
        self.assertFalse(creative_director.says_what_changed("Manappuram Finance lends against gold"))

    def test_broken_lines_keep_words_order_and_marks(self):
        self.assertEqual(cover_build.broken(["Oil *fell", "again* today"], 2), ["Oil *fell*", "*again* today"])
        self.assertIsNone(cover_build.broken(["One", "two"], 3))


if __name__ == "__main__":
    unittest.main()


def test_the_clip_is_told_to_leave_the_words_space_empty_and_a_bought_one_keeps_its_order():
    """10 of 29 first clips of 20-26 December moved behind the words: their order never named that space (E-560)"""
    words = {"label": {"text": "26 December", "x": 60, "y": 130, "size": 28}, "claim": {"lines": ["Two", "lines"], "x": 60, "y": 200, "w": 700, "size": 96}}
    o = {**words, "motion": {"action": "The beam tilts.", "still": "The hand stays still."}}
    order = cover_build.held_still(o, {})
    assert order.startswith("The hand stays still. The empty area at the top of the picture stays empty")
    assert "at the bottom" in cover_build.held_still({**o, "label": None, "claim": {**words["claim"], "y": 900}}, {})
    assert "around the moving" in cover_build.held_still({**o, "dek": {"lines": ["Below"], "x": 60, "y": 1100, "size": 44}}, {})
    assert cover_build.held_still({"motion": {"action": "The beam tilts."}}, {}) == ""
    assert cover_build.held_still(o, {"action": "The beam tilts.", "still": "The hand stays still."}) == "The hand stays still."       # bought before this rule
    assert cover_build.held_still(o, {"action": "The beam tilts.", "still": order}) == order
    assert cover_build.held_still(o, {"action": "The pans dip.", "still": "The hand stays still."}) == order
