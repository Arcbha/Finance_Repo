#!/usr/bin/env python3
"""tests for the per-post DeepSeek budget (engine/post_budget.py), the relay's refusal and the repair engine's answer check"""
import http.client
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import post_budget  # noqa: E402
import repair  # noqa: E402

CFG = {"enforce": True, "ceiling": 0.20, "essential_from": 0.12, "margin": 1.25}


class Budget(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(post_budget.tier(0.05, CFG), "normal")
        self.assertEqual(post_budget.tier(0.15, CFG), "essential")
        self.assertEqual(post_budget.tier(0.20, CFG), "stop")

    def test_soft_threshold(self):
        cfg = {**CFG, "enforce": False}
        self.assertEqual(post_budget.tier(.25, cfg), "over-target")
        self.assertTrue(post_budget.decide(.25, .01, True, cfg)[0])

    def test_decide(self):
        self.assertTrue(post_budget.decide(0.05, 0.004, True, CFG)[0])
        self.assertFalse(post_budget.decide(0.13, 0.004, False, CFG)[0])      # optional work stops at $0.12
        self.assertTrue(post_budget.decide(0.13, 0.004, True, CFG)[0])        # essential work goes on
        ok, why = post_budget.decide(0.198, 0.004, True, CFG)                  # the next request would pass $0.20
        self.assertFalse(ok)
        self.assertIn("ceiling", why)
        self.assertTrue(post_budget.decide(5.0, 1.0, True, {**CFG, "enforce": False})[0])

    def test_run_cost_prefers_the_bill(self):
        run = {"measurements": [{"model": "deepseek", "spend": 0.31, "detail": {"input": 10**6, "cache_read": 0, "output": 0}},
                                {"model": "seedream-5.5", "spend": 0.08}, {"model": "seedance", "spend": 0.09}]}
        c = post_budget.run_cost(run, f=0.5)
        self.assertAlmostEqual(c["deepseek"], 0.31)
        self.assertAlmostEqual(c["images"], 0.17)
        run["measurements"][0]["spend"] = None                                 # no balance reading → calibrated estimate
        self.assertAlmostEqual(post_budget.run_cost(run, f=0.5)["deepseek"], 0.10)

    def test_a_zero_bill_for_real_requests_is_not_free(self):                 # E-222: the balance moves late, in whole cents
        run = {"measurements": [{"model": "deepseek", "spend": 0.0, "requests": 5, "detail": {"input": 10**6, "cache_read": 0, "output": 0}}]}
        c = post_budget.run_cost(run, f=0.5)
        self.assertAlmostEqual(c["deepseek"], 0.10)
        self.assertIsNone(c["deepseek_billed"])

    def test_a_rebuild_is_counted_under_its_own_name(self):                   # E-222: the receipt files "-v2" under the edition
        def run(at, spend):
            return {"slug": "post-x", "at": at, "measurements": [{"model": "deepseek", "spend": spend, "requests": 1}]}
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "studio/schedule/build").mkdir(parents=True)
            for name, slug in (("one", "post-x"), ("two", "post-x-v2"), ("three", "post-x-v2")):
                (root / f"studio/schedule/build/{name}.json").write_text(json.dumps({"slug": slug}))
            (root / "2026-12.json").write_text(json.dumps({"runs": {"one:1": run("1", 0.5), "two:1": run("2", 0.03), "three:1": run("3", 0.01)}}))
            with patch.object(post_budget, "ROOT", root), patch.object(post_budget, "USAGE_DIR", root):
                self.assertAlmostEqual(post_budget.past("post-x-v2"), 0.04)
                self.assertAlmostEqual(post_budget.past("post-x"), 0.5)

    def test_optional_stage_names(self):
        self.assertTrue(post_budget.essential_stage("fix-a"))
        self.assertTrue(post_budget.essential_stage("slides"))
        self.assertFalse(post_budget.essential_stage("polish-cover"))


class Relay(unittest.TestCase):
    def test_refuses_past_the_ceiling_without_calling_deepseek(self):
        out = Path(os.environ.get("TMPDIR", "/tmp")) / f"relay-usage-{os.getpid()}.json"
        env = {**os.environ, "DEEPSEEK_API_KEY": "test", "SLUG": "zz-no-such-post"}
        port = 18000 + os.getpid() % 1000
        code = ("import sys,post_budget;post_budget.past=lambda s:0.2;post_budget.config=lambda: {'enforce': True, 'ceiling': 0.2, 'essential_from': 0.12, 'margin': 1.25};sys.argv=['x','%d','%s'];"
                "import runpy;runpy.run_path('engine/deepseek_proxy.py',run_name='__main__')") % (port, out)
        p = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, env={**env, "PYTHONPATH": str(ROOT / "engine")})
        r = None
        try:
            for _ in range(50):
                try:
                    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                    c.request("POST", "/v1/messages", body=json.dumps({"model": "x", "max_tokens": 800, "messages": [
                        {"role": "user", "content": "hello " * 200}]}), headers={"content-type": "application/json"})
                    r = c.getresponse()
                    break
                except ConnectionRefusedError:
                    time.sleep(0.1)
            self.assertEqual(r.status, 402)
            self.assertIn("budget_exhausted", r.read().decode())
            self.assertEqual(json.loads(out.read_text()).get("refused"), 1)
        finally:
            p.kill()
            p.wait()
            c.close()
            out.unlink(missing_ok=True)


class Advisory(unittest.TestCase):
    """Phase 7 P0 (2026-12-19): with enforce off the budget never stops a post — the relay forwards past $0.20, and the
    planner's instructions never call the $0.20 line a stop (evening-2026-12-18 was blocked by a stale prompt line)."""
    def test_relay_forwards_past_the_ceiling_when_advisory(self):
        out = Path(os.environ.get("TMPDIR", "/tmp")) / f"relay-adv-{os.getpid()}.json"
        port = 19000 + os.getpid() % 1000
        fake = ("import http.client,json\n"
                "class R:\n status=200\n def getheader(self,k,d=None): return 'application/json'\n"
                " def getheaders(self): return [('content-type','application/json')]\n"
                " def read(self,*a):\n  b=getattr(self,'b',None)\n  self.b=b''\n"
                "  return json.dumps({'content':[{'type':'text','text':'ok'}],'usage':{'input_tokens':5,'output_tokens':1}}).encode() if b is None else b''\n"
                "class C:\n def __init__(self,*a,**k): pass\n def request(self,*a,**k): pass\n def getresponse(self): return R()\n def close(self): pass\n"
                "http.client.HTTPSConnection=C\n")
        code = fake + ("import sys,post_budget;post_budget.past=lambda s:5.0;post_budget.config=lambda: {'enforce': False, 'ceiling': 0.2, "
                       "'essential_from': 0.12, 'margin': 1.25};sys.argv=['x','%d','%s'];"
                       "import runpy;runpy.run_path('engine/deepseek_proxy.py',run_name='__main__')") % (port, out)
        env = {**os.environ, "DEEPSEEK_API_KEY": "test", "SLUG": "zz-no-such-post", "PYTHONPATH": str(ROOT / "engine")}
        p = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, env=env)
        r = c = None
        try:
            for _ in range(50):
                try:
                    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                    c.request("POST", "/v1/messages", body=json.dumps({"model": "x", "max_tokens": 800, "messages": [
                        {"role": "user", "content": "hello"}]}), headers={"content-type": "application/json", "x-rm-essential": "0"})
                    r = c.getresponse()
                    break
                except ConnectionRefusedError:
                    time.sleep(0.1)
            self.assertEqual(r.status, 200)
            self.assertNotIn("budget_exhausted", r.read().decode())
        finally:
            p.kill()
            p.wait()
            if c:
                c.close()
            out.unlink(missing_ok=True)

    def test_instructions_match_the_switch(self):
        import studio_prompt
        if post_budget.config()["enforce"]:
            self.skipTest("budget is enforced: a hard stop is the rule")
        text = Path(ROOT / "engine/studio_prompt.py").read_text()
        block = text[text.index("POST BUDGET"):text.index("POST BUDGET") + 900]
        self.assertIn("ADVISORY", block)
        self.assertIn("NEVER a reason to block", block)
        for f in ("engine/prompts/build-now.md", ".claude/commands/postmarket.md", ".claude/commands/premarket.md",
                  ".claude/commands/deepdive.md", ".claude/commands/carousel.md"):
            body = (ROOT / f).read_text() if (ROOT / f).exists() else ""
            self.assertNotRegex(body, r"(?i)(refuses?|stops?|blocks?)[^.\n]{0,40}past \$0\.20", f)


class RepairAnswer(unittest.TestCase):
    S = {"heading": "Micron, a memory-chip maker, fell about 8% after the close.", "dek": "Long dek.",
         "rows": [{"name": "Micron share price after the close", "value": "−8%", "change": ""}],
         "fact": "Micron shares fell about 8% (−8%) in extended trading on 17 Dec."}

    def test_words_only_and_figures_locked(self):
        ok, why = repair.check_patch(self.S, {"dek": "Micron's weak outlook cooled the chip rally."}, self.S["fact"])
        self.assertEqual(why, "")
        self.assertEqual(ok, {"dek": "Micron's weak outlook cooled the chip rally."})
        self.assertIn("new figure", repair.check_patch(self.S, {"dek": "Micron fell 12%."}, self.S["fact"])[1])
        self.assertIn("may not change", repair.check_patch(self.S, {"cite": "F09"}, "")[1])
        rows = repair.check_patch(self.S, {"rows": [{"name": "Micron after hours", "value": "+50%"}]}, "")[0]["rows"]
        self.assertEqual(rows[0]["value"], "−8%")                              # values never change, only the row name
        self.assertIn("source", repair.check_patch(self.S, {"dek": "Reuters says Micron fell."}, "")[1])

    def test_words_per_slide_names_only_the_heavy_slides(self):
        line = "✗ Words per slide · 8:line 13w · words/limit per slide 1:12/38 2:0/50 8:23/38 · want ≤ 38"
        self.assertEqual(repair.slides_for("Words per slide", line, 8), [8])

    def test_classes(self):
        self.assertTrue(repair.mandatory("Text contrast"))
        self.assertFalse(repair.mandatory("Sameness review"))
        self.assertEqual(repair.kind("Reader clarity"), "copy")
        self.assertEqual(repair.kind("Something new"), "agent")

    def test_financial_meaning_is_locked(self):
        s = {"heading": "Profit fell -5% in the quarter.", "fact": "Net profit fell 5% (−5%) year on year."}
        bad = {"Profit rose +5% in the quarter.": "went up", "Profit rose 5%.": "went up", "Profit did not fall 5%.": "negation",
               "Profit fell 5 bps.": "unit"}
        for text, why in bad.items():
            self.assertIn(why, repair.check_patch(s, {"heading": text}, s["fact"])[1], text)
        self.assertEqual(repair.check_patch(s, {"heading": "Quarterly profit fell 5%."}, s["fact"])[1], "")

    def test_another_story_never_lends_its_direction(self):
        """2026-12-18 review: Micron's fall turned into a rise because Nvidia rose elsewhere"""
        s = {"heading": "Micron fell 5% after the close.", "fact": "Micron fell 5% after the close; Nvidia rose 2%."}
        self.assertIn("went up", repair.check_patch(s, {"heading": "Micron rose 5% after the close."}, s["fact"])[1])

    def test_a_crashed_audit_is_never_read(self):
        import tempfile
        from unittest import mock
        d = Path(tempfile.mkdtemp()) / "studio/carousels/zz"
        d.mkdir(parents=True)
        (d / "audit.txt").write_text("old")
        crash = subprocess.CompletedProcess([], 1, "", "Traceback (most recent call last):\nKeyError: 'accent'")
        with mock.patch.object(repair, "ROOT", d.parents[2]), mock.patch.object(repair.subprocess, "run", return_value=crash):
            with self.assertRaises(repair.AuditFailed):
                repair.audit("zz")


if __name__ == "__main__":
    unittest.main()


def test_controller_trial_turns_on_structured_phases_for_that_post_only(monkeypatch):
    import post_budget
    monkeypatch.setattr(post_budget.edition_budget, "ECON", {"budget": {"phases": {"3_fact_pack": "off", "6_image_trial": "off"}}})
    monkeypatch.setattr(post_budget, "controller_trial", lambda slug: slug == "premarket-2099-01-01")
    assert post_budget.phase_on("3_fact_pack", "premarket-2099-01-01")
    assert post_budget.phase_on("2_slide_build", "premarket-2099-01-01")
    assert not post_budget.phase_on("3_fact_pack", "premarket-2099-01-02")
    assert not post_budget.phase_on("3_fact_pack")
    assert not post_budget.phase_on("6_image_trial", "premarket-2099-01-01")   # not a controller phase


def test_switch_on_still_wins_without_a_slug(monkeypatch):
    import post_budget
    monkeypatch.setattr(post_budget.edition_budget, "ECON", {"budget": {"phases": {"2_slide_build": "on 2099"}}})
    assert post_budget.phase_on("2_slide_build")
