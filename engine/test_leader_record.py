"""Test 15 (2026-12-22): the strategy's leader becomes carousel.json leaderFace with a real photo on the slide that names the
business; 'No leader face: …' becomes leaderFace.none; a strategy that names nobody fails before anything is bought."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import leaders


def post(tmp_path, monkeypatch, strategy):
    monkeypatch.setattr(leaders, "ROOT", tmp_path)
    (tmp_path / "studio").mkdir()
    (tmp_path / "studio/leaders.json").write_text(json.dumps({"groups": [
        {"name": "Vedanta", "match": ["vedanta"], "faces": ["Anil Agarwal"]}]}))
    d = tmp_path / "studio/carousels/premarket-2099-01-02"
    d.mkdir(parents=True)
    (d / "notes.md").write_text("| F05 | Vedanta Aluminium closed at ₹343.75 | x | S1 | — | OK |\n")
    (d / "carousel.json").write_text(json.dumps({"slides": [
        {"type": "cover", "title": "Chip curbs"}, {"heading": "Vedanta Aluminium buyback", "art": "x"},
        {"heading": "Acko files"}, {"type": "end"}]}))
    (d / "cover-strategy.md").write_text(strategy)
    return d


def fake_fetch(img):
    def f(person):
        return ("https://upload.wikimedia.org/x/Anil_Agarwal.jpg", "https://en.wikipedia.org/wiki/Anil_Agarwal")
    return f


def test_named_face_gets_photo_on_its_slide(tmp_path, monkeypatch):
    d = post(tmp_path, monkeypatch, "Cover: chips. Slide 2 carries Anil Agarwal.")
    from PIL import Image
    img = tmp_path / "face.jpg"
    Image.new("RGB", (1400, 1600)).save(img)
    monkeypatch.setattr("urllib.request.urlopen", lambda req, timeout=0: open(img, "rb"))
    print(leaders.record("premarket-2099-01-02", fetch=fake_fetch(img)))
    spec = json.loads((d / "carousel.json").read_text())
    assert spec["leaderFace"]["person"] == "Anil Agarwal" and spec["leaderFace"]["slide"] == 2
    assert (d / spec["leaderFace"]["photo"]).exists()
    assert spec["slides"][1]["seedreamAssets"][0].endswith("leader-anil-agarwal.jpg")
    assert leaders.check(d)[1]


def test_no_leader_face_line_is_recorded(tmp_path, monkeypatch):
    d = post(tmp_path, monkeypatch, "No leader face: the buyback is a corporate action, the cover carries the chip story")
    leaders.record("premarket-2099-01-02", fetch=lambda p: (None, None))
    assert "none" in json.loads((d / "carousel.json").read_text())["leaderFace"]
    assert leaders.check(d)[1]


def test_strategy_naming_nobody_fails_before_options(tmp_path, monkeypatch):
    d = post(tmp_path, monkeypatch, "")
    assert not leaders.strategy(d, "Cover: chip curbs.")[0]
    assert leaders.strategy(d, "Slide 2: Anil Agarwal.")[0]


def test_unused_fact_business_needs_no_face(tmp_path, monkeypatch):
    d = post(tmp_path, monkeypatch, "")
    (d / "notes.md").write_text("| F10 | Religare picks Mahindra & Mahindra | x | S1 | — | OK |\n")
    (tmp_path / "studio/leaders.json").write_text(json.dumps({"groups": [
        {"name": "Mahindra", "match": ["mahindra"], "faces": ["Anand Mahindra"]}]}))
    spec = json.loads((d / "carousel.json").read_text())
    spec["slides"][1]["cite"] = "F05"
    (d / "carousel.json").write_text(json.dumps(spec))
    assert leaders.strategy(d, "Cover: chip curbs.")[0]


def test_missing_leader_buys_no_cover_picture(tmp_path, monkeypatch):
    """test 15 replayed: the leader check runs before the options buy anything"""
    import cover_build
    d = post(tmp_path, monkeypatch, "Cover: chip curbs.")
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    got = cover_build.before_purchase("premarket-2099-01-02", tmp_path / "studio/posters/premarket-2099-01-02-cover")
    assert any("must name the leader" in x for x in got) and any("poster.json" in x for x in got)


def test_no_photo_stops_the_art_stage_before_the_slide_pictures(tmp_path, monkeypatch, capsys):
    """test 17 (2026-12-22): no photo was found, the stage said done, and the render refused the post"""
    monkeypatch.setattr(leaders, "post_dir", lambda slug: tmp_path)
    monkeypatch.setattr(leaders, "record", lambda slug: "no photo found")
    monkeypatch.setattr(leaders, "check", lambda d: (True, False, "Vedanta: leaderFace missing"))
    assert leaders.main(["", "record", "premarket-2099-01-02"]) == 1 and "Business face" in capsys.readouterr().out
    monkeypatch.setattr(leaders, "check", lambda d: (True, True, "fine"))
    assert leaders.main(["", "record", "premarket-2099-01-02"]) == 0


def test_the_photos_file_ending_never_comes_from_the_address_query():
    """test 18 (2026-12-23): slide 4 printed blank under 'leader-anil-agarwal.org&utm_campaign=api&utm_content=original'"""
    base = "https://upload.wikimedia.org/x/Anil_Agarwal"
    assert leaders.photo_type(base + ".JPG?utm_source=commons.wikimedia.org&utm_campaign=api") == ".jpg"
    assert leaders.photo_type(base + ".png") == ".png" and leaders.photo_type(base) == leaders.photo_type(base + ".tif") == ".jpg"


def test_a_slide_whose_picture_cannot_be_used_is_never_printed_blank(tmp_path):
    import compose
    import pytest
    (tmp_path / "p.org&utm").write_bytes(b"x")
    color = json.loads((Path(__file__).parents[1] / "studio/carousels/premarket-2026-12-22/color.json").read_text())
    with pytest.raises(SystemExit, match="slide 2: its picture can't be used"):
        compose.section({"heading": "A", "layout": "diagonal", "seedreamAssets": [str(tmp_path / "p.org&utm")]}, 2, 8, color, tmp_path)


def test_a_leaders_portrait_is_shown_whole(tmp_path):
    import compose
    color = json.loads((Path(__file__).parents[1] / "studio/carousels/premarket-2026-12-22/color.json").read_text())
    for name, cls in (("leader-anil-agarwal.jpg", "cz-pic face"), ("premarket-s4.png", "cz-pic")):
        (tmp_path / name).write_bytes(b"x")
        page = compose.section({"heading": "A", "layout": "centered-poster", "seedreamAssets": [str(tmp_path / name)]}, 4, 8, color, tmp_path)
        assert f'<img class="{cls}" ' in page
