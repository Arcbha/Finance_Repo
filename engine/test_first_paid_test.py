"""What the approved test post of 1 January 2027 found (midday-2027-01-01-v2): E-707 to E-710. Offline, no model."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine")]
import deal_words as W  # noqa: E402
import open_pages as P  # noqa: E402
import slide_build as S  # noqa: E402
import story_line as L  # noqa: E402

COLOR = {"accent": "#FFC02E", "accent_text": "#7A1277", "base": "#CDEFF2", "type": "#1C1233", "slides": {"2": {"palette": {"ground": "#FFC83D", "accent": "#7A1277"}}}}
FACT = "NPCI first proposed the cap in 2020, and the deadline has been extended twice before: by two years in December 2022 and by another two years in December 2024."
WORRY = {"heading": "NPCI first proposed the cap in 2020", "dek": "The worry was UPI leaning too heavily on two apps. This delay leaves that open.", "block": "para", "copy": ["The worry was two apps carrying most payments."],
         "cite": "F06"}


# ------------------------------------------------------------------ markup is no word (E-707)
@pytest.mark.parametrize("raw,clean", [("44.9%</br>", "44.9%"), ("First line<br/>second line", "First line second line"), ("<b>PhonePe</b> leads", "PhonePe leads"), ("up <b>5</b>%", "up 5%"),
                                       ("<5% of loans", "<5% of loans"), ("a < b and c > d", "a < b and c > d"), ("EBITDA <by> plan", "EBITDA <by> plan")])
def test_a_slide_prints_no_markup(raw, clean):
    assert S.untagged(raw) == clean


def test_saved_words_lose_their_markup_and_nothing_private_is_touched():
    spec = {"slides": [{}, {"rows": [{"name": "PhonePe", "value": "44.9%</br>"}], "note": "<b>kept</b>"}, {"copy": ["One<br>two"]}]}
    assert len(S.no_tags(spec)) == 2 and spec["slides"][1] == {"rows": [{"name": "PhonePe", "value": "44.9%"}], "note": "<b>kept</b>"} and spec["slides"][2]["copy"] == ["One two"]
    assert S.no_tags(spec) == []


# ------------------------------------------------------------------ the last line says something new (E-708)
@pytest.fixture
def on(monkeypatch, tmp_path):
    monkeypatch.setattr(W, "on", lambda slug: True)
    monkeypatch.setattr(W, "ROOT", tmp_path)
    at = tmp_path / "studio/carousels/x"
    at.mkdir(parents=True)
    return lambda *orders: (at / "picture-orders.json").write_text(json.dumps({"orders": list(orders)}))


def post(s):
    return {"slides": [{"type": "cover"}, json.loads(json.dumps(s)), {"type": "end"}]}


def test_the_fact_s_untold_part_takes_the_place_of_a_repeat(on):
    spec = post(WORRY)
    assert W.once("x", spec, {"F06": {"text": FACT}}, lambda n: None)
    assert spec["slides"][1]["copy"] == ["The deadline has been extended twice before: by two years in December 2022 and by another two years in December 2024."]
    assert spec["slides"][1]["dek"] == WORRY["dek"] and not W.once("x", spec, {"F06": {"text": FACT}}, lambda n: None)


def test_the_picture_is_explained_where_the_fact_has_no_more(on):
    on({"slide": 2, "teaches": "A cheap tea and a costly refrigerator each add one payment to the count."})
    s = {"heading": "UPI cap counts payments", "dek": "An app's share is its slice of that count. They were worth more, but value does not count.", "block": "para", "copy": ["Each app's share is its slice of the payment count."]}
    spec = post(s)
    long = lambda n: ["too long"] if len(spec["slides"][1]["dek"]) > 60 else []  # noqa: E731
    was = lambda n: [] if spec["slides"][1]["copy"] == s["copy"] else long(n)  # noqa: E731
    assert W.once("x", spec, {}, was) and spec["slides"][1]["copy"][0].startswith("A cheap tea") and spec["slides"][1]["dek"] == "They were worth more, but value does not count."


def test_the_second_line_is_split_when_nothing_else_stands_and_left_when_it_cannot_be(on):
    s = {"heading": "NPCI will keep reviewing the limit", "dek": "A phased plan is coming; look for it in NPCI announcements.", "block": "para", "copy": ["A phased plan will come later, in NPCI announcements."]}
    spec = post(s)
    assert W.once("x", spec, {}, lambda n: None) and (spec["slides"][1]["dek"], spec["slides"][1]["copy"]) == ("A phased plan is coming.", ["Look for it in NPCI announcements."])
    spec = post(s)
    assert not W.once("x", spec, {}, lambda n: ["wrong"] if spec["slides"][1] != s else []) and spec["slides"][1] == s


@pytest.mark.parametrize("dek,line", [("The worry was UPI leaning on two apps.", "Rural users pay by UPI too."), ("Food prices rose 9.04% in May.", "Rural food prices rose 6.74% in May."),
                                      ("NPCI credits steps like AutoPay that works across apps.", "The two big apps are getting a smaller slice, and NPCI credits steps that help smaller apps.")])
def test_a_line_with_its_own_point_is_no_repeat(dek, line):
    assert not W.told_above({"dek": dek, "copy": [line], "block": "para"})


def test_two_decembers_of_one_fact_each_keep_their_own_year():
    pack = {"F06": {"text": FACT, "sources": ["S01"]}}
    held = lambda line: [x for _, x in L.dated({"slides": [{"type": "cover"}, {"heading": "The deadline moved", "dek": line, "cite": "F06"}, {"type": "end"}]}, [FACT], pack) if "guess" in x]  # noqa: E731
    assert not held("The deadline has been extended twice before: by two years in December 2022 and by another two years in December 2024.")
    assert held("The deadline has been extended twice before: by another two years in December 2022.")


# ------------------------------------------------------------------ the picture beside and behind the words (E-709, E-710)
def test_the_crop_keeps_the_thing_and_not_the_busier_grass(tmp_path):
    im = Image.new("RGB", (1600, 1300), "#5FA84A")
    dr = ImageDraw.Draw(im)
    for x in range(0, 1600, 9):                                                                                # grass everywhere, thicker on the left
        for y in range(0, 1300, 14 if x < 700 else 26):
            dr.line((x, y, x + 3, y + 7), fill="#3F7A30", width=3)
    dr.rectangle((1050, 850, 1300, 1150), fill="#D83A3A")
    im.save(tmp_path / "p.png")
    at, box = P.across(tmp_path / "p.png", 424 / 1132), 1300 * 424 / 1132
    left = at / 100 * (1600 - box)
    assert left <= 1050 and left + box >= 1300


def ground(tmp_path, top):
    im = Image.new("RGB", (1280, 1600), "#8FD3D8")
    dr = ImageDraw.Draw(im)
    for k in range(12):
        dr.rectangle((60 + 100 * k, top, 85 + 100 * k, 420), fill="#D84A3A")
    im.save(tmp_path / f"g{top}.png")
    return str(tmp_path / f"g{top}.png")


def test_nothing_is_drawn_under_the_magazine_s_name(tmp_path):
    s = {"heading": "NPCI will keep reviewing the limit", "dek": "A phased plan is coming.", "block": "para", "copy": ["Look for it in its announcements."]}
    page, why = P.make("bleed", 2, [{}, s, {}], COLOR, tmp_path, ground(tmp_path, 20))
    assert page and "data-head" in page and "top:124px" in page, why
    page, why = P.make("bleed", 2, [{}, s, {}], COLOR, tmp_path, ground(tmp_path, 250))
    assert page and "data-head" not in page, why


def test_the_follow_line_stays_in_the_words_column(tmp_path):
    s = {"heading": "One more year", "dek": "The limit waits.", "block": "para", "copy": ["It was due in December."], "follow": "Follow The Rupee Magazine as this app limit story moves."}
    page, why = P.make("rail", 3, [{}, {}, s, {}], COLOR, tmp_path, ground(tmp_path, 250))
    assert page and f'cz-follow" style="max-width:{P.COLUMN}px' in page, why


# ------------------------------------------------------------------ a wide thing in a tall picture (E-711)
def pegs(tmp_path, across):
    im = Image.new("RGB", (1280, 1600), "#8FD3D8")
    dr = ImageDraw.Draw(im)
    for x in across:
        dr.rectangle((x, 300, x + 34, 400), fill="#D84A3A")
    for y in range(900, 1600, 40):                                                                              # the ground's own shadows
        dr.line((0, y, 1280, y + 15), fill="#5FA3A8", width=6)
    im.save(tmp_path / f"w{len(across)}.png")
    return str(tmp_path / f"w{len(across)}.png")


def test_a_wide_thing_goes_in_a_band_cut_round_it_and_a_tall_one_stays_beside_the_words(tmp_path):
    wide, narrow = pegs(tmp_path, (60, 330, 610, 900, 1190)), pegs(tmp_path, (560, 700))
    assert P.band_is_kinder(wide) and not P.band_is_kinder(narrow)
    at, box = P.down(wide, 1080 / 560), 1280 * 560 / 1080
    top = at / 100 * (1600 - box)
    assert top <= 300 and top + box >= 400
    assert not P.band_is_kinder(tmp_path / "gone.png")
