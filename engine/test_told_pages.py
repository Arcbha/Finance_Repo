"""E-715, E-716: real marks of the story's own companies, one colour for one company, and a page or a picture chosen by what it makes plain"""
import json
import re

import pytest

import compose
import deal_words
import marks as M
import share_words
import told_pages as T

SAID = ["PhonePe and Google Pay got another year to comply with the 30% cap on UPI market share, until 31 December, 2027. The combined market share of PhonePe and Google Pay has declined from a peak of 86.45% to 76.81%. "
        "In November 2026 PhonePe led with a share of 44.9% and Google Pay with 31.4%."]
F = lambda i, t: {"id": i, "text": t, "status": "OK"}  # noqa: E731
FACTS = [F("F01", "NPCI has extended the deadline for PhonePe and Google Pay to comply with the 30% UPI volume market share cap by one year, until 31 December 2027."),
         F("F02", "The combined UPI volume market share of PhonePe and Google Pay fell from a peak of 86.45% to 76.81%."), F("F04", "UPI processed 24.7 billion transactions worth ₹31.13 trillion in November 2026."),
         F("F05", "In November 2026, PhonePe had a 44.9% share of UPI transactions, Google Pay 31.4% and Paytm 7.8%."),
         F("F06", "NPCI first proposed the 30% UPI market share cap in 2020, and the deadline has been extended twice before: by two years in December 2022 and by another two years in December 2024."),
         F("F07", "NPCI will conduct periodic reviews of the UPI volume cap and communicate a phased approach in due course based on market conditions.")]
COLOR = {"chosen_by": "colorist", "base": "#FFFFFF", "type": "#16132B", "type_soft": "#474A5C", "accent": "#A63A00", "gain": "#00695A", "loss": "#B3261E",
         "brand": {"PhonePe": {"hex": "#5F259F", "on_dark": "#B182F5"}, "Google Pay": {"hex": "#4285F4", "on_dark": "#8AB4F8"}, "limit": {"hex": "#D94F00", "on_dark": "#FF9A3D"}}, "slides": {}}


def post():
    row = lambda n, v: {"name": n, "value": v, "change": "of UPI transactions"}  # noqa: E731
    return {"slides": [
        {"type": "cover", "heading": "PhonePe and Google Pay get one more year", "dek": "The 30% UPI share limit waits.", "cite": "F01"},
        {"heading": "PhonePe and Google Pay each sit above the limit", "dek": "UPI payment shares, November 2026.", "block": "rows", "rows": [row("PhonePe", "44.9%"), row("Google Pay", "31.4%"), row("Paytm", "7.8%")], "cite": "F05"},
        {"heading": "NPCI gives PhonePe and Google Pay until 31 December 2027", "dek": "It cites customer convenience.", "block": "para", "copy": ["The limit is on each app's share of UPI payments."], "cite": "F01"},
        {"heading": "UPI cap measures each app by its number of payments", "dek": "UPI handled 24.7 billion payments.", "block": "para", "copy": ["A cheap tea and a costly refrigerator each add one payment to the count."], "cite": "F04"},
        {"heading": "PhonePe and Google Pay's joint share was 76.3% in November 2026", "dek": "That is their two shares added up.", "cite": "F02"},
        {"heading": "NPCI first proposed the 30% cap in 2020", "dek": "The worry was UPI leaning too heavily on two apps.", "block": "para",
         "copy": ["The deadline has been extended twice before: by two years in December 2022 and by another two years in December 2024."], "cite": "F06"},
        {"heading": "NPCI will keep reviewing the limit facing PhonePe, Google Pay", "dek": "NPCI will later share a staged plan for its cap.", "block": "para", "copy": ["It will depend on market conditions and UPI's growth."], "cite": "F07"},
        {"type": "end", "heading": "Follow"}]}


@pytest.fixture(autouse=True)
def switched_on(monkeypatch):
    for m in (T, M):
        monkeypatch.setattr(m, "on", lambda slug: slug != "off")
    for m in (deal_words, share_words):
        monkeypatch.setattr(m, "articles", lambda slug: SAID)


ROOF = {"slide": 6, "visible": ["one wide roof", "two massive pillars", "slim posts behind"], "shows": "A huge flat roof rests mainly on two massive coral pillars near the centre.", "teaches": "Why a cap was proposed: a system can rest too heavily on two supports."}
PEGS = {"slide": 7, "visible": ["pegs in the ground", "a string outline of steps"], "shows": "Coral pegs joined with string trace wide steps on bare ground.", "teaches": "A staged plan is set out before it is built."}
TEA = {"slide": 4, "visible": ["a glass of tea", "a refrigerator", "two identical discs"], "shows": "A small glass of tea stands at the left, a refrigerator at the right, one disc before each.", "teaches": "Each counts once."}


def test_each_slide_gets_what_its_own_point_needs():
    got = T.decide("x", post(), FACTS, [ROOF, PEGS, TEA])
    assert {n: j["job"] for n, j in got.items()} == {2: "SHARES", 3: "DAY", 4: "KEEP", 5: "SUM", 6: "DATES", 7: "STATUS"}
    assert got[2]["limit"] == 30 and [e[1] for e in got[6]["events"]] == ["2020", "December 2022", "December 2024", "31 December 2027"] and got[6]["events"][1][2] == "Extended by two years"


@pytest.mark.parametrize("order", [ROOF, PEGS, {**ROOF, "visible": ["a roof with the PhonePe logo", "two pillars with app icons"], "shows": "A roof marked PhonePe and Google Pay rests on two pillars."},
                                   {**ROOF, "shows": "A wide canopy held up by two thick columns.", "visible": ["canopy", "columns"]}, {**PEGS, "shows": "A staircase is chalked on a floor.", "visible": ["a chalk staircase"]}])
def test_a_picture_that_says_nothing_of_the_slide_is_never_ordered(order):
    p = post()
    for s in p["slides"]:                                          # even where no exact page can be drawn
        s["cite"] = "F04" if s.get("cite") in ("F06", "F07") else s.get("cite")
    good, why = T.explains(order, p["slides"][order["slide"] - 1], FACTS, ["PhonePe", "Google Pay", "Paytm"])
    assert not good and "nothing of that" in why


def test_the_reason_behind_an_order_is_never_read():
    a = T.explains({**ROOF, "teaches": "the cap, UPI, two apps, payments, the worry"}, post()["slides"][5], FACTS)
    assert not a[0] and a == T.explains({**ROOF, "teaches": ""}, post()["slides"][5], FACTS)
    assert T.explains(TEA, post()["slides"][3], FACTS)[0] and not T.explains(TEA, post()["slides"][6], FACTS)[0]          # the same picture on another slide


@pytest.mark.parametrize("slide,order,good", [
    ({"heading": "Lenders want gold loans settled by weight", "dek": "A branch weighs the jewellery before it lends."}, {"visible": ["a bangle on a scale"], "shows": "Jewellery lies on a brass weighing scale."}, True),
    ({"heading": "18 regional airports have no flights", "dek": "Their runways stand unused."}, {"visible": ["an empty runway"], "shows": "A runway with grass in its cracks."}, True),
    ({"heading": "The regulator wants faster rulings", "dek": "It has asked for comments."}, {"visible": ["a runner at a start line"], "shows": "A runner crouches at a white line."}, False),
    ({"heading": "Inflation crossed the 6% line", "dek": "Food prices led."}, {"visible": ["a glass thermometer breaking"], "shows": "A thermometer bursts at its top."}, False)])          # a sound metaphor is lost here: said so in the handoff
def test_other_stories(slide, order, good):
    assert T.explains(order, slide, [])[0] is good


def test_every_length_is_exact_and_every_word_is_the_slides_own(tmp_path):
    p = post()
    for n, j in T.decide("x", p, FACTS, []).items():
        if j["job"] in T.MAKE:
            got = T.make(j, n, p["slides"], COLOR, tmp_path)
            assert got.get("html"), (n, got)
            if j["job"] == "SHARES":
                bars = {float(v): float(w) for v, w in re.findall(r'data-bar="([\d.]+)"[^>]*?width:([\d.]+)px', got["html"])}
                one = {round(w / v, 1) for v, w in bars.items()}
                assert len(one) == 1, bars
    line = T.make(T.decide("x", p, FACTS, [])[2], 2, p["slides"], COLOR, tmp_path)["html"]
    assert line.count("of UPI transactions") == 1 and "30% limit for each" in line


@pytest.mark.parametrize("parts,want", [((44.9, 31.4), [45, 31, 24]), ((33.3, 33.3), [33, 33, 34]), ((0.4, 62.0), [0, 62, 38]), ((60.5, 39.5), [61, 39, 0]), ((50, 50), [50, 50, 0]), ((24.5, 24.5, 24.5), [25, 25, 24, 26])])
def test_the_hundred_squares_always_make_a_hundred(parts, want):
    got = T.hundred(parts)
    assert sum(got) == 100 and all(abs(a - b) < 1 for a, b in zip(got, parts)) and got == want


def test_the_sum_is_counted_in_squares(tmp_path):
    p = post()
    page = T.make(T.decide("x", p, FACTS, [])[5], 5, p["slides"], COLOR, tmp_path)["html"]
    assert [page.count(f'<i data-of="{w}"') for w in ("PhonePe", "Google Pay", "All others")] == [45, 31, 24] and "Each square is 1 in every 100, rounded" in page
    p["slides"][4]["dek"] = "That is about three in every four UPI payments."
    assert "Each square is 1 in every 100 UPI payments, rounded" in T.make(T.decide("x", p, FACTS, [])[5], 5, p["slides"], COLOR, tmp_path)["html"]


def test_what_was_lost_since_the_peak_is_shown_only_where_the_slide_says_it(tmp_path):
    p = post()
    page = lambda: T.make(T.decide("x", p, FACTS, [])[5], 5, p["slides"], COLOR, tmp_path)["html"]  # noqa: E731
    assert "data-was" not in page() and "peak" not in page()
    p["slides"][4]["dek"] = "That is their two shares added up, down from a peak of 86.45%."
    assert page().count("data-was") == 10 and "Lost since the peak" in page()          # 76 squares now, 86 then


def test_a_company_keeps_its_colour_and_a_missing_mark_its_name(monkeypatch, tmp_path):
    p = post()
    j = T.decide("x", p, FACTS, [])[2]
    page = T.make(j, 2, p["slides"], COLOR, tmp_path)["html"]
    assert re.search(r'data-of="PhonePe"[^>]*#5F259F', page) and re.search(r'data-of="Google Pay"[^>]*#4285F4', page) and page.count("data-mark=") == 3
    who = M.subjects(p, FACTS)
    assert who["lead"] == ["PhonePe", "Google Pay"] and M.problems(p, COLOR, who, {2: page}) == []
    swapped = page.replace("#5F259F", "#000001").replace("#4285F4", "#5F259F")
    assert any("Google Pay is drawn in the colour of PhonePe" in x for _, x in M.problems(p, COLOR, who, {2: swapped}))
    wrong = page.replace('data-mark="PhonePe"', 'data-mark="Google Pay"')
    assert any("beside the name PhonePe" in x for _, x in M.problems(p, COLOR, who, {2: wrong}))
    assert any("cover only" in x for _, x in M.problems(p, COLOR, who, {2: "<section>PhonePe</section>"}))
    monkeypatch.setattr(M, "SHELF", tmp_path)
    (tmp_path / "marks.json").write_text(json.dumps({"marks": [{"name": "PhonePe", "file": "gone.png", "sha256": "0", "page": "p", "published_by": "PhonePe", "publishers": ["PhonePe"]}]}))
    bare = T.make(j, 2, p["slides"], COLOR, tmp_path)["html"]
    assert "data-mark=" not in bare and "PhonePe" in bare and M.subjects(p, FACTS)["gaps"] == ["PhonePe: its file is missing"]


def test_a_mark_is_the_companys_own_or_none(monkeypatch, tmp_path):
    assert all(M.sound(m) == [] for m in M.book()) and len(M.book()) >= 4
    assert M.find("phonepe")["name"] == "PhonePe" and M.find("Yes") is None and M.find("Google") is None and M.named("Yes, the bank said") == []
    m = M.find("PhonePe")
    assert M.sound({**m, "published_by": "Somebody Else"}) and M.sound({**m, "sha256": "0"}) and M.sound({**m, "page": ""})
    only_talked_of = {"slides": [{"heading": "Lenders get more time"}, {"heading": "PhonePe was asked too"}]}
    assert M.subjects(only_talked_of, [F("F1", "The RBI gave lenders more time.")])["all"] == []


def test_the_post_keeps_to_three_grounds_and_a_post_without_a_brand_is_not_touched():
    eight = ["#FFFFFF", "#0A4A57", "#FFF0A8", "#F58F7C", "#FFFFFF", "#17305A", "#8FD3D7", "#00594A"]
    color = {"slides": {str(n): {"palette": {"ground": g, "accent": "#A63A00"}, "type": "#FFFFFF" if g in ("#0A4A57", "#17305A", "#00594A") else "#111111"} for n, g in enumerate(eight, 1)}}
    was = json.dumps(color)
    M.carry(color, post(), {"all": [], "lead": [], "gaps": []})
    assert json.dumps(color) == was
    M.carry(color, post(), M.subjects(post(), FACTS))
    used = {s["palette"]["ground"] for s in color["slides"].values()}
    assert len(used) <= 3 and used <= set(eight) and all(compose.contrast(s["type"], s["palette"]["ground"]) >= 4.5 for s in color["slides"].values())


def reply():
    return {"color": COLOR, "cover_spec": {"options": [{"id": i, "claim": {"lines": ["PhonePe and", "Google Pay get"], "size": 96}, "dek": {"lines": ["x"], "size": 44}, "art": {"prompt": "lorries"}, "motion": {"action": "x"}} for i in "ac"]}}


def test_one_cover_stands_on_the_real_marks_and_the_artist_may_say_why_not(monkeypatch, tmp_path):
    monkeypatch.setattr(M, "ROOT", tmp_path)
    monkeypatch.setattr(M, "post", lambda slug: (post(), FACTS, M.subjects(post(), FACTS)))
    r = reply()
    said = M.cover("x", r)
    c = r["cover_spec"]["options"][1]
    assert c["art"]["marks"] == ["PhonePe", "Google Pay"] and (tmp_path / c["art"]["src"]).is_file() and "motion" not in c and "prompt" not in c["art"] and "no picture is bought" in said[-1]
    assert r["cover_spec"]["options"][0]["art"] == {"prompt": "lorries"}
    r = reply()
    r["cover_spec"]["options"][0]["exception"] = "the story is the crowd at the counter"
    assert "exception" in M.cover("x", r)[-1] and all("marks" not in o["art"] for o in r["cover_spec"]["options"])
    r = reply()
    assert M.cover("off", r) == [] and r == reply()
    monkeypatch.setattr(M, "usable", lambda n: None if n == "Google Pay" else M.find(n))          # one real mark beside a missing one would take sides
    assert all("marks" not in o["art"] for o in (M.cover("x", r), r)[1]["cover_spec"]["options"])


def test_the_marks_stand_on_the_limit_only_where_the_article_puts_them_above_it():
    assert M.above("x", ["PhonePe", "Google Pay"]) and not M.above("x", ["PhonePe", "Paytm"]) and not M.above("x", ["PhonePe"], ["PhonePe grew its market share."])


def test_many_slides_of_bare_words_are_told_to_the_review_and_no_picture_is_bought_to_hide_it():
    line = lambda n: {"heading": f"The regulator answers question {n}", "dek": "Lenders were told by letter.", "block": "para", "copy": ["Nothing else changed."], "cite": "F9"}  # noqa: E731
    p = {"slides": [{"type": "cover", "heading": "x"}, *[line(n) for n in range(2, 8)], {"type": "end"}]}
    got = T.decide("x", p, [F("F9", "The regulator answered lenders by letter.")], [{"slide": n, "shows": "A ladder leans on a cliff.", "visible": ["a ladder"]} for n in range(2, 8)], sources=[])
    assert [j["job"] for j in got.values()] == ["WORDS"] * 6 and sum("LOOK AT THIS" in j["why"] for j in got.values()) == 3


FULL = {"page": "", "approach": "direction", "medium": "photograph", "view": "eye level", "crop": "all whole", "setting": "a plain room", "light": "daylight", "surface": "paint", "colour": "wall #DADEE8", "calm": "the left",
        "at": "lower", "relations": ["one beside the other"], "never": [{"implies": "a winner", "so": "both are equal"}]}


@pytest.fixture
def bought(monkeypatch, tmp_path):
    """the saved UPI post on a desk of its own; what reaches the image model is counted, nothing is sent"""
    import art_direction as D
    import compose
    import slide_build as B
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "color.json").write_text(json.dumps(COLOR))
    (d / "facts.json").write_text(json.dumps({"facts": FACTS}))
    sent = []

    def run(cmd, **k):
        sent.append(int(cmd[cmd.index("--slide-number") + 1]))
        raise SystemExit("sent")
    for m in (D, B, T):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda name, slug: name != D.INNER)
    monkeypatch.setattr(D, "is_open", lambda slug: True)
    monkeypatch.setattr(D, "chosen", lambda slug: ({}, None))
    monkeypatch.setattr(B, "facts", lambda slug: {})
    monkeypatch.setattr(B, "layouts", lambda: {})
    monkeypatch.setattr(B, "put_right", lambda *a: [])
    monkeypatch.setattr(B, "problems", lambda *a: [])
    monkeypatch.setattr(compose, "composable", lambda *a: True)
    monkeypatch.setattr(B.post_budget, "phase_on", lambda *a: False)
    monkeypatch.setattr(B, "load", lambda slug: json.loads((d / "carousel.json").read_text()))
    monkeypatch.setattr(B, "save", lambda slug, spec: (d / "carousel.json").write_text(json.dumps(spec)))
    monkeypatch.setattr(B.subprocess, "run", run)

    def go(p, orders, nums):
        (d / "carousel.json").write_text(json.dumps(p))
        (d / "picture-orders.json").write_text(json.dumps({"orders": orders}))
        for n in nums * 2:                                 # and again, as a resumed run does
            try:
                B.art("x", [n])
            except SystemExit:
                pass
        return sent, json.loads((d / "carousel.json").read_text())
    return go


def metaphors(exact):
    p = post()
    for n, o in ((6, ROOF), (7, PEGS)):
        p["slides"][n - 1].update(art=o["shows"], artFact=f"{o['shows']}: {o['teaches']}")
        if not exact:                                      # not even a date or an open point to draw: the words get the page
            p["slides"][n - 1].update(cite="F04", copy=["Nothing else has changed."])
    return p


@pytest.mark.parametrize("exact", [True, False])
@pytest.mark.parametrize("how", ["whole order", "order without its medium", "order without anything seen", "no order", "an older settled order", "an older order, changed since"])
def test_an_empty_metaphor_reaches_the_image_model_by_no_road(bought, how, exact):
    p, orders = metaphors(exact), [{**FULL, **ROOF}, {**FULL, **PEGS}]
    if how == "order without its medium":
        orders = [{k: v for k, v in o.items() if k != "medium"} for o in orders]
    elif how == "order without anything seen":
        orders = [{k: v for k, v in o.items() if k not in ("visible", "shows")} for o in orders]
    elif how == "no order":
        orders = []
    elif how.startswith("an older"):
        for o in orders:
            p["slides"][o["slide"] - 1].update(pictureOrder=o, artSize="2048x1152", artRefs=[], **({"artFor": "0"} if "changed" in how else {}))
    sent, left = bought(p, orders, [6, 7])
    assert sent == [] and all(left["slides"][n - 1]["toldBy"]["why"] and "pictureOrder" not in left["slides"][n - 1] and left["slides"][n - 1]["art"].startswith("No picture") for n in (6, 7))


@pytest.mark.parametrize("how", ["whole order", "order without its medium", "no order"])
def test_a_picture_that_explains_is_still_bought(bought, how):
    p, o = post(), {**FULL, **TEA}
    p["slides"][3].update(art=TEA["shows"], artFact=TEA["shows"] + ": " + TEA["teaches"])
    sent, left = bought(p, {"whole order": [o], "order without its medium": [{k: v for k, v in o.items() if k != "medium"}], "no order": []}[how], [4])
    assert sent == [4, 4] and "toldBy" not in left["slides"][3]          # tried once a run; the stand-in never delivers


def test_a_changed_slide_or_order_is_judged_anew():
    p = post()
    s = p["slides"][3]
    s["pictureOrder"], s["artFor"] = TEA, T.stands_on(s, FACTS, TEA)
    assert T.reopen(p["slides"], FACTS, [TEA]) == [] and s["pictureOrder"]
    s["heading"] = "The regulator has not set a date"
    assert T.reopen(p["slides"], FACTS, [TEA]) == [4] and "pictureOrder" not in s
    s["pictureOrder"], s["artFor"] = TEA, T.stands_on(s, FACTS, TEA)
    other = [{**f, "text": f["text"].replace("24.7", "25.1")} if f["id"] == "F04" else f for f in FACTS]
    assert T.reopen(p["slides"], other, [TEA]) == [4]                     # the fact behind it moved
    s["seedreamAssets"], s["artFor"] = ["a.png"], "0"
    assert T.reopen(p["slides"], FACTS, [TEA]) == []                       # paid for: never thrown away


@pytest.mark.parametrize("text,who", [("A phone shows the PhonePe logo on its screen", "PhonePe"), ("Two app icons glow on a counter", "a company"), ("A phone with no logo beside a glass of tea", ""), ("A glass of tea outside a PhonePe shop", "")])
def test_a_mark_is_never_ordered_from_the_model(text, who):
    assert M.ordered({"shows": text}) == who


YES = {"slides": [
    {"type": "cover", "heading": "Yes Bank stock closes below deal price", "dek": "SMBC will buy shares at ₹22.1 each. The stock rose 2.41% to ₹21.71.", "cite": "Y4"},
    {"heading": "Yes Bank backs a proposed 62% stake", "dek": "Japan's Sumitomo Mitsui Financial Group owns 24.9%.", "block": "rows", "rows": [{"name": "Investor", "value": "SMBC, its banking arm"}], "cite": "Y1"},
    {"heading": "Yes Bank closes below the transaction price", "dek": "The price belongs to the stake proposal.", "block": "bullets", "bullets": ["Stock closed at ₹21.71 on Wednesday, up 2.41%.", "Deal price set at ₹22.1 per share.", "The rise left it below."], "cite": "Y4"},
    {"type": "end", "heading": "Follow"}]}


def yes_facts(one="", four=""):
    f = lambda i, t: {"id": i, "text": t, "status": "OK"}  # noqa: E731
    return [f("Y1", one or "Yes Bank's board approved a proposal for SMFG to raise its stake from 24.9% to 62% through a ₹53,180 crore capital infusion."),
            f("Y4", four or "Yes Bank's stock on BSE gained 2.41% on Wednesday, closing at ₹21.71 apiece, lower than the transaction price of ₹22.1 per share.")]


def fixed_ids(p):
    import copy
    p = copy.deepcopy(p)
    for s in p["slides"]:
        if s.get("cite"):
            s["cite"] = s["cite"].replace("Y", "F0")
    return p, [{**f, "id": f["id"].replace("Y", "F0")} for f in yes_facts()]


def test_a_stake_and_two_prices_are_drawn_from_their_own_facts(tmp_path):
    p, facts = fixed_ids(YES)
    got = T.decide("x", p, facts, [], sources=[])
    assert got[2]["job"] == "STAKE" and (got[2]["now"], got[2]["then"]) == ("24.9", "62") and got[3]["job"] == "PRICE" and got[3]["gap"] == "₹0.39"
    a = T.make(got[2], 2, p["slides"], COLOR, tmp_path)["html"]
    assert "width:580.3px" in a and "left:233.1px" in a and "as proposed" in a and "held now" in a and "Half" in a          # 62 and 24.9 of 936
    b = T.make(got[3], 3, p["slides"], COLOR, tmp_path)["html"]
    assert b.count("₹21.71") == 1 and b.count("₹22.1<") == 1 and "Stock closed on Wednesday, up 2.41%" in b and "₹0.39 lower" in b and "The rise left it below." in b


def test_the_holder_is_called_what_the_slide_calls_it():
    p, facts = fixed_ids(YES)
    facts[0]["text"] = facts[0]["text"].replace("SMFG", "Sumitomo Mitsui Financial Group (SMFG)")
    assert T.decide("x", p, facts, [], sources=[])[2]["who"] == "Sumitomo"


@pytest.mark.parametrize("one,four", [
    ("SMFG raised its stake in the insurer to 62%.", "Yes Bank's stock closed at ₹21.71 after the lender raised ₹22.1 crore."),                         # one holding; an amount is no price
    ("Yes Bank's profit margin rose from 24.9% to 62%.", "Yes Bank's stock opened at ₹21.71 and touched ₹22.1."),                                     # no holding; two prices nobody sets against each other
])
def test_nothing_is_drawn_that_the_fact_does_not_set_side_by_side(one, four):
    p, _ = fixed_ids(YES)
    facts = [{"id": "F01", "text": one, "status": "OK"}, {"id": "F04", "text": four, "status": "OK"}]
    assert not {"STAKE", "PRICE"} & {j["job"] for j in T.decide("x", p, facts, [], sources=[]).values()}


def test_a_price_line_stands_only_over_the_headline_it_is_about(monkeypatch):
    p, facts = fixed_ids(YES)
    monkeypatch.setattr(M, "post", lambda slug: (p, facts, {"lead": ["Yes Bank"], "all": ["Yes Bank"], "gaps": []}))
    assert M.line_of("x", ["Yes Bank"], sources=[]) == "₹22.1 deal price"
    assert M.line_of("x", ["Yes Bank"], "Yes Bank board approves plan for 62% Japanese stake", []) == ""
    assert M.line_of("x", ["Yes Bank"], "Yes Bank stock beats deal price", []) == ""


def test_a_person_is_not_a_reason_and_neither_are_coins_in_a_press():
    """a cold reader took the press for printing money"""
    sell = {"heading": "Yes Bank shareholders get a chance to sell", "dek": "SMBC will offer to buy shares from shareholders."}
    assert not T.explains({"visible": ["a shareholder with one paper", "an open window"], "shows": "A woman holds a paper at a window."}, sell, [])[0]
    cash = {"heading": "Yes Bank is set to receive fresh capital", "dek": "SMBC will put in money in return for shares."}
    assert not T.explains({"visible": ["coins about to go in", "a sheet coming out"], "shows": "A hand holds coins over a press; a sheet is halfway out."}, cash, [])[0]
    assert not T.explains({"visible": ["banknotes viewed edge-on"], "shows": "A pile of banknotes."}, cash, [])[0]


def test_the_logo_is_a_window_on_the_untouched_file():
    m = M.find("Yes Bank")
    a, b, c, e = m["box"]
    tag = M.icon("Yes Bank", 84)
    assert M.sound(m) == [] and "overflow:hidden" in tag and f"width:{c - a:.1f}px;height:84px" in tag and 'data-mark="Yes Bank"' in tag


def test_one_share_of_one_whole(tmp_path):
    s = {"heading": "Yes Bank shareholders get a chance to sell", "dek": "SMBC will offer to buy shares.", "block": "para", "copy": ["The offer covers up to 26% of Yes Bank's share capital."], "cite": "F03"}
    p = {"slides": [{"type": "cover", "heading": "c"}, s, {"type": "end"}]}
    fact = lambda t: [{"id": "F03", "text": t, "status": "OK"}]  # noqa: E731
    got = T.decide("x", p, fact("SMBC will make an open offer for up to 26% of its expanded share capital."), [], sources=[])[2]
    assert (got["job"], got["part"], got["bound"]) == ("PART", "26", "up to")
    page = T.make(got, 2, p["slides"], COLOR, tmp_path)["html"]
    assert "Up to 26%" in page and "width:243.4px" in page
    assert T.decide("x", p, fact("Profit rose 26% and the capital is ₹5 crore."), [], sources=[]).get(2) is None          # a rise is not a part
    s["copy"] = ["The offer covers 26% of Yes Bank's share capital."]                                                    # "up to" was lost: nothing is drawn on it
    assert T.decide("x", p, fact("SMBC will make an open offer for up to 26% of its expanded share capital."), [], sources=[]).get(2) is None


def test_a_picture_kept_beside_its_page_leaves_no_colour_code_in_the_build():
    s = {"heading": "H", "art": "Two trucks with coral #F58F7C loads under a bar"}
    T.settle(s, {"job": "DOCUMENT", "reason": "r", "moved": []}, [])
    assert s["toldBy"]["art"] == "Two trucks with coral loads under a bar"


def test_a_refused_plan_picture_keeps_its_page_when_it_is_drawn():
    """asked once before the orders and again when the pages are drawn: the second time the refused picture is no longer there to be refused, and the slide was left half empty"""
    say = {"type": "clip", "heading": "Nomination rights depend on ownership", "dek": "With over half it names most directors.", "block": "bullets", "bullets": ["Other holders keep theirs.", "Independent directors are outside this."],
           "art": "A bank counter with an employee serving a customer"}
    spec = {"slides": [{}, say, {"type": "end"}]}
    first = T.decide("x", spec, [], sources=[])[2]
    assert first["job"] == "WORDS"
    T.settle(say, {"job": "DOCUMENT", "reason": first["why"], "moved": []}, [])
    assert T.decide("x", spec, [], sources=[])[2] == {"job": "WORDS", "why": first["why"]}


# ---- E-725: both things and their relation, not one shared word
COUNT = {"heading": "UPI cap measures each app by its number of payments", "block": "para", "copy": ["A cheap tea and a costly refrigerator each add one payment to the count."]}
FULL = {"visible": ["a glass of tea", "a refrigerator", "two identical discs"], "shows": "A glass of tea at the left, a refrigerator at the right, one disc in front of each.", "relations": ["Exactly one disc in front of each", "The discs are the same size"]}
TWICE = {"heading": "The fee is by weight", "copy": ["Tea counts once. A fridge counts twice."]}
DEAR = {"heading": "A gram of gold costs more than a kilo of silver", "copy": []}
CASES = [
    ("both, one equal marker each", COUNT, FULL, True),
    ("a refrigerator alone", COUNT, {"visible": ["a refrigerator"], "shows": "A mint refrigerator stands in a kitchen."}, False),
    ("a refrigerator alone with a disc", COUNT, {"visible": ["a refrigerator", "one disc"], "shows": "One disc lies in front of a refrigerator.", "relations": ["Exactly one disc"]}, False),
    ("tea alone", COUNT, {"visible": ["a glass of tea"], "shows": "A glass of tea steams on a counter."}, False),
    ("both, nothing that says equal", COUNT, {"visible": ["a glass of tea", "a refrigerator"], "shows": "A glass of tea stands beside a refrigerator."}, False),
    ("its reason says equal, the picture does not", COUNT, {"visible": ["a glass of tea", "a refrigerator"], "shows": "A glass of tea stands beside a refrigerator.", "teaches": "each counts the same"}, False),
    ("the caption turned round", {**COUNT, "copy": ["A refrigerator counts for more than a tea."]}, FULL, False),
    ("the caption of another slide", {"heading": "NPCI will keep reviewing the limit", "copy": ["It will depend on market conditions and growth."]}, FULL, False),
    ("other words for the things", {"heading": "One tea counts as much as one fridge"}, FULL, True),
    ("a difference that is seen", {"heading": "A gram of gold costs more than a kilo of silver", "copy": []}, {"visible": ["a gold grain", "a silver bar"], "shows": "A tiny grain of gold outweighs a large silver bar on a balance.", "relations": ["The gold side hangs lower"]}, True),
    ("a difference that is not seen", {"heading": "A gram of gold costs more than a kilo of silver", "copy": []}, {"visible": ["a gold grain", "a silver bar"], "shows": "A grain of gold beside a silver bar."}, False),
    ("one thing, nothing compared", {"heading": "18 regional airports have no flights", "dek": "Their runways stand unused."}, {"visible": ["an empty runway"], "shows": "A runway with grass in its cracks."}, True),
    ("a metaphor with the slide's own share", {"heading": "The offer covers up to 26% of the bank"}, {"visible": ["four seats in a row", "one gold seat"], "shows": "Four theatre seats, one of them gold.", "relations": ["Exactly one of four seats is gold"]}, True),
    ("the same metaphor, another share", {"heading": "The offer covers up to 62% of the bank"}, {"visible": ["four seats in a row", "one gold seat"], "shows": "Four theatre seats, one of them gold.", "relations": ["Exactly one of four seats is gold"]}, False),
    ("a metaphor without a share", {"heading": "The offer covers up to 26% of the bank"}, {"visible": ["a door ajar"], "shows": "A door stands a little open."}, False),
    ("one colour is no equal count", COUNT, {"visible": ["a glass of tea", "a refrigerator", "three tokens"], "shows": "Both objects are the same colour, two tokens by the fridge and one by the tea."}, False),
    ("one colour and nothing counted", COUNT, {"visible": ["a glass of tea", "a refrigerator"], "shows": "Tea and refrigerator stand side by side.", "relations": ["Both are the same mint colour"]}, False),
    ("equal height is no equal count", COUNT, {"visible": ["a glass of tea", "a refrigerator"], "shows": "A glass of tea beside a refrigerator.", "relations": ["Both stand on the same shelf"]}, False),
    ("one marker told for each", COUNT, {"visible": ["a glass of tea", "a refrigerator"], "shows": "One token lies by the tea and one token lies by the refrigerator."}, True),
    ("the two markers in two fields", COUNT, {"visible": ["a glass of tea with one token", "a refrigerator with one token"], "shows": "Tea and refrigerator stand side by side."}, True),
    ("two fields that disagree", COUNT, {"visible": ["a glass of tea with one token", "a refrigerator with two tokens"], "shows": "One token before each, tea and refrigerator."}, False),
    ("two markers each", COUNT, {"visible": ["a glass of tea", "a refrigerator"], "shows": "Two coins lie by the tea and two coins lie by the refrigerator."}, True),
    ("two sentences, a refrigerator alone", {"heading": "UPI counts payments", "copy": ["Tea counts once. A fridge counts once too."]}, {"visible": ["a refrigerator"], "shows": "A mint refrigerator stands in a kitchen."}, False),
    ("two sentences, both shown", {"heading": "UPI counts payments", "copy": ["Tea counts once. A fridge counts once too."]}, FULL, True),
    ("two sentences that differ, shown equal", {"heading": "The fee is by weight", "copy": ["Tea counts once. A fridge counts twice."]}, FULL, False),
    ("two sentences that differ, shown so", {"heading": "The fee is by weight", "copy": ["Tea counts once. A fridge counts twice."]}, {"visible": ["a glass of tea", "a refrigerator"], "shows": "One coin lies by the tea and two coins lie by the fridge."}, True),
    ("the counts the wrong way round", TWICE, {"visible": ["a glass of tea", "a refrigerator"], "shows": "Two coins lie by the tea and one coin lies by the fridge."}, False),
    ("another multiple", TWICE, {"visible": ["a glass of tea", "a refrigerator"], "shows": "One coin lies by the tea and three coins lie by the fridge."}, False),
    ("the same multiple, larger numbers", TWICE, {"visible": ["a glass of tea", "a refrigerator"], "shows": "Two coins lie by the tea and four coins lie by the fridge."}, True),
    ("told and shown in the other order", TWICE, {"visible": ["a refrigerator", "a glass of tea"], "shows": "Two coins lie by the fridge and one coin lies by the tea."}, True),
    ("one thing with two counts", TWICE, {"visible": ["a glass of tea", "a refrigerator with two coins"], "shows": "One coin lies by the tea and one coin lies by the fridge."}, False),
    ("one thing with two counts, slide says equal", COUNT, {"visible": ["a glass of tea with two coins", "a refrigerator with one coin"], "shows": "One coin lies by the tea and one coin lies by the fridge."}, False),
    ("only one of the two is counted", TWICE, {"visible": ["a glass of tea", "a refrigerator"], "shows": "Two coins lie by the fridge, a glass of tea stands near."}, False),
    ("dearer, and the picture turns it round", DEAR, {"visible": ["a gold grain", "a silver bar"], "shows": "A large bar of silver outweighs a grain of gold on a balance."}, False),
    ("dearer, told from the other side", DEAR, {"visible": ["a gold grain", "a silver bar"], "shows": "The silver bar weighs less than the grain of gold."}, True),
    ("dearer, and the picture says both", DEAR, {"visible": ["a gold grain", "a silver bar"], "shows": "The gold grain outweighs the silver bar.", "relations": ["The silver bar is heavier than the gold grain"]}, False),
    ("a multiple in words", {"heading": "A flight costs twice as much as a train"}, {"visible": ["a plane", "a train"], "shows": "A model plane on a stack.", "relations": ["Three coins under the plane and one coin under the train"]}, False),
    ("a pair of ideas is no pair of things", {"heading": "Airports wait for both flights and funds", "dek": "Their runways stand unused."}, {"visible": ["an empty runway"], "shows": "A runway with grass in its cracks."}, True),
]


@pytest.mark.parametrize("what,slide,order,good", CASES, ids=[c[0] for c in CASES])
def test_a_picture_shows_the_relation_its_slide_tells(what, slide, order, good):
    """written before the first run; first sight is told in the handoff"""
    assert T.explains(order, slide, [])[0] is good, T.explains(order, slide, [])


def test_what_shows_half_of_it_is_never_bought(monkeypatch):
    p = post()
    p["slides"][3]["pictureOrder"] = {"visible": ["a refrigerator"], "shows": "A refrigerator stands in a kitchen."}
    assert "side by side" in T.may_buy("x", p, 4, FACTS)
    p["slides"][3]["pictureOrder"] = FULL
    assert T.may_buy("x", p, 4, FACTS) == ""


def test_what_a_share_rests_on_does_not_take_its_page():
    fact = "Zen will make an open offer for up to 26% of Acme Bank's share capital."
    rests = "However, Zen's stake could rise to 71.42% if the entire 26% is tendered."
    s = {"heading": "Holders could sell", "block": "para", "dek": "The offer covers up to 26% of Acme Bank's share capital.", "copy": ["Zen's stake could rise to 71.42% if all of it is sold."], "cite": "F03"}
    slides = [{"heading": "x"}, s, {"type": "end"}]
    assert T.job(2, slides, [{"id": "F03", "text": f"{fact} {rests}", "rests": rests, "status": "OK"}])["part"] == "26"
    assert T.job(2, slides, [{"id": "F03", "text": f"{fact} {rests}", "status": "OK"}]) is None


def test_the_most_an_owner_could_hold_and_may_vote_are_two_measures():
    rests = "However, Zen's stake could rise to 71.42% if the entire 26% is tendered."
    facts = [{"id": "F03", "text": f"Zen will make an open offer for up to 26% of Acme Bank's share capital. {rests}", "rests": rests, "status": "OK"},
             {"id": "F10", "text": "RBI rules generally cap one foreign investor's stake at 15%. The regulator has made exceptions while retaining the 26% ceiling on voting rights.", "status": "OK"}]
    own = {"heading": "Holders could sell", "block": "para", "copy": ["If all of it is sold, Zen's stake could rise to 71.42%."], "cite": "F03"}
    vote = {"heading": "Acme Bank votes stop at 26% for any owner", "block": "para", "copy": ["One foreign investor is normally held to 15%."], "cite": "F10"}
    slides = [{"heading": "x"}, own, vote, {"type": "end"}]
    assert (T.job(2, slides, facts)["part"], T.job(2, slides, facts)["of"]) == ("71.42", "of the company")
    assert (T.job(3, slides, facts)["part"], T.job(3, slides, facts)["of"]) == ("26", "of the votes")
    vote["heading"] = "One foreign investor is normally held to 15%"
    assert (T.job(3, slides, facts) or {}).get("of") != "of the votes"


def test_a_long_figure_keeps_inside_the_page():
    import inspect
    src = inspect.getsource(T.part)
    assert "size = min(150" in src and "font-size:{size}px" in src and "font-size:150px" not in src


def test_a_wrong_way_round_picture_is_never_bought():
    """all the way to the question asked before an order is sent, first time and on a retry: both wrong orders refused, the slide keeps its words"""
    for shows in ("Two coins lie by the tea and one coin lies by the fridge.", "One coin lies by the tea and three coins lie by the fridge."):
        p = post()
        p["slides"][3].update(heading="The fee is by weight", copy=["Tea counts once. A fridge counts twice."])
        p["slides"][3]["pictureOrder"] = {"visible": ["a glass of tea", "a refrigerator"], "shows": shows}
        assert "as far apart as it says" in T.may_buy("x", p, 4, FACTS) and T.may_buy("x", p, 4, FACTS)
        p["slides"][3]["pictureOrder"]["shows"] = "One coin lies by the tea and two coins lie by the fridge."
        assert T.may_buy("x", p, 4, FACTS) == ""


def test_an_answer_and_its_reason_stand_without_a_sheet():
    import art_direction
    import open_pages
    slides = [{"heading": "x"}, {"heading": "Users can keep their app", "dek": "The limit is on the apps, not on you.", "block": "para", "copy": ["The regulator gave a year more."], "drawn": "DOCUMENT"}, {"type": "end"}]
    slides[1]["setAs"] = "lines"
    page = open_pages.make("document", 2, slides, COLOR, "/tmp")[0]
    assert "data-lines" in page and "data-sheet" not in page
    slides[1]["copy"] = ["word " * 90]
    assert open_pages.make("document", 2, slides, COLOR, "/tmp")[0] is None and art_direction.second_sheet


@pytest.mark.parametrize("dek,shows,good", [
    ("A step-by-step plan for the apps comes later.", "A road with stone steps climbs a hill.", False), ("The offer is still on the table.", "An empty table in a bright room.", False),
    ("The temple raised 40 stone steps.", "A flight of stone steps climbs a hill.", True), ("The maker sold fewer tables.", "An empty table in a bright room.", True)])
def test_a_saying_is_nothing_to_look_at(dek, shows, good):
    assert T.explains({"shows": shows, "visible": [shows.split(" in ")[0]]}, {"heading": "The rule is unchanged", "dek": dek}, [])[0] is good
