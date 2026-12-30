"""The words of a cover move, break or change ink before a box is laid behind them; what reads today stays as it is."""
import copy
import re
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_build as cb  # noqa: E402
import cover_place as cp  # noqa: E402

COLOR = {"type": "#1B1730", "type_soft": "#4A4463", "accent_text": "#8C1D5A", "loss": "#A3253B", "base": "#F8F9FC", "approved": ["#1B1730", "#4A4463", "#D9CCF0", "#F8F9FC"]}


@pytest.fixture(autouse=True)
def fonts():
    if not cb.set_width({"lines": ["abc"], "size": 96}, "claim")[0]:
        pytest.skip("no font reader")


def option(y=222, dek=1000, **more):
    return {"id": "a", "title": "t", "art": {}, "label": {"text": "25 December · Midday", "x": 60, "y": y - 72, "size": 28},
            "claim": {"lines": ["Sebi seeks wider", "trading *freeze*", "for company staff"], "x": 60, "y": y, "w": 900, "size": 96, "ink": "type", "emph": "accent_text"},
            "dek": {"lines": ["Some staff would pause trades."], "x": 60, "y": dek, "w": 966, "size": 44, "ink": "type"}, **more}


def art(tmp_path, *shapes, ground="#CDE0E6"):
    im = Image.new("RGB", (1280, 1600), ground)
    d = ImageDraw.Draw(im)
    for box, fill in shapes:
        d.rectangle([round(v * 1280 / 1080) for v in box], fill=fill)
    p = tmp_path / "art.png"
    im.save(p)
    return p


def boxes(o):
    return [k for k in cp.KINDS if (o.get(k) or {}).get("plate")]


def test_a_cover_that_reads_today_keeps_its_page_to_the_letter(tmp_path):
    p = art(tmp_path, ((200, 600, 800, 900), "#884422"))
    o, was = option(), option()
    cb.settle(was, cb.placed(p), COLOR)
    new, _ = cp.settled(o, p, COLOR)
    assert not boxes(was) and cp.page(new, COLOR, "x.png", "t") == cb.page(was, COLOR, "x.png", "t")
    assert o == option()                                     # the artist's spec is never changed


def test_words_on_the_subject_move_off_it_without_a_box(tmp_path):
    p = art(tmp_path, ((740, 0, 1020, 620), "#335566"), ((780, 0, 980, 560), "#DDEEFF"))
    was = option(dek=1090)
    cb.settle(was, cb.placed(p), COLOR)
    new, notes = cp.settled(option(dek=1090), p, COLOR)
    assert boxes(was) and not boxes(new) and notes
    g = cp.Ground(cb.lowered(cb.placed(p), new["art"]["shift"]) if new["art"].get("shift") else cb.placed(p))
    for k in cp.KINDS:
        assert cp.reads(g, new[k], k, cb.ink(COLOR, new[k].get("ink") or ("type_soft" if k == "label" else "type")))


def test_the_same_input_gives_the_same_page(tmp_path):
    p = art(tmp_path, ((420, 440, 980, 960), "#335566"), ((500, 480, 900, 900), "#DDEEFF"))
    a, b = (cp.page(cp.settled(option(), p, COLOR)[0], COLOR, "x.png", "t") for _ in range(2))
    assert a == b


def test_a_box_the_artist_asked_for_stays(tmp_path):
    p = art(tmp_path, ((0, 0, 1080, 1350), "#335566"))
    o = option()
    o["claim"]["plate"] = "base"
    new, notes = cp.settled(copy.deepcopy(o), p, COLOR)
    assert new == o and "stays" in notes[0]


def test_where_nothing_reads_the_box_stays_and_is_not_white(tmp_path):
    im = Image.effect_noise((1280, 1600), 180).convert("RGB")
    im.save(tmp_path / "art.png")
    new, notes = cp.settled(option(), tmp_path / "art.png", COLOR)
    assert boxes(new) and "no calmer place" in notes[-1]
    assert new["near"] in {"#D9CCF0", "#F8F9FC"} and new["near"] in cp.page(new, COLOR, "x.png", "t")


def test_a_filmed_picture_never_moves(tmp_path):
    p = art(tmp_path, ((0, 200, 1080, 1100), "#335566"), ((100, 300, 900, 900), "#DDEEFF"))
    new, _ = cp.settled(option(art={"stays": True}), p, COLOR)
    assert not new["art"].get("shift") and not new["art"].get("raise") and not new["art"].get("zoom")


def test_only_approved_colours_are_drawn(tmp_path):
    p = art(tmp_path, ((420, 440, 980, 960), "#335566"), ground="#7FA3A0")
    new, _ = cp.settled(option(), p, COLOR)
    allowed = {v.upper() for v in COLOR.values() if isinstance(v, str)} | set(COLOR["approved"]) | {"#000000", "#FFFFFF"}
    assert {h.upper() for h in cb.HEX.findall(cp.page(new, COLOR, "x.png", "t"))} <= allowed


def test_the_coloured_word_never_turns_into_a_loss_by_itself(tmp_path):
    p = art(tmp_path, ground="#8FA8A4")                       # the accent misses 3:1 here, the red would pass
    new, _ = cp.settled(option(), p, COLOR)
    assert new["claim"]["emph"] != "loss"


def test_lines_break_with_names_whole_and_no_small_word_at_the_end():
    rows = [r for _, r in cp.breaks(["Why did Karur Vysya", "Bank *pause* its app?"], 88, "claim", 620)[:3]]
    assert all(" ".join(r) == "Why did Karur Vysya Bank *pause* its app?" for r in rows)
    best = min(cp.breaks(["The deal covers a list of", "service areas in Europe"], 44, "dek", 420)[0:], key=lambda r: r[0] or 9)[1]
    assert not any(line.split()[-1].lower() in cp.WEAK for line in best[:-1])
    assert any("Karur Vysya" in line for line in rows[0])


def test_a_strong_wash_is_the_picture_falling_off_never_a_smudge_round_the_words(tmp_path):
    """E-648: the restored second line of a rose cover brought its black box back. The picture darkens over its whole width to the edge the words stand at"""
    at = cp.dusk([(20, 830, 800, 380), (20, 1150, 700, 130)])
    assert at[0][0] < 0 and at[0][0] + at[0][2] > cp.W and at[0][1] + at[0][3] > cp.H and at[0][1] < 830
    head = cp.dusk([(20, 150, 800, 300)])
    assert head[0][1] < 0 and 450 < head[0][1] + head[0][3] < cp.H and cp.dusk([(20, 500, 800, 350)]) == []
    o = option()
    o["wash"] = {"color": "#000000", "strength": cp.DUSK, "boxes": at, "blur": cp.FALL}
    assert f"blur({cp.FALL}px)" in cp.page(o, COLOR, "art.png", "t")
    o["wash"].pop("blur")
    assert f"blur({cp.BLUR}px)" in cp.page(o, COLOR, "art.png", "t")
