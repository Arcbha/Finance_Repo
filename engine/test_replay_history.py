"""engine/replay_history.py: what a replayed failure counts as, and that the scorecard never hides a step back (error-log E-325)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay_history as rh  # noqa: E402

ROW = {"id": "build-20261225-1", "slug": "midday-2026-12-20-v2", "at": "2026-12-25T12:41:00+05:30", "stage": "dry", "outage": False, "commit": "x", "testable": True,
       "cause": "✗ preflight (copy): Edition copy: slide 2: name the affected group (who) in the headline, dek or copy"}


def test_each_result_of_a_replay():
    said = ["✗ Edition copy: slide 2: name the affected group (who) in the headline"]
    assert rh.judge(ROW, "", []) == rh.judge(ROW, "render", ["x"]) == "cleared"
    assert rh.judge(ROW, "copy", said) == "earlier"                  # refused before that stage: nothing more is bought for it
    assert rh.judge(ROW, "dry", said) == "open"
    assert rh.judge(ROW, "dry", ["✗ slide 5: 42 words on the slide"]) == "other"
    echo = 'slide 3 as written: {"kicker": "Overnight futures", "heading": "GIFT Nifty moves above"}'
    assert rh.judge({**ROW, "cause": echo}, "dry", [echo, "slide 3: 42 words on the slide"]) == "other"
    assert rh.judge({**ROW, "stage": "review"}, "review", ["reader score 3"]) == "review"
    assert rh.judge({**ROW, "stage": "review"}, "", []) == "cleared" and rh.judge({**ROW, "stage": "review"}, "", [], looked=False) == "review"


def test_a_stand_in_is_never_counted_as_a_repair_or_a_new_fault():
    """the first full run counted nine provider outages as cleared, and answers nobody had saved as another finding"""
    out = {**ROW, "stage": "options", "outage": True}
    assert rh.judge(out, "", []) == "outage" and rh.judge(out, "options", ["a: claim too wide"]) == "other"
    plan = {**ROW, "stage": "plan"}
    lost = ["the plan answer of that build was not saved, so nothing can stand in for it"]
    assert rh.judge(plan, "plan", lost) == "unsaved"
    assert rh.judge({**ROW, "stage": "facts"}, "plan", lost) == "cleared"    # the stage it had stopped at did run and pass
    assert rh.judge({**ROW, "stage": "facts"}, "facts", ["Fact pack could not draft (fewer than two sources fetched)"]) == "untested"
    assert rh.judge({**ROW, "stage": "loop"}, "loop", ["16% of the motion is under words"]) == "untested"
    assert rh.judge({**ROW, "stage": "review"}, "loop", ["25% of the motion is under words"]) == "untested"    # its own clip had passed (E-360)
    assert rh.judge({**ROW, "stage": "review"}, "review", ["reader score 3"]) == "review"


def test_a_build_is_judged_on_its_own_words(tmp_path):
    """Lupin's fourth run counted as cleared, and its post as finished, on the words of its third run"""
    slide = lambda x: [{"2": {"copy": [x]}}, {"input_tokens": 1}]  # noqa: E731
    calls = {"a": {"step": "slides", "status": "answered", "req": "another", "at": "1", "reply": slide("theirs")},
             "c": {"step": "slides", "status": "rejected", "req": ROW["id"], "at": "3", "refused_reply": slide("second")},
             "b": {"step": "slides", "status": "rejected", "req": ROW["id"], "at": "2", "refused_reply": slide("first")},
             "d": {"step": "plan", "status": "answered", "req": "another", "at": "1", "reply": "{}"}}
    (tmp_path / ".paid-calls.json").write_text(json.dumps({"calls": calls}))
    got, review = rh.answers(tmp_path, ROW, tmp_path / "own")
    assert ["first" in got["words"][0], "second" in got["words"][1], len(got["words"])] == [True, True, 2] and "plan" not in got and review is None


def test_older_refused_words_come_from_the_builds_own_print(tmp_path):
    said = 'slide 3 as written: {"kicker": "Gold", "copy": ["Gold rose {again}."]} · left'
    rows = [{"run": "another", "error": said.replace("Gold", "Oil")}, {"run": ROW["id"], "error": said}]
    (tmp_path / "steps.jsonl").write_text("\n".join(map(json.dumps, rows)))
    assert rh.written(tmp_path, ROW["id"])["3"]["kicker"] == "Gold"
    (tmp_path / "steps.jsonl").write_text(json.dumps({"run": ROW["id"], "error": said[:60]}))
    assert rh.written(tmp_path, ROW["id"]) == {}                            # half an answer is not the answer


def test_the_stage_is_the_one_the_record_names():
    assert rh.stage_of({"card": {"build": {"stopped": "dry"}}, "error": "facts failed"}) == "dry"
    assert rh.stage_of({"error": "facts done plan done slides failed slide 3 as written"}) == "slides"
    assert rh.stage_of({"error": "CONTROLLER STOPPED: options failed · a: claim"}) == "options"
    assert rh.stage_of({"error": "The assigned poster-artist stage did not complete."}) == ""


def card(original, completed, before=None, fast=False, **more):
    return rh.score([ROW], [{"id": ROW["id"], "original": original, "completed": completed, "stopped_at": "", "lines": [], **more}], fast, before or {})


def test_the_two_figures_stay_apart_and_a_step_back_is_named():
    good = card("cleared", False)
    assert good["original"]["cleared"] == 1 and good["completed_posts"] == [] and not good["worse"]
    assert card("cleared", True)["completed_posts"] == ["midday-2026-12-20-v2"]
    assert card("open", False, good)["worse"] == [ROW["id"]]
    assert card("cleared", False, card("cleared", True))["worse"] == [ROW["id"]]
    assert card("open", False, card("open", False))["worse"] == []


def test_a_fast_run_keeps_the_last_full_runs_word_on_the_whole_post():
    assert card("cleared", False, card("cleared", True), fast=True)["completed_builds"] == 1


def test_a_replay_that_broke_is_no_result():
    """the first full run printed PASS with 84 of 84 replays broken by their own set-up"""
    assert card("untested", False, broken=True)["broken"] == [ROW["id"]]
    assert card("untested", False, card("cleared", True), broken=True)["worse"] == []          # the runner's disk was full, not the engine at fault (E-602)


def test_the_list_is_no_saved_session():
    """in fixtures/replay the list was read as a session, and the free replay stopped with KeyError: 'slug' on every run"""
    import carousel_replay
    assert all("slug" in json.loads(f.read_text()) for f in carousel_replay.SAVED.glob("*.json") if f.name != "faults.json")


def test_the_list_holds_pointers_only():
    """the repository is public: a build is named by its commit, no article or model answer is copied"""
    for r in json.loads(rh.INDEX.read_text())["builds"]:
        assert set(r) == {"id", "slug", "at", "stage", "commit", "cause", "outage", "testable"} and len(r["cause"]) <= 400


def test_no_scorecard_from_a_machine_without_a_builds_tools(monkeypatch):
    """GitHub's first scorecard: no text reader there, so every post that reached the render was refused by our own gate (E-327)"""
    import pytest
    monkeypatch.setattr(rh.shutil, "which", lambda t: None if t == "tesseract" else "/usr/bin/" + t)
    with pytest.raises(SystemExit, match="tesseract"):
        rh.run({})


def test_the_replay_installs_what_a_build_installs():
    flows = rh.ROOT / ".github/workflows"
    packages = [set(next(x for x in (flows / f).read_text().splitlines() if "--no-install-recommends" in x and "ffmpeg" in x)
                    .split("--no-install-recommends")[1].split(">")[0].split()) for f in ("build-now.yml", "failure-replay.yml")]
    assert packages[0] <= packages[1]


def test_a_card_made_without_a_builds_tools_is_nothing_to_compare_with():
    wrong = {k: v for k, v in card("earlier", True).items() if k != "tools"}
    assert card("other", False, wrong)["worse"] == [] and card("other", False, card("earlier", True))["worse"] == [ROW["id"]]


def test_the_stop_is_where_the_build_ended():
    """Lupin's fifth attempt: its card kept the cover clip its repair had got past, and the stand-in clip then counted as a repair (E-328)"""
    card = {"build": {"stopped": "loop"}}
    assert rh.stage_of({"card": card, "error": "repair done review done certify failed ✗ Sameness review"}) == "certify"
    assert rh.stage_of({"card": card, "error": "the action dies out"}) == rh.stage_of({"card": card, "error": "art failed, then again"}) == "loop"


def test_the_timer_replays_only_when_the_scorecard_is_behind(monkeypatch):
    files, rows, now = [""], [1], {"engine": "abc", "builds_failed": 1}
    monkeypatch.setattr(rh, "read", lambda p: now if p == rh.SCORE else {"builds": rows})
    monkeypatch.setattr(rh, "git", lambda *a, **k: type("R", (), {"returncode": 0, "stdout": files[0]}))
    assert rh.due() == ""
    files[0] = "engine/test_claims.py\n"
    assert rh.due() == ""                                         # a test alone changes no result
    files[0] = "engine/claims.py\nengine/test_claims.py\n"
    assert rh.due() == "1 engine file(s) changed since abc"
    files[0], rows[:] = "", [1, 2]
    assert rh.due() == "1 new failed build(s)"


def test_the_second_look_is_not_the_first_one_handed_back(tmp_path):
    """build-20261225-091716: the saved review was told, then the same answer came back from the receipts in place of the stand-in's"""
    (tmp_path / ".paid-calls.json").write_text(json.dumps({"calls": {"review-1": {"step": "review", "reply": {}}, "plan-1": {"step": "plan", "reply": "{}"}}}))
    (tmp_path / "cold-read.json").write_text("{}")
    rh.unlooked(tmp_path)
    assert list(json.loads((tmp_path / ".paid-calls.json").read_text())["calls"]) == ["plan-1"] and not (tmp_path / "cold-read.json").exists()
    rh.unlooked(tmp_path / "nothing")


def test_the_first_list_does_not_grow_with_new_builds():
    """E-527"""
    import json
    import replay_history as rh
    card = json.loads(rh.SCORE.read_text())
    assert rh.first_list(card["builds"])["builds"] == 104
    more = [*card["builds"], {"id": "build-20270101-000000-x", "slug": "x", "original": "cleared", "completed": True}]
    assert rh.first_list(more) == rh.first_list(card["builds"])
