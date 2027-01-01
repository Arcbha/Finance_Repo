"""studio/creative-trials: what RM Inbox shows is there, and nothing of it stands in the feed"""
import json
import re
from pathlib import Path

from PIL import Image

import creative_trials as C

ROOT = Path(__file__).resolve().parents[1]


def card():
    rows = lambda names: {"by": "b", "about": "as shown", "rows": [{"what": n, "mark": "good", "slides": [1], "why": "w"} for n in names]}  # noqa: E731
    return {"copy": rows(C.COPY), "visual": rows(C.VISUAL), "reader": {"score": None, "of": 5, "current": False, "version": "unknown", "note": "none"}}


def made(tmp_path):
    src, root = tmp_path / "src", tmp_path / "repo"
    src.mkdir()
    for n in ("1.png", "2.png", "g.png", "a.png"):
        Image.new("RGB", (1080, 1350), "#334455").save(src / n)
    (src / "f.mp4").write_bytes(b"film")
    (root / "studio/previews").mkdir(parents=True)
    (root / "bookmarks/x").mkdir(parents=True)
    (root / "bookmarks/x/01.jpg").write_bytes(b"x")
    entry = {"slug": "evening-2099-01-01-v2", "title": "T", "subject": "s", "when": "w", "finished": "2099-01-01", "certified": True, "certification": "c", "editorial": "e", "grid": "g.png",
             "slides": [{"type": "video", "from": "f.mp4", "as": "01.mp4", "poster_from": "1.png", "poster_as": "01.jpg"}, {"type": "image", "from": "2.png", "as": "02.jpg"}],
             "covers": [{"id": "a", "from": "a.png", "as": "cover-a.jpg", "idea": "i", "chosen": True}], "corrections": [], "influence": "none",
             "references": [{"id": "x", "src": "bookmarks/x/01.jpg", "verdict": "Not used"}], "cost": {"tokens": 1, "usd": 0.1, "runs": 1}}
    (tmp_path / "e.json").write_text(json.dumps(entry))
    C.add(tmp_path / "e.json", src, root)
    (tmp_path / "s.json").write_text(json.dumps({entry["slug"]: card()}))
    C.score(tmp_path / "s.json", root)
    return root, entry["slug"]


def test_a_trial_is_added_whole_and_again_without_a_double(tmp_path):
    root, slug = made(tmp_path)
    C.add(tmp_path / "e.json", tmp_path / "src", root)
    got = json.loads((root / C.BOX / "index.json").read_text())["trials"]
    assert [t["slug"] for t in got] == [slug] and got[0]["slides"][0] == {"type": "video", "src": f"{slug}/01.mp4", "poster": f"{slug}/01.jpg"}
    C.score(tmp_path / "s.json", root)
    assert C.problems(root) == []


def test_a_missing_file_a_feed_entry_and_a_stray_rating_are_named(tmp_path):
    root, slug = made(tmp_path)
    (root / C.BOX / slug / "02.jpg").unlink()
    (root / "studio/previews/index.json").write_text(json.dumps({"carousels": [{"slug": slug}]}))
    (root / C.BOX / "ratings").mkdir()
    (root / C.BOX / "ratings/other.json").write_text('{"slug": "other", "verdict": "loved"}')
    got = "\n".join(C.problems(root))
    assert "02.jpg is not there" in got and "previews/index.json" in got and "other.json" in got


def test_words_and_pictures_are_scored_apart_and_from_slides(tmp_path):
    root, slug = made(tmp_path)
    t = json.loads((root / C.BOX / "index.json").read_text())["trials"][0]
    assert C.card_problems(t) == []
    for spoil in (lambda s: s.pop("visual"), lambda s: s["copy"]["rows"][0].update(slides=[]), lambda s: s["copy"]["rows"][0].update(slides=[9]), lambda s: s["visual"]["rows"][1].update(mark="unknown"),
                  lambda s: s["copy"]["rows"].pop(), lambda s: s["reader"].update(current=True), lambda s: s["copy"]["rows"][2].update(why=" ")):
        x = json.loads(json.dumps(t))
        spoil(x["scores"])
        assert C.card_problems(x), x["scores"]
    t.pop("scores")
    assert C.card_problems(t) == ["no scorecards"]


def read_by(tmp_path, root, slug, **more):
    t = trial(root)
    c = card()
    c["reader"] = {"score": 5, "of": 5, "note": "5 of 5", "current": True, "read": {"render": C.render(t, root)}, **more}
    (tmp_path / "s.json").write_text(json.dumps({slug: c}))
    C.score(tmp_path / "s.json", root)
    return trial(root)["scores"]["reader"]


def trial(root):
    return json.loads((root / C.BOX / "index.json").read_text())["trials"][0]


def test_a_readers_score_belongs_to_the_slides_it_was_given_to(tmp_path):
    root, slug = made(tmp_path)
    assert read_by(tmp_path, root, slug)["version"] == "this" and C.problems(root) == []
    assert read_by(tmp_path, root, slug, read=None)["version"] == "unknown"                     # "current": true alone proves nothing
    assert read_by(tmp_path, root, slug, read={"render": "0" * 64})["version"] == "earlier"
    read_by(tmp_path, root, slug)
    Image.new("RGB", (1080, 1350), "#334456").save(root / C.BOX / slug / "02.jpg")                # one slide is drawn again
    assert any("says “this” and the slides shown say “earlier”" in x for x in C.problems(root))


def test_swapped_slides_and_changed_words_are_another_version(tmp_path):
    root, slug = made(tmp_path)
    read_by(tmp_path, root, slug)
    t = trial(root)
    t["slides"].reverse()
    assert C.version(t, root) == "earlier"
    t["slides"].reverse()
    t["words"] = [["A headline"], ["Another"]]
    assert C.version(t, root) == "earlier"
    t["scores"]["reader"]["read"]["text"] = C.text(t["words"])
    assert C.version(t, root) == "this"
    t["words"][1] = ["Another."]
    assert C.version(t, root) == "earlier"


def test_a_card_with_wrong_types_is_named_not_believed(tmp_path):
    root, slug = made(tmp_path)
    read_by(tmp_path, root, slug)
    t = trial(root)
    for spoil in (lambda s: s["reader"].update(current="false"), lambda s: s["reader"].update(score=6), lambda s: s["reader"].update(score=True), lambda s: s["reader"].update(of="5"), lambda s: s.update(reader="good"),
                  lambda s: s["copy"].update(rows=None), lambda s: s.update(copy=[]), lambda s: s["visual"]["rows"][0].update(slides=[True]), lambda s: s["visual"]["rows"].__setitem__(0, "good"), lambda s: s["copy"]["rows"][0].update(why=3)):
        x = json.loads(json.dumps(t))
        spoil(x["scores"])
        assert C.card_problems(x, root), x["scores"]


def test_a_new_picture_set_keeps_no_old_score(tmp_path):
    """a trial added again has other slides: its old marks go with them"""
    root, slug = made(tmp_path)
    C.add(tmp_path / "e.json", tmp_path / "src", root)
    assert C.problems(root) == [f"{slug}: no scorecards"]


def test_the_trials_in_the_repository_keep_every_promise():
    assert C.problems() == []


def test_nothing_else_in_the_engine_reads_them():
    """isolation: the feed's own code never opens the folder, and no workflow starts for a push to it"""
    mine = {"creative_trials.py", "test_creative_trials.py"}
    assert [p.name for p in (ROOT / "engine").glob("*.py") if p.name not in mine and "creative-trials" in p.read_text()] == []
    for w in (ROOT / ".github/workflows").glob("*.yml"):
        for paths in re.findall(r"paths: *\[(.*?)\]", w.read_text()):
            assert "creative-trials" not in paths and "'studio/**'" not in paths and '"studio/**"' not in paths, w.name
