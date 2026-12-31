"""Phase 2 (engine/slide_build.py) and Phase 3 (engine/fact_pack.py) checks — no network, DeepSeek mocked."""
import json

import pytest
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
            "block": "bullets", "bullets": ["The open follows the US.", "Chip makers led the move.", "Traders read it before the bell."], "picture": {"subject": "a lamp", "kind": "literal",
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

    def test_a_body_line_loses_the_heading_figure_it_repeats(self):
        # test 21, third try (2026-12-24): five rounds kept "to $3,706.70 per ounce" under a heading with the same price (E-182)
        s = {"heading": "Spot gold climbs to $3,706.70 per ounce", "dek": "A weaker dollar helped.",
             "copy": ["Spot gold rose 1.3% of its Thursday value to $3,706.70 per ounce by 2:02 p.m. ET.", "Short-covering lifted metals."]}
        self.assertTrue(slide_build.heading_echo(s))
        self.assertEqual(s["copy"][0], "Spot gold rose 1.3% of its Thursday value by 2:02 p.m. ET.")
        s = {"heading": "Nifty ends flat at 25,660.25", "copy": ["The Nifty 50 closed at 25660.25.", "Banks gained 0.4% while IT fell."]}
        slide_build.heading_echo(s)
        self.assertEqual(s["copy"], ["Banks gained 0.4% while IT fell."])          # a line left with nothing to say goes
        line = "GIFT Nifty (overnight Nifty futures) was at 25,781.00, +0.29% vs previous close of 25,706.50 for these futures."
        s = {"heading": "GIFT Nifty at 25,781.00", "copy": [line]}
        self.assertEqual(slide_build.heading_echo(s), [])                           # the market line the audit reads stays whole
        import editorial
        s = {"heading": "Voltamp gets ₹341.5 crore order", "copy": ["The ₹341.5 crore order is due in 16 months, from GETCO."]}
        slide_build.heading_echo(s)
        self.assertFalse(editorial.copy_issues([s["heading"], *s["copy"]]))

    def test_a_body_that_stays_too_long_is_shortened_by_code(self):
        """paid midday test of 2026-12-24: 55 words of 50 after four calls stopped the post (E-180)"""
        body = ("Aditya Infotech (the company behind CP Plus cameras) unlocks 20% of its equity on 4 February. Owners may not sell on that day. "
                "The stock has run far ahead of the price that IPO buyers paid. Many other companies face the same kind of date before the end of March.")
        s = {"block": "para", "heading": "Aditya Infotech gained 552%", "dek": "Early owners have a gain to take.", "copy": [body]}
        self.assertGreater(slide_build.visible_words(s), slide_build.copy_limit(s))
        self.assertFalse(slide_build.shorten({"slides": [s]}, 1, lambda: ["still wrong"]))
        self.assertEqual(s["copy"], [body])                      # nothing changes when no shorter version passes
        self.assertTrue(slide_build.shorten({"slides": [s]}, 1, lambda: None))
        self.assertLessEqual(slide_build.visible_words(s), slide_build.copy_limit(s))
        self.assertIn("Owners may not sell on that day.", s["copy"][0])        # the sentence that limits the claim stays

    def test_a_deep_dives_body_limit_is_checked_before_the_pictures(self):
        s = {**self.spec["slides"][1], **good(2, "stack-bottom", "Nasdaq rose 3.86% to 24,353.43 on 17 Dec."), "block": "para", "bullets": None,
             "dek": "The tone is set abroad.", "copy": ["Shares there " + "moved " * 23 + "again."]}
        spec = {**self.spec, "slides": [self.spec["slides"][0], s, *self.spec["slides"][2:]]}
        found = lambda sp: [x for x in slide_build.check_all(sp, [2], slide_build.facts(SLUG), self.allowed).get(2, []) if "under the dek" in x]  # noqa: E731
        self.assertEqual(len(found({**spec, "shape": "panorama"})), 1)
        self.assertEqual(found(spec), [])

    def test_the_slide_that_can_change_is_asked(self):
        """paid midday test of 2026-12-24: slide 4's locked dek held the figure, slide 3's written body repeated it, slide 4 was asked (E-186)"""
        said = "slide 3: 222.04 crore already said on slide 2 — give it one home and say something new"
        slides = [{}, {"lockedCopy": {"heading": "The exchange unlocks 90%"}}, {"lockedCopy": {"dek": "222.04 crore shares at ₹2,629"}}]
        self.assertTrue(slide_build.blame(said, slides).startswith("slide 2: leave 222.04 crore out"))
        slides[1]["lockedCopy"]["dek"] = "222.04 crore shares open"
        self.assertEqual(slide_build.blame(said, slides), said)             # both locked: nothing to move
        self.assertEqual(slide_build.blame("slide 3: other", slides), "slide 3: other")

    def test_rupees_are_written_one_way(self):
        rows = fact_pack.check([{"id": "F01", "text": "NSE trades at Rs 2,629", "sources": ["S01"]}], {"S01": "NSE shares were at Rs 2,629 on Friday."}, True)
        self.assertEqual((rows[0]["text"], rows[0]["status"]), ("NSE trades at ₹2,629", "OK"))
        self.assertEqual(slide_build.cleaned(["worth Rs. 574 a share"]), ["worth ₹574 a share"])

    def test_a_finished_slide_is_read_whole_before_the_plan_is_done(self):
        """every answer passed, and the assembled slide still says more than its facts: held, not done (E-703)"""
        import deal_words
        good_two = lambda msg: ({"2": good(2, "stack-bottom", "Nasdaq rose 3.86% to 24,353.43 on 17 Dec."), "3": good(3, "split-vertical", "Micron fell about 8% after the close on 17 Dec.")}, {})  # noqa: E731
        orig, asked = (deal_words.unproven, deal_words.plan_faults), []
        try:
            deal_words.unproven = lambda *a: ["slide 2: says more than its fact"]
            self.assertEqual(slide_build.plan(SLUG, ask_fn=good_two), 3)
            deal_words.unproven, deal_words.plan_faults = orig[0], lambda *a: ["slide 2: long done"]
            self.assertEqual(slide_build.plan(SLUG, overwrite=True, ask_fn=lambda msg: asked.append(msg)), 3)
            self.assertEqual(asked, [])          # nothing is asked for under a headline no writer may change
        finally:
            deal_words.unproven, deal_words.plan_faults = orig

    def test_plan_reasks_only_failing_slides(self):
        asked = []

        def fake(msg):
            want = json.loads(msg.split("Slides to ")[1].split(":\n", 1)[1].split("\n\nVisual brief")[0])
            asked.append([w["n"] for w in want])
            if len(asked) == 1:
                return {"2": good(2, "stack-bottom", "Nasdaq rose 3.86% to 24,353.43 on 17 Dec."),
                        "3": good(3, "split-vertical", "Micron fell 12% after the close.")}, {"input_tokens": 10}
            return {"3": good(3, "split-vertical", "Micron fell about 8% after the close on 17 Dec.")}, {"output_tokens": 5}

        orig, book, booked = slide_build.ask, slide_build.step_result.deepseek_call, []
        slide_build.ask, slide_build.step_result.deepseek_call = fake, lambda slug, step, usage: booked.append((step, usage))
        try:
            code = slide_build.plan(SLUG)
        finally:
            slide_build.ask, slide_build.step_result.deepseek_call = orig, book
        self.assertEqual(code, 0)
        self.assertEqual(asked, [[2, 3], [3]])
        self.assertEqual(booked, [("slides", {"input_tokens": 10}), ("slides-again", {"output_tokens": 5})])     # one step row per request
        spec = json.loads((self.d / "carousel.json").read_text())
        self.assertEqual(spec["slides"][2]["heading"], "Micron fell about 8% after the close on 17 Dec.")
        self.assertEqual(spec["slides"][0], self.spec["slides"][0])          # the cover is never touched
        row = json.loads((self.d / "stages.jsonl").read_text().splitlines()[-1])
        self.assertEqual((row["stage"], row["calls"], row["status"]), ("slide-build", 2, "ok"))

    def test_unchanged_invalid_answer_stops_after_one_retry(self):
        from unittest.mock import patch
        reply = {"2": good(2, "stack-bottom", "Nasdaq rose 99%")}
        with patch.object(slide_build, "ask", return_value=(reply, {})) as ask:
            self.assertEqual(slide_build.plan(SLUG, nums=[2]), 3)
        self.assertEqual(ask.call_count, 2)

    def test_one_valid_citation_cannot_hide_missing_one(self):
        slide = {**good(2, "stack-bottom", "Nasdaq rose 3.86%"), "cite": ["F01", "F99"]}
        problems = slide_build.problems(2, slide, None, None, slide_build.facts(SLUG), self.allowed)
        self.assertTrue(any("F99" in p for p in problems))

    def test_cross_story_direction_is_refused(self):
        """review 2026-12-18 #2: a falling company may not become rising because another fact in the pack rose"""
        (self.d / "facts.json").write_text(json.dumps({"facts": FACTS + [
            {"id": "F04", "text": "Micron fell 5% on 17 Dec", "status": "OK"},
            {"id": "F05", "text": "Infosys rose 2% on 17 Dec", "status": "OK"}]}))
        pack = slide_build.facts(SLUG)
        s = {"type": "clip", "cite": "F04", **good(2, "stack-bottom", "Micron rose 5% on 17 Dec.")}
        self.assertTrue(any("went up" in p for p in slide_build.problems(2, s, None, None, pack, self.allowed)))
        s["heading"] = "Micron fell 5% on 17 Dec."
        self.assertEqual(slide_build.problems(2, s, None, None, pack, self.allowed), [])

    def test_no_pictures_while_words_fail(self):
        """review 2026-12-18 #3: no Seedream spend after the slide checks are exhausted"""
        calls = []
        orig_plan, orig_run = slide_build.plan, subprocess.run
        slide_build.plan = lambda slug: 3
        subprocess.run = lambda *a, **k: calls.append(a) or subprocess.CompletedProcess(a, 0)
        try:
            self.assertEqual(slide_build.run(SLUG), 3)
        finally:
            slide_build.plan, subprocess.run = orig_plan, orig_run
        self.assertEqual(calls, [])
        s = {**self.spec["slides"][1], **good(2, "stack-bottom", "Nasdaq rose 4.1% on 17 Dec.")}     # a wrong figure
        spec = {**self.spec, "slides": [self.spec["slides"][0], s, self.spec["slides"][2], self.spec["slides"][3]]}
        (self.d / "carousel.json").write_text(json.dumps(spec))
        subprocess.run = lambda *a, **k: calls.append(a) or subprocess.CompletedProcess(a, 0, "{}", "")
        try:
            self.assertEqual(slide_build.art(SLUG, [2]), 0)
        finally:
            subprocess.run = orig_run
        self.assertEqual(calls, [])

    def test_compose_failure_stops_the_run(self):
        """review 2026-12-18 #4: a composer failure is never ignored"""
        calls = []
        orig = (slide_build.plan, slide_build.art, subprocess.run)
        slide_build.plan = lambda slug: 0
        slide_build.art = lambda slug: 0
        subprocess.run = lambda cmd, **k: calls.append(cmd[1]) or subprocess.CompletedProcess(cmd, 2)
        try:
            self.assertEqual(slide_build.run(SLUG), 1)
        finally:
            slide_build.plan, slide_build.art, subprocess.run = orig
        self.assertEqual([Path(c).name for c in calls], ["compose.py"])         # repair never ran

    def test_switch_off_refuses(self):
        r = subprocess.run([sys.executable, str(ROOT / "engine/slide_build.py"), "plan", SLUG], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Phase 2 is off", r.stderr)


class FactPack(unittest.TestCase):
    def test_wire_copies_and_conflict(self):
        wire = ("Micron fell 5% in extended trading after the company reported lower than expected sales "
                "for the quarter and reduced its outlook for memory chip demand next year.")
        texts = {"A": "# Market news\nMonday\n\n" + wire, "B": "# Another headline\nTuesday\n\n" + wire + " Read more.",
                 "C": "Micron rose 5% in early trade."}
        row = {"text": "Micron fell 5%", "sources": ["A", "B"]}
        self.assertEqual(fact_pack.check([row], texts)[0]["status"], "HOLD")
        texts["D"] = "Micron shares dropped 5% after hours."
        self.assertEqual(fact_pack.check([row], texts)[0]["verified_in"], ["A", "D"])
        row = {"text": "Micron issued guidance", "sources": ["A", "A", "B"]}
        self.assertNotEqual(fact_pack.check([row], texts)[0]["status"], "OK")

    def test_sign_flip_is_never_verified(self):
        """review 2026-12-18 #1: both sources print −5%; "+5%" must not be verified"""
        texts = {"S01": "Micron shares fell 5% in extended trading.", "S02": "Micron dropped −5% after a weak outlook; Nvidia rose 2%."}
        rows = {r["id"]: r["status"] for r in fact_pack.check([
            {"id": "F1", "text": "Micron +5% on 17 Dec"}, {"id": "F2", "text": "Micron fell 5% on 17 Dec"},
            {"id": "F3", "text": "Nvidia fell 5%"}, {"id": "F4", "text": "Micron fell ₹5 cr"},
            {"id": "F5", "text": "Micron fell 5 bps"}], texts)}
        self.assertEqual(rows, {"F1": "DROPPED", "F2": "OK", "F3": "DROPPED", "F4": "DROPPED", "F5": "DROPPED"})

    def test_index_names_keep_their_level(self):
        self.assertIn(("25781", ""), fact_pack.norm_figs("GIFT Nifty 25,781 at 6:33 IST"))
        self.assertNotIn(("500", ""), fact_pack.norm_figs("S&P 500 +2.88%"))

    def test_no_evidence_for_direction_or_unchecked_prose(self):
        rows = fact_pack.check([{"text": "Micron rose 5%"},
                                {"text": "Micron announced a split", "sources": ["A", "B"]}],
                               {"A": "Micron rose 5%", "B": "Micron did not rise 5%"})
        self.assertEqual([r["status"] for r in rows], ["HOLD", "HOLD"])
        self.assertEqual(rows[0]["verified_in"], ["A"])
        self.assertEqual(rows[1]["reason"], "no_checkable_figure")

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


def test_a_market_row_in_the_notes_is_in_the_fact_table(tmp_path, monkeypatch):
    """test 21 (premarket-2026-12-18-v2): the plan gave GIFT Nifty a slide citing F90, a row gift_nifty.py writes into notes.md
    after the fact pack; the slide check refused it 5 times as "not in the fact table" (E-178)"""
    import slide_build as sb
    monkeypatch.setattr(sb, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels/premarket-2026-12-18-v2"
    d.mkdir(parents=True)
    (d / "facts.json").write_text(json.dumps({"facts": [{"id": "F01", "text": "Nasdaq closed at 24420.18.", "status": "OK"}]}))
    (d / "notes.md").write_text("| key | fact | who | s1 | s2 | status |\n|---|---|---|---|---|---|\n"
                                "| F01 | Nasdaq closed at 24420.18. | you | S01 | — | OK |\n"
                                "| F90 | GIFT Nifty was at 25,781.00, +0.29% vs previous close of 25,706.50 | traders | NSE market data | — | OK |\n"
                                "| F44 | Something the pack dropped | you | S02 | — | HOLD |\n")
    pack = slide_build.facts("premarket-2026-12-18-v2")
    assert set(pack) == {"F01", "F90"} and "25781.00" in pack["F90"]["figures"]


LONG = ("GETCO (Gujarat Energy Transmission Corporation) awarded the letter of intent (a formal offer to supply) for power transformers. "
        "Voltamp will execute the order within 16 months from the commencement date.")


def test_a_paragraph_over_three_lines_is_cut_by_code():
    """premarket-2026-12-18-v2 slide 6: 41 words, inside the word limit, on four lines (E-188)"""
    s = {"type": "clip", "block": "para", "heading": "Voltamp wins an order", "dek": "", "copy": [LONG]}
    assert slide_build.long_paragraph(s) == 4 and not slide_build.long_paragraph({**s, "type": "end"})
    spec = {"slides": [s]}
    assert slide_build.shorten(spec, 1, lambda: slide_build.long_paragraph(s))
    assert "formal offer" in s["copy"][0] and "Gujarat" not in s["copy"][0] and "16 months" in s["copy"][0]


def test_lines_are_measured_not_letters():
    import compose
    kept = LONG.replace(" (a formal offer to supply)", "")
    assert len(kept) < 180 and compose.para_lines(kept) == 4        # as the browser drew it
    assert compose.para_lines("a short line") == 1


def test_the_gift_nifty_line_is_never_the_one_to_go():
    gift = "GIFT Nifty (overnight Nifty futures) was at 25,781.00, +0.29% vs previous close of 25,706.50."
    s = {"type": "clip", "block": "para", "heading": "h", "dek": "", "copy": ["US chipmakers rallied for a second session on Thursday. " * 2 + "Buyers returned to beaten-down names.", gift]}
    assert slide_build.long_paragraph(s) and slide_build.shorten({"slides": [s]}, 1, lambda: slide_build.long_paragraph(s))
    assert "GIFT Nifty" in " ".join(s["copy"]) and "25,706.50" in " ".join(s["copy"])


def test_a_picture_prompt_never_asks_for_readable_figures():
    """premarket-2026-12-18-v2 slide 4: its picture showed invented stock names and prices (E-213)"""
    got = slide_build.clean_art("A stock market trading screen displaying the Nifty 50 index level with surrounding trading activity. Glowing numbers on "
                                "dark background. Dramatic lighting. Photographic style.")
    asked = got.split("No readable text")[0]
    assert "Nifty" not in got and "umbers" not in asked and "unlabelled" in got and "Dramatic lighting" in got and got.endswith("no logos.")
    gold = slide_build.clean_art("Gold bars on a counter, soft light, shallow depth of field, no text, no numbers, no logos")
    assert gold == "Gold bars on a counter, soft light, shallow depth of field. No readable text, no numbers, no names, no logos."
    bank = slide_build.clean_art("A bank in London, low angle, no text or logos, photographic style.")
    assert "photographic style" in bank and "screen" not in bank and slide_build.clean_art(bank) == bank
    assert not slide_build.clean_art("")


def test_a_kept_picture_prompt_is_left_alone():
    """the picture bought for it is found by its prompt"""
    spec = {"slides": [{"type": "cover"}, {"type": "clip", "art": "A trading screen with prices"}]}
    slide_build.merge(spec, [2], {"2": {"heading": "x"}})
    assert spec["slides"][1]["art"] == "A trading screen with prices"


@pytest.mark.parametrize("heading, line, want", [
    ("AMD falls 8% in chip selloff", "AMD fell 8% of its value on Tuesday amid the wider selloff.", "AMD fell on Tuesday amid the wider selloff."),
    ("Nifty slips 97.35 points", "Nifty 50 fell 97.35 points or 0.38% to 25,465.20 on Tuesday.", "Nifty 50 fell 0.38% to 25,465.20 on Tuesday."),
    ("Nifty slips 0.38%", "Nifty 50 fell 97.35 points or 0.38% to 25,465.20 on Tuesday.", "Nifty 50 fell 97.35 points to 25,465.20 on Tuesday."),
    ("70% saleable, 20% soon", "The lock-in covers 2.36 crore shares, 20% of equity, worth more now.", "The lock-in covers 2.36 crore shares, worth more now."),
    ("Shares close 7% below", "At ₹532 the shares sit 7% below their ₹574 IPO price.", "At ₹532 the shares sit below their ₹574 IPO price."),
])
def test_a_figure_taken_out_leaves_a_whole_sentence(heading, line, want):
    """code left "AMD fell of its value" and "Nifty fell or 0.38%" on premarket-2026-12-23 (found by carousel_replay.py, E-214)"""
    s = {"heading": heading, "copy": [line]}
    slide_build.heading_echo(s)
    assert s["copy"] == [want]


def test_a_sentence_that_would_break_keeps_its_figure():
    s = {"heading": "Yield at 6.85%", "copy": ["The yield moved from 6.85% to 6.91% over the week."]}
    slide_build.heading_echo(s)
    assert "from to" not in s["copy"][0]


def test_a_row_that_repeats_the_headline_goes_when_others_stay():
    rows = [{"name": "Nasdaq close", "value": "24,667.68", "change": "down 1.40%"}, {"name": "Drop in points", "value": "349.60"}, {"name": "S&P 500", "value": "6,012.10"}]
    s = {"heading": "Nasdaq Composite falls 349.60 points", "block": "rows", "rows": list(rows)}
    assert slide_build.heading_echo(s) and [r["name"] for r in s["rows"]] == ["Nasdaq close", "S&P 500"]


def test_a_slide_hears_which_amounts_another_headline_prints_before_it_writes():
    """premarket-2026-12-17-v2 (test 33, E-222): the closing headline said ₹400, slide 4's body repeated it, and two runs stopped"""
    def s(h, d="A line."):
        return {"heading": h, "dek": d, "lockedCopy": {"heading": h, "dek": d}, "block": "para"}
    spec = {"slides": [{}, s("Sensex falls again"), s("Patanjali approves buyback of up to ₹965 crore"),
                       s("Patanjali Foods sets ₹400 buyback ceiling"), {"type": "end"}]}
    assert slide_build.told_elsewhere(spec, 2) == slide_build.told_elsewhere(spec, 3) == ["₹400"]
    assert slide_build.told_elsewhere(spec, 4) == ["₹965"] and slide_build.told_elsewhere(spec, 5) == slide_build.told_elsewhere(spec, 1) == []
    msg = slide_build.request(spec, [2, 3], {}, ["statement"], {}, slug="x")
    assert msg.count("another_slide_prints_these_never_in_this_body") == 2
    spec["slides"][2] = s("Patanjali offers ₹400 a share")            # its own headline prints it: nothing to leave out
    assert slide_build.told_elsewhere(spec, 3) == []


def test_words_a_plan_locks_do_not_stop_a_post():
    """test 34 (evening-2026-12-21-v3, E-225): "margin" in the locked dek, a subsidiary's own name, and a table over its room"""
    import carousel
    import editorial
    m = lambda x: slide_build.MARGIN.sub(r"profit \1", x)  # noqa: E731
    dek = "Belrise Industries shareholders saw a 13.5% manufacturing margin in the second quarter."
    assert m(dek) == dek.replace("margin", "profit margin") and not editorial.jargon_issues([(2, m(dek))])
    for same in ("The net interest margin rose.", "A margin call hit traders.", "Its profit margin rose.", "The EBITDA margin is 30%.", "Marginal gains."):
        assert m(same) == same
    assert not editorial.jargon_issues([(2, dek), (2, "Margin"), (2, "what is left of each sale after running costs")])
    assert editorial.jargon_issues([(2, dek), (2, "Margin"), (2, "13.5% in the second quarter")])
    names = lambda x: carousel.short_names(["Belrise Industries"], [(3, x)], "")  # noqa: E731
    assert not names("Belrise UK Holdings") and names("Belrise rose 15.6%") and names("Belrise UK plant opens")


def test_a_table_over_its_room_loses_words_by_code_never_a_figure():
    rows = [{"name": "Close", "value": "₹279"}, {"name": "Buyer", "value": "its British arm (owned in full through another company)"},
            {"name": "Mood", "value": "investors greeted the expansion warmly " * 9}]
    s = {"block": "rows", "heading": "Belrise Industries shares rise", "dek": "A line.", "rows": rows}
    assert slide_build.visible_words(s) > slide_build.copy_limit(s) and slide_build.shorten({"slides": [s]}, 1, lambda: None)
    assert s["rows"][0]["value"] == "₹279" and len(s["rows"]) == 2 and slide_build.visible_words(s) <= slide_build.copy_limit(s)
    s["rows"] = had = [{"name": f"Row {i}", "value": "₹279 " + "more words here " * 8} for i in range(3)]
    assert not slide_build.shorten({"slides": [s]}, 1, lambda: None) and s["rows"] == had


def test_a_short_name_with_its_s_becomes_the_whole_name():
    """"Belrise's expansion" (test 35's first answer) is Belrise Industries' expansion, not Industries's (E-229)"""
    def f(line, name="Belrise Industries Ltd"):
        spec = {"practical": {"companies": [name]}, "slides": [{}, {"copy": [line]}, {}]}
        slide_build.whole_names(spec)
        return spec["slides"][1]["copy"][0]
    assert f("Investors cheered Belrise's expansion.") == "Investors cheered Belrise Industries' expansion."
    assert f("Rico’s plant opens", "Rico Auto") == "Rico Auto’s plant opens"
    assert f("Belrise Industries’ subsidiary signs") == "Belrise Industries’ subsidiary signs"


def test_a_dek_one_word_over_loses_its_empty_word():
    """27 words of 26 cost the reviewer's own dek its place and bought a DeepSeek request (test 37, E-233)"""
    s = {"block": "rows", "dek": "Any lift to profit is still unproven for shareholders.", "rows": [{"name": "A", "value": "1"}]}
    assert slide_build.TOO_LONG.search("dek 2 sentences / 27 words (≤ 2 / ≤ 26)")
    assert slide_build.shorten({"slides": [s]}, 1, lambda: "still" in s["dek"]) and s["dek"] == "Any lift to profit is unproven for shareholders."


def test_the_follow_line_is_never_the_body_of_slide_3():
    """printed by code below the body, it stood on the slide twice and the story was gone (postmarket-2026-12-16-v2, E-372)"""
    import slide_build as sb
    line = "Follow The Rupee Magazine to see where US rates go next."
    s = {"type": "clip", "block": "para", "follow": line, "copy": [line]}
    assert sb.without_follow(s) and s["copy"] == [] and sb.missing_body(s)
    s = {"type": "clip", "block": "para", "follow": line, "copy": ["The central bank raised its rate.", "Follow The Rupee Magazine for more."]}
    assert sb.without_follow(s) and s["copy"] == ["The central bank raised its rate."]
    for keep in ({"type": "end", "follow": True, "copy": [line]}, {"type": "clip", "follow": "own", "copy": [line]},
                 {"type": "clip", "follow": line, "copy": ["Lenders follow the central bank."]}):
        assert not sb.without_follow(keep) and keep["copy"]


def test_a_picture_of_people_with_no_place_is_set_in_india():
    """Account 2's finding (E-420): midday-2026-12-20-v3 slide 6's queue was refused for not looking Indian; 21 of 39 orders with
    people in December named no place. Another country in the order or the slide's words keeps its own place; set once only."""
    queue = "A long queue of people outside a bank branch at dawn. No readable text, no numbers, no names, no logos."
    got = slide_build.in_india(queue, {"headline": "Banks run short of cash", "dek": "Let us look at why"})
    assert got.endswith(slide_build.SET_IN_INDIA) and slide_build.in_india(got, {}) == got
    assert slide_build.in_india("Workers at a chip plant", {"headline": "US tariffs hit chipmakers"}) == "Workers at a chip plant"
    assert slide_build.in_india("Workers at a plant", {"headline": "U.S. tariffs"}) == "Workers at a plant"
    assert slide_build.in_india("A pharmacy counter in Brazil, staff handing medicine", {}).endswith("medicine")
    assert slide_build.in_india("Busy Indian bank cash counter, queue of customers", {}).endswith("customers")
    assert slide_build.in_india("Gold bars on a counter", {}) == "Gold bars on a counter"            # no people, no setting


def test_the_setting_is_added_only_when_the_words_change_the_order():
    """the purchase never sees a changed order of a picture already bought: in_india runs beside clean_art, only on new words"""
    src = Path(slide_build.__file__).read_text()
    assert 's["art"] = in_india(clean_art(s["art"]), s)' in src
    assert src.count("in_india(") == 2                         # the definition and that one call
