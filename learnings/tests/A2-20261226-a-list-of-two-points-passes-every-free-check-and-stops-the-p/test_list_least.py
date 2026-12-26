"""a list of two points is refused while the words are written, not at the render (postmarket-2026-12-17-v2)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dry_run  # noqa: E402
import slide_build as sb  # noqa: E402

SHORT = "entries: write 3 to 5"


def spec(n, items):
    s = [{"n": i, "type": "clip", "layout": "low", "heading": "Gold rose", "dek": "It fell a day earlier.", "block": "para", "copy": ["Gold rose."]} for i in range(1, 9)]
    s[n - 1].update(block="numbered", items=items)
    return {"slug": "synthetic-list", "slides": s}


def said(n, items):
    return [x for x in sb.own_checks(spec(n, items), [n], {}, ["low"]).get(n, []) if SHORT in x]


def test_a_list_needs_three_points_on_a_story_slide():
    assert said(6, ["Gold rose 1.61%.", "It gained ₹1,997."])
    assert not said(6, ["Gold rose 1.61%.", "It gained ₹1,997.", "It fell 2.16% a day earlier."])


def test_the_closing_slide_may_hold_two():                  # grammar.py reads slides 2 to the third-last
    assert not said(7, ["Watch gold.", "Watch the dollar."])


def test_an_empty_list_keeps_its_own_line():
    assert not said(6, [])


def test_the_dry_run_goes_on_past_a_stand_ins_own_contrast():
    c = "✗ cover option a · local contrast below 4.5:1 on ‘Sensex and Bank Nifty also beat theirs.’ — move the text off the artwork"
    assert dry_run.only_contrast(["COVER OPTIONS FAILED: poster.py concepts exit 1", c])
    assert not dry_run.only_contrast([c, "✗ cover option a · 2 % appears in both ‘far above 2%’ and ‘wants 2%’"])
    assert not dry_run.only_contrast(["COVER OPTIONS FAILED: poster.py concepts exit 1"])
