"""engine/cover_ready.py + cover_build.grounded — the editor's saved pictures offered to a controller cover: measured, not listed by age"""
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import cover_build  # noqa: E402
import cover_ready  # noqa: E402
import creative_director  # noqa: E402

COLOR = {"base": "#EDEDE9", "ground": ["#EDEDE9"], "type": "#17191E", "type_soft": "#55595F", "loss": "#A8231A", "plate": "#F7F7F4"}


def busy(size):
    im = Image.new("RGB", size, "#204080")
    d = ImageDraw.Draw(im)
    for x in range(0, size[0], 24):
        for y in range(0, size[1], 24):
            if (x + y) // 24 % 2:
                d.rectangle((x, y, x + 24, y + 24), fill="#F0C040")
    return im


@pytest.fixture
def pictures(tmp_path, monkeypatch):
    monkeypatch.setattr(cover_ready, "KEPT", tmp_path / "ready.json")
    monkeypatch.setattr(cover_ready, "lettering", lambda p: 9 if "page" in str(p) else 0)
    calm = Image.new("RGB", (800, 1000), "#CFE0F0")
    ImageDraw.Draw(calm).ellipse((250, 560, 550, 960), fill="#A03020")
    topped = busy((960, 720))
    ImageDraw.Draw(topped).rectangle((0, 0, 960, 120), fill="#F8F4F0")
    made = {"calm": calm, "busy": topped, "strip": busy((960, 720)), "page": calm.rotate(180), "plain": Image.new("RGB", (800, 1000), "#80A050"),
            "crumb": busy((90, 60))}
    for n, im in made.items():
        im.save(tmp_path / f"{n}.png")
    return [{"id": n, "note": "a bridge over water" if n == "busy" else "", "src": f"studio/artwork/bm-{n}/01.jpg", "file": tmp_path / f"{n}.png"}
            for n in made]


def test_each_picture_is_offered_for_what_it_can_carry(pictures):
    rows = {r["id"]: r for r in cover_ready.shelf(pictures)}
    assert set(rows) == {"calm", "busy", "strip"}        # a page of lettering, a plain colour and a crumb are taste only
    assert rows["calm"]["use"] == "calm" and any(z.startswith("top") for z in rows["calm"]["calm"])
    assert rows["busy"]["use"] == "ground" and rows["strip"]["use"] == "strip" and "as a strip" in cover_ready.line(rows["strip"])


def test_a_picture_is_measured_once(pictures, monkeypatch):
    first = cover_ready.shelf(pictures)
    monkeypatch.setattr(cover_ready, "measure", lambda p: pytest.fail("measured again"))
    assert [r["id"] for r in cover_ready.shelf(pictures)] == [r["id"] for r in first]


def test_without_tesseract_nothing_is_offered_and_nothing_is_kept(pictures, monkeypatch):
    monkeypatch.setattr(cover_ready, "lettering", lambda p: None)
    assert cover_ready.shelf([p for p in pictures if p["id"] != "crumb"]) == [] and not cover_ready.KEPT.exists()


def test_the_offer_is_short_differs_by_post_and_puts_a_fitting_note_first(monkeypatch):
    many = [{"id": f"p{i}", "note": "the bridge opens" if i == 29 else "", "src": f"s{i}", "use": ("calm", "ground", "strip", "strip", "strip")[i % 5], "calm": []} for i in range(40)]
    monkeypatch.setattr(cover_ready, "unused", lambda: many)
    monkeypatch.setattr(cover_ready, "shelf", lambda p: p)
    a, b = cover_ready.offer("midday-2026-12-24"), cover_ready.offer("evening-2026-12-24")
    assert len(a) == len(b) == cover_ready.MOST and [x["id"] for x in a] != [x["id"] for x in b]
    assert [x["use"] == "strip" for x in a] == sorted(x["use"] == "strip" for x in a) and len([x for x in a if x["use"] != "strip"]) == cover_ready.MOST
    many[29]["use"] = "ground"
    assert "p29" == cover_ready.offer("midday-2026-12-24", "A new bridge for Mumbai")[0]["id"]


def test_a_wide_picture_stands_whole_under_the_words(tmp_path, monkeypatch):
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    busy((960, 640)).save(tmp_path / "wide.png")
    o = {"id": "a", "art": {"src": "wide.png", "ground": "base"}, "label": {"text": "2 January", "x": 60, "y": 150, "size": 28},
         "claim": {"lines": ["Chips surged.", "Nifty may *rise*."], "x": 60, "y": 222, "w": 700, "size": 96, "emph": "loss"},
         "dek": {"lines": ["Micron's outlook fell short."], "x": 60, "y": 1100, "w": 800, "size": 44}}
    shown = cover_build.grounded("wide.png", o, COLOR)
    im = Image.open(tmp_path / shown).convert("RGB")
    assert im.size == (1080, 1350) and im.getpixel((500, 300)) == (0xED, 0xED, 0xE9) and im.getpixel((500, 1000)) != (0xED, 0xED, 0xE9)
    cover_build.settle(o, cover_build.placed(tmp_path / shown), COLOR)
    assert not any(o[k].get("plate") for k in ("label", "claim", "dek")) and o["dek"]["y"] < 610       # above the picture, no white box
    assert cover_build.grounded("wide.png", {"art": {"src": "wide.png"}}, COLOR) == "wide.png"          # no ground asked: as before


def test_a_ground_needs_a_token_and_an_editor_picture():
    def bad(art):
        o = {"id": "a", "kind": "same-art", "art": art, "claim": {"lines": ["Nifty *rises*"], "x": 60, "y": 222, "size": 96}}
        return " ".join(cover_build.problems({"options": [o]}, COLOR))
    assert "art.ground" in bad({"src": "x.png", "ground": "#ABCDEF"}) and "art.ground" in bad({"prompt": "a lamp, no text", "ground": "base"})
    assert "art.ground" not in bad({"src": "x.png", "ground": "base"})


def test_the_brief_offers_them_with_their_sheet_and_the_answer_need_not_list_them(monkeypatch, tmp_path):
    rows = [{"id": "p1", "note": "", "src": "studio/artwork/bm-p1/01.jpg", "use": "calm", "calm": ["top at 50% 0%"], "file": tmp_path / "p.png"},
            {"id": "p2", "note": "n", "src": "studio/artwork/bm-p2/01.jpg", "use": "ground", "calm": [], "file": tmp_path / "p.png"}]
    busy((300, 200)).save(tmp_path / "p.png")
    monkeypatch.setattr(cover_ready, "offer", lambda slug, story: rows)
    assert creative_director.cover_offer("x", tmp_path, "") == rows and (tmp_path / "cover-offer.jpg").is_file()
    assert cover_ready.line(rows[0]).endswith("· words top at 50% 0%") and "on a ground · note: n" in cover_ready.line(rows[1])
    monkeypatch.setattr(cover_ready, "offer", lambda slug, story: [])
    creative_director.cover_offer("x", tmp_path, "")
    assert not (tmp_path / "cover-offer.jpg").exists()   # never an older build's sheet


def test_a_picture_that_ends_in_one_colour_is_shown_whole_with_no_seam(tmp_path, monkeypatch):
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    im = Image.new("RGB", (900, 700), "#F8F4F0")
    ImageDraw.Draw(im).rectangle((300, 40, 600, 660), fill="#C02040")
    im.save(tmp_path / "dancer.png")
    o = {"art": {"src": "dancer.png", "ground": "base"}, "claim": {"lines": ["A", "B", "C"], "size": 96}, "dek": {"lines": ["d", "e"], "size": 44}}
    got = Image.open(tmp_path / cover_build.grounded("dancer.png", o, COLOR)).convert("RGB")
    assert got.getpixel((20, 100)) == got.getpixel((20, 1000)) == (0xF8, 0xF4, 0xF0)                    # the ground is the picture's own
    red = [y for y in range(1350) if got.getpixel((540, y))[0] == 0xC0]
    assert red and red[0] > cover_build.words_end(o) + cover_build.AIR and red[-1] < 1349               # whole, clear of the words


def test_a_picture_with_a_plain_top_keeps_it_and_shows_no_seam(tmp_path, monkeypatch):
    """a hand that runs out of the frame at the sides: the ground takes the colour of the top edge, and the flowers are not cut off"""
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    im = Image.new("RGB", (900, 700), "#FDF5E9")
    ImageDraw.Draw(im).rectangle((0, 420, 900, 700), fill="#F0B090")
    ImageDraw.Draw(im).ellipse((400, 90, 500, 190), fill="#C03020")
    im.save(tmp_path / "hand.png")
    o = {"id": "a", "art": {"src": "hand.png", "ground": "base"}, "label": {"text": "2 January", "x": 60, "y": 150, "size": 28},
         "claim": {"lines": ["Pay bill *up*."], "x": 60, "y": 222, "w": 700, "size": 96}, "dek": {"lines": ["A forecast."], "x": 60, "y": 546, "w": 800, "size": 44}}
    shown = Image.open(tmp_path / cover_build.grounded("hand.png", o, COLOR)).convert("RGB")
    column = [shown.getpixel((20, y)) for y in range(round(shown.height * 0.62))]
    assert max(abs(i - j) for x, y in zip(column, column[1:]) for i, j in zip(x, y)) <= 3        # no edge where the picture begins
    assert shown.getpixel((20, 20)) == (253, 245, 233)
    reds = [y for y in range(shown.height) if shown.getpixel((shown.width // 2, y))[0] < 215 and shown.getpixel((shown.width // 2, y))[1] < 90]
    assert reds and reds[-1] - reds[0] > 100                    # the whole flower
