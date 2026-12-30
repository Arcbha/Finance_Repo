"""likeness.py (E-639): a recolour and another prop are not a new design; two stories told two ways are"""
import subprocess
from pathlib import Path

import pytest
from PIL import Image, ImageOps

import likeness as L

ROOT = Path(__file__).resolve().parents[1]
H = ROOT / "studio/benchmarks/creative-trial/history"
BANK, TAX, AIR, RICE = "evening-2026-12-29-v4", "midday-2026-12-30-v2", "evening-2026-12-29-v3", "evening-2026-12-29-v2"
page = lambda post, n: H / post / f"{n:02d}.jpg"  # noqa: E731


def recolour(src, out, turn=90):
    h, s, v = Image.open(src).convert("RGB").convert("HSV").split()
    Image.merge("HSV", (h.point(lambda x: (x + turn) % 256), s, v)).convert("RGB").save(out)
    return out


def test_the_two_bars_of_two_nights_are_found():
    assert L.pair(L.seen(page(BANK, 2)), L.seen(page(TAX, 5)))["same"] == "same page"


@pytest.mark.parametrize("post,n", [(BANK, 1), (AIR, 1), (RICE, 1), (TAX, 1), (BANK, 5), (AIR, 7)])
def test_a_recolour_is_the_same_page_however_far_its_colours_are(tmp_path, post, n):
    p = L.pair(L.seen(page(post, n)), L.seen(recolour(page(post, n), tmp_path / "x.png")))
    assert p["same"] == "same page" and p["shape"] > .95


@pytest.mark.parametrize("post", [BANK, AIR, RICE, TAX])
def test_another_prop_in_the_same_scene_is_the_same_recipe(tmp_path, post):
    """the middle third of the picture replaced by a thing from another post, order words unchanged"""
    im = Image.open(page(post, 1)).convert("RGB").resize((1080, 1350))
    other = Image.open(page(TAX if post != TAX else AIR, 1)).convert("RGB").resize((1080, 1350))
    im.paste(ImageOps.mirror(other.crop((400, 620, 720, 1000))), (400, 620))
    im.save(tmp_path / "x.png")
    way = L.ways(ROOT, "none") or {1: {"medium": "miniature model, photographed", "view": "close, from slightly above", "form": "cover"}}
    p = L.pair(L.seen(page(post, 1), way[1]), L.seen(tmp_path / "x.png", {**way[1]}))
    assert p["same"] in ("same page", "same recipe")


def test_four_covers_of_four_stories_are_four():
    got = {p: L.seen(page(p, 1)) for p in (BANK, TAX, AIR, RICE)}
    assert all(not L.pair(got[a], got[b])["same"] for a in got for b in got if a < b)


def test_what_is_not_known_is_never_called_different():
    p = {"shape": .5, "place": .95, "medium": None, "view": None, "form": None}
    assert L.verdict(p) is None and L.verdict({**p, "form": True}) == "same recipe" and L.verdict({**p, "medium": True, "view": False}) == "" and L.verdict({**p, "place": .3}) == ""


def test_the_wordmark_does_not_make_two_pages_alike(tmp_path):
    a, b = Image.new("RGB", (1080, 1350), "#223344"), Image.new("RGB", (1080, 1350), "#223344")
    a.paste("white", (72, 60, 500, 110))
    for im, f in ((a, "a.png"), (b, "b.png")):
        im.save(tmp_path / f)
    assert abs(L.place(tmp_path / "a.png")).max() < 1e-3


def test_a_moving_cover_is_compared_at_its_start_middle_and_end(tmp_path):
    for i, c in enumerate(("0x202020", "0xE0E0E0")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={c}:s=432x540:d=1", "-pix_fmt", "yuv420p", str(tmp_path / f"{i}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_path / "0.mp4"), "-i", str(tmp_path / "1.mp4"), "-filter_complex", "concat=n=2", str(tmp_path / "c.mp4")], check=True)
    got = [L.ground(f) for f in L.film(tmp_path / "c.mp4", tmp_path / "f")]
    assert len(got) == 3 and got[0] != got[2]


def test_posts_reads_every_inner_slide_and_the_moving_cover():
    s = {n: [L.seen(page(BANK, n))] for n in (2, 3)}
    out = L.posts({1: [L.seen(page(BANK, 1))], **s}, {1: [L.seen(page(TAX, 1)), L.seen(page(BANK, 1))], 5: [L.seen(page(TAX, 5))]})
    assert out["cover"]["same"] == "same page" and out["compared"] == 2 and [(x["mine"], x["theirs"]) for x in out["same"]] == [(2, 5)]


def test_what_returns_is_named_whatever_the_picture_is_called():
    """E-647: another medium word, another view word and another colour do not hide the same page"""
    a = L.seen(page(BANK, 5), {"medium": "documentary photograph", "view": "eye level", "form": "document"})
    b = L.seen(page(BANK, 5), {"medium": "oil on canvas", "view": "straight down from above", "form": "document"})
    p = L.pair(a, b)
    assert p["medium"] is False and p["view"] is False and p["recurs"] == ["page form document", "busy and calm parts alike (1.00)"]


def test_a_reordered_and_recoloured_post_is_found_slide_by_slide(tmp_path):
    """the control Codex asked for: the same six pages in another order and other colours are six returning pages"""
    order = {2: 5, 3: 7, 4: 2, 5: 6, 6: 3, 7: 4}
    mine = {n: [L.seen(page(BANK, n))] for n in order}
    theirs = {m: [L.seen(recolour(page(BANK, n), tmp_path / f"{m}.png"))] for n, m in order.items()}
    got = L.posts({1: [L.seen(page(BANK, 1))], **mine}, {1: [L.seen(page(TAX, 1))], **theirs})
    assert {(x["mine"], x["theirs"]) for x in got["same"] if x["same"] == "same page"} >= set(order.items())
    assert {(x["mine"], x["theirs"]) for x in got["recurring"]} >= set(order.items())


@pytest.mark.parametrize("claim,where", [({"x": 60, "y": 180, "size": 96, "lines": ["a", "b"]}, "head left"), ({"x": 60, "y": 880, "size": 96, "lines": ["a", "b", "c"]}, "foot left"),
                                         ({"x": 500, "y": 206, "size": 96, "lines": ["a", "b", "c", "d"]}, "head right"), ({"x": 60, "y": 560, "size": 96, "lines": ["a", "b"]}, "middle left"), ({}, "")])
def test_where_a_headline_stands(claim, where):
    assert L.stand({"claim": claim}) == where


def test_two_covers_with_words_in_one_place_say_so():
    a, b = L.seen(page(AIR, 1), {"words": "foot left"}), L.seen(page(TAX, 1), {"words": "foot left"})
    assert "words at the foot left" in L.pair(a, b)["recurs"] and not L.pair(a, b)["same"]


def test_a_tall_picture_changes_side_when_a_recent_post_used_the_same_place(tmp_path, monkeypatch):
    """E-647: the same picture and words, set at the other side, only where the place returns; nothing is rotated for its own sake"""
    import json

    import numpy as np

    import art_direction as D
    import sameness
    import vary
    d = tmp_path / "studio/carousels/x"
    (d / "build").mkdir(parents=True)
    at, right, left = d / "carousel.json", np.array([1.0, 0.0]), np.array([0.0, 1.0])
    monkeypatch.setattr(D, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda *a: True)
    monkeypatch.setattr(D, "is_open", lambda s: True)
    side = {}
    def pages(slug, spec):  # noqa: E306
        side["now"] = spec["slides"][1].get("railAt", "right")
        (d / "build/custom-2.html").write_text(side["now"])
    monkeypatch.setattr(D, "pages", pages)
    monkeypatch.setattr(vary, "shoot", lambda d, spec, nums: {n: right * .4 for n in nums})
    monkeypatch.setattr(vary, "crowded", lambda *a: False)
    monkeypatch.setattr(sameness, "_desc", lambda f: right * .4)
    monkeypatch.setattr(L, "place", lambda f: left if side.get("now") == "left" else right)
    spec = {"slides": [{"type": "cover"}, {"heading": "h", "pictureOrder": {"page": "rail"}}]}
    pages("x", spec)
    at.write_text(json.dumps(spec))
    assert D.turn_scales("x", {"y": [right]}, {"y": [("between", right)]}) == [] and "railAt" not in at.read_text()
    assert "picture at the left" in D.turn_scales("x", {"y": [right]}, {"y": [("rail", right)]})[0] and json.loads(at.read_text())["slides"][1]["railAt"] == "left"
