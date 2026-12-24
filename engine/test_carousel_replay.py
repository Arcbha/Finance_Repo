"""engine/carousel_replay.py and engine/copy_contract.py (Archit's plan of 2026-12-24, steps 4 and 7)"""
import json
import subprocess
import sys

import pytest

import carousel_replay as cr
import copy_contract as cc

CASES = json.loads((cr.SAVED / "faults.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_a_past_fault_is_caught_and_its_correction_passes(case):
    assert not cr.fault(case)


def test_a_fault_nobody_catches_fails():
    assert "not caught" in cr.fault({"id": "x", "rule": "advice", "slide": {}})


def test_a_connection_is_refused_and_counted(tmp_path):
    env, log = cr.fenced(tmp_path)
    code = ("import socket, urllib.request\n"
            "try: urllib.request.urlopen('http://api.example.invalid/x', timeout=2)\n"
            "except OSError: pass\n"
            "try: socket.create_connection(('192.0.2.1', 443), timeout=2)\n"
            "except OSError: print('refused')")
    r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    assert r.stdout.strip() == "refused", r.stderr
    assert "api.example.invalid:80" in log.read_text() and "192.0.2.1" in log.read_text()
    subprocess.run(["codex", "exec"], env=env)
    assert "codex exec" in log.read_text()
    assert not [k for k in env if cr.SECRET.search(k)]


def test_a_finding_says_rule_field_value_and_limit():
    s = {"type": "clip", "heading": "Gold climbs", "copy": ["Fed cut rates by 25 basis points."]}
    f = cc.finding(4, s, "slide 4: 41 words on the slide (≤ 38)")
    assert (f["rule"], f["slide"], f["field"], f["observed"], f["local"]) == ("body-length", 4, "body", "41", True) and f["allowed"]
    assert cc.finding(4, s, "“Fed cut rates by 25 basis”: explain it")["field"] == "copy"
    assert cc.finding(4, s, "a line nobody wrote a rule for")["rule"] == "other"


def test_a_repair_reads_the_first_drafts_rules():
    """a repair read `problems` and the writing rules only: a trade word it brought in came back from the render's audit"""
    import repair_round as rr
    slide = lambda n, body, **k: {"type": "clip", "component": f"BODY {n}", "block": "para", "cite": ["F01"], "fact": "Oil rose 4% to $91 a barrel.",  # noqa: E731
                                  "heading": f"Oil story {n} for Acme", "dek": "Acme drivers pay more.", "who": "Acme drivers", "copy": [body], **k}
    spec = {"slug": "x", "slides": [{"type": "cover", "title": "Oil"}, slide(1, "Oil rose 4% on Tuesday."), slide(2, "Acme fuel costs move with it."),
                                    slide(3, "Watch the next session."), {"type": "end"}]}
    pack = {"F01": {"id": "F01", "text": "Oil rose 4% to $91 a barrel.", "status": "OK"}}
    before = rr.complaints(spec, 3, pack).keys()
    spec["slides"][2]["copy"] = ["Acme's P/E ratio moves with it."]
    assert [x for k, x in rr.complaints(spec, 3, pack).items() if k not in before and "p/e" in x]
