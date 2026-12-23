"""The review with its pictures in the message (switch 11_inline_review): facts only after the blind reading, one defect list by
slide, the same slides never paid for twice."""
import json
import os
import stat
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_stream  # noqa: E402
import cold_read  # noqa: E402
import post_budget  # noqa: E402
import sameness  # noqa: E402
import step_result  # noqa: E402
import studio_role  # noqa: E402

READING = {"what": "The Fed raised its rate again in December", "why": "Prices in America are still rising too quickly",
           "soWhat": "Foreign money may leave Indian shares for America", "confusions": [], "repeats": [], "score": 5}
LATER = {"freshness": {"elements": ["stone steps"], "resting_hits": [], "verdict": "PASS", "why": "new"},
         "desk": {"figures": [], "fixes": [{"slide": 4, "change": "Say which lender"}], "voice": "PASS", "verdict": "FIX", "why": "x"}}


@pytest.fixture
def post(tmp_path, monkeypatch):
    from PIL import Image
    d = tmp_path / "studio/carousels/p"
    (d / "out").mkdir(parents=True)
    for i in (1, 2):
        Image.new("RGB", (108, 135), (i * 40, 0, 0)).save(d / f"out/{i:02d}.png")
    Image.new("RGB", (2400, 1200)).save(d / "recent.jpg")
    (d / "carousel.json").write_text(json.dumps({"slides": [{"heading": "Rates rise"}, {"heading": "Gold falls"}]}))
    (d / "notes.md").write_text("| F01 | SECRETFACT 25,728.55 | x | S01 | S02 | OK |\n")
    for mod in (cold_read, step_result, studio_role):
        monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(cold_read, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(sameness, "brief", lambda slug: None)
    monkeypatch.setattr(sameness, "resting", lambda slug: {})
    monkeypatch.setattr(sameness, "recent", lambda slug, n: [])
    monkeypatch.setenv("RM_INLINE_REVIEW", "1")
    monkeypatch.setenv("RM_STUDIO_ROLE_SOCKET", "/nowhere")
    monkeypatch.delenv("RM_PAID_FRESH", raising=False)
    return d


def test_facts_travel_only_in_the_second_message(post):
    first, second = cold_read.inline_messages("p", True)
    assert [i["label"] for i in first["images"]] == ["Slide 1", "Slide 2"]
    assert "Read each file" not in first["text"] and "SECRETFACT" not in first["text"] and "{{" not in first["text"]
    assert "SECRETFACT" in second["text"] and "Read" not in second["text"].split("=== DESK PACK")[0].replace("Reply", "")
    assert '"freshness", "desk"' in second["text"] and second["images"][0]["label"] == "Recent posts"
    from PIL import Image
    assert Image.open(cold_read.ROOT / second["images"][0]["path"]).width == 1680


def test_only_the_slides_when_the_review_is_not_combined(post):
    assert len(cold_read.inline_messages("p", False)) == 1


def test_second_answer_cannot_rewrite_the_blind_reading():
    data = cold_read.merge([json.dumps(READING), json.dumps({**LATER, "score": 1, "what": "changed"})])
    assert data["score"] == 5 and data["what"] == READING["what"] and data["desk"]["fixes"]


def test_broken_second_answer_leaves_no_desk_pass():
    assert "desk" not in cold_read.merge([json.dumps(READING), "sorry"])
    with pytest.raises(ValueError):
        cold_read.merge([])


def test_defects_are_one_list_in_slide_order():
    data = {**READING, **LATER, "confusions": [{"slide": 6, "line": "this", "why": "which?"}],
            "repeats": [{"slides": [2, 3], "figure": "4.25%", "why": "twice"}],
            "motion": {"review": "fail: the pot is cut"}}
    got = cold_read.defects(data, ["slide 5: figure 9 has no fact"])
    assert [(x["slide"], x["area"]) for x in got] == [(1, "motion"), (3, "repeat"), (4, "desk"), (5, "engine"), (6, "reader")]


def test_run_saves_usage_and_never_pays_twice(post, monkeypatch, capsys):
    sent = []

    def server(role, brief):
        sent.append(json.loads(brief)["messages"])
        return {"model": "sonnet", "results": [json.dumps(READING), json.dumps(LATER)],
                "usage": [{"attempts": [{"tokens": {"total": 30000, "input": 29000, "output": 1000}, "turns": 2, "requests": 2,
                                         "session_pct": 1.0}]}]}
    monkeypatch.setattr(studio_role, "call_role_server", server)
    monkeypatch.setattr(cold_read, "combined", lambda slug: True)
    monkeypatch.setattr(cold_read, "audit_gate", lambda d: [])
    monkeypatch.setattr(cold_read, "money_gate", lambda slug: [])
    monkeypatch.setattr(cold_read, "save_fresh", lambda *a: [])
    rows = []
    monkeypatch.setattr(step_result, "record", lambda slug, r, *a, **k: rows.append(r))
    assert cold_read.run("p") == 1 and cold_read.run("p") == 1
    assert len(sent) == 1
    call = rows[0].calls[0]
    assert (call["tokens"], call["requests"], call["session_pct"]) == (30000, 2, 1.0) and rows[1].calls == []
    assert json.loads((post / "review.json").read_text())["defects"][0]["slide"] == 4
    assert "slide 4 · desk: Say which lender" in capsys.readouterr().out


def test_role_server_sends_no_tools_and_refuses_other_folders(post, monkeypatch, tmp_path):
    got = {}

    def fake(directory, name, model, text, env, tools=None, budget=0, detail=None, own_tmp=False):
        got.update(tools=tools, env=env, messages=json.loads(Path(env["CLAUDE_RUN_STREAM"]).read_text()))
        detail.update(results=["a", "b"], attempts=[{"turns": 2, "requests": 2, "tokens": {"total": 9}}])
        return "b"
    monkeypatch.setattr(studio_role, "run_claude", fake)
    server = SimpleNamespace(slug="p", env={}, models={}, directory=tmp_path)
    server.run_inline_review = lambda own, brief: studio_role.RoleServer.run_inline_review(server, own, brief)
    ok = {"messages": [{"text": "look", "images": [{"label": "Slide 1", "path": "studio/carousels/p/out/01.png"}]}]}
    reply = studio_role.RoleServer.run_review(server, json.dumps(ok))
    assert reply["results"] == ["a", "b"] and reply["usage"][0]["attempts"][0]["requests"] == 2
    assert got["tools"] == [] and got["env"]["CLAUDE_RUN_MAX_TURNS"] == "1"
    assert Path(got["messages"][0]["images"][0]["path"]).is_absolute()
    ok["messages"][0]["images"][0]["path"] = "studio/carousels/p/../../../ledger.jsonl"
    (tmp_path / "ledger.jsonl").write_text("x")
    assert "own files" in studio_role.RoleServer.run_review(server, json.dumps(ok))["error"]


FAKE = """#!/usr/bin/env python3
import json, sys
n = 0
for line in sys.stdin:
    n += 1
    m = json.loads(line)["message"]["content"]
    print(json.dumps({"type": "assistant", "message": {"id": f"m{n}"}}), flush=True)
    bad = "FAIL" in m[-1]["text"]
    print(json.dumps({"type": "result", "result": f"{len(m)} blocks", "num_turns": 1, "is_error": bad}), flush=True)
"""


def test_stream_sends_the_next_message_only_after_an_answer(tmp_path):
    from PIL import Image
    Image.new("RGB", (5, 5)).save(tmp_path / "a.png")
    exe = tmp_path / "claude"
    exe.write_text(FAKE)
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    pic = {"label": "Slide 1", "path": str(tmp_path / "a.png")}
    reply, rc = claude_stream.converse([{"text": "one", "images": [pic]}, {"text": "two"}], [], str(exe))
    assert (rc, reply["results"], reply["requests"], reply["num_turns"]) == (0, ["3 blocks", "1 blocks"], 2, 2)
    reply, rc = claude_stream.converse([{"text": "FAIL"}, {"text": "two"}], [], str(exe))
    assert rc == 1 and reply["is_error"] and len(reply["results"]) == 1


def test_switch_is_on_for_the_test_post_only(monkeypatch):
    monkeypatch.delenv("RM_INLINE_REVIEW", raising=False)
    assert post_budget.phase_on("11_inline_review", "premarket-2026-12-22")
    assert not post_budget.phase_on("11_inline_review", "premarket-2026-12-24")
    assert os.environ.get("RM_INLINE_REVIEW") is None
