"""a repair keeps both halves of a comparison and the sentence an "it" leans on (E-457); a cover picture stands clear of its words (E-458)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cover_build as cb  # noqa: E402
import repair_round as rr  # noqa: E402
import slide_build  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

CYCLE = "Its cash conversion cycle, from paying for stock to collecting cash, was 33 days."
PEERS = "Peers averaged 60 days, according to the CareEdge industry report."


def test_one_half_of_a_comparison_never_gives_way():
    s = {"block": "para", "heading": "Acme recovers cash faster than peers", "copy": [f"{CYCLE} {PEERS}"],
         "fact": "F09 | Acme had a cash conversion cycle of 33 days, compared with a peer average of 60 days."}
    assert rr.half_of_comparison(s, CYCLE) and rr.half_of_comparison(s, PEERS)
    assert not rr.half_of_comparison(s, "A shorter cycle means cash returns sooner.")            # no figure: it may go
    assert not rr.half_of_comparison({**s, "copy": [CYCLE]}, CYCLE)                              # nothing beside it to compare with
    assert not rr.half_of_comparison({**s, "fact": "F09 | Acme had a peer average of 60 days."}, CYCLE)   # not this slide's own figure
    assert rr.without_worn(s, [{"what": f"reader: “{CYCLE}” — which year?", "worn": True}]) == []


def test_a_worn_line_without_its_own_figure_still_goes():
    line = "Oil prices and US yields made bonds less attractive."
    s = {"block": "para", "copy": ["On 16 December, India's bond yield rose about 0.02 points to 7.2115%. " + line]}
    assert rr.without_worn(s, [{"what": f"reader: “{line}” — which way?", "worn": True}])


def test_a_sentence_another_one_leans_on_is_not_cut():
    names = "Its shareholders can track the cash conversion cycle, from paying for stock to collecting cash."
    puts = "The CareEdge industry report puts it at 33 days, against a 60-day peer average."
    assert slide_build.leans_back([names, puts], 0)
    assert not slide_build.leans_back([names, puts], 1)
    assert not slide_build.leans_back([CYCLE, PEERS], 0)
    assert not slide_build.leans_back(["The board met.", "It will meet again in May."], 0)       # opens with "It": the company, as a rule


def cover(draw):
    page = Image.new("RGB", (cb.W, cb.H), (200, 220, 240))
    draw(ImageDraw.Draw(page))
    return page


def option():
    return {"id": "a", "label": {"x": 56, "y": 132, "size": 28, "text": "25 December"},
            "claim": {"x": 56, "y": 222, "size": 88, "lines": ["Acme files", "for a sale", "of shares"]},
            "dek": {"x": 56, "y": 560, "size": 44, "lines": ["Buyers wait for the price."]}}


def test_a_subject_under_the_words_moves_down_as_far_as_plain_ground_allows():
    page = cover(lambda d: [d.ellipse((200, 420, 900, 1100), fill=(200, 60, 40)), d.rectangle((300, 700, 800, 760), fill=(20, 20, 20))])
    o = option()
    after, note = cb.make_room(o, page)
    assert note and 108 < o["art"]["shift"] <= cb.SHIFT


def test_a_subject_is_never_shown_a_second_time_at_the_top():
    page = cover(lambda d: d.polygon([(540, 100), (240, 1300), (840, 1300)], fill=(200, 60, 40)))
    assert cb.goes_on(page, 96) and not cb.goes_on(page, 276)
    o = option()
    assert cb.make_room(o, page)[1] is None and "shift" not in (o.get("art") or {})


def test_a_chain_from_the_edge_goes_on():
    page = cover(lambda d: d.rectangle((700, 0, 720, 600), fill=(200, 150, 40)))
    assert cb.goes_on(page, 276)


def test_a_picture_whose_clip_passed_stays_where_it_is(tmp_path):
    page = cover(lambda d: [d.ellipse((200, 420, 900, 1100), fill=(200, 60, 40)), d.rectangle((300, 700, 800, 760), fill=(20, 20, 20))])
    (tmp_path / "poster.html").write_text('<img id="art" src="/x.png">')
    assert not cb.filmed_as_is(tmp_path, "x.png")                    # no clip yet
    (tmp_path / "loop.json").write_text('{"ok": false}')
    assert not cb.filmed_as_is(tmp_path, "x.png")                    # refused: it may move
    (tmp_path / "loop.json").write_text('{"ok": true}')
    assert cb.filmed_as_is(tmp_path, "x.png") and not cb.filmed_as_is(tmp_path, "another.png")
    assert cb.make_room({**option(), "art": {"stays": True}}, page) == (page, None)
