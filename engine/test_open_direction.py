"""switch 37_open_direction (E-639): off nothing changes; on, code adds nothing to a picture's look that its order did not say"""
import json
import re
from pathlib import Path

import pytest

import art_direction as D
import artwork_shortlist as S
import open_direction as O
import open_pages as P
import picture_orders as orders
import post_budget

ROOT = Path(__file__).resolve().parents[1]
COLOR = {"accent": "#E07B39", "accent_text": "#94310A", "counter": "#1F5C7A", "base": "#F8F8FB", "type": "#16202E", "type_soft": "#46505F",
         "slides": {str(n): {"palette": {"ground": g, "accent": "#F2B84B" if g != "#F8F8FB" else "#94310A"}} for n, g in zip(range(1, 9), ["#6E0F1D"] * 7 + ["#F8F8FB"])}}
ORDER = {"medium": "Photograph", "view": "Very close", "shows": "a brass dial on a safe door", "visible": ["the dial"], "setting": "the painted steel door", "crop": "the door runs out on every side",
         "light": "one lamp from the left", "surface": "chipped paint", "colour": "door in counter, dial true to life", "calm": "the unlit lower half of the door"}
SLIDES = [{"type": "cover"}, {"heading": "Frauds reported in FY26 involved ₹48,379 crore", "dek": "That is up 56% from the previous year.", "block": "para", "copy": ["Fewer cases were reported."]},
          {"heading": "Reported fraud cases fell to 10,085", "dek": "Banks had reported 23,707 a year earlier.", "block": "para", "copy": ["Fewer cases came in."], "follow": "Follow The Rupee Magazine"},
          {"heading": "18 of 97 airports lack flights", "dek": "They were built under one scheme.", "block": "para", "copy": ["No flights are scheduled now."]},
          {"heading": "Banks change what they report", "dek": "Rules changed in July 2024.", "block": "bullets", "bullets": ["Only frauds on the bank count.", "Cases fell to 293.", "They involved ₹29 crore."]}, {"type": "end"}]
FACTS = [{"id": "F01", "status": "OK", "text": "18 of the 97 airports built under the scheme do not have flights."},
         {"id": "F02", "status": "OK", "text": "Cases fell to 10,085 in FY26 from 23,707 a year earlier."},
         {"id": "F03", "status": "OK", "text": "Collections were ₹18,561 crore in FY17."}, {"id": "F04", "status": "OK", "text": "Collections reached ₹1.81 trillion in FY26."}]


def switched(monkeypatch, *names):
    monkeypatch.setattr(post_budget, "phase_on", lambda n, s=None: n in names)


def test_the_switch_is_off_and_needs_its_two_neighbours(monkeypatch):
    econ = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]["economics"]["budget"]
    assert econ["phases"][D.OPEN].startswith("off ") and D.OPEN not in econ["phase_slugs"] and not D.is_open("evening-2026-12-26-v2")
    switched(monkeypatch, D.OPEN)
    assert not D.is_open("x")
    switched(monkeypatch, D.OPEN, D.APPROACHES, D.INNER)
    assert D.is_open("x")


def test_without_the_switch_an_order_is_bought_with_today_s_words(monkeypatch):
    """the same answer, the switch off: the prompt is picture_orders' own, to the letter"""
    from test_art_direction import reply
    switched(monkeypatch, D.APPROACHES, D.INNER)
    monkeypatch.setattr(O, "text", lambda *a, **k: pytest.fail("reached with the switch off"))
    r = reply("hybrid", "direction")
    D.answer(r, "x")
    assert "Colours only: " in r["cover_spec"]["options"][0]["art"]["prompt"]


def test_code_adds_no_pale_ground_and_no_empty_frame():
    o, notes, lacks = O.tidy(ORDER)
    said = O.text(o, COLOR, "#F3E4F0", ("bottom", 48), dark=True)
    assert not lacks and not re.search(r"plain|even|empty|inside the frame|margin", said.lower()) and "F3E4F0" not in said
    assert "fills the frame to every edge" in said and "blue #1F5C7A" in said and "unlit lower half" in said and "white words" in said
    before = orders.text(orders.tidy(ORDER)[0], COLOR, "#F3E4F0", ("bottom", 48))
    assert "plain, even" in before and "smooth, empty and even" in before


def test_a_thing_that_should_stand_alone_still_can():
    o, *_ = O.tidy({**ORDER, "setting": "plain", "colour": ""})
    assert "on a plain, even" in O.text(o, COLOR, "#F3E4F0")


def test_a_relation_is_asked_for_only_when_the_fact_needs_one():
    assert O.tidy(ORDER)[2] == [] and "a measured relation" in orders.tidy(ORDER)[2]


def test_a_technique_is_borrowed_with_the_place_it_is_seen_or_not_at_all():
    good = {"from": "studio/artwork/bm-x/01.jpg", "technique": "tight crop from below", "seen": "the dial is cut by the top edge"}
    o, *_ = O.tidy({**ORDER, "borrow": good})
    assert o["borrow"] == good and "dial is cut by the top edge" in O.text(o, COLOR) and any("clear, faint or absent" in x for x in O.reviewer(o))
    o, notes, _ = O.tidy({**ORDER, "borrow": {"from": good["from"], "technique": "nice"}})
    assert "borrow" not in o and any("nothing is borrowed" in x for x in notes)


def test_either_cover_option_may_borrow_only_from_the_six(monkeypatch):
    switched(monkeypatch, D.OPEN, D.APPROACHES, D.INNER)
    monkeypatch.setattr(O, "six", lambda slug: ["in"])
    monkeypatch.setattr(O, "lend", lambda slug, p, six: "studio/editor-assets/x/a.jpg" if "bm-in/" in p else None)
    opt = lambda i, b: {"id": i, "approach": "direction", "claim": {"lines": ["Bank fraud"], "x": 60, "y": 800, "w": 900, "size": 96, "ink": "white"},  # noqa: E731
                        "art": {"order": {**ORDER, "borrow": {"from": f"studio/artwork/bm-{b}/01.jpg", "technique": "t", "seen": "s"}}, "ref": ["other"]}}
    r = {"color": COLOR, "cover_spec": {"options": [opt("a", "out"), opt("c", "in")]}}
    D.answer(r, "x")
    a, c = r["cover_spec"]["options"]
    assert a["art"]["ref"] == [] and a["approach"] == "direction" and "borrow" not in a["art"]["order"]
    assert c["art"]["ref"] == ["studio/editor-assets/x/a.jpg"] and c["approach"] == "hybrid" and "white words" in c["art"]["prompt"]


def test_the_example_shows_no_colour_to_copy():
    assert O.no_colours('{"base": "#FBFAFC"}') == '{"base": "#RRGGBB"}'


def test_the_brief_is_told_a_measure_only_when_grounds_really_were_pale(monkeypatch, tmp_path):
    import sameness
    monkeypatch.setattr(sameness, "recent", lambda slug, n: ["p", "q"])
    monkeypatch.setattr(sameness, "PALETTE_REG", tmp_path / "r.json")
    rows = lambda *g: json.dumps({p: [{"slide": n + 2, "ground": x} for n, x in enumerate(g)] for p in ("p", "q")})  # noqa: E731
    (tmp_path / "r.json").write_text(rows(*["#F8F8FB"] * 6))
    assert "12 of the last 12" in O.pale_line("x")
    (tmp_path / "r.json").write_text(rows(*["#F8F8FB", "#6E0F1D"] * 3))
    assert O.pale_line("x") == ""


# ---------------------------------------------------------------- the pages
def test_every_word_of_a_slide_stands_once_and_in_its_order():
    for n, kind in ((2, "numeral"), (2, "document"), (5, "document"), (2, "between"), (5, "rail")):
        page, why = P.make(kind, n, SLIDES, COLOR, ROOT / "studio/carousels/x", "a.png")
        assert page, why
        said = " ".join(re.sub(r"<[^>]+>", " ", page).split())
        s = SLIDES[n - 1]
        assert said.startswith(s["heading"].split()[0]) and said.count(s["dek"]) == 1
        for x in s.get("copy") or s.get("bullets"):
            assert said.count(x) == 1
        assert [w for w in said.split() if w in s["heading"].split()][:len(s["heading"].split())] == s["heading"].split()


def test_a_year_or_two_figures_make_no_numeral_page():
    for head in ("What the 2024 rule changed", "Margins may reach 8.5% to 8.75%", "UDAN 6.0 opens again", "Banks report more"):
        assert P.make("numeral", 2, [{}, {**SLIDES[1], "heading": head}, {}], COLOR, ROOT)[0] is None


def shares(page):
    return [float(x) for x in re.findall(r"\* ([\d.]+)\)", page)]


def test_a_data_page_is_drawn_to_scale_from_confirmed_facts():
    T = P.compose.tokens(COLOR, SLIDES[2], 3)
    page, _, labels = P.data("FY26 = 10,085; a year earlier = 23,707", FACTS, 3, SLIDES[2], SLIDES, T, COLOR)
    assert shares(page) == pytest.approx([1, 10085 / 23707], abs=1e-4) and "10,085" in labels
    with pytest.raises(ValueError):
        P.data("FY26 = 10,085; a year earlier = 33,707", FACTS, 3, SLIDES[2], SLIDES, T, COLOR)


def test_trillion_and_crore_are_one_measure():
    """₹1.81 trillion beside ₹18,561 crore hid a tenfold rise (midday-2026-12-30-v2)"""
    T = P.compose.tokens(COLOR, SLIDES[1], 2)
    page, *_ = P.data("FY17 = ₹18,561 crore; FY26 = ₹1.81 trillion", FACTS, 2, SLIDES[1], SLIDES, T, COLOR)
    assert shares(page) == pytest.approx([18561 / 181000, 1], abs=1e-4)
    assert [g[2] for g in P.one_measure([("a", "5 km", 5.0, "km"), ("b", "₹1 crore", 1.0, "₹ crore")])] == [5.0, 1.0]


def test_a_part_stands_inside_its_whole_only_when_the_fact_says_so():
    T = P.compose.tokens(COLOR, SLIDES[3], 4)
    page, *_ = P.data("airports built under the scheme = 97; do not have flights = 18", FACTS, 4, SLIDES[3], SLIDES, T, COLOR)
    assert 'data-inner="part"' in page and f"width:{18 / 97 * 1080:.1f}px" in page
    assert P.part_whole([("x", "10,085", 10085.0, ""), ("y", "23,707", 23707.0, "")], FACTS) is None


def test_words_over_a_picture_are_measured_and_get_a_gradient_before_a_band(tmp_path):
    from PIL import Image
    import random
    random.seed(1)
    calm = Image.new("RGB", (1280, 1600), "#101820")
    busy = Image.effect_noise((160, 200), 120).resize((1280, 1600)).convert("RGB")
    calm.save(tmp_path / "calm.png")
    busy.save(tmp_path / "busy.png")
    page, why = P.make("bleed", 2, SLIDES, COLOR, tmp_path, str(tmp_path / "calm.png"))
    assert page and "data-veil" not in page and "#FFFFFF" in page
    page, why = P.make("bleed", 2, SLIDES, COLOR, tmp_path, str(tmp_path / "busy.png"))
    assert page is None or "data-veil" in page


def test_a_page_that_can_not_hold_its_words_says_why():
    long = {**SLIDES[1], "copy": ["This sentence is far too long for a narrow column of words beside a tall picture, because it needs more than the three lines that the house allows."]}
    page, why = P.make("rail", 2, [{}, long, {}], COLOR, ROOT, "a.png")
    assert page is None and "four lines" in why


# ---------------------------------------------------------------- the six
def test_the_six_are_six_ways_and_one_statue_does_not_come_back():
    rows, past, seen = S.catalogue(), [], []
    facts = lambda t: [{"id": "F01", "status": "OK", "text": t}]  # noqa: E731
    for k, t in enumerate(("The government scheme spent money on airports", "Bank fraud amounts rose, the RBI said", "Tax collections on share gains rose", "Rice exporters may earn more")):
        got = S.pick(rows, f"evening-2026-12-{10 + k}", facts(t), past, span=True)["pictures"]
        assert len(got) == 6 and len({p["medium"] for p in got}) >= 3
        past.append([p["id"] for p in got])
        seen += past[-1]
    assert max(seen.count(i) for i in seen) == 1


def test_a_screenshot_is_lent_as_its_artwork_alone():
    rows = S.catalogue()
    cropped = next(r for r in rows if r.get("crop"))
    if not (S.BOOKMARKS / cropped["id"]).is_dir():
        pytest.skip("no shelf here")
    from PIL import Image
    d = S.BOOKMARKS / cropped["id"]
    whole = Image.open(d / S.rj(d / "bookmark.json")["images"][0]).size
    assert S.art_of(cropped["id"]).height < whole[1]


@pytest.mark.parametrize("kind,how,n", [("document", "slips", 5), ("numeral", "field", 2)])
def test_a_page_has_a_second_setting_with_the_same_words(kind, how, n):
    words = lambda h: sorted(" ".join(re.sub(r"<[^>]+>", " ", h).split()).split())  # noqa: E731
    a, _ = P.make(kind, n, SLIDES, COLOR, ROOT)
    b, why = P.make(kind, n, [{**s, "setAs": how} if i == n - 1 else s for i, s in enumerate(SLIDES)], COLOR, ROOT)
    assert b, why
    assert words(a) == words(b) and a != b


def test_bars_that_lie_down_keep_their_lengths():
    s = {**SLIDES[2], "setAs": "laid"}
    page, _, labels = P.data("FY26 = 10,085; a year earlier = 23,707", FACTS, 3, s, SLIDES, P.compose.tokens(COLOR, s, 3), COLOR)
    got = [float(x) for x in re.findall(r'data-bar="[\d.]+" style="[^"]*?width:([\d.]+)px', page)]
    assert got[1] / got[0] == pytest.approx(10085 / 23707, abs=2e-3) and got[0] == 1080 and "10,085" in labels


def test_refused_figures_get_a_page_and_not_a_blank(monkeypatch):
    """slide 2 of the banking demonstration: the line said "a year earlier", its fact said "in the previous year", and the slide stood empty"""
    got = {2: {"job": "SCALE", "buys": True, "why": "the fact does not say it"}}
    spec = {"slides": SLIDES}
    D.open_settings("x", spec, COLOR, FACTS, got, "SLIDE 2: SCALE | a year earlier = ₹31,034 crore; FY26 = ₹48,379 crore\n")
    assert got[2]["job"] == "NUMERAL" and "48,379" in got[2]["html"] and not got[2]["buys"] and got[2]["instead"]


def test_the_brief_tells_how_the_last_posts_were_built(monkeypatch):
    import likeness
    import sameness
    monkeypatch.setattr(sameness, "recent", lambda slug, n: ["p"])
    monkeypatch.setattr(likeness, "ways", lambda root, p: {1: {"form": "cover"}, 2: {"form": "NUMERAL"}, 3: {"form": "rail", "medium": "documentary photograph of a long thing"}})
    assert "2 numeral · 3 rail (documentary photograph of a)" in O.pages_line("x")
    monkeypatch.setattr(likeness, "ways", lambda root, p: {})
    assert O.pages_line("x") == ""


def test_time_runs_from_left_to_right():
    names = lambda *x: [g[0] for g in P.earliest_first([(n, "1", 1.0, "") for n in x])]  # noqa: E731
    assert names("FY26", "a year earlier") == ["a year earlier", "FY26"] and names("previous year", "FY26") == ["previous year", "FY26"]
    assert names("FY25", "previous fiscal") == ["FY25", "previous fiscal"] and names("this year", "last year") == ["last year", "this year"]
    assert names("FY26", "FY17", "FY25") == ["FY17", "FY25", "FY26"] and names("airports built", "no flights") == ["airports built", "no flights"]


def test_a_drawn_slide_3_says_what_stands_behind_its_words(monkeypatch, tmp_path):
    """the rehearsals of tax and banking both stopped before the render: gate "Follow on slide 3" asks for `art`, and a page of figures orders none (E-642)"""
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    monkeypatch.setattr(D, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda name, slug: name == D.INNER)
    monkeypatch.setattr(D, "chosen", lambda slug: ({}, None))
    monkeypatch.setattr(D, "settings", lambda *a: {3: {"job": "SCALE", "html": "<p>1</p>", "labels": ["1"]}})
    for open_, want in ((True, "No picture: code draws the slide's own figures as the page"), (False, None)):
        monkeypatch.setattr(D, "is_open", lambda slug: open_)
        spec = {"slides": [{}, {}, {"heading": "x"}, {}]}
        D.prepare("x", spec)
        assert spec["slides"][2].get("art") == want


def test_the_closing_slide_reads_on_its_own_ground(tmp_path):
    import carousel
    import compose
    color = {"ground": ["#1F0D06", "#0E4A37"], "type": "#1A0C12", "type_soft": "#4B3A42", "accent": "#F2C14A", "approved": ["#F1F7F3"],
             "slides": {"8": {"palette": {"ground": "#0E4A37", "accent": "#F2C14A"}, "type": "#F1F7F3"}}}
    (tmp_path / "color.json").write_text(json.dumps(color))
    before, after = carousel.post_theme(tmp_path), carousel.end_theme(tmp_path, {"palette": {"ground": "#0E4A37", "accent": "#F2C14A"}}, 8)
    assert compose.contrast(before["ink"], before["canvas"][0]) < 1.2                     # what the rehearsal showed
    assert set(after["canvas"]) == {"#0E4A37"} and compose.contrast(after["ink"], "#0E4A37") > 7


def test_a_ground_the_gate_refuses_gets_the_nearest_that_passes(monkeypatch):
    import carousel
    import slide_fields
    c = {"ground": ["#6F0E1F"], "approved": ["#6F0E1F", "#8E1226", "#F1F7F3"]}
    assert carousel.ground_family("#6F0E1F")["earth"] and not carousel.ground_family("#8E1226")["earth"]
    monkeypatch.setattr(carousel, "created_of", lambda *a: "2026-12-30T00:00:00Z")
    for open_, want in ((True, "#8E1226"), (False, "#6F0E1F")):
        monkeypatch.setattr(D, "is_open", lambda slug: open_)
        assert slide_fields.safe_ground("x", c, "#6F0E1F") == want


def test_lakh_crore_is_one_unit_on_a_numeral_page():
    page, _ = P.make("numeral", 2, [{}, {**SLIDES[1], "heading": "Long-term gains tax reaches ₹1.81 lakh crore"}, {}], COLOR, ROOT)
    assert ">₹1.81<" in page and ">lakh crore<" in page


def test_a_comparison_may_print_the_figure_it_compares_with():
    """rehearsal of midday-2026-12-30-v2: slide 3 draws FY17 beside FY26, and slide 2 tells FY26 (E-644)"""
    import editorial
    said = lambda s3: [x for x in editorial.writing_issues({"slides": [{"type": "cover"}, {"type": "clip", "heading": "Gains tax reaches ₹1.81 lakh crore"}, {"type": "clip", **s3}, {"type": "end"}]}) if "already said" in x]  # noqa: E731
    new = {"heading": "Gains tax was ₹18,561 crore in FY17", "labels": ["₹18,561 crore", "FY17", "₹1.81 lakh crore", "FY26"]}
    assert said({**new, "drawn": "SCALE"}) == [] and said(new)                                                         # a drawing alone earns it
    assert said({**new, "drawn": "SCALE", "copy": ["It is ₹1.81 lakh crore now."]})                                     # its own sentence does not
    assert said({"heading": "Gains tax again", "drawn": "SCALE", "labels": ["₹1.81 lakh crore", "FY26"]})                # nothing new in the bars


def test_no_tall_picture_is_ordered_for_a_table(monkeypatch, tmp_path):
    """insurance trial, slide 5: a page that is all picture was ordered for a table, which never stands on one; the tall picture was cut to a strip and lost its helmet (E-676)"""
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    order = {"slide": 2, "page": "bleed", "approach": "direction", "medium": "photograph", "view": "eye level", "crop": "all of it is whole", "setting": "a room", "light": "daylight", "surface": "paint",
             "colour": "wall #B5D3C6", "calm": "the wall at the left", "shows": "A helmet hangs on a hook beside six pencil marks", "relations": ["one helmet on one hook"], "visible": ["a helmet"],
             "never": [{"implies": "the claim is settled", "so": "the helmet still hangs"}], "teaches": "how long it is"}
    (d / "picture-orders.json").write_text(json.dumps({"orders": [order]}))
    monkeypatch.setattr(D, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda name, slug: name not in (D.INNER, "41_told_pages"))
    monkeypatch.setattr(D, "chosen", lambda slug: ({}, None))
    monkeypatch.setattr(D, "is_open", lambda slug: True)
    monkeypatch.setattr(D, "ground", lambda color, n: "#B5D3C6")
    monkeypatch.setattr(D, "unrelated", lambda *a: [])
    for body, size in (({"block": "rows", "rows": [{"name": "a", "value": "1"}]}, "2048x1152"), ({"block": "para", "copy": ["Words."]}, "1280x1600")):
        spec = {"slides": [{"type": "cover"}, {"type": "clip", "heading": "Old claims", "fact": "F01", **body}, {"type": "end"}]}
        done = D.prepare("x", spec)
        assert spec["slides"][1].get("artSize") == size, done


def test_a_referenced_scene_must_show_a_change_and_come_from_the_shortlist(tmp_path, monkeypatch):
    monkeypatch.setattr(O,"ROOT",tmp_path)
    (tmp_path/"other.jpg").write_bytes(b"")
    assert O.lend("x","other.jpg",["in"]) is None
    source = "studio/artwork/bm-in/01.jpg"
    assert O.lend("x",source,None) is None
    assert O.lend("x",source,["other"]) is None
    for technique,seen in [("nice","red light"),("engraving","engraving"),("backlight","everywhere")]:
        o,notes,_=O.tidy({**ORDER,"borrow":{"from":source,"technique":technique,"seen":seen}})
        assert "borrow" not in o and any("visible change" in x for x in notes)


@pytest.mark.parametrize("reason",["mask","detail","comparison"])
def test_narrow_rail_preserves_wide_relationships(tmp_path,reason):
    from PIL import Image, ImageDraw
    src=tmp_path/"two.png"
    mask=Image.new("RGB",(800,400),"white")
    draw=ImageDraw.Draw(mask)
    draw.rectangle((20,140,130,340),fill="black")
    if reason=="mask":
        draw.rectangle((670,140,780,340),fill="black")
    mask.save(src)
    order={"page":"rail","at":"upper"}
    if reason=="detail":
        order["borrow"]={"technique":"backlight","seen":"rim on the far right"}
    if reason=="comparison":
        order["relations"]=["a short queue opposite a longer one"]
    for at in ("upper","lower"):
        slide=dict(SLIDES[3],pictureOrder=dict(order,at=at))
        page,why=P.make("rail",2,[{},slide,{}],COLOR,tmp_path,str(src))
        assert page,why
        assert 'data-frame="whole"' in page and 'object-fit:contain' in page
        assert (page.index("<img")<page.index("18 of 97")) == (at=="upper")
        assert page.count(slide["copy"][0])==1


def test_a_single_narrow_detail_keeps_the_column(tmp_path):
    from PIL import Image, ImageDraw
    src=tmp_path/"one.png"
    im=Image.new("RGB",(800,400),"white")
    ImageDraw.Draw(im).rectangle((300,100,350,320),fill="black")
    im.save(src)
    assert not P.keep_frame(src,{},.4)
    assert not P.keep_frame(src,{"relations":["one"]},2)
    page,why=P.make("rail",2,[{},SLIDES[3],{}],COLOR,tmp_path,str(src))
    assert page and 'data-page="rail"' in page,why


def test_vertical_crop_and_overlong_text(tmp_path):
    from PIL import Image
    src = tmp_path / "tall.png"
    Image.new("RGB", (100, 600), "white").save(src)
    order = {"relations": ["top against bottom"]}
    assert P.keep_frame(src, order, .4)
    slide = dict(SLIDES[3], pictureOrder=order, copy=["Very long text. " * 90])
    page, why = P.make("rail", 2, [{}, slide, {}], COLOR, tmp_path, str(src))
    assert not page and "cannot share" in why


@pytest.mark.parametrize("at,edge", [("upper", "left"), ("lower", "right"), ("lower", "left")])
def test_print_holds_reference_edge_and_follow_on_swapped_headlines(tmp_path, at, edge):
    from PIL import Image
    src = tmp_path / "print.png"
    Image.new("RGB", (400, 500), "brown").save(src)
    order = {"at": at, "borrow": {"technique": "raking light", "seen": f"lit {edge} edge"}}
    for heading in ("18 of 97 airports lack flights", "Banks change what they report"):
        slide = dict(SLIDES[2], heading=heading, pictureOrder=order)
        page, why = P.make("rail", 3, [{}, {}, slide, {}], COLOR, tmp_path, str(src))
        assert page, why
        assert f'data-print="{edge}"' in page and "object-fit:contain" in page
        assert page.count(heading) == page.count(slide["follow"]) == 1
        assert (page.index("<img") < page.index(heading)) == (at == "upper")
        assert f'bottom:{P.compose.FOOT + 150}px' in page
        retry, _ = P.make("rail", 3, [{}, {}, slide, {}], COLOR, tmp_path, str(src))
        assert page == retry


def test_facing_refuses_wide_art_and_table_or_copy_overflow(tmp_path):
    from PIL import Image
    src = tmp_path / "print.png"
    Image.new("RGB", (800, 400), "brown").save(src)
    slide = dict(SLIDES[2], pictureOrder={"relations": ["left and right"]})
    page, why = P.make("rail", 3, [{}, {}, slide, {}], COLOR, tmp_path, str(src))
    assert page and 'data-page="mounted"' in page, why
    Image.new("RGB", (400, 500), "brown").save(src)
    for update in (dict(block="rows", rows=[dict(name="A", value="1", change="2")]),
                   dict(copy=["The long story. " * 90])):
        page, why = P.make("rail", 3, [{}, {}, dict(slide, **update), {}], COLOR, tmp_path, str(src))
        assert not page and why
