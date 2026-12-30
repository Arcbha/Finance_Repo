"""word_parity.py (E-646): no page form, second setting or fallback band changes the words, and a cover keeps what limits its figure"""
import json
import re

import pytest

import art_direction as D
import compose
import cover_quality
import open_pages as P
import word_parity as W
from test_open_direction import COLOR, FACTS, ROOT, SLIDES

BASMATI = {"title": "Basmati export revenue may rise 18% to 20%", "dek": "Crisil Ratings' forecast for this fiscal"}
BANKING = {"title": "Bank fraud cases fall, amount climbs 56%", "dek": "Reported in FY26, versus a year earlier"}
TABLE = {"heading": "Collections more than doubled", "dek": "More people reported gains.", "block": "rows", "rows": [{"name": "FY21 tax collections", "value": "₹38,711 crore"}, {"name": "FY22 tax collections", "value": "₹85,880 crore"}]}
option = lambda claim, dek=None: {"id": "c", "claim": {"lines": claim, "size": 96, "x": 60, "y": 200, "w": 960, "ink": "type"}, "dek": {"lines": dek, "size": 44, "x": 60, "y": 600, "w": 900, "ink": "type"} if dek else None}  # noqa: E731


def every_page():
    for n in range(2, 6):
        s = SLIDES[n - 1]
        for kind in P.MAKE:
            for as_ in (None, "slips", "field"):
                page, _ = P.make(kind, n, [*SLIDES[:n - 1], {**s, **({"setAs": as_} if as_ else {})}, *SLIDES[n:]], COLOR, ROOT / "studio/carousels/x", "a.png") if kind != "bleed" else (None, None)
                if page:
                    yield f"{kind} {as_} {n}", s, page
        for comp in sorted(set(compose.COMPOSITION.values())):                        # the bands every refused page falls back to
            for block in ("para", "bullets", "numbered"):
                lines = s.get("copy") or s.get("bullets")
                x = {**{k: v for k, v in s.items() if k not in ("copy", "bullets")}, "composition": comp, "block": block, {"para": "copy", "bullets": "bullets", "numbered": "items"}[block]: lines}
                yield f"band {comp} {block} {n}", x, compose.section(x, n, 8, COLOR, ROOT / "studio/carousels/x")


def test_every_form_second_setting_and_fallback_prints_the_approved_words_and_no_other():
    seen = list(every_page())
    assert len({name.split()[0] for name, _, _ in seen}) >= 5 and len(seen) > 60
    assert {name: W.page(s, page) for name, s, page in seen if W.page(s, page)} == {}


@pytest.mark.parametrize("change,told", [(lambda t: t.replace("reported", "", 1), "loses “reported”"), (lambda t: t.replace("Banks had", "For investors, banks had"), "adds"), (lambda t: t.replace("Banks had", "had Banks"), "breaks up")])
def test_a_lost_limit_an_added_claim_and_a_torn_line_are_caught(change, told):
    page, _ = P.make("between", 3, SLIDES, COLOR, ROOT / "studio/carousels/x", "a.png")
    s = {**SLIDES[2]}
    assert W.page(s, page) == [] and told in " ".join(W.page(s, re.sub(r"(<p class=\"g-dek\">.*?</p>)", lambda m: change(m[0]), page)))


def test_make_refuses_such_a_page(monkeypatch):
    monkeypatch.setitem(P.MAKE, "between", lambda *a: ("<p>18 of 97 airports lack flights</p>", {}))
    page, why = P.make("between", 4, SLIDES, COLOR, ROOT, "a.png")
    assert page is None and "loses" in why


def test_a_table_keeps_its_row_names_or_stays_a_table():
    facts = [{"id": "F9", "status": "OK", "text": "Tax collections rose to ₹85,880 crore in FY22 from ₹38,711 crore in FY21."}]
    with pytest.raises(ValueError, match="loses"):
        P.data("FY21 = ₹38,711 crore; FY22 = ₹85,880 crore", facts, 4, TABLE, SLIDES, compose.tokens(COLOR, TABLE, 4), COLOR)
    page, _, labels = P.data("FY26 = 10,085; a year earlier = 23,707", FACTS, 3, SLIDES[2], SLIDES, compose.tokens(COLOR, SLIDES[2], 3), COLOR)
    assert W.page(SLIDES[2], page, [*labels, "A year earlier"]) == []


def test_a_cover_names_what_it_leaves_out():
    assert W.scope(BASMATI, option(["Basmati export", "revenue may", "*rise* 18% to 20%"])) == ["the period it is compared with or counted in", "whose statement it is (Crisil Ratings)"]
    assert W.scope(BANKING, option(["Bank fraud", "cases fall, amount", "climbs 56%"]))[0] == "that it was reported"
    assert W.scope(BASMATI, option(["Basmati export", "revenue may", "rise 18% to 20%"], ["Crisil Ratings' forecast", "for this fiscal"])) == []
    assert W.scope(BANKING, option(["Banks re-reported", "315 older cases"])) == []                       # another figure, held to its own fact elsewhere


def test_the_plan_s_line_comes_back_and_a_loss_it_can_not_mend_fails(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    monkeypatch.setattr(D, "ROOT", tmp_path)
    (d / "carousel.json").write_text(json.dumps({"slides": [BASMATI]}))
    o = option(["Basmati export", "revenue may", "rise 18% to 20%"])
    assert "Crisil" in D.keeps_scope("x", o)[0] and " ".join(o["dek"]["lines"]) == BASMATI["dek"] and "leavesOut" not in o
    sure = option(["Basmati export", "revenue rises", "18% to 20%"])
    (d / "carousel.json").write_text(json.dumps({"slides": [{**BASMATI, "dek": "Crisil Ratings said for this fiscal"}]}))
    D.keeps_scope("x", sure)
    assert sure["leavesOut"] == ["that it is a forecast or a plan"]
    assert any("Meaning" in p for p in cover_quality.problems({"options": [sure]}, {}))


def test_changed_fields_are_listed_one_by_one():
    a, b = {"3": {"dek": "A built airport may lack regular flights."}}, {"3": {"dek": "Indian retail investors can’t count every completed airport."}}
    assert W.against(a, a) == [] and W.against(a, b)[0][:2] == (3, "dek")
