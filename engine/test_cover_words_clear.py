"""a cover's words on the picture as painted: what poster.py refuses is settled by code first (E-596, E-597). No network, no browser."""
import json

from PIL import Image, ImageDraw

import cover_build as cb

COLOR = {"type": "#1E1A2E", "type_soft": "#57506A", "accent_text": "#8A1246", "base": "#FBFAFC"}


def option():
    return {"id": "a", "label": {"text": "27 December · Evening", "x": 54, "y": 150, "size": 28, "w": 352},
            "claim": {"lines": ["RBI reserves *fell*", "by $1.17 billion"], "x": 54, "y": 222, "w": 972, "size": 96, "ink": "type"},
            "dek": {"lines": ["Gold's lower value pulled the total down", "to $700.87 billion by 18 December."], "x": 54, "y": 450, "w": 972,
                    "size": 44, "ink": "type"}}


def picture(*leaves):
    im = Image.new("RGB", (cb.W, cb.H), "#EE7060")
    for box in leaves:
        ImageDraw.Draw(im).rectangle(box, fill="#4A1636")
    return im


def test_one_word_on_a_leaf_moves_all_the_words_in():
    # evening-2026-12-27-v2: "to $700.87 billion" began on a dark leaf; its block as a whole read well, and the post stopped at the options
    o = option()
    notes = cb.settle(o, picture((0, 500, 82, 560)), COLOR)
    xs = {o[k]["x"] for k in ("label", "claim", "dek")}
    assert len(xs) == 1 and 60 < xs.pop() <= 54 + cb.SIDESTEP and not o["dek"].get("plate")
    assert any("the words" in x and "px in" in x for x in notes)
    assert all(o[k]["x"] + o[k]["w"] <= cb.W - cb.SIDE for k in ("claim", "dek"))
    was = json.dumps(o)
    assert not cb.settle(o, picture((0, 500, 82, 560)), COLOR) and json.dumps(o) == was          # settled once


def test_words_that_cannot_move_get_a_plate():
    o = option()
    o["dek"]["lines"][0] = "Gold's lower value pulled India's total down now"
    cb.settle(o, picture((0, 500, 82, 560)), COLOR)
    assert o["dek"].get("plate") == "base" and o["claim"]["x"] == 54


def test_calm_ground_changes_nothing():
    o = option()
    was = json.dumps({k: o[k]["x"] for k in ("label", "claim", "dek")})
    cb.settle(o, picture(), COLOR)
    assert json.dumps({k: o[k]["x"] for k in ("label", "claim", "dek")}) == was and not o["dek"].get("plate")


def test_a_headline_is_measured_as_the_render_measures_it():
    # evening-2026-12-27-v7: three lines of 140 px are 449 px tall to poster.py, 32 % is 432
    assert cb.set_height(3, 140) == 451 and cb.set_height(3, 140) > cb.H * cb.CLAIM_SHARE
    assert cb.set_height(3, 118) < cb.H * cb.CLAIM_SHARE and cb.set_height(4, 96) < cb.H * cb.CLAIM_SHARE


def test_the_fit_makes_a_tall_headline_smaller(monkeypatch):
    o = {"id": "c", "label": {"text": "27 December · Evening", "x": 60, "y": 150, "size": 28}, "art": {"prompt": "a plane, no text"},
         "claim": {"lines": ["SpiceJet", "*seeks* up to", "₹55 billion"], "x": 60, "y": 216, "w": 960, "size": 140, "ink": "type"},
         "dek": {"lines": ["The airline needs money to shore"], "x": 60, "y": 1092, "w": 900, "size": 44, "ink": "type"}}
    cb.preflight({"options": [o]}, COLOR, fit=True)
    assert cb.set_height(3, o["claim"]["size"]) <= cb.H * cb.CLAIM_SHARE and o["claim"]["size"] >= 118
