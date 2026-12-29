"""E-619: what the first complete automated carousel (evening-2026-12-29-v2) let through, each held by its own switch"""
import json

import numpy as np
import pytest
from PIL import Image

import art_direction as ad
import picture_orders as orders
import still_cover


def test_a_count_above_six_is_named():
    o = {"relations": ["exactly twelve bowls stand in a row", "the ship is three times as long as the cart"], "visible": ["six sacks", "a 45 degree slope", "8 percent"]}
    assert orders.uncountable(o) == ["exactly twelve bowls stand in a row"]


@pytest.mark.parametrize("scene", ["a man weighs sacks in a warehouse", "a quiet godown at dusk", "rice in a mill floor", "a container port at night"])
def test_places_that_stand_for_any_story(scene):
    assert ad.GENERIC.search(scene)


def test_a_thing_is_not_a_place():
    assert not ad.GENERIC.search("a single runway light left on in tall grass")


def test_the_review_is_told_what_each_picture_had_to_show(tmp_path, monkeypatch):
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    d = tmp_path / "studio/carousels/s"
    d.mkdir(parents=True)
    (d / "cover-strategy.md").write_text("Slide 3 …\nCHECK slide 4: is the forecast Crisil's?\n")
    order = orders.tidy({"slide": 2, "approach": "direction", "medium": "photo", "view": "side", "shows": "a cart", "relations": ["the cart is half as high as the ship"],
                         "visible": ["the whole cart"], "never": ["a loss"], "teaches": "costs rise", "at": "upper"})
    order = order[0] if isinstance(order, tuple) else order
    told = "\n".join(ad.review_notes("s", {"slides": [{}, {"pictureOrder": order}, {"pictureOrder": order, "drawn": "SCALE"}]}))
    assert "slide 2" in told and "half as high" in told and "slide 3" not in told and "CHECK slide 4" in told and "at most 2" in told
    monkeypatch.setattr(ad, "on", lambda name, slug: False)
    assert ad.review_notes("s", {"slides": [{}, {"pictureOrder": order}]}) == []


def settled(plate):
    return {"id": "c", "label": {"text": "x", "x": 60, "y": 150, "size": 28}, "art": {"prompt": "a price tag"},
            "claim": {"lines": ["One long claim", "in two lines"], "x": 60, "y": 216, "w": 972, "size": 118, **({"plate": "near"} if plate else {})},
            "dek": {"lines": ["a line"], "x": 60, "y": 1190, "w": 972, "size": 44}}


@pytest.mark.parametrize("clears", [True, False])
def test_one_more_cover_and_the_better_one_is_kept(tmp_path, monkeypatch, clears):
    rng = np.random.default_rng(1)
    noise = rng.integers(0, 255, (1350, 1080, 3), dtype=np.uint8)
    Image.fromarray(noise).save(tmp_path / "one.png")
    second = noise.copy()
    if clears:
        second[:700] = 200
    Image.fromarray(second).save(tmp_path / "two.png")
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    asked, bought = settled(False), []

    def buy(slug, o):
        bought.append(o)
        return "two.png"

    def set_down(o, path, color, slug):
        if not clears:
            o["claim"]["plate"] = "near"
        return []

    o = settled(True)
    got = ad.clear_cover("s", asked, o, "one.png", {}, buy, set_down)
    assert len(bought) == 1 and "upper" in bought[0]["art"]["prompt"] and bought[0]["art"]["prompt"].endswith("a price tag")
    assert (got is not None) == clears and (o["claim"].get("plate") is None) == clears and o["art"]["prompt"] == "a price tag"


def test_no_second_cover_when_the_words_stand_clear(tmp_path):
    assert ad.clear_cover("s", settled(False), settled(False), "none.png", {}, None, None) is None


def test_no_film_under_a_box(tmp_path):
    page = '<div class="hl" data-bleed style="left:42px;color:#111;%s">'
    (tmp_path / "poster.html").write_text(page % "background:#F6B8CE;")
    assert still_cover.boxed(tmp_path) == "headline"
    (tmp_path / "poster.html").write_text(page % "")
    assert still_cover.boxed(tmp_path) == ""
    (tmp_path / "poster.html").write_text(page % "background:#F6B8CE;")
    (tmp_path / "assets/seedance").mkdir(parents=True)
    (tmp_path / "assets/seedance/loop.mp4").write_bytes(b"x")
    assert still_cover.boxed(tmp_path) == ""
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{}], "editorOverrides": {"stillCover": still_cover.UNFILMED}}))
    assert "box over its picture" in still_cover.issue(tmp_path)
