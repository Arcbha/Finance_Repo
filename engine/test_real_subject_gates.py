"""E-722: a cover on the company's own mark isn't held to the saved-picture share, and pages code draws are no copied build."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402
import marks as M  # noqa: E402
import open_pages  # noqa: E402,F401
import sameness  # noqa: E402

ME = "midday-2026-12-25"
COVER = [{"type": "cover", "coverTest": {"artwork": {"offered": [], "chose": None, "why": "none of the saved pictures shows the company this story is about",
                                                     "taste": {"from": ["a"], "took": "flat colour and one large object"}}}}]


@pytest.fixture
def feed(tmp_path, monkeypatch):
    """nine earlier posts, `used` of them with a saved picture; `real` are the posts whose cover file stands on real marks"""
    def make(used, real=(), on=True, **bad):
        posts = [f"evening-2026-12-1{i}" for i in range(1, 10)]
        (tmp_path / "studio/schedule/build").mkdir(parents=True, exist_ok=True)
        for p in posts[:used]:
            (tmp_path / "studio/artwork" / p).mkdir(parents=True)
            (tmp_path / "studio/artwork" / p / "art.json").write_text(json.dumps({"id": "bm-" + p, "status": "used", "used_by": p}))
        (tmp_path / "studio/artwork").mkdir(exist_ok=True)
        (tmp_path / "studio/artwork/status.json").write_text(json.dumps({"unused": 74}))
        (tmp_path / "palettes.json").write_text(json.dumps({p: [] for p in posts}))
        for s in real:
            d = tmp_path / f"studio/posters/{s}-cover"
            (d / "assets").mkdir(parents=True)
            art = {"src": f"studio/posters/{s}-cover/assets/marks-cover.png", "marks": ["PhonePe"], **bad.get("art", {})}
            if not bad.get("no_file"):
                (d / "assets/marks-cover.png").write_bytes(b"x")
            (d / "cover-spec.json").write_text(bad.get("text") or json.dumps({"chosen": bad.get("chosen", "c"), "options": [{"id": "a", "art": {"src": "other.png"}}, {"id": "c", "art": art}]}))
        monkeypatch.setattr(carousel, "ROOT", tmp_path)
        monkeypatch.setattr(carousel, "PALETTE_REG", tmp_path / "palettes.json")
        monkeypatch.setattr(M, "ROOT", tmp_path)
        monkeypatch.setattr(M, "on", lambda s: on)
        monkeypatch.setattr(M, "post", lambda s: ({}, [], {"lead": bad.get("lead", ["PhonePe"]), "all": [], "gaps": []}))
        monkeypatch.setattr(M, "usable", lambda n: bad.get("usable", True))
        return carousel.artwork_problems(ME, COVER)
    return make


def test_a_cover_on_the_real_mark_passes(feed):
    assert feed(3, [ME]) == []


@pytest.mark.parametrize("bad", [
    {"on": False}, {"chosen": "a"}, {"no_file": True}, {"usable": False}, {"lead": ["Paytm"]}, {"text": "not json"}, {"text": "[]"},
    {"art": {"marks": []}}, {"art": {"src": "studio/posters/x/assets/truck.png"}}, {"art": {"marks": None}}, {"art": {"src": None}}])
def test_any_other_cover_is_still_held(feed, bad):
    assert "artwork share" in feed(3, [ME], **bad)[0]


def test_the_record_is_still_asked_for(feed, monkeypatch):
    feed(3, [ME])
    assert "no coverTest.artwork" in carousel.artwork_problems(ME, [{"type": "cover"}])[0]


def test_the_next_post_does_not_pay_for_it(feed):
    """six with a saved picture, three on real marks: 6 of 7 without them, 6 of 10 with them; five and four: 5 of 6"""
    assert feed(5, [f"evening-2026-12-1{i}" for i in range(6, 10)]) == []


def test_without_real_marks_the_same_feed_is_refused(feed):
    assert "50%" in feed(5)[0]


OWN = '<section class="g page cz custom" id="s3"><div style="margin:auto 72px"><b>hand made page with its own build</b><i style="height:12px"></i></div></section>'
TOLD = '<section class="g page cz told" id="s3" data-page="told" style="--g-ground:#fff"><div style="margin:auto 72px"><b>₹22.1</b><i style="height:12px"></i></div></section>'


@pytest.mark.parametrize("page,seen", [(TOLD, 0), (TOLD.replace("told", "open"), 0), (OWN, 1), (OWN.replace("<b>", '<b data-page="told">'), 1), (TOLD.replace('data-page="told"', 'data-page="other"'), 1)])
def test_only_pages_code_draws_are_left_out(tmp_path, monkeypatch, page, seen):
    monkeypatch.setattr(sameness, "CAR", tmp_path)
    (tmp_path / "x/build").mkdir(parents=True)
    (tmp_path / "x/build/custom-3.html").write_text(page)
    assert len(sameness._pages("x")) == seen


def test_a_copied_page_is_still_caught(tmp_path, monkeypatch):
    monkeypatch.setattr(sameness, "CAR", tmp_path)
    monkeypatch.setattr(sameness, "recent", lambda *a: ["y"])
    for s in "xy":
        (tmp_path / s / "build").mkdir(parents=True)
        (tmp_path / s / "build/custom-3.html").write_text(OWN)
        (tmp_path / s / "build/custom-4.html").write_text(TOLD)
    assert sameness.skeleton("x") == [("y", 1.0)]


# ---- E-723: where a mark stands says what the line says; two sheets in one post are not one slide twice
COLOR = {"base": "#FFFFFF", "brand": {"limit": {"hex": "#B45F00", "text": "#8A4700"}}}


def _rows(at, hexes):
    from PIL import Image
    im = Image.open(at).convert("RGB")
    want = tuple(int(hexes[i:i + 2], 16) for i in (1, 3, 5))
    return im, [y for y in range(0, im.height, 4) if im.getpixel((4, y)) == want]


@pytest.mark.parametrize("name", ["Yes Bank", "PhonePe"])
def test_a_price_closed_below_has_its_mark_under_the_line(tmp_path, name):
    from PIL import ImageChops, Image
    im, line = _rows(M.plate("x", [name], COLOR, tmp_path / "a.png", "₹22.1 deal price", below=("₹21.71", "closing price")), "#B45F00")
    assert line and min(line) == M.LINE * 2
    above_ = im.crop((0, 0, im.width, (M.LINE - 90) * 2))
    assert ImageChops.difference(above_, Image.new("RGB", above_.size, "#FFFFFF")).getbbox() is None       # nothing but words will stand there
    im2, line2 = _rows(M.plate("x", [name], COLOR, tmp_path / "b.png", "₹22.1 deal price"), "#B45F00")
    assert line2 and im2.crop((0, 0, im2.width, min(line2))).getcolors(1) is None                           # the other way round: the mark stands on it


def test_below_without_a_line_is_the_plain_cover(tmp_path):
    a, b = M.plate("x", ["PhonePe"], COLOR, tmp_path / "a.png", "", below=("₹1", "x")), M.plate("x", ["PhonePe"], COLOR, tmp_path / "b.png", "")
    assert a.read_bytes() == b.read_bytes()


@pytest.mark.parametrize("line,limit,under", [("₹22.1 deal price", "", True), ("30% limit", "30% limit", False), ("", "", False)])
def test_the_story_decides_the_side(tmp_path, monkeypatch, line, limit, under):
    monkeypatch.setattr(M, "on", lambda s: True)
    monkeypatch.setattr(M, "ROOT", tmp_path)
    monkeypatch.setattr(M, "post", lambda s: ({}, [], {"lead": ["Yes Bank"], "all": ["Yes Bank"], "gaps": []}))
    monkeypatch.setattr(M, "above", lambda *a: limit)
    monkeypatch.setattr(M, "line_of", lambda *a: line)
    monkeypatch.setattr(M, "closed_under", lambda *a: {"low": ("close", "₹21.71", 21.71), "high": ("deal price", "₹22.1", 22.1)} if under else None)
    r = {"color": COLOR, "cover_spec": {"options": [{"id": "a", "art": {}, "claim": {"lines": ["Yes Bank stock", "closes below", "deal price"]}, "dek": {"lines": ["One line", "and two"]}}]}}
    M.cover("x", r)
    o = r["cover_spec"]["options"][0]
    assert (o["claim"]["y"] < 300) == under
    if under:
        assert o["dek"]["y"] + 2 * 44 * 1.2 < M.LINE - 80


@pytest.mark.parametrize("on,drawn,want", [(True, ["DOCUMENT", "DOCUMENT"], [None, "slips"]), (True, ["DOCUMENT", "PRICE"], [None, None]), (False, ["DOCUMENT", "DOCUMENT"], [None, None]),
                                           (True, ["DOCUMENT", "DOCUMENT", "DOCUMENT"], [None, "slips", None])])
def test_the_second_sheet_is_set_as_slips(monkeypatch, tmp_path, on, drawn, want):
    import art_direction as A
    import told_pages
    monkeypatch.setattr(told_pages, "on", lambda s: on)
    s = [{"drawn": k} for k in drawn]
    monkeypatch.setattr(open_pages, "make", lambda kind, n, slides, *a: (None, "no answer and reason") if slides[n - 1].get("setAs") == "lines" else ("<section>", None))
    A.second_sheet("x", s, {}, tmp_path)
    assert [x.get("setAs") for x in s] == want
    A.second_sheet("x", s, {}, tmp_path)                    # drawn again after a repair: the same pages
    assert [x.get("setAs") for x in s] == want
    if on:                                                  # an answer and its reason: the first drops its sheet, so one sheet at most is left (E-740)
        monkeypatch.setattr(open_pages, "make", lambda *a: ("<section>", None))
        one = [{"drawn": "DOCUMENT"}, {"drawn": "DOCUMENT"}]
        A.second_sheet("x", one, {}, tmp_path)
        assert [x.get("setAs") for x in one] == ["lines", None]
    t = [{"drawn": "DOCUMENT"}, {"drawn": "DOCUMENT"}]
    monkeypatch.setattr(open_pages, "make", lambda *a: (None, "too long"))
    A.second_sheet("x", t, {}, tmp_path)
    assert not any("setAs" in x for x in t)                 # its lines don't fit: it stays a sheet


@pytest.mark.parametrize("facts,want", [([], "₹22.1 deal price"), ([{"id": "F9", "status": "OK", "needs": "It needs approvals."}], "₹22.1 proposed deal price")])
def test_a_price_of_a_deal_that_still_needs_approval_is_proposed(monkeypatch, facts, want):
    f = [{"id": "F1", "status": "OK", "text": "The bank's stock closed at ₹21.71, lower than the deal price of ₹22.1 per share."}, *facts]
    monkeypatch.setattr(M, "above", lambda *a: "")
    monkeypatch.setattr(M, "post", lambda s: ({"slides": [{"title": "Yes Bank stock closes below deal price", "sub": "₹22.1 each. It closed at ₹21.71.", "cite": "F1"}]}, f, {}))
    assert M.line_of("x", ["Yes Bank"]) == want and M.closed_under("x", ["Yes Bank"])["low"][1] == "₹21.71"
    assert M.closed_under("x", ["Yes Bank"], "Yes Bank stock beats deal price") is None and M.closed_under("x", ["Yes Bank", "PhonePe"]) is None
