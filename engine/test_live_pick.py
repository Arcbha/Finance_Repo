"""E-121: a live post on the controller — its first job record, the wait for the editor's cover pick, the tap, and Retry. No network."""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gift_nifty  # noqa: E402
import produce  # noqa: E402
import slide_build  # noqa: E402

SLUG = "premarket-2099-01-01"
ENGINE = Path(__file__).resolve().parent
OPTIONS = [{"id": "a", "kind": "same-art"}, {"id": "c", "kind": "wild"}]


@pytest.fixture
def root(tmp_path, monkeypatch):
    """a small git checkout: the pick runs with the real carousel.py --options and jobs.py"""
    shutil.copytree(ENGINE, tmp_path / "engine", ignore=shutil.ignore_patterns("__pycache__", "runtime", "test_*"))
    for d in ("studio/previews", "studio/jobs", "studio/schedule/build"):
        (tmp_path / d).mkdir(parents=True)
    for f in ("studio/model-routing.json", "studio/audit-classes.json"):
        shutil.copy(ENGINE.parent / f, tmp_path / f)
    (tmp_path / "studio/previews/index.json").write_text("{}")
    subprocess.run("git init -q && git config user.name t && git config user.email t@t", shell=True, cwd=tmp_path, check=True)
    monkeypatch.setattr(produce, "ROOT", tmp_path)
    for k, v in {"RM_JOBS_NO_PUSH": "1", "GITHUB_ACTIONS": "1", "RM_CONTROLLER_TEST": "0", "RM_COVER_PICK": "", "REQ": "b1",
                 "GITHUB_RUN_ID": "1"}.items():
        monkeypatch.setenv(k, v)
    for k in ("RM_COVER_AUTO", "RM_JOBS_ROOT", "CLAUDE_CODE_REMOTE_SESSION_ID"):
        monkeypatch.delenv(k, raising=False)
    return tmp_path


def runner(root, log, fail=""):
    """model and picture stages write stand-in files, the way the real ones touch shared files; the pick is the real command"""
    d, p = root / "studio/carousels" / SLUG, root / "studio/posters" / f"{SLUG}-cover"

    def go(argv):
        st = next(s for s in produce.STAGES if [produce.fill(x, SLUG) for x in s.cmd] == argv)
        log.append(st.name)
        if st.name == "pick":
            return subprocess.run(argv, cwd=root, capture_output=True, text=True)
        if st.name == fail:
            return subprocess.CompletedProcess(argv, 1, "boom", "")
        for o in st.outputs:
            f = (d / produce.fill(o, SLUG)).resolve()
            f.parent.mkdir(parents=True, exist_ok=True)
            if f.name == "carousel.json":
                f.write_text(json.dumps({"slides": [{"poster": f"{SLUG}-cover"}], "by": st.name}))
            elif f.parent.name != "jobs":
                f.write_text(json.dumps({"by": st.name, "options": OPTIONS, "chosen": "c"}))
        if st.name == "options":
            for o in OPTIONS:
                (p / "concepts" / f"{o['id']}.jpg").write_bytes(b"jpg")
            (p / "concepts/concepts.json").write_text(json.dumps({"chosen": "c", "concepts": [
                {**o, "src": f"studio/posters/{SLUG}-cover/concepts/{o['id']}.jpg"} for o in OPTIONS]}))
        if st.name in ("options", "art"):                       # the type fitting and the cover's HOOK
            (p / "cover-spec.json").write_text(json.dumps({"by": st.name, "options": OPTIONS, "chosen": "c"}))
            (d / "notes.md").write_text((d / "notes.md").read_text() + st.name)
        return subprocess.CompletedProcess(argv, 0, "", "")
    return go


def job(root):
    return json.loads((root / "studio/jobs" / f"{SLUG}.json").read_text())


def test_live_post_waits_then_finishes_the_tapped_cover_only(root, monkeypatch):
    log = []
    assert produce.ensure_job(SLUG) and job(root)["status"] == "open"            # a brand-new post had no record: block refused
    assert produce.run(SLUG, runner(root, log))[-1].status == "parked"
    assert job(root)["status"] == "blocked" and job(root)["blocked"].startswith(f"COVER OPTIONS {SLUG}:")
    entry = json.loads((root / "studio/previews/index.json").read_text())["carousels"][0]
    assert entry["audit"] == "CHOOSE" and len(entry["coverOptions"]["options"]) == 2

    log.clear()
    monkeypatch.setenv("RM_COVER_PICK", "a")
    monkeypatch.setenv("REQ", "b2")
    monkeypatch.setenv("GITHUB_RUN_ID", "2")
    d = root / "studio/carousels" / SLUG
    (d / "notes.md").write_text((d / "notes.md").read_text() + "GIFT Nifty has moved")
    assert produce.ensure_job(SLUG) and job(root)["status"] == "open" and "blocked" not in job(root)
    assert produce.run(SLUG, runner(root, log, fail="render"))[-1].step == "render"
    assert log == ["readiness", "market", "pick", "art", "render"] and (d / ".cover-pick").read_text() == "a\n"

    log.clear()                                                                  # Retry: a request with no pick in it
    monkeypatch.setenv("RM_COVER_PICK", "")
    monkeypatch.setenv("REQ", "b3")
    monkeypatch.setenv("GITHUB_RUN_ID", "3")
    assert produce.run(SLUG, runner(root, log))[-1].step == "done"
    assert log == ["readiness", "market", "render", "loop", "review", "certify", "done"]


def test_pick_is_not_parked_when_nobody_could_be_asked(root):
    log = []
    assert produce.run(SLUG, runner(root, log))[-1].status == "failed"           # no job record: say so, never wait in silence
    assert not (root / "studio/jobs" / f"{SLUG}.json").exists()


def test_words_first_is_one_named_post_off_the_controller(monkeypatch):
    import post_budget
    monkeypatch.setattr(post_budget.edition_budget, "ECON", {"budget": {"phase_slugs": {"2_slide_build": [SLUG]}}})
    monkeypatch.setattr(produce, "controller_on", lambda s: False)
    assert produce.words_first(SLUG) and not produce.words_first("premarket-2099-01-02")
    monkeypatch.setattr(produce, "controller_on", lambda s: True)
    assert not produce.words_first(SLUG)


def test_slide_two_leaves_room_for_the_gift_sentence(monkeypatch):
    r = {"value": "25538.50", "previousClose": "25488.00", "pct": "+0.20%"}
    monkeypatch.setattr(gift_nifty, "reading", lambda slug: r)
    n = slide_build.words(gift_nifty.slide_line(r))
    assert slide_build.gift_words(SLUG, 2, {"block": "para"}) == n > 5
    assert slide_build.gift_words(SLUG, 2, {"block": "rows"}) == slide_build.gift_words(SLUG, 3, {"block": "para"}) == 0
    spec = {"slides": [{}, {"block": "para", "copy": ["One line."]}, {}]}
    slide_build.with_gift(SLUG, spec)
    assert slide_build.visible_words(spec["slides"][1]) == n + 2


def test_a_rehearsal_slug_runs_as_the_same_day_and_never_as_a_rival(monkeypatch):
    import carousel, morning, trial_start
    r = "premarket-2026-12-23-v9"
    assert produce.fill("{kind} {date} {session}", r) == produce.fill("{kind} {date} {session}", r[:-3]) == "premarket 2026-12-23 pre"
    assert morning.slug_day("titan-q3") == "" and carousel.same_post(r, r[:-3]) and carousel.FORMAT_SLUG.match(r)
    assert carousel.date_label_problems(Path("/nonexistent"), r, []) == carousel.date_label_problems(Path("/nonexistent"), r[:-3], [])
    monkeypatch.setattr(morning, "gather", lambda *a: (_ for _ in ()).throw(ValueError("gathered")))
    monkeypatch.setattr(morning, "OUT", Path("/nonexistent"))
    now = datetime(2026, 12, 23, 1, 30, tzinfo=morning.IST)
    for slug, said in ((r, "gathered"), ("premarket-2026-12-22-v9", "differs"), ("midday-2026-12-23", "differs")):
        with pytest.raises(ValueError, match=said):
            trial_start.prepare(slug, now)
