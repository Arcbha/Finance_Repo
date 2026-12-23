"""A build whose machine goes before "Save to main" (the 150-minute limit of 2026-12-09): the next run finds its paid work."""
import json
import subprocess

import pytest

import run_save

SLUG = "premarket-2099-01-05"


def git(cwd, *a):
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


@pytest.fixture
def studio(tmp_path, monkeypatch):
    """a main with one post, and machine(name): a new checkout of it that runs the next build"""
    hub = tmp_path / "hub.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(hub))
    seed = tmp_path / "seed"
    git(tmp_path, "init", "-q", "-b", "main", str(seed))
    (seed / "studio/carousels" / SLUG).mkdir(parents=True)
    (seed / "studio/carousels" / SLUG / "notes.md").write_text("facts\n")
    git(seed, "add", "-A")
    git(seed, "commit", "-qm", "main")
    git(seed, "push", "-q", str(hub), "main")

    def machine(run, req="b1"):
        here = tmp_path / f"machine-{run}"
        git(tmp_path, "clone", "-q", "--depth=1", f"file://{hub}", str(here))
        monkeypatch.setattr(run_save, "ROOT", here)
        monkeypatch.setenv("GITHUB_RUN_ID", run)
        monkeypatch.setenv("REQ", req)
        return here / "studio/carousels" / SLUG
    monkeypatch.setenv("RM_SAVE_REMOTE", str(hub))
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    machine.hub = hub
    return machine


def test_a_lost_machines_answers_and_pictures_come_back(studio):
    d = studio("1")
    assert not run_save.restore(SLUG)
    (d / ".paid-calls.json").write_text("{}")
    assert run_save.push(SLUG) and not run_save.push(SLUG)
    name = f"studio/posters/{SLUG}-cover/assets/option-a.png"
    picture = run_save.ROOT / name
    picture.parent.mkdir(parents=True)
    picture.write_bytes(b"paid")
    assert run_save.push(SLUG)
    d = studio("2", req="retry")
    assert run_save.restore(SLUG)
    assert (d / ".paid-calls.json").exists() and (run_save.ROOT / name).read_bytes() == b"paid"
    (d / "carousel.json").write_text("{}")                 # lost again before its end: both runs' work is there
    assert run_save.push(SLUG)
    d = studio("3")
    assert run_save.restore(SLUG) and (d / "carousel.json").exists() and (d / ".paid-calls.json").exists()


@pytest.mark.parametrize("change", ["saved", "emptied"])
def test_a_post_that_moved_on_is_left_alone(studio, change):
    d = studio("1")
    (d / "notes.md").write_text("facts, second draft\n")
    assert run_save.push(SLUG)
    if change == "emptied":
        (d / "notes.md").write_text("start again\n")
    git(run_save.ROOT, "commit", "-qam", "main moves on")
    git(run_save.ROOT, "push", "-q", str(studio.hub), "HEAD:main")
    said = (d / "notes.md").read_text()
    d = studio("2")
    assert not run_save.restore(SLUG) and (d / "notes.md").read_text() == said


def test_another_posts_save_is_not_taken(studio):
    studio("1")
    assert run_save.push(SLUG)
    studio("2")
    assert not run_save.restore("premarket-2099-01-06")


def test_nothing_happens_off_github_and_a_failed_push_only_says_so(studio, monkeypatch, capsys):
    studio("1")
    monkeypatch.setenv("RM_SAVE_REMOTE", "")
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    assert not run_save.push(SLUG) and not run_save.restore(SLUG)
    for k, v in {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": "a/b", "GH_TOKEN": "s3cret"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(run_save, "remote", lambda: "/nowhere/s3cret")
    assert not run_save.push(SLUG)
    said = capsys.readouterr().err
    assert "push skipped" in said and "s3cret" not in said


def test_the_build_saves_after_a_paid_answer(studio, monkeypatch):
    import paid_calls
    d = studio("1")
    monkeypatch.setattr(paid_calls, "ROOT", run_save.ROOT)
    paid_calls.ask(d, "plan", "sol", "q", lambda: "the plan")
    d = studio("2")
    assert run_save.restore(SLUG)
    assert [r["reply"] for r in json.loads((d / ".paid-calls.json").read_text()).values()] == ["the plan"]


def test_the_reviews_row_in_the_shared_ledger_comes_back(studio, monkeypatch):
    """without it a finished review failed the last audit ("Sameness review"): only this post's row, main's other rows stay"""
    import sameness
    d = studio("1")
    ledger = d.parent / "sameness.json"
    ledger.write_text(json.dumps({"version": 2, "elements": {}, "posts": {SLUG: {"elements": ["e1"], "phrases": ["a red balloon"]},
                                                                            "other": {"elements": [], "phrases": ["not ours"]}}}))
    assert run_save.push(SLUG)
    d = studio("2")
    monkeypatch.setattr(sameness, "LEDGER", d.parent / "sameness.json")
    assert run_save.restore(SLUG)
    got = json.loads((d.parent / "sameness.json").read_text())["posts"]
    assert got[SLUG]["phrases"] == ["a red balloon"] and "other" not in got
