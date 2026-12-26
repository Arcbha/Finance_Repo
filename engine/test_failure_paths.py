"""The audit's failure tests of 2026-12-22 ("Tests to run before Test 12"): crashes, timeouts, resumes and double submits. No network,
no paid call: every provider is a fake that counts how often it was asked."""
import base64
import json
import subprocess
import sys
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

import build_now
import creative_director
import editorial_coordinator
import flash_agent
import paid_calls
import produce
import produce_end
import seedance
import seedream
from test_controller import SLUG, fake, tree

PASS = "PASS\ncarousel x\n✓ Slide count · 8\n"
FAIL = "FAIL — 1 gate(s)\ncarousel x\n✗ Follow accent · ΔE 20\n"


@pytest.fixture(autouse=True)
def one_run(monkeypatch):
    for k in ("RM_COVER_PICK", "RM_PAID_FRESH", "RM_STUDIO_ROLE_SOCKET"):
        monkeypatch.delenv(k, raising=False)
    start_run(monkeypatch, "1", "build-1")


def start_run(monkeypatch, run, req):
    monkeypatch.setenv("GITHUB_RUN_ID", run)
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    monkeypatch.setenv("REQ", req)


# ---- stale and empty audits are rejected

@pytest.fixture
def post(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "carousel.json").write_text(json.dumps({"slides": [{"poster": "x-cover"}]}))
    monkeypatch.setattr(produce_end, "ROOT", tmp_path)

    def renderer(writes=None, rc=1, err=""):
        def run(argv, **_):
            if "carousel.py" in str(argv[1]) and writes is not None:
                (d / "audit.txt").write_text(writes)
            code = 0 if "poster.py" in str(argv[1]) else rc
            return subprocess.CompletedProcess(argv, code, "", err)
        monkeypatch.setattr(produce_end.subprocess, "run", run)
    return d, renderer


@pytest.mark.parametrize("stage", ["draft", "loop", "certify"])
def test_crashed_render_never_passes_on_the_old_audit(post, stage):
    d, renderer = post
    (d / "audit.txt").write_text(PASS)
    renderer(err="Traceback (most recent call last):\nboom")
    assert getattr(produce_end, stage)("x") == 1
    assert not (d / "audit.txt").exists()               # and no later reader can find the old PASS either


@pytest.mark.parametrize("text", ["", "PASS", "PASS\n", "FAIL — 1 gate(s)\n", "◌ half a line"])
@pytest.mark.parametrize("stage", ["draft", "loop", "certify"])
def test_empty_or_cut_audit_is_rejected(post, stage, text):
    _, renderer = post
    renderer(writes=text, rc=0)
    assert getattr(produce_end, stage)("x") == 1


@pytest.mark.parametrize("text,rc,err,want", [
    (PASS, 0, "", 0), (FAIL, 1, "", 1),
    (PASS, 1, "", 1),                                      # crashed after the audit was written
    ("FAIL — 1 gate(s)\n✓ Slide count · 8\n◌ Cover moves · still\n", 1, "", 0),
    ("FAIL — 1 gate(s)\n✓ Slide count · 8\n◌ Cover moves · still\n", 1, "Traceback (most recent call last):\npreview", 1)])
def test_draft_reads_only_the_render_that_just_ran(post, text, rc, err, want):
    _, renderer = post
    renderer(writes=text, rc=rc, err=err)
    assert produce_end.draft("x") == want


# ---- a crash right after a paid answer

@pytest.fixture
def opus(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    asked = []
    monkeypatch.setattr(creative_director, "ROOT", tmp_path)
    monkeypatch.setattr(creative_director, "sheets_ready", lambda *a: None)
    monkeypatch.setattr(creative_director, "brief", lambda slug: ("the brief", []))
    monkeypatch.setattr(creative_director, "problems", lambda got, slug: list(got.get("bad", [])))
    monkeypatch.setattr(creative_director, "record", lambda *a: None)
    answer = {"color": {"accent": "x"}, "cover_spec": {"options": []}, "strategy": "s"}

    def call(text, sheets, rows, **_):
        asked.append(text)
        rows.append({"provider": "claude-opus", "rc": 0, "usage": []})
        return json.dumps(answer)
    monkeypatch.setattr(creative_director, "call", call)
    return asked, answer


def test_crash_after_opus_answered_asks_opus_once(opus, monkeypatch):
    asked, _ = opus
    saved = []

    def crash(*_):
        raise KeyboardInterrupt
    monkeypatch.setattr(creative_director, "save", crash)
    with pytest.raises(KeyboardInterrupt):
        creative_director.direct(SLUG)
    start_run(monkeypatch, "2", "build-1")
    monkeypatch.setattr(creative_director, "save", lambda slug, reply: saved.append(reply))
    reply, issues, _, rows = creative_director.direct(SLUG)
    assert len(asked) == 1 and saved == [reply] and not issues and rows[-1]["reused"]


def test_a_redo_and_a_refused_answer_do_buy_a_new_one(opus, monkeypatch):
    asked, answer = opus
    monkeypatch.setattr(creative_director, "save", lambda *a: None)
    creative_director.direct(SLUG)
    start_run(monkeypatch, "2", "build-2")
    monkeypatch.setenv("RM_PAID_FRESH", "1")
    creative_director.direct(SLUG)
    assert len(asked) == 2
    start_run(monkeypatch, "3", "build-2")                 # that redo's run died: its own answer is not bought again
    creative_director.direct(SLUG)
    assert len(asked) == 2
    monkeypatch.delenv("RM_PAID_FRESH")
    answer["bad"] = ["claim too wide"]
    monkeypatch.setattr(creative_director, "brief", lambda slug: ("another brief", []))
    creative_director.direct(SLUG)
    creative_director.direct(SLUG)
    assert len(asked) == 6                                 # one call and one repair each time: a refused answer is never replayed


def test_text_timeout_is_not_resent_in_the_same_run(tmp_path, monkeypatch):
    sent = []

    def lost():
        sent.append(1)
        raise TimeoutError
    with pytest.raises(TimeoutError):
        paid_calls.ask(tmp_path, "facts", "deepseek", "q", lost)
    with pytest.raises(paid_calls.Unresolved):
        paid_calls.ask(tmp_path, "facts", "deepseek", "q", lost)
    assert len(sent) == 1
    start_run(monkeypatch, "2", "build-1")
    assert paid_calls.ask(tmp_path, "facts", "deepseek", "q", lambda: "facts")[0] == "facts"   # and never blocked for good
    assert paid_calls.ask(tmp_path, "facts", "deepseek", "q", lost)[2] is True


def test_lost_plan_request_does_not_move_to_another_provider(tmp_path, monkeypatch):
    ec, asked = editorial_coordinator, []
    (tmp_path / "studio/carousels" / SLUG).mkdir(parents=True)
    monkeypatch.setattr(ec, "ROOT", tmp_path)
    monkeypatch.setattr(ec, "config", lambda: {"order": ["sol", "claude-sonnet"], "max_calls": 3})
    monkeypatch.setattr(ec, "prompt_for", lambda *a: "plan it")
    monkeypatch.setattr(ec, "slide_count", lambda *a: 8)

    def call(text, provider, cfg, rows):
        asked.append(provider)
        raise TimeoutError
    monkeypatch.setattr(ec, "call", call)
    for want in (TimeoutError, paid_calls.Unresolved):
        with pytest.raises(want):
            ec.plan_post(SLUG)
    assert asked == ["sol"]


# ---- pictures and clips

def png(size=(400, 500)):
    out = BytesIO()
    Image.new("RGB", size, "blue").save(out, format="PNG")
    return out.getvalue()


def image_reply(*_):
    return {"data": [{"b64_json": base64.b64encode(png()).decode(), "size": "1280x1600"}],
            "usage": {"generated_images": 1, "output_tokens": 8000}}


def test_seedream_timeout_is_not_bought_twice(tmp_path, monkeypatch):
    asked, spec = [], {"name": "option-a", "target": "cover", "prompt": "A paper model."}
    make = lambda: seedream.generate(tmp_path, tmp_path, "k", "x", spec, post_kind="carousel")

    def lost(*_, **__):
        asked.append(1)
        raise TimeoutError
    monkeypatch.setattr(seedream, "urlopen", lost)
    for _ in range(2):
        with pytest.raises(seedream.ImageError):
            make()
    assert len(asked) == 1
    start_run(monkeypatch, "2", "build-1")
    monkeypatch.setattr(seedream, "request_image", image_reply)
    assert not make().get("reused") and make()["reused"]
    assert not list((tmp_path / "studio").rglob("*sent.json"))


def test_seedream_crash_before_the_rename_keeps_the_picture(tmp_path, monkeypatch):
    spec = {"name": "option-a", "target": "cover", "prompt": "A paper model."}
    make = lambda: seedream.generate(tmp_path, tmp_path, "k", "x", spec, post_kind="carousel")
    monkeypatch.setattr(seedream, "request_image", image_reply)
    replace = Path.replace

    def crash(*_):
        raise KeyboardInterrupt
    monkeypatch.setattr(Path, "replace", crash)
    with pytest.raises(KeyboardInterrupt):
        make()
    monkeypatch.setattr(Path, "replace", replace)
    monkeypatch.setattr(seedream, "request_image", crash)
    assert make()["reused"]


def test_new_brief_gets_a_new_name_and_the_same_brief_the_same_picture(tmp_path, monkeypatch):
    monkeypatch.setattr(seedream, "request_image", image_reply)
    folder = tmp_path / "studio/carousels/x/assets/seedream"
    ask = {"target": "slide", "slide_number": 4, "refs": []}

    def name(prompt):
        return seedream.asset_name(tmp_path, folder, "x-s4", {**ask, "prompt": prompt})
    assert name("A gold-loan counter.") == "x-s4"
    seedream.generate(tmp_path, tmp_path, "k", "x", {**ask, "name": "x-s4", "prompt": "A gold-loan counter."}, post_kind="carousel")
    assert name("A gold-loan counter.") == "x-s4"
    other = name("A share certificate.")
    assert other != "x-s4"
    assert not seedream.generate(tmp_path, tmp_path, "k", "x", {**ask, "name": other, "prompt": "A share certificate."},
                                 post_kind="carousel").get("reused")


@pytest.mark.parametrize("status,creates", [("succeeded", 1), ("expired", 2)])
def test_seedance_crash_while_rendering_picks_the_same_task_up(tmp_path, monkeypatch, status, creates):
    folder = tmp_path / "studio/posters/x-cover"
    folder.mkdir(parents=True)
    (folder / "plate.png").write_bytes(png())
    spec = {"poster": "x-cover", "plate": "studio/posters/x-cover/plate.png", "action": "The boom swings."}
    made, polls = [], []

    def call(key, url, payload=None):
        if payload:
            made.append(1)
            return {"id": f"task-{len(made)}"}
        polls.append(url)
        if len(polls) == 1:
            raise KeyboardInterrupt
        return {"status": status if url.endswith("task-1") else "succeeded", "content": {"video_url": "https://x"}}
    monkeypatch.setattr(seedance, "_call", call)
    monkeypatch.setattr(seedance, "download", lambda url: b"clip")
    make = lambda: seedance.generate(tmp_path, tmp_path, "k", "x", spec)
    with pytest.raises(KeyboardInterrupt):
        make()
    make()
    assert len(made) == creates and make()["reused"]


# ---- resuming

def test_changed_cover_pick_reruns_nothing_before_it(tmp_path, monkeypatch):
    d, log = tree(tmp_path), []
    base = fake(d, log=log)

    def runner(argv):
        r = base(argv)
        if log[-1] == "pick":
            (d / ".cover-pick").write_text((produce_pick() or "c") + "\n")
        return r

    def produce_pick():
        import os
        return os.environ.get("RM_COVER_PICK")
    produce.run(SLUG, runner, d)
    log.clear()
    start_run(monkeypatch, "2", "build-2")
    monkeypatch.setenv("RM_COVER_PICK", "a")
    produce.run(SLUG, runner, d)
    assert log == ["readiness", "market", "pick", "art", "render", "loop", "review", "certify", "done"]
    assert (d / ".cover-pick").read_text() == "a\n"
    log.clear()
    produce.run(SLUG, runner, d)                           # the same pick again: nothing at all
    assert log == ["readiness", "market"]


def test_a_changed_fact_makes_everything_after_it_again(tmp_path, monkeypatch):
    """R20: an approval belongs to the facts it was given for (Archit's plan of 2026-12-24, step 2 and 3)"""
    d, log = tree(tmp_path), []
    runner = fake(d, log=log)
    produce.run(SLUG, runner, d)
    log.clear()
    start_run(monkeypatch, "2", "build-2")
    f = d / "facts.json"
    f.write_text(f.read_text() + "\n")                          # another digest: what the stage saved is not what it made
    produce.run(SLUG, runner, d)
    assert {"plan", "slides", "review", "certify"} <= set(log), log



def test_run_that_dies_after_a_redo_does_not_leave_old_slides_in_use(tmp_path, monkeypatch):
    d, log = tree(tmp_path), []
    base = fake(d, log=log)
    produce.run(SLUG, base, d)
    log.clear()

    def dies(argv):
        if "creative_director.py" in " ".join(argv):
            raise KeyboardInterrupt
        return base(argv)
    start_run(monkeypatch, "2", "build-2")
    with pytest.raises(KeyboardInterrupt):
        produce.run(SLUG, dies, d, redo=("plan",))
    log.clear()
    start_run(monkeypatch, "3", "build-2")                 # the same request, taken up by another runner
    produce.run(SLUG, base, d, redo=("plan",))
    assert "plan" not in log                               # redone once, not once per attempt
    assert log[2:] == [s.name for s in produce.STAGES[produce_index("creative"):]]


def produce_index(name):
    return [s.name for s in produce.STAGES].index(name)


def test_saved_running_row_of_a_dead_run_does_not_block(tmp_path, monkeypatch):
    d, log = tree(tmp_path), []

    def dies(argv):
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        produce.run(SLUG, dies, d)
    f = d / ".produce-facts.json"
    f.write_text(json.dumps({"status": "running", "inputs": {}, **paid_calls.stamp()}))      # mtime = now, like a checkout
    assert produce.run(SLUG, fake(d, log=log), d)[-1].status == "blocked"
    start_run(monkeypatch, "2", "build-1")
    assert produce.run(SLUG, fake(d, log=log), d)[-1].status == "done"


def test_replanned_slide_keeps_its_picture_only_for_the_same_story(tmp_path, monkeypatch):
    ec = editorial_coordinator
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    monkeypatch.setattr(ec, "ROOT", tmp_path)
    monkeypatch.setattr(ec, "structure_md", lambda st: "## Structure\n")
    monkeypatch.setattr(ec, "fact_line", lambda d, key: {"F1": "Gold fell", "F2": "Acko filed papers"}.get(key, ""))
    paid = {"art": "gold bars", "seedreamAssets": ["gold.png"]}
    (d / "carousel.json").write_text(json.dumps({"slides": [
        {"type": "cover", "title": "t"}, {"heading": "Gold fell", "fact": "Gold fell", **paid},
        {"heading": "Banks rose", "fact": "Banks rose", **paid}, {"type": "end"}]}))
    ec.merge("x", {"slides": [{"n": 1, "heading": "t"}, {"n": 2, "heading": "Gold slipped again", "cite": "F1"},
                             {"n": 3, "heading": "Acko files papers", "cite": "F2"}, {"n": 4}],
                   "follow": {"slide3": "f", "last": "l"}, "structure": {}}, d)
    slides = json.loads((d / "carousel.json").read_text())["slides"]
    assert slides[1]["seedreamAssets"] == ["gold.png"]     # one slide changed: the other's paid picture is untouched
    assert "seedreamAssets" not in slides[2] and "art" not in slides[2]


# ---- the same build sent twice

def queue(tmp_path, monkeypatch, *rows):
    monkeypatch.setattr(build_now, "Q", tmp_path)
    monkeypatch.setattr(build_now, "slot_near", lambda t: None)       # whatever the clock says now
    t = datetime.now(build_now.IST)
    for i, r in enumerate(rows):
        (tmp_path / f"build-{i}.json").write_text(json.dumps({
            "slug": "midday-2099-01-01", "kind": "midday", "note": "", "by": "app",
            "added": (t + timedelta(minutes=r.pop("minute", i))).isoformat(), **r}))
    return lambda: [p.stem for p in build_now.waiting()], t


def test_the_days_post_goes_before_development_builds(tmp_path, monkeypatch):
    """26 Dec 2026: the 11:00 reel stood behind six unpublished test carousels (E-510)"""
    past = "2020-01-01T00:00:00+05:30"
    names, _ = queue(tmp_path, monkeypatch, {"slug": "midday-2099-01-01-v2", "by": "chat"}, {"slug": "evening-2099-01-01-v2", "by": "chat"},
                     {"slug": "midday-2099-01-02", "by": "app", "status": "limited", "retry_at": past},
                     {"slug": "flow-2099-01-01", "kind": "flowviz", "by": "scheduler"})
    assert names() == ["build-3", "build-2", "build-0", "build-1"]


def test_no_development_build_starts_just_before_a_scheduled_post(tmp_path, monkeypatch):
    """E-511: a build can't be stopped halfway, so one started at 10:55 would delay the 11:00 reel"""
    import schedule
    at = lambda hhmm: datetime.fromisoformat(f"2099-01-01T{hhmm}:00+05:30")  # noqa: E731
    monkeypatch.setattr(schedule, "recurring", lambda all_runs=False: [
        {"id": "flowviz", "kind": "flowviz", "at": "11:00", "days": "mon,tue,wed,thu,fri,sat,sun", "late_after_min": 120}])
    monkeypatch.setattr(schedule, "ITEMS", tmp_path / "items")
    monkeypatch.setattr(schedule, "RUNS", tmp_path / "runs")
    near = [build_now.slot_near(at(x)) for x in ("10:35", "10:45", "11:05", "11:15")]
    assert near == [None, "2099-01-01-flowviz", "2099-01-01-flowviz", None]      # a slot that never queues frees the line again
    (tmp_path / "runs").mkdir()
    (tmp_path / "runs/2099-01-01-flowviz.json").write_text("{}")
    assert build_now.slot_near(at("11:02")) is None                              # queued: it is first in line already
    names, _ = queue(tmp_path, monkeypatch, {"by": "chat"}, {"by": "app", "slug": "midday-2099-01-02"})
    monkeypatch.setattr(build_now, "slot_near", lambda t: "2099-01-01-flowviz")
    assert names() == ["build-1"] and len(build_now.waiting(hold=False)) == 2


def test_same_build_sent_twice_runs_once(tmp_path, monkeypatch):
    names, t = queue(tmp_path, monkeypatch, {"status": "pending"}, {"status": "pending"})
    assert names() == ["build-0"]
    first = json.loads((tmp_path / "build-0.json").read_text())
    for status in ("running", "limited"):
        (tmp_path / "build-0.json").write_text(json.dumps({**first, "status": status, "started": t.isoformat(),
                                                           "retry_at": (t + timedelta(hours=1)).isoformat()}))
        assert names() == []
    done = {**first, "status": "done", "finished": (t + timedelta(minutes=30)).isoformat()}
    (tmp_path / "build-0.json").write_text(json.dumps(done))
    assert names() == [] and json.loads((tmp_path / "build-1.json").read_text())["status"] == "dead"


@pytest.mark.parametrize("first,second", [
    ({"status": "failed"}, {}),                                                    # the first one failed: the second is the retry
    ({"status": "done", "finished": "2020-01-01T00:00:00+05:30"}, {}),             # asked again after it finished
    ({"status": "pending", "note": "Cover option a"}, {"note": "Cover option c"}),
    ({"status": "pending", "cover_only": True}, {}),
])
def test_a_different_ask_still_runs(tmp_path, monkeypatch, first, second):
    names, _ = queue(tmp_path, monkeypatch, first, {"status": "pending", **second})
    assert "build-1" in names()


# ---- a failed visual review stays away from Flash

@pytest.mark.parametrize("args", [["--stage", "freshness-review"], ["--stage", "review", "--role", "freshness"],
                                  ["--stage", "cover-motion-review"], ["--stage", "x", "--role", "cold-reader"]])
def test_flash_never_gets_the_visual_task(monkeypatch, capsys, args):
    import cold_read
    monkeypatch.setattr(cold_read, "combined", lambda slug: True)
    monkeypatch.setattr(flash_agent, "worker_route", lambda: {"provider": "deepseek"})
    monkeypatch.setattr(flash_agent, "call", lambda *a, **k: pytest.fail("Flash was called"))
    monkeypatch.setattr(sys, "argv", ["flash_agent.py", "--slug", "x", *args])
    with pytest.raises(SystemExit) as stop:
        flash_agent.main()
    assert stop.value.code == 1 and "cold_read.py run x" in capsys.readouterr().out


def test_controller_posts_have_one_facts_owner():
    sh = Path(__file__).with_name("planner_studio_run.sh").read_text()
    assert '[ "$controller$words" != 00 ] || python3 engine/trial_facts.py' in sh
    assert sum("trial_facts.py" in " ".join(s.cmd) for s in produce.STAGES) == 1


@pytest.mark.parametrize("times,bought", [(1, True), (2, False)])
def test_a_broken_seedream_answer_is_asked_once_more(tmp_path, monkeypatch, times, bought):
    """rehearsal 2026-12-23: the answer to option a broke on the way and the post stopped before the cover options"""
    asked, spec = [], {"name": "option-a", "target": "cover", "prompt": "A paper model."}

    def reply(*_, **__):
        asked.append(1)
        body = json.dumps(image_reply()).encode()
        return BytesIO(body[:200] if len(asked) <= times else body)
    monkeypatch.setattr(seedream, "urlopen", reply)
    make = lambda: seedream.generate(tmp_path, tmp_path, "k", "x", spec, post_kind="carousel")
    if bought:
        assert make()["usage"]["lost_answers"] == 1
        assert seedream.measurements(tmp_path)[0]["spend"] == 0.04
    else:
        with pytest.raises(seedream.ImageError, match="broken"):
            make()
    assert len(asked) == 2


def test_an_unexpected_picture_error_names_its_line():
    import studio_role
    try:
        json.loads("{")
    except ValueError as exc:
        assert studio_role.where(exc).startswith("JSONDecodeError at test_failure_paths.py:")


def test_a_review_that_opens_its_files_is_not_paid_for_twice(tmp_path, monkeypatch):
    """the review outside the inline switch had no saved answer: a run that died after it bought it again (E-145)"""
    import cold_read
    import studio_role
    d = tmp_path / "studio/carousels/p"
    d.mkdir(parents=True)
    (d / "01.jpg").write_bytes(b"slide")
    asked = []
    monkeypatch.setattr(cold_read, "ROOT", tmp_path)
    monkeypatch.setattr(cold_read, "folder", lambda slug: d)
    monkeypatch.setattr(studio_role, "call_role_server", lambda role, brief: asked.append(role) or {"model": "sonnet", "result": "{}"})
    text = "Read these pictures:\n- studio/carousels/p/01.jpg\nReply with JSON."
    assert not cold_read.ask_reading("p", text)[2] and cold_read.ask_reading("p", text)[2]
    (d / "01.jpg").write_bytes(b"another slide")
    assert not cold_read.ask_reading("p", text)[2] and len(asked) == 2
