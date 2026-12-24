"""Phase 7 P1B: the structured editorial coordinator — off by default, shape-checked, merged, repaired in ≤ max_calls calls."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import editorial_coordinator as ec  # noqa: E402

NOTES = """# Notes
| figure | NSE | Yahoo | key |
|---|---|---|---|
| Nifty 50 close | 25,728.55, +0.27% | 25,728.55 | `n50cl` |
| Nifty Bank | 63,909.60, +0.52% | 63,909.60 | `nbnk` |
"""


def plan(n=4, cite="n50cl"):
    pic = {"subject": "the NSE trading floor", "kind": "place", "why": "where it happened"}
    slides = [{"n": 1, "component": "HOOK", "heading": "Nifty 50 closed at 25,728.55", "dek": "A calm Friday.", "picture": pic}]
    for i in range(2, n):
        slides.append({"n": i, "component": "CLOSING" if i == n - 1 else "BODY 1", "cite": cite if i == 2 else "nbnk",
                       "who": "Indian stock investors", "heading": f"Point {chr(64 + i)}" if i != 2 else "Nifty 50 rose 0.27%",
                       "dek": "Indian stock investors saw the index rise.", "block": "bullets", "items": ["a", "b", "c"], "picture": pic})
    slides.append({"n": n, "component": "CTA", "dek": "Follow The Rupee Magazine to read the index before the bell."})
    return {"picks": [{"key": "n50cl", "why": "the close"}, {"key": "nbnk", "why": "banks"}, {"key": "n50cl2", "why": "x"}][:2]
            + [{"key": "nbnk", "why": "again"}],
            "structure": {"HOOK": "Nifty 50 closed at 25,728.55", "LOCK-IN": {"type": "proof", "text": "Nifty 50 rose 0.27%"},
                          "BODY 1": {"slides": [2], "insight": "x"}, "REHOOK 1": "Point C", "BODY 2": {"slides": [3], "insight": "y"},
                          "CTA": "Follow for Monday's open"},
            "slides": slides, "follow": {"slide3": "Follow The Rupee Magazine for Monday's open", "last": "See which way the index turns"},
            "caption": "A calm Friday."}


class Coordinator(unittest.TestCase):
    def test_off_by_default(self):
        self.assertFalse(ec.config()["enabled"])
        self.assertEqual(ec.planner("postmarket-2026-12-18"), "")

    def test_validate_names_shape_problems(self):
        self.assertEqual(ec.validate(plan(), 4, NOTES), [])
        bad = ec.validate(plan(cite="nope"), 4, NOTES)
        self.assertTrue(any("cite 'nope'" in p for p in bad))
        self.assertIn("cite 'n50'", " ".join(ec.validate(plan(cite="n50"), 4, NOTES)))   # a substring of a key is not a key
        self.assertTrue(ec.validate(plan(3), 4, NOTES)[0].startswith("slides: must be"))
        p = plan(); p["slides"][1]["who"] = ""
        self.assertTrue(any("who" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["slides"][1]["dek"] = "It rose 0.31% for Indian stock investors."
        self.assertTrue(any("numbers not in fact `n50cl`: ['0.31%']" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["slides"][2]["picture"] = {}
        self.assertTrue(any("slide 3: picture plan" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); del p["slides"][-1]["dek"]          # the solo follow slide, found before any picture is bought
        said = [x for x in ec.validate(p, 4, NOTES) if x.startswith("slide 4 and follow.last")]
        self.assertTrue(any("cta" in x for x in said) and any("Follow The Rupee Magazine" in x for x in said), said)
        p = plan(); p["slides"][2]["component"] = "BODY 2"
        self.assertTrue(any("CLOSING" in x for x in ec.validate(p, 4, NOTES)))
        p = plan(); p["picks"].append({"key": "vix", "why": "x"})
        self.assertTrue(any(x.startswith("picks") for x in ec.validate(p, 4, NOTES)))

    def test_merge_writes_words_and_structure(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "notes.md").write_text(NOTES + "\n## Structure\nHOOK: old\n")
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover", "poster": "p"}, {"type": "clip", "layout": "x"},
                                                                    {"type": "clip"}, {"type": "end", "line": "old"}]}))
            ec.merge("postmarket-2099-01-01", plan(), d)
            spec = json.loads((d / "carousel.json").read_text())
            self.assertEqual(spec["slides"][0]["poster"], "p")             # structure the builders own is kept
            self.assertEqual(spec["slides"][1]["layout"], "x")
            self.assertEqual(spec["slides"][0]["title"], "Nifty 50 closed at 25,728.55")
            self.assertIn("25,728.55", spec["slides"][1]["fact"])          # the cited notes line becomes the fact
            self.assertEqual(spec["slides"][2]["follow"], "Follow The Rupee Magazine for Monday's open")
            self.assertEqual(spec["slides"][-1]["line"], "See which way the index turns")
            self.assertEqual(spec["slides"][1]["bullets"], ["a", "b", "c"])     # a bullets slide reads `bullets`, not `items`
            self.assertNotIn("items", spec["slides"][1])
            notes = (d / "notes.md").read_text()
            self.assertNotIn("HOOK: old", notes)
            self.assertIn("LOCK-IN (proof): Nifty 50 rose 0.27%", notes)

    def test_house_rules_checked_on_the_plan(self):
        # 2026-12-22 test 4 of premarket-2026-12-22: these were found only by the final audit
        p = plan()
        p["slides"][1]["picture"] = {"subject": "a gold bar", "kind": "object", "why": "w"}
        p["slides"][2]["picture"] = {"subject": "scales", "kind": "metaphor", "why": "w"}        # slide 3: a metaphor is fine
        why = " | ".join(ec.validate(p, 4, NOTES))
        self.assertIn("slide 2: `picture`", why)
        self.assertNotIn("slide 3: a metaphor", why)
        p["follow"]["slide3"] = "Follow The Rupee Magazine for every single move of the market on Monday morning"
        self.assertIn("follow: slide3 is", " | ".join(ec.validate(p, 4, NOTES)))

    def test_roundup_one_story_slide_per_fact(self):
        # premarket-2026-12-22 test 6: 4 of 7 slides on one company (F04 twice, F06 twice)
        p = plan(6)
        for x in p["slides"][1:4]:
            x["cite"] = "nbnk"
        self.assertNotIn("one story slide per fact", " | ".join(ec.validate(p, 6, NOTES, slug="deepdive-2026-12-22")))
        self.assertIn("fact `nbnk` is cited on slides 2, 3, 4 ", " | ".join(ec.validate(p, 6, NOTES, slug="premarket-2026-12-23")))

    def test_merge_clears_old_follow_fields(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"},
                                                                    {"type": "clip", "cta": "Follow The Rupee Magazine", "line": "Follow us"},
                                                                    {"type": "end"}]}))
            ec.merge("postmarket-2099-01-01", plan(), d)
            sl = json.loads((d / "carousel.json").read_text())["slides"]
            self.assertNotIn("cta", sl[2])
            self.assertTrue(sl[-1]["follow"])
            self.assertEqual(sl[1]["slot"], "data")

    def test_repair_round_then_stop_at_max_calls(self):
        slug = "postmarket-2099-01-02"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            fixed = plan()["slides"][1]
            replies = [json.dumps(plan(cite="nope")), json.dumps({"slides": [fixed]})]      # the repair sends slide 2 only
            seen = []

            def fake(text, provider, cfg, rows):
                seen.append(text)
                rows.append({"provider": provider})
                return replies.pop(0)
            with patch.object(ec, "call", fake), patch.object(ec, "record"), \
                    patch("preflight.check", return_value={}), patch("preflight.fix", return_value=[]):
                p, problems, calls, _ = ec.plan_post(slug)
            self.assertEqual((calls, problems), (2, []))
            self.assertIn("cite 'nope'", seen[1])                          # the repair call names what failed
            self.assertEqual(json.loads((d / "carousel.json").read_text())["slides"][1]["cite"], "n50cl")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_recorded_responses_replay_offline(self):
        # 2026-12-22: the plan now also runs the audit's picture-plan, slide-2 payoff and slide-3 line-length rules (test 4 of
        # premarket-2026-12-22 found them only after the render). A recorded PASS may fail on those new rules alone, nothing else.
        new_rules = ("`picture` {subject", "metaphor picture", "follow: slide3 is", "follow.last (", "the dense payoff", "names nothing a reader can check", "one story slide per fact", "items on a story slide", "tell the same story", "the dek repeats its headline", "words on the slide (≤", "never as an opening 'For")
        for run in sorted(ec.BENCH.rglob("responses")):
            for slug, want, got in ec.regression(run.parent):
                if not (ROOT / "studio/carousels" / slug).is_dir() or got == want:
                    continue
                rec = json.loads(next(f for f in (run).glob("*.json") if json.loads(f.read_text())["slug"] == slug).read_text())
                real = ec.validate

                def without_new(*a, **k):
                    return [p for p in real(*a, **k) if not any(r in p for r in new_rules)]
                with patch.object(ec, "validate", without_new):        # the same replay with the old rule set: same verdict
                    plan_, problems, _, _ = ec.plan_post(slug, write=False, context="regression", replies=list(rec["responses"]))
                self.assertEqual(("PASS" if plan_ and not problems else "FAIL"), want, f"{run.parent.name} {slug}: {problems[:3]}")

    def test_benchmark_leaves_production_untouched(self):
        slug = "postmarket-2099-01-03"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        before = {f: (ROOT / f).read_bytes() for f in ec.MUTABLE if (ROOT / f).is_file()}
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            with tempfile.TemporaryDirectory() as t, patch.object(ec, "BENCH", Path(t)), \
                    patch.object(ec, "call", lambda *a: json.dumps(plan(cite="nope"))), patch.object(ec, "record") as rec:
                summary = ec.bench([slug], "r1")
                report = json.loads((Path(t) / "r1/report.json").read_text())
            self.assertEqual(summary["verdict"], "FAIL")                      # failed checks never read as success
            self.assertEqual(report["posts"][0]["verdict"], "FAIL")
            self.assertGreater(report["posts"][0]["unsupported_figures"], 0)
            self.assertEqual(json.loads((d / "carousel.json").read_text())["slides"][1], {"type": "clip"})   # the post untouched
            self.assertFalse((ROOT / "studio/carousels" / f"{slug}-bench").exists())
            self.assertEqual(before, {f: (ROOT / f).read_bytes() for f in ec.MUTABLE if (ROOT / f).is_file()})
            self.assertTrue(all(c.args[-1] == "benchmark" for c in rec.call_args_list))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_no_notes_no_call(self):
        with patch.object(ec, "call") as c, self.assertRaises(SystemExit):
            ec.prompt_for("postmarket-1999-01-01")
        c.assert_not_called()


class OpposingSigns(unittest.TestCase):
    """GPT review 2026-12-19, D: every relaxed rule has its opposing test (financial meaning, owner, unit, precision)"""
    def problems(self, fact, slide):
        num = ec.nums(ec.printed(slide)) - ec.nums(fact)            # the number check (units: 33 basis points is not 33%)
        return ([f"numbers {sorted(num)}"] if num else []) + ec.figure_problems(3, slide, fact, "a")

    def test_the_table(self):
        down = "`a` Index down approximately 33% vs last year"
        self.assertEqual(self.problems(down, {"heading": "Index down ~33% vs last year"}), [])
        self.assertEqual(self.problems(down, {"rows": [{"name": "Index", "value": "-33%", "note": "vs last year"}]}), [])
        self.assertTrue(any("sign" in p for p in self.problems(down, {"heading": "Index +33%, about"})))
        self.assertTrue(any("sign" in p for p in self.problems("`a` Shares rose 33% vs previous close", {"heading": "Shares −33% today"})))
        both = "`a` Revenue fell 33%, profit rose 10%"
        self.assertTrue(any("owner" in p for p in self.problems(both, {"rows": [{"name": "Profit", "value": "-33%", "note": ""}]})))
        self.assertTrue(any("owner" in p for p in self.problems(both, {"heading": "Revenue down 10%"})))
        self.assertEqual(self.problems(both, {"heading": "Revenue fell 33%, profit rose 10%"}), [])
        self.assertTrue(self.problems("`a` Yield fell 33 basis points", {"heading": "Yield -33% today"}))
        self.assertTrue(any("approximation" in p for p in self.problems(down, {"heading": "Index fell 33% this year"})))

    def test_dates_and_second_figures_have_no_owner(self):
        self.assertEqual(ec.figure_problems(3, {"heading": "Nifty rose 0.27% to 25,966"},
                                            "`a` Nifty +0.27% vs previous close at 25,966", "a"), [])
        self.assertEqual(ec.figure_problems(3, {"dek": "It sold shares at ₹1,785"},          # a rate and a price never swap owners (E-175)
                                            "NSE shares were trading 47% above their IPO price of ₹1,785", "a"), [])
        self.assertEqual(ec.figure_problems(3, {"heading": "Listed at ₹495.90"},
                                            "`a` listed 15 Jun 2026; first close ₹495.90", "a"), [])


class Consumption(unittest.TestCase):
    """GPT review 2026-12-19, B: an unread call is never zero; Claude and Codex stay apart"""
    CLAUDE = {"provider": "claude-sonnet", "rc": 0, "usage": [{"usage": {"output_tokens": 9}, "attempts": [{"session_pct": 1.0}]}]}
    UNREAD = {"provider": "claude-sonnet", "rc": 1, "usage": []}
    SOL = {"provider": "sol", "rc": 0, "usage": [{"measurements": [
        {"model": "gpt-6.2-sol", "tokens": 100, "attempt": {"input": 20, "cache_read": 70, "output": 10}},
        {"model": "codex-account", "session_pct": 1.5, "reading": "measured"}]}]}

    def test_states(self):
        u = ec.usage_of([self.CLAUDE])
        self.assertEqual(u["providers"]["claude"]["state"], "measured")
        u = ec.usage_of([self.CLAUDE, self.UNREAD])
        self.assertEqual((u["providers"]["claude"]["state"], u["providers"]["claude"]["session_pct"]), ("partial", 1.0))
        u = ec.usage_of([self.UNREAD])
        self.assertEqual((u["providers"]["claude"]["state"], u["providers"]["claude"]["session_pct"]), ("unavailable", None))
        u = ec.usage_of([self.CLAUDE, self.SOL])
        self.assertEqual(u["providers"]["codex"]["session_pct"], 1.5)
        self.assertEqual(u["providers"]["claude"]["session_pct"], 1.0)        # never one summed figure
        self.assertEqual((u["cache_read"], u["output"]), (70, 19))

    def test_a_pass_needs_every_call_read(self):
        slug = "postmarket-2099-01-05"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        good = plan()

        def fake(text, provider, cfg, log_rows):
            log_rows.append(dict(self.UNREAD, rc=0))
            return json.dumps(good)
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            with tempfile.TemporaryDirectory() as t, patch.object(ec, "BENCH", Path(t)), patch.object(ec, "call", fake), \
                    patch.object(ec, "validate", lambda *a, **k: []), patch.object(ec, "merge"), \
                    patch("preflight.fix", lambda s: []), patch("preflight.check", lambda s: {}):
                summary = ec.bench([slug], "r2")
            self.assertEqual(summary["coordinator_verdict"], "PASS")
            self.assertEqual(summary["providers"]["claude"]["state"], "unavailable")
            self.assertEqual(summary["verdict"], "FAIL")                        # unread consumption is not a PASS
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_ledger_reconciles_batch_a(self):
        _, total = ec.ledger(ROOT / "studio/benchmarks/coordinator/history")
        self.assertEqual(total["claude"]["session_pct"], 11)                  # 5 + 4 + 2, not the 9 first reported
        self.assertNotIn("codex", total)


class StorytellerBypass(unittest.TestCase):
    def test_no_storyteller_call_after_a_coordinator_plan(self):
        import studio_role
        server = studio_role.RoleServer.__new__(studio_role.RoleServer)
        server.slug, server.carousel_job, server.carousel_edit = "postmarket-2099-01-06", True, False
        server.matrix = {"storyteller": {"provider": "claude", "model": "sonnet", "words": True}}
        server.models = {}
        with patch.object(studio_role, "coordinator_planned", lambda s: True), patch.object(ec, "bypassed") as log, \
                patch.object(studio_role.RoleServer, "run_artist", side_effect=AssertionError("a words call")):
            reply = server.run_role("storyteller", "write the lines")
        self.assertEqual(reply["model"], "editorial-coordinator")
        log.assert_called_once_with("postmarket-2099-01-06", "storyteller")        # the trial check can prove the bypass
        with patch.object(studio_role, "coordinator_planned", lambda s: False), \
                patch.object(studio_role.RoleServer, "run_artist", return_value=("sonnet", "lines")):
            self.assertEqual(server.run_role("storyteller", "write the lines")["result"], "lines")


class FactIndex(unittest.TestCase):
    """Batch B (2026-12-19): desks write fact IDs three ways; only verified lines are citable"""
    def test_three_formats_and_no_unverified(self):
        notes = """## Figures
| # | Figure | Source 1 | Source 2 | Verdict |
|---|---|---|---|---|
| 1 | Floor price ₹148 | B | C | OK |
| 2 | ₹2.72 trn outstanding | ET only | — | DROP |
| key | value | source 1 | source 2 |
| revQ2 | Revenue ₹852.4 cr | P | SA |
- F01 Nifty 50: 25,662.55 vs 25,666.70. Sources: Yahoo, TE.
- F04 India VIX 14.16. Single source.
- F08 Honasa record ₹571.50. Source: Mint only.
- F05 Patanjali about −9%. Sources: PTI, Mint.
- Slide 6: Honasa (F05) DROPPED. Now food (F01, MoSPI).
## Single-source — do not put on screen
| x9 | Retail 16.5% | A | — |
"""
        idx = ec.fact_index(notes)
        self.assertEqual(sorted(idx), ["F01", "R1", "revQ2"])
        self.assertIn("148", idx["R1"])
        self.assertIn("| R1 |", ec.numbered(notes))


class Repairs(unittest.TestCase):
    """B1 (2026-12-19): a repair that returns only picks is patched on, and an unused pick is dropped with no call"""
    def test_picks_only_repair_keeps_the_slides(self):
        kept = plan()
        self.assertEqual(ec.patch_plan(kept, {"picks": [{"key": "n50cl"}]})["slides"], kept["slides"])

    def test_unused_pick_dropped_locally(self):
        p = {**plan(), "picks": [{"key": k} for k in ("n50cl", "nbnk", "x1", "x2")]}
        with patch.object(ec, "validate", lambda plan, *a: []):
            fixed, problems = ec.local_repairs(p, ["picks: x2 picked but on no slide — cite it or drop the pick"], 4, NOTES, "", None)
            self.assertEqual(([x["key"] for x in fixed["picks"]], problems), (["n50cl", "nbnk", "x1"], []))
            two = ["picks: x1, x2 picked but on no slide — cite it or drop the pick"]
            self.assertEqual(ec.local_repairs(p, two, 4, NOTES, "", None), (p, two))          # fewer than 3 would stay: a call
            mixed = ["slide 2: numbers not in fact", "picks: x2 picked but on no slide"]
            self.assertEqual(ec.local_repairs(p, mixed, 4, NOTES, "", None), (p, mixed))      # never beside a words/figure problem



class Gaps(unittest.TestCase):
    """B3 (2026-12-19): two plans passed with a defect a reader would catch"""
    def test_superseded_figures_and_spelled_numbers(self):
        notes = """- F01 Nifty 50: 25,662.55 vs 25,666.70. Sources: Yahoo, TE.
- F02 Sensex: 83,525.82. Sources: Yahoo, TE.
- F05 Rupee 92.41. Sources: ET, Yahoo.
- F01–F02 index rows: now read 25,660.25; the values above were intraday pulls and no longer match.
"""
        self.assertEqual(ec.provisional(notes), {"F01", "F02"})
        sk = [{}] * 4
        p = plan()
        p["slides"][1].update({"cite": "F01", "heading": "Nifty 50 ended at 25,662.55", "who": "Indian stock investors",
                               "dek": "Indian stock investors saw a flat day."})
        self.assertTrue(any("superseded" in x for x in ec.validate(p, 4, notes + NOTES, "", sk)))
        p["slides"][1].update({"heading": "Nifty 50 close still unconfirmed"})
        self.assertFalse(any("superseded" in x for x in ec.validate(p, 4, notes + NOTES, "", sk)))   # "Nifty 50" is a name
        p["slides"][1].update({"heading": "Duty falls from a hundred and ten rupees"})
        self.assertTrue(any("digits" in x for x in ec.validate(p, 4, notes + NOTES, "", sk)))

    def test_one_named_trial_post(self):
        with patch.object(ec, "config", lambda: {"enabled": False, "editions": [], "trial_slugs": ["postmarket-2099-01-02"]}):
            self.assertTrue(ec.enabled("postmarket-2099-01-02"))
            self.assertFalse(ec.enabled("postmarket-2099-01-03"))


class InsideABuild(unittest.TestCase):
    """B4 prep: in build-now the planner holds no keys — the coordinator calls through the role server, and a Sol failure
    falls back to Sonnet"""
    def test_calls_go_through_the_role_server(self):
        import studio_role
        seen = []
        with patch.dict("os.environ", {"RM_STUDIO_ROLE_SOCKET": "/tmp/x.sock"}, clear=False), \
                patch.object(studio_role, "call_role_server", lambda role, brief: seen.append((role, json.loads(brief))) or {"result": "{}"}):
            for k in ("CODEX_AUTH_JSON", "OAUTH_SECRET", "KEY_SECRET", "CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B"):
                os.environ.pop(k, None)
            rows = []
            self.assertEqual(ec.call("prompt", "sol", {"claude_model": "sonnet"}, rows), "{}")
        self.assertEqual(seen[0][0], "coordinator-call")
        self.assertEqual(seen[0][1]["provider"], "sol")
        self.assertEqual(rows[0]["via"], "role-server")

    def test_a_sol_failure_falls_back_to_sonnet(self):
        good = plan()
        calls = []

        def fake(text, provider, cfg, log_rows):
            calls.append(provider)
            log_rows.append({"provider": provider, "rc": 1 if provider == "sol" else 0})
            if provider == "sol":
                raise RuntimeError("sol failed (exit 1)")
            return json.dumps(good)
        slug = "postmarket-2099-01-07"
        d = ROOT / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        try:
            (d / "notes.md").write_text(NOTES)
            (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip"}, {"type": "clip"}, {"type": "end"}]}))
            with patch.object(ec, "call", fake), patch.object(ec, "validate", lambda *a, **k: []), \
                    patch.object(ec, "config", lambda: {"order": ["sol", "claude-sonnet"], "max_calls": 3, "claude_model": "sonnet"}), \
                    patch.object(ec, "record"):
                plan_, problems, n, _ = ec.plan_post(slug, write=False)
            self.assertEqual((calls, problems, n), (["sol", "claude-sonnet"], [], 1))  # the unanswered Sol call takes nothing from Sonnet
        finally:
            shutil.rmtree(d, ignore_errors=True)


class StatusAndContradictions(unittest.TestCase):
    """GPT review 2026-12-19: a fact's status decides whether its figure prints; statements may not fight across slides"""
    def test_status(self):
        notes = """- F01 Nifty 50: 25,662.55. Sources: Yahoo, TE.
- F02 Rupee 92.41. Sources: ET, Yahoo. TradingEconomics DISAGREES by 0.2%.
- F03 Brent $88. Sources: ET, Yahoo.
| fii | FII/DII provisional 18 Dec: FII net buy ₹4,126 cr | NSE | FE |
- F01 index rows: the values above were intraday pulls and no longer match.
"""
        st = ec.fact_status(notes)
        self.assertEqual((st["F01"], st["F02"], st["F03"], st["fii"]), ("superseded", "disputed", "confirmed", "confirmed"))

    def test_pending_versus_in_effect(self):
        mk = lambda *heads: {"slides": [{"n": i, "heading": h} for i, h in enumerate(heads, 1)]}
        self.assertTrue(ec.contradictions(mk("No tariff cut has taken effect yet", "Exporters are exempt from the US tariff"), ""))
        self.assertEqual(ec.contradictions(mk("No tariff cut has taken effect yet", "Exporters will be exempt once it applies"), ""), [])
        self.assertEqual(ec.contradictions(mk("None of the cuts is in force yet", "Talks still await signatures"), ""), [])
        self.assertEqual(ec.contradictions(mk("Exporters are exempt from the US tariff"), ""), [])     # nothing pending: no fight

    def test_intraday_is_not_a_close(self):
        notes = "- F05 Patanjali about −9% intraday to ₹300. Sources: PTI, Mint.\n"
        p = {"slides": [{"n": 2, "cite": "F05", "heading": "Patanjali closed at ₹300"}]}
        self.assertTrue(ec.contradictions(p, notes))
        p["slides"][0]["heading"] = "Patanjali touched ₹300 intraday"
        self.assertEqual(ec.contradictions(p, notes), [])


if __name__ == "__main__":
    unittest.main()


class Signs(unittest.TestCase):
    def test_minus_glyphs_match_but_signs_never_flip(self):
        import edition
        f = ec.fact_with_values("| close ₹349.80 (−4.19%) · up 0.27% | `x` |")
        have = set(edition.NUMBER.findall(f))
        self.assertTrue({"-4.19%", "−4.19%", "4.19%", "0.27%"} <= have)
        self.assertFalse({"-0.27%", "−0.27%"} & have)
        self.assertIn("+0.27%", have)                                     # "up 0.27%"
        have = set(edition.NUMBER.findall(ec.fact_with_values("| down ~33% in 2026 · rose 2% on Friday | `y` |")))
        self.assertTrue({"-33%", "−33%", "+2%"} <= have)
        self.assertFalse({"-2%", "+33%"} & have)                          # never the opposite direction


class NoDuplicateCopy(unittest.TestCase):
    def test_draft_skips_when_the_coordinator_wrote_the_words(self):
        import edition
        spec = {"plannedBy": "editorial-coordinator", "slides": [
            {"type": "cover", "title": "Nifty 50 closed at 25,728.55", "dek": "A calm Friday."},
            {"type": "clip", "fact": "x", "heading": "Nifty 50 rose 0.27%", "dek": "For you."}, {"type": "end"}]}
        with patch.object(edition, "request_copy", side_effect=AssertionError("a second words call")), \
                patch.object(ec, "bypassed") as log:
            self.assertEqual(edition.draft("postmarket-2099-01-04", spec, NOTES), {})
        log.assert_called_once_with("postmarket-2099-01-04", "edition-draft")


def test_same_story_and_dek_echo():
    notes = NOTES + "| A one | 1 | 1 | `a1` | S04 |\n| A two | 2 | 2 | `a2` | S04 |\n| B | 3 | 3 | `b1` | S05 |\n| C | 4 | 4 | `c1` | S06 |\n"
    p = plan(6)
    p["slides"][1]["cite"], p["slides"][2]["cite"], p["slides"][3]["cite"] = "a1", "a2", "b1"
    why = " | ".join(ec.validate(p, 6, notes, slug="premarket-2026-12-30"))
    assert "tell the same story (source S04)" in why
    p["slides"][3]["heading"], p["slides"][3]["dek"] = "Global gold trades near recent lows", \
        "Gold investors face a question as global gold trades near recent lows."
    assert "slide 4: the dek repeats its headline" in " | ".join(ec.validate(p, 6, notes))
