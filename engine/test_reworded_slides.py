"""words corrected in a saved post are set on the slide before anything else is judged (E-575)"""
import json
import shutil
from pathlib import Path

import pytest

import compose
import produce

ROOT = Path(__file__).resolve().parents[1]
SLUG = "evening-2026-12-24-v4"


@pytest.fixture
def post(tmp_path):
    src = ROOT / "studio/carousels" / SLUG
    d = tmp_path / SLUG
    (d / "build").mkdir(parents=True)
    for f in ("carousel.json", "color.json", "build/slides.html"):
        shutil.copy(src / f, d / f)
    (d / compose.STAMP).write_text(compose.builder())
    return d


def reword(d, n, dek):
    spec = json.loads((d / "carousel.json").read_text())
    spec["slides"][n - 1]["dek"] = dek
    (d / "carousel.json").write_text(json.dumps(spec))


def test_a_line_corrected_after_the_picture_was_taken_is_set_again(post):
    assert not compose.stale(post) and produce.reworded(post) == []            # an old post has no record: as before
    (post / compose.SET).write_text(json.dumps(compose.pages(json.loads((post / "carousel.json").read_text()), post)))
    assert not compose.stale(post) and produce.reworded(post) == []
    reword(post, 7, "Indian companies buying dollars later can fix the price now.")
    assert produce.reworded(post) == [7] and not compose.stale(post)


def test_only_the_corrected_slide_is_drawn_again(post, monkeypatch):
    """a slide nobody touched keeps the very picture its review passed, so the next look is a short one"""
    import produce_end
    (post / compose.SET).write_text(json.dumps(compose.pages(json.loads((post / "carousel.json").read_text()), post)))
    monkeypatch.setattr(produce_end, "folder", lambda slug: post)
    monkeypatch.setattr("preflight.fix", lambda slug: [])
    ran = []
    monkeypatch.setattr(produce_end.subprocess, "run", lambda a, **k: ran.append(a) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""}))
    assert produce_end.words_on_slides(SLUG) == [] and not ran
    reword(post, 7, "Indian companies buying dollars later can fix the price now.")
    assert produce_end.words_on_slides(SLUG) == [] and ran[0][-3:] == [SLUG, "--slides", "7"]


def test_a_finished_render_is_not_reused_over_corrected_words(post, monkeypatch):
    (post / compose.SET).write_text(json.dumps(compose.pages(json.loads((post / "carousel.json").read_text()), post)))
    asked = {}

    def stage(slug, st, runner=None, d=None, reuse=False, **k):
        asked[st.name] = reuse
        return produce.StepResult(st.name, "skipped" if reuse else "done")
    monkeypatch.setattr(produce, "run_stage", stage)
    monkeypatch.setattr(produce, "new_pick", lambda d: None)
    produce.run(SLUG, runner=lambda a: None, d=post, stop_after="render")
    assert asked["render"] is True
    reword(post, 7, "Indian companies buying dollars later can fix the price now.")
    produce.run(SLUG, runner=lambda a: None, d=post, stop_after="render")
    assert asked["render"] is False and asked["art"] is True                   # nothing is bought for it


def test_setting_one_slide_vouches_for_that_slide_only(post, monkeypatch):
    spec = json.loads((post / "carousel.json").read_text())
    for x in spec["slides"]:
        x.pop("seedreamAssets", None)
    (post / "carousel.json").write_text(json.dumps(spec))
    monkeypatch.setattr(compose, "ROOT", post.parents[0])
    (post.parents[0] / "engine").symlink_to(ROOT / "engine")
    car = post.parents[0] / "studio/carousels"
    car.mkdir(parents=True)
    shutil.move(str(post), str(car / SLUG))
    d = car / SLUG
    was = compose.pages(spec, d)
    (d / compose.SET).write_text(json.dumps({**was, "3": "old"}))
    reword(d, 7, "Indian companies buying dollars later can fix the price now.")
    monkeypatch.setattr(compose, "render", lambda d, nums, spec=None: {n: d / f"build/slide-{n}.png" for n in nums})
    monkeypatch.setattr(compose, "chrome_colors", lambda s, n, c: s.get("chromeColors"))
    monkeypatch.setattr("sys.argv", ["compose.py", SLUG, "--slides", "7"])
    compose.main()
    assert compose.reworded(d) == [3]
