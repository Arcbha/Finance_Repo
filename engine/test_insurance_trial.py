"""What Codex's look at the insurance trial asked to prove (revision 9): E-678 to E-680. Offline, no model, no bought picture."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose  # noqa: E402
import deal_words as W  # noqa: E402
import open_pages as P  # noqa: E402
import picture_orders as O  # noqa: E402

SOURCE = ("Insurers have set aside an average of ₹15.9 lakh for each death claim. Claims pending for more than five years make up 25.8% of the reserves at state-run companies, "
          "compared with 20% at private insurers. Their motor claims rose to 110.3% of premium earned in FY26 from 93.2% in FY22.")
COLOR = {"accent": "#C2334D", "accent_text": "#8E1238", "base": "#B5D3C6", "type": "#10272B", "slides": {"2": {"palette": {"ground": "#B5D3C6", "accent": "#8E1238"}}}}


def spec(**s):
    return {"slides": [{"type": "cover", "title": "x"}, {"type": "clip", "heading": "H", **s}, {"type": "end"}]}


@pytest.mark.parametrize("line,wrong", [
    ("Paid more than premium", True), ("They paid out more than they earned", True), ("Motor claims were larger than the premium they earned", False), ("about 74%", False)])
def test_a_claims_ratio_is_no_payment(line, wrong):
    s = spec(heading="Motor claims reached 110.3% of premium", block="rows", rows=[{"name": "State-run insurers", "value": line}])
    assert bool(W.stretched(s, [SOURCE])) == wrong
    assert not W.stretched(s, [SOURCE.replace("Their motor claims rose", "Claims paid rose")])          # an article that speaks of payments may be told so


@pytest.mark.parametrize("row,wrong", [
    ({"name": "Share of reserves at state-run companies", "value": "25.8%"}, True), ({"name": "Private insurers", "value": "20%"}, True),
    ({"name": "State-run: reserves in claims over five years", "value": "25.8%"}, False), ({"name": "These claims' share at private insurers", "value": "20%"}, False)])
def test_a_share_keeps_the_condition_it_is_the_share_of(row, wrong):
    got = W.stretched(spec(heading="₹20,758 crore is tied to claims pending over five years", block="rows", rows=[row]), [SOURCE])
    assert bool(got) == wrong and (not wrong or "more than five years" in got[0][1])


def test_a_reserve_says_nothing_of_who_was_paid():
    for line, wrong in (("Families have not received the money.", True), ("The money is reserved, not yet paid.", True), ("It is an average reserve. A tribunal may award more or less.", False)):
        assert bool(W.stretched(spec(dek=line), [SOURCE])) == wrong, line
    assert not W.stretched(spec(dek="Families have not received the money."), [SOURCE + " The families have not received anything."])


def test_the_new_lines_stop_a_render_only_where_the_switch_is_on(monkeypatch):
    s = spec(heading="Motor claims reached 110.3% of premium", dek="They paid more than the premium.")
    monkeypatch.setattr(W, "articles", lambda slug: [SOURCE])
    monkeypatch.setattr(W, "on", lambda slug: True)
    assert any("paid out" in x for x in W.stops("x", s, {})) and W.problems("x", s, {})[2]
    monkeypatch.setattr(W, "on", lambda slug: False)
    assert W.stops("x", s, {}) == [] and W.problems("x", s, {}) == {}


# ------------------------------------------------------------------ the cut
def strip(tmp_path, *more, colour="#C2334D"):
    """the strip of slide 2, and whatever else stands in the picture"""
    im = Image.new("RGB", (1600, 900), "#17494A")
    dr = ImageDraw.Draw(im)
    dr.rectangle((700, 0, 780, 800), fill=colour)
    for box, c in more:
        dr.rectangle(box, fill=c)
    im.save(tmp_path / "p.png")
    return tmp_path / "p.png"


def test_a_distractor_in_the_same_colour_does_not_move_the_cut(tmp_path):
    ratio = 1080 / 440
    alone = compose.low_end(strip(tmp_path), ratio, "#C2334D")
    assert compose.low_end(strip(tmp_path, ((100, 860, 200, 899), "#C2334D")), ratio, "#C2334D") == alone                # a red tag at the foot
    assert compose.low_end(strip(tmp_path, ((1200, 0, 1300, 120), "#B52C46")), ratio, "#C2334D") == alone                # a red book at the head
    assert compose.low_end(strip(tmp_path, colour="#3355CC"), ratio, "#C2334D") is None                                  # what was ordered isn't there: no guess
    assert compose.low_end(strip(tmp_path, ((0, 0, 1600, 899), "#C2334D")), ratio, "#C2334D") is None                    # the ground itself has that colour


def test_a_strip_that_ends_the_other_way_round_is_not_guessed_at(tmp_path):
    p = strip(tmp_path)
    Image.open(p).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(p)
    assert compose.low_end(p, 1080 / 440, "#C2334D") is None


def door(tmp_path):
    """slide 5: marks above, a helmet below, both right of the middle; too tall for a band"""
    im = Image.new("RGB", (1280, 1600), "#B5D3C6")
    dr = ImageDraw.Draw(im)
    for y in range(380, 800, 60):
        dr.rectangle((820, y, 860, y + 6), fill="#333333")
    dr.ellipse((620, 1040, 1020, 1440), fill="#C2334D")
    for y in range(1060, 1420, 24):
        dr.line((660, y, 980, y), fill="#5A1020", width=5)
    im.save(tmp_path / "door.png")
    return str(tmp_path / "door.png")


def test_two_things_that_do_not_fit_a_band_both_stay_on_the_rail(tmp_path):
    src, ratio = door(tmp_path), (compose.W - 72 - P.COLUMN - 44) / (compose.H - compose.BAND - compose.FOOT)
    band = 1280 * 540 / 1080
    assert 1440 - 380 > band                                                                              # no cut of a band holds the marks and the helmet
    width, at = 1600 * ratio, P.across(src, ratio)
    left = at / 100 * (1280 - width)
    assert left <= 620 and left + width >= 1020
    slide = {"heading": "Claims pending over five years", "dek": "The report's count.", "block": "para", "copy": ["These old claims hold a part of the reserves."]}
    page, why = P.make("rail", 2, [{}, slide, {}], COLOR, tmp_path, src)
    assert page and f"object-position:{at}% 50%" in page and "data-cut" in page, why
    assert P.make("rail", 2, [{}, {**slide, "block": "rows", "rows": [{"name": "a", "value": "1"}] * 4}, {}], COLOR, tmp_path, src)[0] is None


# ------------------------------------------------------------------ counts
def test_a_count_no_fact_gives_is_not_ordered():
    order = lambda: {"shows": "A door frame carries six short pencil lines", "crop": "the frame is whole", "setting": "a home", "relations": ["exactly six pencil marks, each higher than the last"],  # noqa: E731
                     "visible": ["four people", "a line 5 metres long"]}
    o = order()
    assert O.loosen(o, "₹20,758 crore is tied to claims pending for more than five years") and o["relations"] == ["several pencil marks, each higher than the last"]
    assert o["shows"] == "A door frame carries several short pencil lines" and o["visible"] == ["four people", "a line 5 metres long"]
    o = order()
    assert O.loosen(o, "Six insurers hold the claims") == [] and o == order()


def test_every_relation_reaches_the_reviewer_word_for_word():
    """code can't see a wrong count or a comparison the wrong way round in a photograph: the review is asked, so nothing of the order may be missing from its list"""
    o = {"relations": ["the right bundle is taller than the left", "one bundle beside each helmet"], "visible": ["two helmets"], "never": [{"implies": "the money has been paid out", "so": "x"}]}
    asked = " | ".join(O.reviewer(o))
    assert all(x in asked for x in (*o["relations"], *o["visible"], "the money has been paid out"))


# ------------------------------------------------------------------ a row that fits by a hair
ROWS = [{"name": f"{w} insurers: share of pending motor claims", "value": v, "change": c} for w, v, c in (("Four state-run", "half", "Reserves: ₹41,373 crore"), ("20 private", "the other half", "Reserves: ₹50,554 crore"))]


@pytest.mark.parametrize("scale", [1, 2])
@pytest.mark.parametrize("font", ["Inter", "DejaVu Sans", "serif", "Arial"])
def test_no_text_runs_past_three_lines_in_any_font_or_resolution(font, scale):
    from playwright.sync_api import sync_playwright
    from assets import launch
    css = (Path(compose.__file__).parent / "runtime/grammar.css").read_text()
    T = {"ink": "#000000", "accent": "#000000", "soft": "#000000", "ground": "#FFFFFF"}
    body = compose.block({"block": "rows", "rows": ROWS}, T)
    html = f'<style>{css} .cz *{{font-family:"{font}",sans-serif!important}}</style><section class="g page cz" style="width:1080px;height:1350px"><div class="cz-col" style="height:1300px;padding:0 72px">{body}</div></section>'
    count = """() => Math.max(...[...document.querySelectorAll('.g-rows span')].filter(e => e.textContent).map(e => { const g = document.createRange(); g.selectNodeContents(e);
        return Math.round(g.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight)); }))"""
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=scale)
        pg.set_content(html)
        before = pg.evaluate(count)
        pg.evaluate(compose.FIT_JS, True)
        after, small = pg.evaluate(count), pg.evaluate("() => Math.min(...[...document.querySelectorAll('.g-rows span')].map(e => parseFloat(getComputedStyle(e).fontSize)))")
        b.close()
    assert after <= 3 and small >= 24, (font, before, after, small)


def test_the_brief_tells_what_earlier_inner_pictures_showed(monkeypatch, tmp_path):
    """hands over tied papers stood on slide 4 of the bank-fraud trial and came again on slide 7 of this one: only covers were held against earlier ones (E-681)"""
    import open_direction as D
    import sameness
    monkeypatch.setattr(sameness, "recent", lambda slug, n: ["p", "q"])
    monkeypatch.setattr(sameness, "LEDGER", tmp_path / "s.json")
    assert D.scenes_line("x") == ""
    (tmp_path / "s.json").write_text(json.dumps({"posts": {"p": {"phrases": ["photo band across the top over the headline", "two hands loosening tape on a paper-topped old ledger"]}, "q": {"phrases": ["headline over a list"]}}}))
    line = D.scenes_line("x")
    assert "two hands loosening tape" in line and "band across" not in line and line.count("\n") == 3 and "No record of what q showed" in line
