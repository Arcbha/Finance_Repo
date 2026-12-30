"""What the fresh trial of 30 December found (evening-2026-12-30-v2): E-650 to E-652. Offline, no model."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "studio/benchmarks/creative-trial")]
import carousel  # noqa: E402
import inner_slides as I  # noqa: E402
import memory as M  # noqa: E402
import open_pages as P  # noqa: E402

STAKE = [{"id": "F01", "status": "OK", "text": "The bank's board on Wednesday approved a proposal for the group to raise its stake from 24.9% to 62% through a ₹53,180 crore capital infusion."}]
COLOR = {"accent": "#FFC02E", "accent_text": "#7A1277", "base": "#CDEFF2", "type": "#1C1233", "slides": {"2": {"palette": {"ground": "#FFC83D", "accent": "#7A1277"}}}}
SLIDE = {"heading": "The board will have a nominee majority", "dek": "The new owner's appointees will hold most seats, including executive positions.", "block": "para",
         "copy": ["The board may go up to 15 directors.", "The owner's nominees are set to be the majority."]}


def test_one_thing_at_two_times_can_be_drawn_and_never_swapped():
    assert I.stands(STAKE, "stake", 24.9, "%") == "F01"
    assert I.stands(STAKE, "stake under the proposal", 62.0, "%") == "F01"
    assert I.stands(STAKE, "proposed stake", 62.0, "%") == "F01"
    for label, n in (("stake under the proposal", 24.9), ("stake", 62.0), ("infusion", 24.9), ("deposits after the deal", 62.0), ("stake now planned by rivals", 62.0)):
        with pytest.raises(ValueError):
            I.stands(STAKE, label, n, "%")


def test_a_range_of_two_different_things_is_not_a_change():
    f = [{"id": "F1", "status": "OK", "text": "The stake is 24.9% and the offer covers 26% of the capital."}]
    with pytest.raises(ValueError):
        I.stands(f, "stake under the proposal", 26.0, "%")


def chairs(tmp_path, top):
    """a plain field, with what the slide is about from `top` down"""
    im = Image.new("RGB", (1280, 1600), "#F9A825")
    dr = ImageDraw.Draw(im)
    for k, c in enumerate(("#5A2A9C", "#5A2A9C", "#5A2A9C", "#7FD6DE", "#7FD6DE")):
        dr.rectangle((140 + 220 * k, top, 280 + 220 * k, top + 270), fill=c)
    dr.rectangle((140, top + 270, 1280, top + 650), fill="#EDE6E6")
    at = tmp_path / f"p{top}.png"
    im.save(at)
    return str(at)


def test_words_that_end_above_the_subject_need_no_veil(tmp_path):
    page, why = P.make("bleed", 2, [{}, SLIDE, {}], COLOR, tmp_path, chairs(tmp_path, 690))
    assert page and "data-veil" not in page, why


def test_a_veil_never_washes_out_what_the_picture_is_about(tmp_path):
    at = chairs(tmp_path, 330)
    im = Image.open(at).resize((1080, 1350))
    assert P.erased(im, "#FFC83D", .94, "head", 724) > P.LOST
    page, why = P.make("bleed", 2, [{}, SLIDE, {}], COLOR, tmp_path, at)
    assert page is None or "data-veil" not in page or "0deg" in page
    assert P.erased(Image.new("RGB", (1080, 1350), "#F9A825"), "#FFC83D", .94, "head", 724) == 0


def test_a_trial_laid_out_for_comparison_is_no_post_of_the_feed(tmp_path, monkeypatch):
    box = tmp_path / "history/evening-2026-12-29-v3"
    box.mkdir(parents=True)
    for n in range(1, 4):
        Image.new("RGB", (108, 135), "white").save(box / f"0{n}.jpg")
    (box / "keep.json").write_text(json.dumps({"at": "2026-12-29", "urls": [], "palette": [], "elements": [], "cover": {}, "shortlist": []}))
    monkeypatch.setattr(carousel, "ROOT", tmp_path)
    assert M.restore("x", history=tmp_path / "history", root=tmp_path) == ["evening-2026-12-29-v3"]
    carousel.TESTS_READ.clear()
    assert carousel.unpublished_tests() == {"evening-2026-12-29-v3"}
    carousel.TESTS_READ.clear()
    assert M.restored("studio/schedule/build/build-trial-evening-2026-12-29-v3.json")


def test_a_slide_s_own_type_colours_are_the_colorist_s_too():
    c = {"slides": {"2": {"palette": {"ground": "#3B1763", "accent": "#FFC83D"}, "type": "#FFFFFF", "type_soft": "#E3D6F5", "note": "never #123456"}}}
    assert carousel.slide_colours(c) == {"#3B1763", "#FFC83D", "#FFFFFF", "#E3D6F5"}


def test_the_quieter_bar_is_never_a_brown_made_by_mixing():
    assert P.step({"ground": "#3B1763", "accent": "#FFC83D", "ink": "#FFFFFF"}) == P.mix("#3B1763", "#FFFFFF", .38)
    assert P.step({"ground": "#F8F8FB", "accent": "#1F5C7A", "ink": "#16202E"}) == P.mix("#F8F8FB", "#1F5C7A", .5)


def test_a_lost_picture_is_drawn_again_beside_word_fixes_and_within_the_limit(tmp_path, monkeypatch):
    import art_direction as ad
    import picture_limits
    monkeypatch.setattr(ad, "ROOT", tmp_path)
    monkeypatch.setattr(ad, "on", lambda name, slug: True)
    monkeypatch.setattr(picture_limits, "bought", lambda root, slug: [{"slide": n} for n in (1, 1, 3, 4, 5, 6)])
    d = tmp_path / "studio/carousels/s"
    d.mkdir(parents=True)
    order = {"approach": "direction", "medium": "photo", "view": "level", "shows": "two posts under a rule", "relations": ["The right post does not touch the rule"], "visible": ["a gap"], "never": []}
    (d / "carousel.json").write_text(json.dumps({"slides": [{}, {}, *[{"pictureOrder": order}] * 4]}))
    words = [{"slide": n, "change": "Say it plainly.", "set": {"dek": "x"}} for n in (7, 2, 3)]
    got = ad.picture_fixes("s", {"pictures": [{"slide": 3, "saw": "both touch", "point": "lost"}], "fixes": words, "verdict": "FIX"})["fixes"]
    assert len(got) == 4 and got[3]["slide"] == 3 and "does not touch" in got[3]["change"]
    assert len(ad.picture_fixes("s", {"pictures": [{"slide": n, "point": "lost"} for n in (3, 4, 5, 6)], "fixes": words})["fixes"]) == 3 + picture_limits.AGAIN_POST


def test_a_line_the_reader_quotes_in_part_is_asked_about():
    import repair_round as R
    s = {"dek": "The board approved majority ownership, but the market had its own price."}
    assert R.asked_about(s, "dek", [{"what": "reader: “but the market had its own price”: a figure of speech I had to decode"}])
    assert not R.asked_about(s, "dek", [{"what": "reader: “Buyer SMBC branch merger”: a branch merger is not a buyer"}])


def test_a_lost_picture_stays_open_when_only_words_were_looked_at_again():
    import recheck
    lost = {"slide": 3, "saw": "both touch", "point": "lost"}
    old = {"export": "x", "desk": {"pictures": [lost, {"slide": 6, "point": "kept"}], "fixes": [], "figures": []}}
    new = {"score": 4, "desk": {"verdict": "PASS", "pictures": [{"slide": 1, "point": "kept"}]}}
    job = {"changed": [1], "own": [3], "pictures": [1]}
    assert recheck.merged(old, new, job)["desk"]["pictures"] == [lost, {"slide": 1, "point": "kept"}]
    assert lost not in recheck.merged(old, new, {**job, "pictures": [1, 3]})["desk"]["pictures"]


def test_what_an_eye_can_settle_is_kept_in_an_order():
    import picture_orders as orders
    o = {"medium": "Photograph", "view": "level", "shows": "two posts under a rule", "visible": ["a gap"], "never": [],
         "relations": ["The left post touches the rule", "The right post is slightly shorter and does not touch it", "The window is open", "The sill is empty", "The mood feels heavier"]}
    assert orders.tidy(o)[0]["relations"] == o["relations"][:4]


def test_a_picture_to_draw_again_is_one_order():
    import art_direction as ad
    import repair_round
    said = ad.redraw({"relations": ["The left post touches the rule", "The rule is level."], "visible": ["Two posts"], "never": [{"implies": "The deal closed", "so": "x"}]}, {"saw": "Two posts. One bar."})
    assert len(repair_round.ORDER.split(said)) == 1 and "the left post touches the rule; the rule is level; two posts" in said


def test_a_cover_line_is_held_to_its_fact_when_it_is_written():
    import repair_round as rr
    pack = {"F04": {"id": "F04", "text": "Yes Bank's stock on BSE gained 2.41% on Wednesday, closing at ₹21.71 apiece, lower than the transaction price of ₹22.1 per share."},
            "F02": {"id": "F02", "text": "SMBC will invest up to $5.7 billion in Yes Bank."}}
    s = {"cite": "F04", "fact": "F04 | " + pack["F04"]["text"]}
    now = {"claim": ["Yes Bank stock closes below deal price"], "dek": ["The stock rose 2.41% to ₹21.71."]}
    assert "another name" in rr.cover_against(s, now, {"dek": ["A buyer, SMBC, will pay ₹22.1 a share.", "The stock rose 2.41% to ₹21.71."]}, pack)
    assert not rr.cover_against(s, now, {"dek": ["The deal price is ₹22.1 a share.", "The stock rose 2.41% to ₹21.71."]}, pack)


def test_the_desk_s_advice_goes_to_the_writer(tmp_path):
    import json
    import repair_round as rr
    (tmp_path / "cold-read.json").write_text(json.dumps({"desk": {"clearer": [{"slide": 1, "change": "Introduce SMBC"}, {"slide": 5, "change": "x", "set": {"dek": "y"}}]}}))
    got = rr.hinted(tmp_path, {1: [{"what": "reader: unclear"}], 5: [{"what": "reader: unclear"}]})
    assert "Introduce SMBC" in got[1][0]["what"] and got[5][0]["what"] == "reader: unclear"


def test_a_refused_render_gives_its_own_reason(monkeypatch):
    import preflight
    import produce_end
    import repair_round as rr
    monkeypatch.setattr(preflight, "structure_lines", lambda slug: None)
    monkeypatch.setattr(produce_end, "render", type("R", (), {"started": 0, "__call__": lambda self, slug: (1, ["✗ preflight (financial): slide 1: says more"])})())
    monkeypatch.setattr(produce_end, "failing", lambda slug, since=None: ["no audit.txt"])
    monkeypatch.setattr(produce_end, "crashed", lambda slug, rc: [])
    assert rr.render("x") == ["✗ preflight (financial): slide 1: says more"]


def test_a_strip_keeps_the_line_two_things_meet(tmp_path):
    import compose
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1600, 900), "#CDEFF2")
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 1600, 210), fill="#2a2a2a")
    dr.rectangle((380, 211, 740, 900), fill="#5A2A9C")
    dr.rectangle((870, 235, 1230, 900), fill="#FFC02E")
    im.save(tmp_path / "p.png")
    ratio = 1080 / 240
    tall, at = compose.crop_at(tmp_path / "p.png", ratio, None, True)
    box = 1600 / ratio
    top = at / 100 * (900 - box)
    assert tall and top + .2 * box < 210 < top + .75 * box
    assert compose.MEETS.search("a thin gap above the marigold post") and not compose.MEETS.search("Three of the five visible chairs are violet")


def test_a_raised_stake_is_a_deal_that_still_needs_its_approvals():
    import claims
    text = ("Yes Bank clears Sumitomo investment; Japanese lender to own 62% stake\nYes Bank said its board had approved a proposal that would see the group increase its stake from 24.9% to 62%. "
            "The latest transaction will require regulatory and shareholder approvals.")
    rows = [{"id": "F01", "text": "Yes Bank's board approved a proposal for SMFG to raise its stake from 24.9% to 62%.", "status": "OK", "verified_in": ["S01"]}]
    pack = {r["id"]: r for r in claims.keep_condition(rows, {"S01": text})}
    assert "F02" in pack and claims.short_condition(pack["F02"]["needs"]) == "The deal still needs regulatory and shareholder approvals."
    slides = [{"dek": "The board approved a proposal to raise its stake."}, {}]
    assert "still needs" in claims.condition(slides, pack)
    slides[0]["copy"] = ["The deal still needs regulatory and shareholder approvals."]
    assert not claims.condition(slides, pack)
