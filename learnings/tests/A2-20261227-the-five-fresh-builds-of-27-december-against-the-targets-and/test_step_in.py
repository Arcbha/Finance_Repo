"""Words over a trunk at the page's edge step in; two bought covers are not refused for one word (evening-2026-12-27-v2, E-596)"""
import copy
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_build as cb  # noqa: E402

COLOR = {"type": "#1E1A2E", "type_soft": "#57506A", "accent_text": "#8A1246", "base": "#FBFAFC"}
COVER = {"id": "a", "art": {}, "label": {"text": "27 December · Evening", "x": 54, "y": 150, "size": 28, "w": 352},
         "claim": {"lines": ["RBI reserves *fell*", "by $1.17 billion"], "x": 54, "y": 222, "w": 972, "size": 96, "ink": "type", "emph": "accent_text"},
         "dek": {"lines": ["Gold's lower value pulled India's total down", "to $700.87 billion by 18 December."], "x": 54, "y": 450, "w": 972, "size": 44, "ink": "type"}}


def picture(left=0, right=0):
    im = Image.new("RGB", (cb.W, cb.H), "#F06D5E")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, left, cb.H), fill="#6B4A3A")
    d.rectangle((cb.W - right, 0, cb.W, cb.H), fill="#6B4A3A")
    return im


def test_the_words_step_in_together_and_read():
    o, pic = copy.deepcopy(COVER), picture(92, 90)
    notes = cb.settle(o, pic, COLOR)
    assert any("px in" in n for n in notes) and len({o[k]["x"] for k in ("label", "claim", "dek")}) == 1
    assert o["dek"]["x"] >= 104 and 40 <= o["dek"]["size"] <= 44 and not any(o[k].get("plate") for k in ("label", "claim", "dek"))
    assert not any(cb.unread(pic, o[k], k, COLOR) for k in ("label", "claim", "dek"))


def test_a_clear_picture_moves_nothing():
    o = copy.deepcopy(COVER)
    assert not any("px in" in n for n in cb.settle(o, picture(), COLOR)) and o["dek"]["x"] == 54 and o["dek"]["size"] == 44


def test_no_room_beside_it_gets_a_plate():
    o = copy.deepcopy(COVER)
    cb.settle(o, picture(95, 260), COLOR)
    assert o["dek"]["x"] == 54 and o["dek"].get("plate")
