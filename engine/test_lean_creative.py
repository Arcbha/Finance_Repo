"""The Opus cover call: hexes settled by code, sheets inside the message, repairs that return only the changed parts."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import creative_director as cd  # noqa: E402
import post_budget  # noqa: E402
import studio_role  # noqa: E402


def answer():
    return {"color": {"accent_text": "#9C1036", "type": "#111111"}, "strategy": "s", "cover_spec": {"chosen": "c", "options": [
        {"id": "a", "art": {"prompt": "plain flat lilac #C9C0F7. The ground (#c9c0f7) is empty."}, "claim": {"ink": "#111111", "size": 96}},
        {"id": "c", "art": {"src": "x.png"}, "claim": {"ink": "#ABCDEF", "lines": ["one", "two"]}}]}}


def test_hexes_are_settled_without_a_call():
    got = answer()
    assert len(cd.named_inks(got)) == 2
    a, c = got["cover_spec"]["options"]
    assert a["art"]["prompt"] == "plain flat lilac. The ground is empty." and a["claim"]["ink"] == "type"
    assert c["claim"]["ink"] == "#ABCDEF"                                   # not a palette value: the check still names it
    assert got["color"]["type"] == "#111111"


def test_a_patch_changes_only_what_it_names():
    old = answer()
    new = cd.patched(old, {"cover_spec": {"options": [{"id": "c", "claim": {"lines": ["three"]}, "art": {"src": None, "prompt": "p"}}]}})
    assert new["cover_spec"]["options"][0] == old["cover_spec"]["options"][0]
    c = new["cover_spec"]["options"][1]
    assert c["claim"] == {"ink": "#ABCDEF", "lines": ["three"]} and c["art"] == {"prompt": "p"} and new["cover_spec"]["chosen"] == "c"
    assert old == answer()
    whole = {**answer(), "strategy": "z"}
    for o, kind in zip(whole["cover_spec"]["options"], ("same-art", "wild")):
        o["kind"] = kind
    assert cd.patched(old, whole) is whole
    touched = cd.patched(old, {"color": {}, "strategy": "z", "cover_spec": {"options": [{"id": "a", "claim": {"lines": ["one"]}}, {"id": "c"}]}})
    assert [o["art"] for o in touched["cover_spec"]["options"]] == [o["art"] for o in old["cover_spec"]["options"]]      # E-620


@pytest.fixture
def slim(monkeypatch, tmp_path):
    monkeypatch.setattr(cd, "lean", lambda slug: True)
    monkeypatch.setattr(cd, "brief", lambda slug: ("the brief", [str(tmp_path / "taste-sheet.jpg")]))
    monkeypatch.setattr(cd, "record", lambda *a, **k: None)
    monkeypatch.setattr(cd, "normalize", lambda got: [])
    monkeypatch.setattr(cd, "problems", lambda got, slug: [] if got["cover_spec"]["options"][0]["claim"]["size"] == 80 else ["a: claim too big"])


def test_repair_asks_for_the_parts_and_is_laid_over(slim):
    fix = {"cover_spec": {"options": [{"id": "a", "claim": {"size": 80}}]}}
    reply, issues, calls, _ = cd.direct("x", write=False, context="bench", replies=[json.dumps(answer()), json.dumps(fix)])
    assert not issues and calls == 2
    want = answer()
    want["cover_spec"]["options"][0]["claim"]["size"] = 80
    assert reply == want
    assert "ONLY the parts to change" in cd.patch_prompt(answer(), ["a: claim too big"])


def test_an_unreadable_patch_leaves_the_real_problem_standing(slim):
    reply, issues, calls, _ = cd.direct("x", write=False, context="bench", replies=[json.dumps(answer()), "sorry, no"])
    assert reply == answer() and issues == ["a: claim too big"]


def test_sheets_travel_inside_the_message(monkeypatch, tmp_path):
    sheet = tmp_path / "taste-sheet.jpg"
    sheet.write_bytes(b"x")
    seen = {}

    def fake(folder, name, model, text, env, tools=None, budget=0, detail=None):
        seen.update(env=env, tools=tools, messages=json.loads(Path(env["CLAUDE_RUN_STREAM"]).read_text()))
        return "ok"
    monkeypatch.setattr(studio_role, "run_claude", fake)
    assert cd.run_vision("the brief", [str(sheet)], {}, {}, inline=True) == "ok"
    assert seen["tools"] == [] and seen["env"]["CLAUDE_RUN_MAX_TURNS"] == "1" and "CLAUDE_RUN_VISION" not in seen["env"]
    assert seen["messages"] == [{"text": "the brief", "images": [{"label": "taste-sheet.jpg", "path": str(sheet)}]}]


def test_switch_is_on_for_the_test_post_only():
    assert post_budget.phase_on("13_lean_creative", "premarket-2026-12-22")
    assert not post_budget.phase_on("13_lean_creative", "premarket-2026-12-23")


def test_the_lean_brief_drops_repeats_not_decisions():
    row = "| F08 | Kospi fell 2.2% to 5,173.41. | Asian investors | S12 | — | OK |"
    assert cd.fact_line("F08", row) == "- F08: Kospi fell 2.2% to 5,173.41."
    assert cd.fact_line("F08", "a plain line") == "- F08: a plain line"
    got = cd.shape({"signals": {"move": "x" * 200}, "ground": ["#1", "#2", "#3", "#4"], "accent": "#F2A33A"})
    assert len(got["signals"]["move"]) == 61 and len(got["ground"]) == 3 and got["accent"] == "#F2A33A"


def test_only_movements_that_passed_both_looks_are_shown(tmp_path, monkeypatch):
    monkeypatch.setattr(cd, "ROOT", tmp_path)

    def post(name, ok, review, engine="seedance"):
        d = tmp_path / "studio/posters" / f"{name}-cover"
        d.mkdir(parents=True)
        (d / "loop.json").write_text(json.dumps({"engine": engine, "ok": ok, "action": f"the cloth of {name} swells"}))
        (d / "poster.json").write_text(json.dumps({"motion": {"review": review}}))
    post("midday-2099-01-01", True, "pass: it swells")
    post("midday-2099-01-02", True, "fail: smears")
    post("midday-2099-01-03", False, "pass: it swells")
    post("evening-2099-01-04", True, "pass: it swells")
    post("premarket-2099-01-05", True, "pass: it swells")
    assert cd.worked_motions("premarket-2099-01-05") == ["- the cloth of evening-2099-01-04 swells", "- the cloth of midday-2099-01-01 swells"]


def test_lean_opus_sends_small_sheets_and_a_medium_effort(monkeypatch, tmp_path):
    """plan step 8 (E-216): a sheet above 1.15 MP travels as a smaller copy, one below as itself; effort medium"""
    from PIL import Image
    big, small = tmp_path / "recent.jpg", tmp_path / "palette-seeds.jpg"
    Image.new("RGB", (2400, 2120), "white").save(big)
    Image.new("RGB", (1080, 960), "white").save(small)
    seen = {}

    def fake(folder, name, model, text, env, tools=None, budget=0, detail=None):
        msgs = json.loads(Path(env["CLAUDE_RUN_STREAM"]).read_text())
        seen.update(env=env, images=[(i["label"], Image.open(i["path"]).size, i["path"]) for i in msgs[0]["images"]])
        return "ok"
    monkeypatch.setattr(studio_role, "run_claude", fake)
    assert cd.run_vision("b", [str(big), str(small)], {}, {}, inline=True, lean=True) == "ok"
    (l1, s1, p1), (l2, s2, p2) = seen["images"]
    assert l1 == "recent.jpg" and s1[0] * s1[1] <= cd.LEAN_PIXELS and abs(s1[0] / s1[1] - 2400 / 2120) < 0.01 and p1 != str(big)
    assert l2 == "palette-seeds.jpg" and s2 == (1080, 960) and p2 == str(small)
    assert seen["env"]["CLAUDE_RUN_EFFORT"] == "medium"
    cd.run_vision("b", [str(small)], {}, {}, inline=True)
    assert "CLAUDE_RUN_EFFORT" not in seen["env"]                         # off: the call is unchanged
    cd.run_vision("b", [str(small)], {}, {}, inline=True, lean="low")
    assert seen["env"]["CLAUDE_RUN_EFFORT"] == "low"                      # E-243: 23_low_effort_opus


def test_low_effort_needs_the_lean_call_too(monkeypatch):
    """E-243: 23_low_effort_opus lowers the effort of the lean cover call only; without 22_lean_opus the call is unchanged"""
    import post_budget
    on = set()
    monkeypatch.setattr(post_budget, "phase_on", lambda phase, slug: phase in on)
    assert cd.lean_opus("x") == ""
    on.add(cd.LOW_PHASE)
    assert cd.lean_opus("x") == ""
    on.add(cd.LEAN_PHASE)
    assert cd.lean_opus("x") == "low"
    on.discard(cd.LOW_PHASE)
    assert cd.lean_opus("x") == "medium"
    assert cd.lean_opus("") == ""


def test_lean_opus_is_on_for_the_live_post_since_january():
    assert cd.lean_opus("premarket-2026-12-18-v2") and cd.lean_opus("premarket-2026-12-24")      # E-624
    assert not cd.lean_opus("premarket-2026-12-10") and not cd.lean_opus(None)
