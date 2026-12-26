"""a head under the wordmark: the picture goes down before anything else is bought (E-519, midday-2026-12-25-v2)"""
from PIL import Image, ImageDraw

import cover_build as cb


def option():
    return {"id": "a", "label": {"x": 60, "y": 700, "size": 28, "text": "25 December"},
            "claim": {"x": 60, "y": 768, "size": 96, "lines": ["Acme files", "for a sale"]},
            "dek": {"x": 60, "y": 1090, "size": 44, "lines": ["Buyers wait for the price."]}}


def cover(head=(200, 60, 330, 420)):
    page = Image.new("RGB", (cb.W, cb.H), (250, 200, 90))
    ImageDraw.Draw(page).rectangle(head, fill=(20, 15, 15))
    return page


INK = {"type": 0.01, "white": 1.0}


def test_the_picture_leaves_the_wordmark_and_the_words_stay():
    o = option()
    page, note = cb.free_wordmark(o, cover(), list(INK), INK.get)
    assert note and 36 <= o["art"]["shift"] <= 60 and o["claim"]["y"] == 768
    assert page.getpixel((250, 80)) == page.getpixel((250, 2)) == (250, 200, 90)          # and no second head at the edge


def test_a_clear_wordmark_or_a_filmed_picture_is_left_alone():
    assert cb.free_wordmark(option(), cover((600, 48, 800, 420)), list(INK), INK.get)[1] is None
    assert cb.free_wordmark({**option(), "art": {"stays": True}}, cover(), list(INK), INK.get)[1] is None


def test_a_picture_that_would_run_into_the_words_stays():
    o = option()
    assert cb.free_wordmark(o, cover((200, 48, 330, 690)), list(INK), INK.get)[1] is None and not (o.get("art") or {}).get("shift")
