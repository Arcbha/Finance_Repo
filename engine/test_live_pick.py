"""E-124: a live post on the controller — its first job record, the wait for the editor's cover pick, the tap, and Retry. No network."""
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
import produce_end  # noqa: E402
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
        cover = (d / ".cover-pick").read_text().strip() if (d / ".cover-pick").is_file() else ""
        for o in st.outputs:
            f = (d / produce.fill(o, SLUG)).resolve()
            f.parent.mkdir(parents=True, exist_ok=True)
            if f.name == "carousel.json":
                f.write_text(json.dumps({"slides": [{"poster": f"{SLUG}-cover"}], "by": st.name + cover}))
            elif f.parent.name != "jobs":
                f.write_text(json.dumps({"by": st.name + cover, "options": OPTIONS, "chosen": "c"}))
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


def ask(root, name, note, at, **more):
    (root / "studio/schedule/build" / f"{name}.json").write_text(json.dumps(
        {"slug": SLUG, "kind": "revise", "note": note, "added": f"2099-01-01T{at}+05:30", "status": "pending", **more}))


def test_late_duplicate_and_changed_picks(root, monkeypatch):
    """after the 60-minute studio pick finished the post: the same option again buys nothing; another option redoes the cover's own
    stages and never the facts, words, Opus call or options"""
    log, d = [], root / "studio/carousels" / SLUG
    poster = root / "studio/posters" / f"{SLUG}-cover"
    produce.ensure_job(SLUG)
    produce.run(SLUG, runner(root, log))
    monkeypatch.setenv("RM_COVER_PICK", "c")
    assert produce.run(SLUG, runner(root, log))[-1].status == "done"
    post = json.loads((d / "carousel.json").read_text())
    post["slides"][0]["clip"] = {"src": "loop.mp4"}
    (d / "carousel.json").write_text(json.dumps(post))
    (poster / "poster.json").write_text(json.dumps({"motion": {"action": "c moves"}, "size": [1080, 1350]}))
    log.clear()
    produce.run(SLUG, runner(root, log))                                          # the same pick again
    assert log == ["readiness", "market"] and (poster / "loop.mp4").exists()
    log.clear()
    monkeypatch.setenv("RM_COVER_PICK", "a")                                      # late and different
    assert produce.run(SLUG, runner(root, log, fail="art"))[-1].status == "failed"
    assert log == ["readiness", "market", "pick", "art"] and (d / ".cover-pick").read_text() == "a\n"
    assert not (poster / "loop.mp4").exists() and "clip" not in json.loads((d / "carousel.json").read_text())["slides"][0]
    assert json.loads((poster / "poster.json").read_text()) == {"size": [1080, 1350]}
    log.clear()
    monkeypatch.setenv("REQ", "b2")                                               # Retry is a new request
    assert produce.run(SLUG, runner(root, log))[-1].status == "done"
    assert log == ["readiness", "market", "art", "render", "loop", "review", "certify", "done"]


def test_the_latest_tap_wins_whichever_request_runs(root, monkeypatch):
    monkeypatch.setattr(produce_end, "ROOT", root)
    ask(root, "b1", "Cover option c", "08:20:00", by="auto-pick")
    assert produce_end.wanted_pick("b1") == "c"
    ask(root, "b2", "Cover option a", "08:25:00")
    assert produce_end.wanted_pick("b1") == produce_end.wanted_pick("b2") == "a"
    ask(root, "b3", "Cover option c", "08:30:00", status="superseded")
    ask(root, "b4", "Fix slide 3", "08:31:00")
    ask(root, "b5", "Cover option c", "08:32:00", slug="premarket-2099-01-02")
    assert produce_end.wanted_pick("b1") == "a" and produce_end.wanted_pick("b4") == produce_end.wanted_pick("none") == ""
    r = subprocess.run([sys.executable, "engine/produce_end.py", "wanted", "b1"], cwd=root, capture_output=True, text=True)
    assert r.stdout == "a\n"
    assert 'produce_end.py wanted "$REQ"' in (ENGINE / "planner_studio_run.sh").read_text()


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
    n = slide_build.words(gift_nifty.whose_close(gift_nifty.slide_line(r)))
    assert slide_build.gift_words(SLUG, 2, {"block": "para"}) == n > 5
    assert slide_build.gift_words(SLUG, 2, {"block": "rows"}) == slide_build.gift_words(SLUG, 3, {"block": "para"}) == 0
    spec = {"slides": [{}, {"block": "para", "copy": ["One line."]}, {}]}
    slide_build.with_gift(SLUG, spec)
    lead = slide_build.words(gift_nifty.LEAD)
    assert slide_build.visible_words(spec["slides"][1]) == n + 2 + lead           # room for the reason it stands there as well (E-717)
    spec["slides"][1]["copy"] = [" ".join(["an"] * (slide_build.copy_limit(spec["slides"][1]) - n))]
    slide_build.with_gift(SLUG, spec)
    assert slide_build.visible_words(spec["slides"][1]) == slide_build.copy_limit(spec["slides"][1])       # a full slide drops the reason


def test_a_rehearsal_slug_runs_as_the_same_day_and_never_as_a_rival(monkeypatch):
    import carousel, morning, trial_start
    r = "premarket-2026-12-23-v9"
    assert produce.fill("{kind} {date} {session}", r) == produce.fill("{kind} {date} {session}", r[:-3]) == "premarket 2026-12-23 pre"
    assert morning.slug_day("titan-q3") == "" and carousel.same_post(r, r[:-3]) and carousel.FORMAT_SLUG.match(r)
    assert carousel.date_label_problems(Path("/nonexistent"), r, []) == carousel.date_label_problems(Path("/nonexistent"), r[:-3], [])
    monkeypatch.setattr(morning, "gather", lambda *a: (_ for _ in ()).throw(ValueError("gathered")))
    monkeypatch.setattr(morning, "OUT", Path("/nonexistent"))
    now = datetime(2026, 12, 23, 1, 30, tzinfo=morning.IST)
    for slug, said in ((r, "gathered"), ("premarket-2026-12-22-v9", "no saved shortlist"), ("midday-2026-12-23", "differs")):
        with pytest.raises(ValueError, match=said):
            trial_start.prepare(slug, now)


@pytest.mark.parametrize("slug,reserved", [("premarket-2026-12-23", True), ("premarket-2026-12-23-v9", False)])
def test_an_offered_bookmark_reaches_the_cover(tmp_path, monkeypatch, slug, reserved):
    """rehearsal 2026-12-23: the creative call named a shelf path nobody had made, so the picture was silently left out"""
    import cover_build
    import schedule
    bid = "20261128-191440-shots-42"
    (tmp_path / "bookmarks" / bid).mkdir(parents=True)
    (tmp_path / "bookmarks" / bid / "01.jpg").write_bytes(b"picture")
    (tmp_path / "bookmarks" / bid / "bookmark.json").write_text(json.dumps({"id": bid, "images": ["01.jpg"]}))
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    for name, path in (("ROOT", ""), ("ART", "studio/artwork"), ("BM", "bookmarks")):
        monkeypatch.setattr(schedule, name, tmp_path / path)
    path = f"studio/artwork/bm-{bid}/01.jpg"

    def spec():
        return {"options": [{"id": "a", "art": {"src": path}, "coverTest": {"artwork": {"chose": path}}},
                            {"id": "c", "art": {"prompt": "x", "ref": [path]}}]}
    first, again = spec(), spec()
    assert cover_build.shelve(slug, first) == [] == cover_build.shelve(slug, again)
    assert first == again
    a, c = first["options"]
    assert a["art"]["src"] == a["coverTest"]["artwork"]["chose"]
    for made in (a["art"]["src"], c["art"]["ref"][0]):
        assert made.startswith(f"studio/editor-assets/{slug}/") and (tmp_path / made).read_bytes() == b"picture"
    assert bool(schedule._taken()) == reserved
    lost = {"options": [{"id": "a", "art": {"src": "studio/artwork/bm-20261128-191440-shots-99/01.jpg"}}]}
    assert cover_build.shelve(slug, lost)


def test_a_brand_new_post_names_its_cover(tmp_path, monkeypatch):
    """rehearsal 3, 2026-12-23: both covers bought, then "no cover options" because slide 1 named no poster"""
    import cover_build
    post = tmp_path / "studio/carousels" / SLUG
    post.mkdir(parents=True)
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    (post / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "statement"}]}))
    cover_build.link_cover(SLUG)
    first, second = json.loads((post / "carousel.json").read_text())["slides"]
    assert first["poster"] == f"{SLUG}-cover" and "poster" not in second


def test_the_planner_path_applies_the_pick_in_code(tmp_path, monkeypatch):
    """premarket-2026-12-23, 09:09: a DeepSeek worker used 40 calls on "Cover option a" and applied nothing (E-141)"""
    monkeypatch.setattr(produce_end, "ROOT", tmp_path)
    monkeypatch.setattr(produce_end, "folder", lambda slug: tmp_path / "studio/carousels" / slug)
    post, cover, queue = (tmp_path / p for p in (f"studio/carousels/{SLUG}", f"studio/posters/{SLUG}-cover", "studio/schedule/build"))
    for p in (post, cover, queue):
        p.mkdir(parents=True)
    (post / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}]}))
    for name, note, kind in (("tap", "Cover option a", "revise"), ("fix", "Fix slide 3", "revise"), ("new", "", "premarket")):
        slug = SLUG if name == "tap" else "other"
        (queue / f"{name}.json").write_text(json.dumps({"slug": slug, "kind": kind, "note": note, "added": "2026-12-23T08:50:32+05:30"}))
    ran, rc = [], [0]

    def fake(cmd, **k):
        ran.append(cmd[2:])
        return subprocess.CompletedProcess(cmd, rc[0], "", "why it failed")
    monkeypatch.setattr(produce_end.subprocess, "run", fake)
    assert produce_end.apply_pick(SLUG, "tap") == 2 and not ran                    # covers the engine did not build
    (cover / "cover-spec.json").write_text(json.dumps({"options": [{"id": "a"}, {"id": "c"}]}))
    assert produce_end.apply_pick(SLUG, "fix") == 2 and produce_end.apply_pick(SLUG, "new") == 2 and not ran
    rc[0] = 3
    assert produce_end.apply_pick(SLUG, "tap") == 1 and not (post / ".cover-pick").exists()
    rc[0] = 0
    assert produce_end.apply_pick(SLUG, "tap") == 0 and (post / ".cover-pick").read_text() == "a\n"
    assert ran[-1] == ["finish", SLUG, "a", "--force"]
    sh = (ENGINE / "planner_studio_run.sh").read_text()
    assert sh.index("produce_end.py apply") < sh.index("for planner in $order")
