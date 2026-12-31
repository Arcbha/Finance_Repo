"""The cut of a slide's picture (E-202): slide 3 of premarket-2026-12-24 showed a sliver of a mitt its picture held whole."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose
import preflight

ORANGE = "#FF6B2C"


def drawn(tmp_path, box=None, fill=ORANGE, size=(1080, 1350)):
    im = Image.new("RGB", size, "#D8D8E8")
    if box:
        ImageDraw.Draw(im).ellipse(box, fill=fill)
    im.save(tmp_path / "p.png")
    return tmp_path / "p.png"


def test_the_covers_object_is_shown_whole(tmp_path):
    tall, at = compose.crop_at(drawn(tmp_path, (240, 850, 840, 1250)), 1080 / 480, ORANGE)
    top = at / 100 * (1350 - 480)
    assert tall and top <= 850 and top + 480 >= 1250


def test_an_ordinary_picture_stays_near_its_middle(tmp_path):
    assert compose.crop_at(drawn(tmp_path), 1080 / 480) == (True, 50)
    _, at = compose.crop_at(drawn(tmp_path, (0, 0, 1080, 1100), "#113355"), 1080 / 480)
    assert 30 <= at <= 70


def test_a_wide_picture_is_cut_along_its_width(tmp_path):
    tall, at = compose.crop_at(drawn(tmp_path, (900, 200, 1300, 600), size=(1350, 800)), 0.8, ORANGE)
    left = at / 100 * (1350 - 640)
    assert not tall and left <= 900 and left + 640 >= 1300


def test_an_acronym_the_facts_print_keeps_its_capitals():
    notes = "| F17 | US PCE inflation advanced 3.8% through November. | who |\n| F18 | GOLD SHARES SINK TODAY AGAIN NOW | who |"
    assert preflight.notes_acronyms(notes) == ["PCE"]


def test_what_people_carry_stays_in_the_picture(tmp_path):
    """the four men under their load of files (evening-2026-12-30-v3, E-697)"""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (2048, 1152), "#F0836B")
    d = ImageDraw.Draw(im)
    d.rectangle((80, 120, 2048, 390), fill="#FFFFFF")
    for x in range(200, 2000, 240):
        d.rectangle((x, 390, x + 120, 1080), fill="#222222")
    im.save(tmp_path / "p.png")
    at = compose.high_end(tmp_path / "p.png", 1080 / 304)
    top = at / 100 * (1152 - 2048 * 304 / 1080)
    assert 60 < top < 120                                                                   # the whole load, and air over it
    assert compose.CARRIED.search("the string is at the middle of the load") and not compose.CARRIED.search("two matching helmets")
    im.paste("#335566", (0, 0, 900, 200))
    im.save(tmp_path / "q.png")
    assert compose.high_end(tmp_path / "q.png", 1080 / 304) is None                          # no plain ground: nothing is guessed
