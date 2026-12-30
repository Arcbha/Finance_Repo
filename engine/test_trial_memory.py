"""E-638: a trial is compared with the trials before it, and a post with a moving cover keeps its slide 2 in the comparison. Offline, no model."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "studio/benchmarks/creative-trial")]
import art_direction as D  # noqa: E402
import inner_slides as I  # noqa: E402
import memory as M  # noqa: E402
import sameness as S  # noqa: E402

T = {"ink": "#111111", "accent": "#884422"}
F = [{"id": f"F{n}", "status": "OK", "text": f"Collections were {v} crore in {y}."} for n, (v, y) in enumerate((("₹400", "FY25"), ("₹100", "FY26"), ("₹200", "FY27")))]


def page(kind, colour="#a03020"):
    im = Image.new("RGB", (1080, 1350), "white")
    dr = ImageDraw.Draw(im)
    for k in range(4):
        dr.rectangle((72, 160 + 330 * k // (1 if kind == "bars" else 2), 1000 - 200 * k, 380 + 330 * k // (1 if kind == "bars" else 2)) if kind == "bars" else (80 + 240 * k, 90 + 150 * k, 200 + 240 * k, 1300 - 90 * k), fill=colour)
    return im


@pytest.fixture
def desk(tmp_path, monkeypatch):
    """an empty repository with a feed post, and a history of two trials of one day"""
    car = tmp_path / "studio/carousels"
    car.mkdir(parents=True)
    monkeypatch.setattr(S, "ROOT", tmp_path)
    monkeypatch.setattr(S, "CAR", car)
    monkeypatch.setattr(S, "PALETTE_REG", car / "palettes.json")
    monkeypatch.setattr(D, "ROOT", tmp_path)
    import carousel
    monkeypatch.setattr(carousel, "ROOT", tmp_path)
    monkeypatch.setattr(carousel, "unpublished_tests", lambda: set())
    (car / "palettes.json").write_text(json.dumps({"evening-2026-12-20": [{"slide": 1, "ground": "#112233", "accent": "#ffffff"}]}))
    box = tmp_path / "history"
    for name, url, kind in (("evening-2026-12-29-v3", "https://a.com/n/story-11111111.html", "bars"), ("evening-2026-12-29-v4", "https://a.com/n/story-22222222.html", "posts")):
        (box / name).mkdir(parents=True)
        for n in range(1, 5):
            page(kind).save(box / name / f"0{n}.jpg", quality=88)
        (box / name / "keep.json").write_text(json.dumps({"at": "2026-12-29", "urls": [url], "palette": [{"slide": 1, "ground": "#F1C6DD", "accent": "#D6E24A"}], "elements": ["x"],
                                                          "cover": {"id": "a", "approach": "reference", "order": {"medium": "gouache illustration", "view": "eye level, wide", "shows": "one marshaller"}},
                                                          "shortlist": ["p1"], "cover_composition": None}))
    monkeypatch.setattr(M, "HISTORY", box)
    return tmp_path


def test_trials_of_one_day_are_two_posts_and_a_rebuild_is_never_compared_with_itself(desk):
    import story
    assert M.restore("midday-2026-12-30-v2", root=desk) == ["evening-2026-12-29-v3", "evening-2026-12-29-v4"]
    assert S.recent("midday-2026-12-30-v2", 5) == ["evening-2026-12-20", "evening-2026-12-29-v3", "evening-2026-12-29-v4"]
    assert not story.same("evening-2026-12-29-v3", "evening-2026-12-29-v4", desk)
    d = desk / "studio/carousels/evening-2026-12-29-v5"
    d.mkdir()
    (d / "subject.json").write_text(json.dumps({"urls": ["https://a.com/n/new-headline-22222222.html"]}))
    assert S.recent("evening-2026-12-29-v5", 5) == ["evening-2026-12-20", "evening-2026-12-29-v3"]      # v5 is v4's story again


def test_the_post_itself_and_a_broken_row_are_left_out(desk):
    (M.HISTORY / "evening-2026-12-28-v9").mkdir()
    assert M.restore("evening-2026-12-29-v3", root=desk) == ["evening-2026-12-29-v4"]


def test_the_same_page_in_another_colour_is_found_and_another_page_is_not(desk):
    M.restore("", root=desk)
    out = desk / "studio/carousels/midday-2026-12-30-v2/out"
    out.mkdir(parents=True)
    page("bars", "#205080").save(out / "02.png")                                           # a moving cover: no 01.png
    Image.effect_noise((1080, 1350), 60).convert("RGB").save(out / "03.png")
    page("posts").save(out / "04.png")                                                    # the follow slide is no body slide
    got = {o: b for o, _, b in S.echo("midday-2026-12-30-v2")}
    assert got["evening-2026-12-29-v3"][0] > S.ECHO_PAIR and got["evening-2026-12-29-v3"][1] == "02"
    assert got["evening-2026-12-29-v4"][0] < S.ECHO_PAIR


def test_missing_evidence_is_said_never_called_different(desk, monkeypatch):
    M.restore("", root=desk)
    got = M.compare("midday-2026-12-30-v2")
    assert got["not_assessed"] == {"evening-2026-12-20": "no rendered slides", "midday-2026-12-30-v2": "this post has no rendered slides"} and not got["slides"]
    assert got["covers_without_an_order"] == ["evening-2026-12-20"] and got["covers_in_words"] == ["evening-2026-12-29-v4", "evening-2026-12-29-v3"]


def test_both_covers_are_held_against_the_last_winners(desk):
    assert D.covers_line("midday-2026-12-30-v2") == ""                                     # nothing known: the brief stays as it is
    M.restore("", root=desk)
    line = D.covers_line("midday-2026-12-30-v2")
    assert "gouache illustration | eye level, wide | one marshaller" in line and "#F1C6DD" in line and "BOTH" in line
    o = lambda i, medium, view: {"id": i, "art": {"order": {"medium": medium, "view": view}}}  # noqa: E731
    page_order = desk / "studio/posters/evening-2026-12-29-v4-cover/cover-spec.json"
    spec = json.loads(page_order.read_text())
    spec["options"][0]["art"]["order"] = {"medium": "documentary photograph", "view": "from far away"}
    page_order.write_text(json.dumps(spec))
    assert D.like_a_recent_cover("x", [o("a", "surreal photograph", "wide, from far"), o("c", "photograph", "from above"), o("d", "engraving", "far")]) \
        == ["option a: photo, far, as the cover of evening-2026-12-29-v4"]


def test_bars_have_other_arrangements_with_the_same_measure():
    rest = "FY25 = ₹400 crore; FY26 = ₹100 crore"
    row, col = I.scale(rest, F, T, None), I.scale(rest, F, {**T, "as": "columns"}, None)
    assert "width:936px" in row and "width:234px" in row and "₹400 crore" in col
    tall = [int(x.split("px")[0]) for x in col.split('<div style="height:')[1:]]
    assert abs(tall[0] - 4 * tall[1]) <= 4                                                          # from zero, in proportion
    assert I.scale(rest, F, {**T, "as": None}, None) == I.scale(rest, F, T, None)
    three = "FY25 = ₹400 crore; FY26 = ₹100 crore; FY27 = ₹200 crore"
    assert "width:936px" in I.scale(three, F, {**T, "as": "columns"}, None)                # three names do not fit upright: the rows stay


def test_switched_off_nothing_is_turned_or_told(monkeypatch):
    import vary
    monkeypatch.setattr(D, "on", lambda *a: False)
    assert vary.turned("evening-2026-12-26-v2") == "" and D.turn_scales("evening-2026-12-26-v2", {"x": [1]}) == []
